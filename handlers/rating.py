from aiogram import Router, types
from aiogram.filters import Command
# from aiogram.utils.markdown import hbold, hlink, hcode, hpre, text
from database.queries import db  
import logging


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = Router()

@router.message(Command("rating"))
async def rating_handler(message: types.Message):
    try:
        top_users = db.get_top_users(limit=10)
        
        if not top_users:
            await message.answer("Рейтинг пока пуст.")
            return
        
        response = ["🏆 *Рейтинг участников:*", ""]
        for idx, user in enumerate(top_users, 1):
            name = user.get('username', f"User{user['user_id']}")
            score = user.get('score', 0)
            response.append(f"{idx}. {name} — {score} очков")
            
        await message.answer("\n".join(response), parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error in rating handler: {e}")
        await message.answer("Произошла ошибка при получении рейтинга")