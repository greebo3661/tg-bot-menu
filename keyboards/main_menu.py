"""
Reply-клавиатура главного меню
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота (5 кнопок из задания)"""
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="➕ Добавить задачу"),
        KeyboardButton(text="➕ Добавить сделку")
    )
    builder.row(
        KeyboardButton(text="📋 Просмотреть задачи"),
        KeyboardButton(text="💼 Просмотреть сделки")
    )
    builder.row(
        KeyboardButton(text="✨ Получить мотивацию")
    )
    return builder.as_markup(resize_keyboard=True)
