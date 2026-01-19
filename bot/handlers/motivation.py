"""
Обработчик получения мотивации через LLM
"""
from aiogram import Router, F
from aiogram.types import Message
from services.llm_service import llm
from keyboards.main_menu import get_main_menu_keyboard

router = Router()


@router.message(F.text == "✨ Получить мотивацию")
async def get_motivation(message: Message):
    """Генерация мотивационной фразы через LLM"""
    # Отправляем "печатает..."
    await message.answer("✨ Генерирую мотивацию...")
    
    # Генерируем мотивацию
    motivation_text = await llm.generate_motivation()
    
    await message.answer(
        f"<b>💪 Мотивация на день:</b>\n\n"
        f"<i>{motivation_text}</i>",
        reply_markup=get_main_menu_keyboard()
    )
