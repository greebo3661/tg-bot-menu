"""
Обработчик статистики по задачам и сделкам
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from services.db_service import db
from keyboards.main_menu import get_main_menu_keyboard
import logging

router = Router()
logger = logging.getLogger(__name__)


async def show_stats(message: Message):
    """Общая функция показа статистики"""
    user_id = message.from_user.id
    
    try:
        # Получаем данные
        tasks = await db.get_tasks(user_id)
        deals = await db.get_deals(user_id)
        
        # Статистика по сделкам
        total_deals = len(deals)
        if total_deals > 0:
            total_amount = sum(d.amount for d in deals)
            closed_deals = [d for d in deals if d.status == "Закрыта"]
            closed_count = len(closed_deals)
            closed_amount = sum(d.amount for d in closed_deals)
            
            cancelled_deals = [d for d in deals if d.status == "Отменена"]
            cancelled_count = len(cancelled_deals)
            
            active_count = total_deals - closed_count - cancelled_count
            active_amount = sum(d.amount for d in deals if d.status not in ["Закрыта", "Отменена"])
            
            conversion_rate = (closed_count / total_deals * 100) if total_deals > 0 else 0
            avg_deal_amount = total_amount / total_deals if total_deals > 0 else 0
        else:
            total_amount = closed_count = closed_amount = cancelled_count = 0
            active_count = active_amount = conversion_rate = avg_deal_amount = 0
        
        # Формируем текст
        text = "📊 <b>Ваша статистика</b>\n\n"
        
        text += "💼 <b>Сделки</b>\n"
        if total_deals > 0:
            text += f"├ Всего: {total_deals} шт.\n"
            text += f"├ Общая сумма: <b>{total_amount:,.2f} ₽</b>\n"
            text += f"├ ✅ Закрыто: {closed_count} ({conversion_rate:.1f}%) на <b>{closed_amount:,.2f} ₽</b>\n"
            text += f"├ 🔄 В работе: {active_count} на <b>{active_amount:,.2f} ₽</b>\n"
            text += f"├ ❌ Отменено: {cancelled_count}\n"
            text += f"└ Средний чек: <b>{avg_deal_amount:,.2f} ₽</b>\n\n"
        else:
            text += "└ Пока нет сделок\n\n"
        
        text += "📋 <b>Задачи</b>\n"
        if tasks:
            text += f"└ Активных: {len(tasks)} шт.\n\n"
        else:
            text += "└ Все задачи выполнены!\n\n"
        
        # Мотивация
        if conversion_rate >= 50:
            text += "🔥 <i>Отличная конверсия! Так держать!</i>"
        elif conversion_rate >= 25:
            text += "💪 <i>Хороший темп. Продолжай работать!</i>"
        elif total_deals > 0:
            text += "📈 <i>Есть над чем работать. Вперёд к результату!</i>"
        else:
            text += "🚀 <i>Время начать продавать!</i>"
        
        await message.answer(text, reply_markup=get_main_menu_keyboard())
        
        logger.info(f"Stats viewed: user={user_id}, deals={total_deals}, tasks={len(tasks)}")
        
    except Exception as e:
        logger.error(f"Failed to fetch stats: {e}")
        await message.answer(
            "❌ Ошибка загрузки статистики",
            reply_markup=get_main_menu_keyboard()
        )


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Команда /stats"""
    await show_stats(message)


@router.message(F.text == "📊 Статистика")
async def btn_stats(message: Message):
    """Кнопка статистики"""
    await show_stats(message)
