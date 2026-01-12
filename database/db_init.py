import psycopg2
from config import DATABASE_URL


class DatabaseInitial:
    def __init__(self):
        print("queries.py: Initializing PostgreSQL connection")
        self.connection = psycopg2.connect(DATABASE_URL)
        self.cursor = self.connection.cursor()

    def fill_initial_words(self):
        initial_words = [
            ("красный", "red"),
            ("синий", "blue"),
            ("зеленый", "green"),
            ("желтый", "yellow"),
            ("я", "I"),
            ("ты", "you"),
            ("он", "he"),
            ("она", "she"),
            ("мы", "we"),
            ("они", "they")
        ]
        
        try:
            for russian, english in initial_words:
                self.cursor.execute(
                    """
                    INSERT INTO common_words (russian_word, english_word)
                    VALUES (%s, %s)
                    ON CONFLICT (russian_word, english_word) DO NOTHING
                    """,
                    (russian, english)
                )
            self.connection.commit()
            print("Базовый словарь успешно заполнен")
        except Exception as e:
            print(f"Ошибка при заполнении базового словаря: {e}")
            self.connection.rollback()

