"""
Обработчик команды /start и главного меню
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from keyboards.main_menu import get_main_menu_keyboard

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Команда /start - приветствие и главное меню"""
    await message.answer(
        "👋 <b>Добро пожаловать в бот-помощник для менеджера по продажам!</b>\n\n"
        "Я помогу тебе:\n"
        "• 📋 Планировать задачи с дедлайнами\n"
        "• 💼 Отслеживать сделки через воронку продаж\n"
        "• 📊 Анализировать конверсию и результаты\n"
        "• ✨ Получать мотивацию на день от AI\n\n"
        "Выбери действие:",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Команда /help - помощь"""
    await message.answer(
        "<b>📖 Помощь по боту</b>\n\n"
        "<b>Команды:</b>\n"
        "/start - Главное меню\n"
        "/stats - Статистика по сделкам и задачам\n"
        "/help - Эта справка\n\n"
        "<b>Функции:</b>\n"
        "• <b>➕ Добавить задачу</b> - Создать задачу с дедлайном\n"
        "• <b>📋 Просмотреть задачи</b> - Список задач с удалением\n"
        "• <b>➕ Добавить сделку</b> - Создать сделку в воронке продаж\n"
        "• <b>💼 Просмотреть сделки</b> - Сделки с аналитикой и сменой статусов\n"
        "• <b>✨ Получить мотивацию</b> - AI-мотивация на день\n\n"
        "<b>Воронка продаж:</b>\n"
        "🆕 Новая → 🔍 Квалификация → 📊 Презентация → 🤝 Переговоры → "
        "📝 Договор → 💳 Оплата → ✅ Закрыта\n\n"
        "<i>Используй /stats для просмотра статистики</i>",
        reply_markup=get_main_menu_keyboard()
    )
