from aiogram import Router, types
from aiogram.filters import Command
from database.queries import db
import logging

router = Router()
logger = logging.getLogger(__name__) 

@router.message(Command("add"))
async def handle_add_word(message: types.Message):
    """Обработчик команды /add с форматом 'word:перевод'"""
    try:
        text = message.text.replace('/add', '').strip()
        if not text:
            await message.answer("Неправильный формат. Используйте: /add english_word:русское_слово")
            return
            
        parts = [part.strip() for part in text.split(":", 1)]
        
        if len(parts) != 2 or not all(parts):
            await message.answer("Неправильный формат. Используйте: /add english_word:русское_слово")
            return
            
        english_word, russian_word = parts
        
        # Вызываем основную функцию добавления
        await add_word_pair_to_user(message, english_word, russian_word)
        
    except Exception as e:
        logger.error(f"Error in handle_add_word: {e}")
        await message.answer("Ошибка обработки команды. Используйте формат: /add english_word:русское_слово")


async def add_word_pair_to_user(message: types.Message, english_word: str, russian_word: str):
    """Добавляет пару слов в словарь пользователя"""
    user_id = message.from_user.id
    
    try:
        # Проверяем наличие пары в common_words
        word_id = db.get_word_id(english_word, russian_word)
        logger.info(f"Found word_id: {word_id}")
        
        if word_id is not None:
            # Если пара существует в common_words
            if db.word_exists(user_id, word_id):
                await message.answer(f"Пара слов '{english_word} - {russian_word}' уже есть в вашем словаре")
                return True
            
            db.add_user_words(user_id, word_id)
            await message.answer(f"Пара слов '{english_word} - {russian_word}' успешно добавлена!")
            return True
        
        # Если пары нет в common_words
        db.add_temp_words(user_id, english_word, russian_word)
        await message.answer(
            f"Новая пара '{english_word} - {russian_word}' отправлена на проверку модератору.\n"
            "Вы получите уведомление, когда она будет подтверждена."
        )
        return True
        
    except Exception as e:
        logger.error(f"Error in add_word_pair_to_user: {e}", exc_info=True)
        await message.answer("Произошла ошибка при добавлении слов. Мы работаем над этим.")
        return False
    
@router.message(Command("look"))
async def look_user_words(message: types.Message):
    """Позволяет просмотреть личный словарь пользователя"""
    user_id = message.from_user.id
    try:
        words = db.look_user_words(user_id)
        if words:
            response = "Ваши слова:\n" + "\n".join(
                # 0 - word_id, 2 - english_word, 1 - russian_word 
                f"{word[0]}. {word[2]} - {word[1]}"  
                for word in words
            )
            await message.answer(response)
        else:
            await message.answer("У вас пока нет сохраненных слов.")
    except Exception as e:
        logger.error(f"Error in look_user_words: {e}")
        await message.answer("Произошла ошибка при получении словаря")

@router.message(Command("del"))
async def del_words(message: types.Message):
    """Удаляет пару слов из словаря пользователя"""
    try:
        word_id = int(message.text.split()[1]) 
        user_id = message.from_user.id
        
        if db.del_user_words(user_id, word_id):
            await message.answer(f"Пара слов № {word_id} удалена")
            return True
        else:
            await message.answer("Не удалось удалить слово. Возможно, указан неверный номер пары")
            return False

    except (IndexError, ValueError):
        await message.answer("Используйте формат: /del номер_пары")
        return False
    except Exception as e:
        logger.error(f"Error in del_words: {e}", exc_info=True)
        await message.answer("Произошла ошибка при удалении.")
        return False