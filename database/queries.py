import psycopg2
import random
from config import DATABASE_URL
import logging
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        """Инициализация подключения к PostgreSQL"""
        print("queries.py: Initializing PostgreSQL connection")
        self.connection = psycopg2.connect(DATABASE_URL)
        self.cursor = self.connection.cursor()

    def register_user(self, user_id, username):
        """Регистрация пользователя (upsert)"""
        try:
            # Проверяем существование пользователя
            self.cursor.execute("SELECT 1 FROM users WHERE user_id = %s", (user_id,))
            if not self.cursor.fetchone():
                # Добавляем нового пользователя
                self.cursor.execute(
                    "INSERT INTO users (user_id, username) VALUES (%s, %s)",
                    (user_id, username)
                )
                
                # Добавляем стартовые слова 
                self.cursor.execute("SELECT word_id FROM common_words")
                common_words = self.cursor.fetchall()
                if common_words:
                    values = ",".join("(%s,%s)" % (user_id, word[0]) for word in common_words)
                    self.cursor.execute(
                        f"INSERT INTO user_words (user_id, word_id) VALUES {values}"
                    )
                self.connection.commit()
        except Exception as e:
            self.connection.rollback()
            print(f"Error in register_user: {e}")

    async def get_quiz_data(self, user_id):
        """
        Возвращает: (word_to_ask, correct_translation, [options_list])
        """
        try:
            # Получаем слова пользователя
            self.cursor.execute("""
                SELECT c.word_id, c.english_word, c.russian_word 
                FROM user_words u
                JOIN common_words c ON u.word_id = c.word_id
                WHERE u.user_id = %s
            """, (user_id,))
            
            user_words = self.cursor.fetchall()
            if len(user_words) < 4:
                return None  # Мало слов для викторины
                
            quiz_set = random.sample(user_words, 4)
            target_word = quiz_set[0]
            
            dir = random.randint(0, 1)
            if dir == 0:
                question = target_word[1]  # english_word
                correct_answer = target_word[2]  # russian_word
                options = [word[2] for word in quiz_set]  # russian words
            else:
                question = target_word[2]  # russian_word
                correct_answer = target_word[1]  # english_word
                options = [word[1] for word in quiz_set]  # english words
                
            random.shuffle(options)
            return question, correct_answer, options
        except Exception as e:
            print(f"Error in get_quiz_data: {e}")
            return None

    def update_score(self, user_id, delta):    
        try:
            self.cursor.execute(
                "INSERT INTO users (user_id, score) VALUES (%s, %s) "
                "ON CONFLICT (user_id) DO UPDATE SET score = users.score + EXCLUDED.score",
                (user_id, delta) 
            )
            self.connection.commit()

        except Exception as e:
            self.connection.rollback()
            raise RuntimeError(f"Failed to update score for user {user_id}: {str(e)}")

    def get_top_users(self, limit=10):
        try:
            self.cursor.execute(
                """SELECT 
                    u.user_id, 
                    COALESCE(NULLIF(u.username, ''), 'Аноним') as username, 
                    u.score 
                FROM users u 
                ORDER BY u.score DESC 
                LIMIT %s""",
                (limit,)
            )
            rows = self.cursor.fetchall()
            columns = [desc[0] for desc in self.cursor.description]
            result = [dict(zip(columns, row)) for row in rows]
            logger.info(f"DB result: {result}") 
            return result
        except Exception as e:
            logger.error(f"Error in get_top_users: {e}")
            return []
        
    def word_exists(self, user_id: int, word_id: int) -> bool:
        try:
            query = "SELECT 1 FROM user_words WHERE user_id = %s AND word_id = %s"
            self.cursor.execute(query, (user_id, word_id)) 
            result = self.cursor.fetchone()
            return bool(result)
        except Exception as e:
            logger.error(f"Error in word_exists: {e}")
            return False

    def get_word_id(self, english_word: str, russian_word: str) -> Optional[int]:
        """
        Проверяет наличие пары слов в базе common_words и возвращает word_id.
        Если пара не найдена, возвращает None.
        """
        query = """
            SELECT word_id FROM common_words
            WHERE russian_word = %s AND english_word = %s
        """
        try:
            self.cursor.execute(query, (russian_word, english_word))  
            result = self.cursor.fetchone()
            logger.info(f"word_id result {result}")
            return result[0] if result else None

        except Exception as e:
            logger.error(f"Error checking word pair: {e}") 
            return None
        
    def add_temp_words(self, user_id: int, english_word: str, russian_word: str) -> bool:
        """Добавление слова в temp_words. Для проверки."""
        try:
            self.cursor.execute(
                "INSERT INTO temp_words (user_id, english_word, russian_word) VALUES (%s, %s, %s)",
                (user_id, english_word, russian_word)
            )
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Error in add_temp_words: {e}") 
            return False

    def add_user_words(self, user_id: int, word_id: int) -> bool:
        """Добавление слова в user_words. """
        if self.word_exists(user_id, word_id):
            return False
        try:
            self.cursor.execute(
                "INSERT INTO user_words (user_id, word_id) VALUES (%s, %s)",
                (user_id, word_id)
            )
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Error in add_user_word: {e}") 
            return False 

    def look_user_words(self, user_id: int) -> Optional[list]:
        """Возвращает список слов пользователя или None если слов нет"""
        try:
            self.cursor.execute(
                "SELECT cw.word_id, cw.russian_word, cw.english_word " \
                "FROM common_words cw " \
                "JOIN user_words uw ON cw.word_id = uw.word_id " \
                "WHERE user_id = %s",
                (user_id,)
            )
            return self.cursor.fetchall()
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Error in look_user_words: {e}")
            return None

    def del_user_words(self, user_id: int, word_id: int) -> bool:
        """Удаление слова в user_words. """
        if not self.word_exists(user_id, word_id):
            return False
        try:
            self.cursor.execute(
               "DELETE FROM user_words WHERE user_id = %s AND word_id = %s",
                (user_id, word_id)
            )
            self.connection.commit()
            logger.info(f"Удалена пара слов: {word_id} у пользователя: {user_id}")
            return True
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Error in del_user_words: {e}") 
            return False 
      

db = DatabaseManager()