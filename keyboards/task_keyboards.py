"""
Inline-клавиатуры для задач
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List
from models.task import Task


def get_tasks_keyboard(tasks: List[Task]) -> InlineKeyboardMarkup:
    """Клавиатура со списком задач и кнопками удаления"""
    builder = InlineKeyboardBuilder()
    for task in tasks:
        builder.button(
            text=f"🗑 Удалить: {task.name[:30]}...",
            callback_data=f"delete_task:{task.id}"
        )
    builder.adjust(1)  # По одной кнопке в ряд
    return builder.as_markup()
