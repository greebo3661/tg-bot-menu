"""
Обработчики для работы со сделками (FSM)
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from states.deal_states import DealStates
from services.db_service import db
from keyboards.main_menu import get_main_menu_keyboard
from keyboards.deal_keyboards import get_deals_keyboard, get_status_keyboard, DEAL_STATUSES
import logging

router = Router()
logger = logging.getLogger(__name__)


@router.message(F.text == "➕ Добавить сделку")
async def add_deal_start(message: Message, state: FSMContext):
    """Начало добавления сделки"""
    await message.answer(
        "💼 <b>Новая сделка</b>\n\n"
        "Введите название сделки:\n"
        "<i>Пример: Поставка оборудования ООО Ромашка</i>"
    )
    await state.set_state(DealStates.waiting_for_name)


@router.message(DealStates.waiting_for_name)
async def deal_name_entered(message: Message, state: FSMContext):
    """Пользователь ввёл название сделки"""
    name = message.text.strip()
    
    # Валидация
    if len(name) < 5:
        await message.answer(
            "❌ Название слишком короткое\n\n"
            "Минимум 5 символов для нормального описания сделки:"
        )
        return
    
    if len(name) > 200:
        await message.answer(
            "❌ Название слишком длинное\n\n"
            "Максимум 200 символов. Сократите:"
        )
        return
    
    await state.update_data(deal_name=name)
    await message.answer(
        "💰 <b>Сумма сделки</b>\n\n"
        "Введите сумму в рублях:\n"
        "<i>Примеры: 150000 или 1500000.50</i>"
    )
    await state.set_state(DealStates.waiting_for_amount)


@router.message(DealStates.waiting_for_amount)
async def deal_amount_entered(message: Message, state: FSMContext):
    """Пользователь ввёл сумму"""
    try:
        # Парсинг суммы
        amount_str = message.text.replace(",", ".").replace(" ", "").replace("₽", "")
        amount = float(amount_str)
        
        # Валидация суммы
        if amount <= 0:
            await message.answer("❌ Сумма должна быть больше нуля")
            return
        
        if amount > 1_000_000_000:  # 1 млрд лимит
            await message.answer("❌ Слишком большая сумма. Проверьте ввод")
            return
        
        await state.update_data(deal_amount=amount)
        
        # Предлагаем статусы кнопками
        builder = InlineKeyboardBuilder()
        initial_statuses = ["Новая", "Квалификация", "Презентация"]
        for status in initial_statuses:
            emoji = DEAL_STATUSES.get(status, "📌")
            builder.button(
                text=f"{emoji} {status}",
                callback_data=f"initial_status:{status}"
            )
        builder.adjust(1)
        
        await message.answer(
            "📊 <b>Начальный статус</b>\n\n"
            "Выберите этап воронки продаж:",
            reply_markup=builder.as_markup()
        )
        await state.set_state(DealStates.waiting_for_status)
        
    except ValueError:
        await message.answer(
            "❌ Неверный формат суммы\n\n"
            "Введите число (например: 50000 или 150000.50):"
        )


@router.callback_query(F.data.startswith("initial_status:"))
async def deal_status_selected(callback: CallbackQuery, state: FSMContext):
    """Выбран статус при создании сделки"""
    status = callback.data.split(":", 1)[1]
    
    data = await state.get_data()
    deal_name = data.get("deal_name")
    deal_amount = data.get("deal_amount")
    
    # Сохраняем в БД
    try:
        deal_id = await db.add_deal(
            user_id=callback.from_user.id,
            name=deal_name,
            amount=deal_amount,
            status=status
        )
        
        emoji = DEAL_STATUSES.get(status, "📌")
        
        await callback.message.edit_text(
            f"✅ <b>Сделка создана!</b>\n\n"
            f"📝 Название: {deal_name}\n"
            f"💰 Сумма: {deal_amount:,.2f} ₽\n"
            f"📊 Статус: {emoji} {status}\n\n"
            f"💪 <i>Каждая сделка — шаг к успеху. Вперёд!</i>"
        )
        
        # Возвращаем главное меню
        await callback.message.answer(
            "Выберите действие:",
            reply_markup=get_main_menu_keyboard()
        )
        
        logger.info(f"Deal created: user={callback.from_user.id}, id={deal_id}, amount={deal_amount}")
        
    except Exception as e:
        logger.error(f"Failed to create deal: {e}")
        await callback.answer("❌ Ошибка сохранения. Попробуйте ещё раз", show_alert=True)
    
    await state.clear()
    await callback.answer()


@router.message(F.text == "💼 Просмотреть сделки")
async def view_deals(message: Message):
    """Просмотр всех сделок пользователя с аналитикой"""
    deals = await db.get_deals(message.from_user.id)
    
    if not deals:
        await message.answer(
            "📭 <b>Нет сделок</b>\n\n"
            "Начните с создания первой сделки!\n"
            "Используйте кнопку <b>➕ Добавить сделку</b>",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    # Аналитика
    total_amount = sum(d.amount for d in deals)
    closed_deals = [d for d in deals if d.status == "Закрыта"]
    closed_amount = sum(d.amount for d in closed_deals)
    
    # Формируем список сделок
    text = f"💼 <b>Ваши сделки ({len(deals)})</b>\n\n"
    
    # Аналитика сверху
    text += f"💰 Общая сумма: <b>{total_amount:,.2f} ₽</b>\n"
    text += f"✅ Закрыто: {len(closed_deals)} шт. на <b>{closed_amount:,.2f} ₽</b>\n"
    
    if len(deals) > len(closed_deals):
        active_amount = total_amount - closed_amount
        text += f"🔄 В работе: {len(deals) - len(closed_deals)} шт. на <b>{active_amount:,.2f} ₽</b>\n"
    
    text += "\n" + "─" * 30 + "\n\n"
    
    # Список сделок
    for i, deal in enumerate(deals, 1):
        emoji = DEAL_STATUSES.get(deal.status, "📌")
        text += f"{i}. <b>{deal.name}</b>\n"
        text += f"   💰 {deal.amount:,.2f} ₽\n"
        text += f"   {emoji} {deal.status}\n"
        text += f"   📅 {deal.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
    
    text += "<i>Нажмите на сделку для изменения статуса:</i>"
    
    await message.answer(
        text,
        reply_markup=get_deals_keyboard(deals)
    )


@router.callback_query(F.data.startswith("change_status:"))
async def change_status_callback(callback: CallbackQuery, state: FSMContext):
    """Выбор сделки для изменения статуса"""
    deal_id = int(callback.data.split(":")[1])
    
    # Получаем текущую сделку
    deals = await db.get_deals(callback.from_user.id)
    current_deal = next((d for d in deals if d.id == deal_id), None)
    
    if not current_deal:
        await callback.answer("❌ Сделка не найдена", show_alert=True)
        return
    
    await state.update_data(selected_deal_id=deal_id)
    
    emoji = DEAL_STATUSES.get(current_deal.status, "📌")
    
    await callback.message.edit_text(
        f"💼 <b>{current_deal.name}</b>\n\n"
        f"💰 Сумма: {current_deal.amount:,.2f} ₽\n"
        f"📊 Текущий статус: {emoji} <b>{current_deal.status}</b>\n\n"
        f"Выберите новый статус:",
        reply_markup=get_status_keyboard(deal_id, current_deal.status)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("set_status:"))
async def set_status_callback(callback: CallbackQuery, state: FSMContext):
    """Установка нового статуса сделки"""
    parts = callback.data.split(":")
    deal_id = int(parts[1])
    new_status = parts[2]
    
    success = await db.update_deal_status(deal_id, callback.from_user.id, new_status)
    
    if success:
        emoji = DEAL_STATUSES.get(new_status, "📌")
        await callback.answer(f"✅ Статус → {emoji} {new_status}")
        
        logger.info(f"Deal status updated: deal_id={deal_id}, status={new_status}")
        
        # Возвращаем обновлённый список сделок
        await view_deals_after_update(callback)
    else:
        await callback.answer("❌ Не удалось изменить статус", show_alert=True)
    
    await state.clear()


@router.callback_query(F.data == "back_to_deals")
async def back_to_deals_callback(callback: CallbackQuery, state: FSMContext):
    """Возврат к списку сделок"""
    await view_deals_after_update(callback)
    await callback.answer()
    await state.clear()


async def view_deals_after_update(callback: CallbackQuery):
    """Вспомогательная функция для обновления списка сделок"""
    deals = await db.get_deals(callback.from_user.id)
    
    # Аналитика
    total_amount = sum(d.amount for d in deals)
    closed_deals = [d for d in deals if d.status == "Закрыта"]
    closed_amount = sum(d.amount for d in closed_deals)
    
    text = f"💼 <b>Ваши сделки ({len(deals)})</b>\n\n"
    text += f"💰 Общая сумма: <b>{total_amount:,.2f} ₽</b>\n"
    text += f"✅ Закрыто: {len(closed_deals)} шт. на <b>{closed_amount:,.2f} ₽</b>\n"
    
    if len(deals) > len(closed_deals):
        active_amount = total_amount - closed_amount
        text += f"🔄 В работе: {len(deals) - len(closed_deals)} шт. на <b>{active_amount:,.2f} ₽</b>\n"
    
    text += "\n" + "─" * 30 + "\n\n"
    
    for i, deal in enumerate(deals, 1):
        emoji = DEAL_STATUSES.get(deal.status, "📌")
        text += f"{i}. <b>{deal.name}</b>\n"
        text += f"   💰 {deal.amount:,.2f} ₽\n"
        text += f"   {emoji} {deal.status}\n"
        text += f"   📅 {deal.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
    
    text += "<i>Нажмите на сделку для изменения статуса:</i>"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_deals_keyboard(deals)
    )
