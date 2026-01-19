"""
Reply-клавиатура главного меню
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота"""
    keyboard = [
        [
            KeyboardButton(text="➕ Добавить задачу"),
            KeyboardButton(text="➕ Добавить сделку")
        ],
        [
            KeyboardButton(text="📋 Просмотреть задачи"),
            KeyboardButton(text="💼 Просмотреть сделки")
        ],
        [
            KeyboardButton(text="📊 Статистика"),
            KeyboardButton(text="✨ Получить мотивацию")
        ]
    ]
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        input_field_placeholder="Выберите действие"
    )
