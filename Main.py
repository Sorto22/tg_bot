import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import TOKEN
from database.db_init import DatabaseInitial
from handlers.commands import router as commands_router
from handlers.learning import router as learn_router
from handlers.rating import router as rating_router
from handlers.words_management import router as word_router


async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    dp.include_router(commands_router)
    dp.include_router(learn_router)
    dp.include_router(rating_router)
    dp.include_router(word_router)
    logging.basicConfig(level=logging.INFO)

    print('Бот запускается')
    await dp.start_polling(bot)
    

if __name__ == "__main__":
    try:
        db_init = DatabaseInitial()
        db_init.fill_initial_words()  # Заполнение начального словаря
        
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен")
    except Exception as e:
        print(f"Произошла ошибка: {e}")
