"""
Обработчик команды /start и главного меню
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, WebAppInfo, InlineKeyboardButton, InlineKeyboardMarkup
from keyboards.main_menu import get_main_menu_keyboard
import os

router = Router()

# URL Web App (настрой под свой домен или localhost)
WEBAPP_URL = os.getenv("WEBAPP_URL", "http://localhost")


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Команда /start - приветствие и Web App"""
    
    # Web App кнопка
    webapp_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🚀 Открыть приложение",
            web_app=WebAppInfo(url=WEBAPP_URL)
        )]
    ])
    
    await message.answer(
        "👋 <b>Добро пожаловать в Sales Manager!</b>\n\n"
        "Я помогу тебе:\n"
        "• 💼 Управлять сделками через воронку продаж\n"
        "• 📋 Отслеживать задачи с дедлайнами\n"
        "• 📊 Анализировать конверсию и результаты\n"
        "• ✨ Получать мотивацию от AI\n\n"
        "Нажми кнопку ниже, чтобы открыть приложение:",
        reply_markup=webapp_kb
    )
    
    # Дополнительно показываем обычное меню
    await message.answer(
        "Или используй команды:",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Команда /help - помощь"""
    
    webapp_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🚀 Открыть Web App",
            web_app=WebAppInfo(url=WEBAPP_URL)
        )]
    ])
    
    await message.answer(
        "<b>📖 Помощь по боту</b>\n\n"
        "<b>Web App</b> (рекомендуется):\n"
        "Нажми кнопку ниже для полнофункционального интерфейса с:\n"
        "• Управлением сделками и задачами\n"
        "• Визуальной воронкой продаж\n"
        "• Детальной аналитикой\n\n"
        "<b>Команды бота:</b>\n"
        "/start - Главное меню\n"
        "/stats - Статистика\n"
        "/help - Эта справка\n\n"
        "<b>Кнопки меню:</b>\n"
        "• <b>➕ Добавить задачу/сделку</b>\n"
        "• <b>📋 Просмотреть задачи/сделки</b>\n"
        "• <b>📊 Статистика</b>\n"
        "• <b>✨ Получить мотивацию</b>\n\n"
        "<i>Web App даёт лучший опыт работы! 🚀</i>",
        reply_markup=webapp_kb
    )
