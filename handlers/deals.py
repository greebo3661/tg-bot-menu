"""
Обработчики для работы со сделками (FSM)
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from states.deal_states import DealStates
from services.db_service import db
from keyboards.main_menu import get_main_menu_keyboard
from keyboards.deal_keyboards import get_deals_keyboard, get_status_keyboard

router = Router()


@router.message(F.text == "➕ Добавить сделку")
async def add_deal_start(message: Message, state: FSMContext):
    """Начало добавления сделки"""
    await message.answer("📝 Введите название сделки (например: Сделка с ООО Ромашка):")
    await state.set_state(DealStates.waiting_for_name)


@router.message(DealStates.waiting_for_name)
async def deal_name_entered(message: Message, state: FSMContext):
    """Пользователь ввёл название сделки"""
    await state.update_data(deal_name=message.text)
    await message.answer("💰 Введите сумму сделки (например: 50000):")
    await state.set_state(DealStates.waiting_for_amount)


@router.message(DealStates.waiting_for_amount)
async def deal_amount_entered(message: Message, state: FSMContext):
    """Пользователь ввёл сумму"""
    try:
        amount = float(message.text.replace(",", ".").replace(" ", ""))
        await state.update_data(deal_amount=amount)
        await message.answer("📊 Введите статус сделки (например: В процессе, Закрыта):")
        await state.set_state(DealStates.waiting_for_status)
    except ValueError:
        await message.answer("❌ Неверный формат суммы. Введите число (например: 50000):")


@router.message(DealStates.waiting_for_status)
async def deal_status_entered(message: Message, state: FSMContext):
    """Пользователь ввёл статус — сохраняем сделку"""
    data = await state.get_data()
    deal_name = data.get("deal_name")
    deal_amount = data.get("deal_amount")
    deal_status = message.text
    
    # Сохраняем в БД
    deal_id = await db.add_deal(
        user_id=message.from_user.id,
        name=deal_name,
        amount=deal_amount,
        status=deal_status
    )
    
    await message.answer(
        f"✅ Сделка <b>'{deal_name}'</b> добавлена!\n"
        f"💰 Сумма: {deal_amount:,.2f} ₽\n"
        f"📊 Статус: {deal_status}\n\n"
        f"💪 <i>Каждая сделка — это шаг к успеху!</i>",
        reply_markup=get_main_menu_keyboard()
    )
    
    await state.clear()


@router.message(F.text == "💼 Просмотреть сделки")
async def view_deals(message: Message):
    """Просмотр всех сделок пользователя"""
    deals = await db.get_deals(message.from_user.id)
    
    if not deals:
        await message.answer(
            "📭 У вас пока нет сделок.\n\n"
            "Добавьте первую сделку через главное меню!",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    # Формируем список сделок
    text = "<b>💼 Ваши сделки:</b>\n\n"
    for i, deal in enumerate(deals, 1):
        text += f"{i}. <b>{deal.name}</b>\n"
        text += f"   💰 Сумма: {deal.amount:,.2f} ₽\n"
        text += f"   📊 Статус: {deal.status}\n"
        text += f"   📅 {deal.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
    
    text += "Нажмите кнопку ниже, чтобы изменить статус сделки:"
    
    await message.answer(
        text,
        reply_markup=get_deals_keyboard(deals)
    )


@router.callback_query(F.data.startswith("change_status:"))
async def change_status_callback(callback: CallbackQuery, state: FSMContext):
    """Выбор сделки для изменения статуса"""
    deal_id = int(callback.data.split(":")[1])
    
    await state.update_data(selected_deal_id=deal_id)
    
    await callback.message.edit_text(
        "📊 Выберите новый статус для сделки:",
        reply_markup=get_status_keyboard(deal_id)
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
        await callback.answer(f"✅ Статус изменён на '{new_status}'")
        
        # Обновляем список сделок
        deals = await db.get_deals(callback.from_user.id)
        
        text = "<b>💼 Ваши сделки:</b>\n\n"
        for i, deal in enumerate(deals, 1):
            text += f"{i}. <b>{deal.name}</b>\n"
            text += f"   💰 Сумма: {deal.amount:,.2f} ₽\n"
            text += f"   📊 Статус: {deal.status}\n"
            text += f"   📅 {deal.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
        
        text += "Нажмите кнопку ниже, чтобы изменить статус сделки:"
        
        await callback.message.edit_text(
            text,
            reply_markup=get_deals_keyboard(deals)
        )
    else:
        await callback.answer("❌ Не удалось изменить статус", show_alert=True)
    
    await state.clear()
