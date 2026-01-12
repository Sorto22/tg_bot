from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.queries import db

router = Router()

async def send_quiz(message: types.Message, user_id: int = None):
    """Функция генерации и отправки вопроса"""
    current_user_id = user_id if user_id else message.from_user.id
    quiz_data = await db.get_quiz_data(current_user_id)
    
    if not quiz_data:
        await message.answer("Недостаточно слов для обучения. Добавьте свои слова.")
        return

    question, answer, options = quiz_data

    builder = InlineKeyboardBuilder()
    for option in options:
        is_correct = "1" if option == answer else "0"
        callback_str = f"check:{is_correct}:{question}" 
        builder.button(text=option, callback_data=callback_str)
    
    builder.button(text="Меню ↩️", callback_data="back_to_menu")
    builder.button(text="Далее ➡️", callback_data="next_question")
    builder.adjust(2, 2)

    await message.answer(
        f"Как переводится слово: *{question}*?",
        reply_markup=builder.as_markup(),
        parse_mode="Markdown"
    )

@router.message(Command("learn"))
async def learn_handler(message: types.Message):
    await send_quiz(message)

@router.callback_query(F.data.startswith("check:"))
async def check_answer(callback: types.CallbackQuery):
    _, is_correct, question = callback.data.split(":")
    user_id = callback.from_user.id
    
    if is_correct == "1":
        db.update_score(user_id, 10)
        text = f"✅ Правильно! *{question}* \n+10 очков."
    else:
        db.update_score(user_id, -5)
        text = f"❌ Неверно. Слово было: *{question}*"

    await callback.message.edit_text(text, parse_mode="Markdown")
    await send_quiz(callback.message, user_id=user_id)
    await callback.answer()

@router.callback_query(F.data == "next_question")
async def next_question_handler(callback: types.CallbackQuery):
    await send_quiz(callback.message, user_id=callback.from_user.id)
    await callback.answer()