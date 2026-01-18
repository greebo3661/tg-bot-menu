"""
Inline-клавиатуры для сделок
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List
from models.deal import Deal


def get_deals_keyboard(deals: List[Deal]) -> InlineKeyboardMarkup:
    """Клавиатура со списком сделок и кнопками изменения статуса"""
    builder = InlineKeyboardBuilder()
    for deal in deals:
        builder.button(
            text=f"🔄 {deal.name[:25]}... [{deal.status}]",
            callback_data=f"change_status:{deal.id}"
        )
    builder.adjust(1)
    return builder.as_markup()


def get_status_keyboard(deal_id: int) -> InlineKeyboardMarkup:
    """Клавиатура выбора статуса сделки (по ДЗ)"""
    builder = InlineKeyboardBuilder()
    statuses = ["Новая", "В работе", "Договор", "Оплата", "Закрыта"]
    for status in statuses:
        builder.button(
            text=status,
            callback_data=f"set_status:{deal_id}:{status}"
        )
    builder.button(text="❌ Отмена", callback_data=f"cancel_status:{deal_id}")
    builder.adjust(1)
    return builder.as_markup()
