from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from . import learning, words_management, rating

router = Router()

async def show_reply_menu() -> ReplyKeyboardMarkup:
    """Создает и возвращает клавиатуру основного меню."""
    builder = ReplyKeyboardBuilder()
    buttons = [
        KeyboardButton(text="Учить слова 🎯"),
        KeyboardButton(text="Добавить слово ➕"),
        KeyboardButton(text="Рейтинг 📊"),
        KeyboardButton(text="Помощь ℹ️")
    ]
    builder.add(*buttons)
    builder.adjust(2, 2)
    return builder.as_markup(resize_keyboard=True, persistent=True)

@router.message(Command("start", "menu"))
async def show_menu(message: types.Message):
    """Обработчик команд /start и /menu."""
    reply_markup = await show_reply_menu()
    await message.answer("Выберите действие:", reply_markup=reply_markup)
    if message.text == "/start":
        await message.answer("Привет! Я помогу тебе учить английские слова 🚀")

@router.message(F.text == "Учить слова 🎯")
async def handle_learning(message: types.Message):
    await learning.send_quiz(message)

@router.message(F.text == "Добавить слово ➕")
async def handle_add_word(message: types.Message):
    await message.answer("Введите слово в формате:\n/add cat:кот")
    await words_management.add_word_pair_to_user(message, english_word, russian_word)

@router.message(F.text == "Удалить слово")
async def del_user_words(message: types.Message):
    await message.answer("Введите номер в формате:\n/del 1")
    await words_management.del_words(message)

@router.message(F.text == "Рейтинг 📊")
async def handle_rating(message: types.Message):
    await rating.rating_handler(message)

@router.message(F.text == "Помощь ℹ️")
async def show_help(message: types.Message):
    await message.answer(
        "Доступные действия:\n"
        "- Учить слова: кнопка '🎯'\n"
        "- Добавить слово: кнопка '➕'\n"
        "- Посмотреть рейтинг: кнопка '📊'\n\n"
        "Или используйте команды:\n"
        "/start - Главное меню\n"
        "/learn - Учить слова\n"
        "/rating - Рейтинг\n"
        "/add - Добавить слово\n"
        "/look - Просмотр словаря пользователя\n"
        "/del - Удалить слово из словаря пользователя"
    )

@router.callback_query(F.data == "back_to_menu")
async def back_to_menu_handler(callback: types.CallbackQuery):
    """Обработчик возврата в меню из callback'а"""
    reply_markup = await show_reply_menu()
    await callback.message.answer(
        "Выберите действие:", 
        reply_markup=reply_markup
    )
    await callback.message.delete()
    await callback.answer()