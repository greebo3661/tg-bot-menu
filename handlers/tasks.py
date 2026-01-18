"""
Обработчики для работы с задачами (FSM)
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from states.task_states import TaskStates
from services.db_service import db
from keyboards.main_menu import get_main_menu_keyboard
from keyboards.task_keyboards import get_tasks_keyboard

router = Router()


@router.message(F.text == "➕ Добавить задачу")
async def add_task_start(message: Message, state: FSMContext):
    """Начало добавления задачи"""
    await message.answer("📝 Введите название задачи:")
    await state.set_state(TaskStates.waiting_for_name)


@router.message(TaskStates.waiting_for_name)
async def task_name_entered(message: Message, state: FSMContext):
    """Пользователь ввёл название задачи"""
    await state.update_data(task_name=message.text)
    await message.answer("⏰ Введите время выполнения задачи (например: 14:00 сегодня, завтра утром):")
    await state.set_state(TaskStates.waiting_for_time)


@router.message(TaskStates.waiting_for_time)
async def task_time_entered(message: Message, state: FSMContext):
    """Пользователь ввёл время — сохраняем задачу"""
    data = await state.get_data()
    task_name = data.get("task_name")
    task_time = message.text
    
    # Сохраняем в БД
    task_id = await db.add_task(
        user_id=message.from_user.id,
        name=task_name,
        time=task_time
    )
    
    # Мотивационная фраза
    await message.answer(
        f"✅ Задача <b>'{task_name}'</b> добавлена!\n"
        f"⏰ Время: {task_time}\n\n"
        f"💪 <i>Это твой шанс показать результат!</i>",
        reply_markup=get_main_menu_keyboard()
    )
    
    await state.clear()


@router.message(F.text == "📋 Просмотреть задачи")
async def view_tasks(message: Message):
    """Просмотр всех задач пользователя"""
    tasks = await db.get_tasks(message.from_user.id)
    
    if not tasks:
        await message.answer(
            "📭 У вас пока нет задач.\n\n"
            "Добавьте первую задачу через главное меню!",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    # Формируем список задач
    text = "<b>📋 Ваши задачи:</b>\n\n"
    for i, task in enumerate(tasks, 1):
        text += f"{i}. <b>{task.name}</b>\n"
        text += f"   ⏰ {task.time}\n"
        text += f"   📅 {task.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
    
    text += "Нажмите кнопку ниже, чтобы удалить задачу:"
    
    await message.answer(
        text,
        reply_markup=get_tasks_keyboard(tasks)
    )


@router.callback_query(F.data.startswith("delete_task:"))
async def delete_task_callback(callback: CallbackQuery):
    """Удаление задачи по Inline-кнопке"""
    task_id = int(callback.data.split(":")[1])
    
    success = await db.delete_task(task_id, callback.from_user.id)
    
    if success:
        await callback.answer("✅ Задача удалена")
        
        # Обновляем список задач
        tasks = await db.get_tasks(callback.from_user.id)
        
        if not tasks:
            await callback.message.edit_text(
                "📭 Все задачи удалены.\n\n"
                "Добавьте новую задачу через главное меню!"
            )
        else:
            text = "<b>📋 Ваши задачи:</b>\n\n"
            for i, task in enumerate(tasks, 1):
                text += f"{i}. <b>{task.name}</b>\n"
                text += f"   ⏰ {task.time}\n"
                text += f"   📅 {task.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
            text += "Нажмите кнопку ниже, чтобы удалить задачу:"
            
            await callback.message.edit_text(
                text,
                reply_markup=get_tasks_keyboard(tasks)
            )
    else:
        await callback.answer("❌ Не удалось удалить задачу", show_alert=True)
