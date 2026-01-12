import psycopg2
from config import DATABASE_URL


class DatabaseStart:
    def __init__(self):
        print("queries.py: Initializing PostgreSQL connection")
        self.connection = psycopg2.connect(DATABASE_URL)
        self.cursor = self.connection.cursor()

    def db_init(self):
        # создание таблиц и заполнение начального словаря
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                            user_id BIGINT PRIMARY KEY,
                            username VARCHAR(100),
                            score INTEGER DEFAULT 0
                            );
                CREATE TABLE IF NOT EXISTS common_words (
                            word_id SERIAL PRIMARY KEY,
                            russian_word VARCHAR(100) NOT NULL,
                            english_word VARCHAR(100) NOT NULL,
                            UNIQUE (russian_word, english_word)
                            );
                CREATE TABLE IF NOT EXISTS user_words (
                            user_id BIGINT REFERENCES users(user_id) ON DELETE CASCADE,
                            word_id INTEGER REFERENCES common_words(word_id) ON DELETE CASCADE,
                            PRIMARY KEY (user_id, word_id)
                            );
                CREATE TABLE IF NOT EXISTS temp_words (
                            user_id BIGINT REFERENCES users(user_id) ON DELETE CASCADE,
                            russian_word VARCHAR(100) NOT NULL,
                            english_word VARCHAR(100) NOT NULL,
                            UNIQUE (russian_word, english_word)
                            );
              """)
            self.connection.commit()
        except Exception as e:
            print(f"ошибка создания таблиц в БД: {e}")
            

db = DatabaseStart()
db.db_init()






