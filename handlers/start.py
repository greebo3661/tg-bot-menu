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
        "👋 <b>Добро пожаловать в бот-помощник для менеджера по продажам и маркетолога!</b>\n\n"
        "Я помогу тебе:\n"
        "• Планировать задачи\n"
        "• Отслеживать сделки\n"
        "• Получать мотивацию на день\n\n"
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
        "/help - Эта справка\n\n"
        "<b>Функции:</b>\n"
        "• <b>Добавить задачу</b> - Создать новую задачу с названием и временем\n"
        "• <b>Просмотреть задачи</b> - Список всех задач с возможностью удаления\n"
        "• <b>Добавить сделку</b> - Создать новую сделку с суммой и статусом\n"
        "• <b>Просмотреть сделки</b> - Список всех сделок с возможностью изменения статуса\n"
        "• <b>Получить мотивацию</b> - Мотивационная фраза от AI на день\n",
        reply_markup=get_main_menu_keyboard()
    )
