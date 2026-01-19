"""
Inline-клавиатуры для сделок
"""
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List
from models.deal import Deal


# Статусы с эмодзи для воронки продаж
DEAL_STATUSES = {
    "Новая": "🆕",
    "Квалификация": "🔍",
    "Презентация": "📊",
    "Переговоры": "🤝",
    "Договор": "📝",
    "Оплата": "💳",
    "Закрыта": "✅",
    "Отменена": "❌"
}


def get_deals_keyboard(deals: List[Deal]) -> InlineKeyboardMarkup:
    """Клавиатура со списком сделок и кнопками изменения статуса"""
    builder = InlineKeyboardBuilder()
    for deal in deals:
        emoji = DEAL_STATUSES.get(deal.status, "📌")
        builder.button(
            text=f"{emoji} {deal.name[:30]}",
            callback_data=f"change_status:{deal.id}"
        )
    builder.adjust(1)
    return builder.as_markup()


def get_status_keyboard(deal_id: int, current_status: str) -> InlineKeyboardMarkup:
    """Клавиатура выбора статуса сделки с воронкой"""
    builder = InlineKeyboardBuilder()
    
    for status, emoji in DEAL_STATUSES.items():
        # Подсвечиваем текущий статус
        prefix = "✓ " if status == current_status else ""
        builder.button(
            text=f"{prefix}{emoji} {status}",
            callback_data=f"set_status:{deal_id}:{status}"
        )
    
    builder.button(text="« Назад к списку", callback_data="back_to_deals")
    builder.adjust(2)  # 2 кнопки в ряд
    return builder.as_markup()
