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
import logging

router = Router()
logger = logging.getLogger(__name__)


@router.message(F.text == "➕ Добавить задачу")
async def add_task_start(message: Message, state: FSMContext):
    """Начало добавления задачи"""
    await message.answer(
        "📝 <b>Новая задача</b>\n\n"
        "Введите название задачи:\n"
        "<i>Пример: Подготовить КП для клиента Ромашка</i>"
    )
    await state.set_state(TaskStates.waiting_for_name)


@router.message(TaskStates.waiting_for_name)
async def task_name_entered(message: Message, state: FSMContext):
    """Пользователь ввёл название задачи"""
    name = message.text.strip()
    
    # Валидация
    if len(name) < 5:
        await message.answer(
            "❌ Название слишком короткое\n\n"
            "Минимум 5 символов для чёткой формулировки:"
        )
        return
    
    if len(name) > 200:
        await message.answer(
            "❌ Название слишком длинное\n\n"
            "Максимум 200 символов. Сократите:"
        )
        return
    
    await state.update_data(task_name=name)
    await message.answer(
        "⏰ <b>Дедлайн задачи</b>\n\n"
        "Введите время выполнения:\n"
        "<i>Примеры:</i>\n"
        "• 14:00 сегодня\n"
        "• завтра 10:00\n"
        "• пятница до обеда\n"
        "• через 2 дня"
    )
    await state.set_state(TaskStates.waiting_for_time)


@router.message(TaskStates.waiting_for_time)
async def task_time_entered(message: Message, state: FSMContext):
    """Пользователь ввёл время — сохраняем задачу"""
    data = await state.get_data()
    task_name = data.get("task_name")
    task_time = message.text.strip()
    
    # Валидация времени
    if len(task_time) < 3:
        await message.answer("❌ Слишком короткое описание времени. Уточните:")
        return
    
    # Сохраняем в БД
    try:
        task_id = await db.add_task(
            user_id=message.from_user.id,
            name=task_name,
            time=task_time
        )
        
        # Мотивационные фразы (ротация)
        motivations = [
            "Это твой шанс закрыть сделку!",
            "Каждая выполненная задача — шаг к цели!",
            "Фокус на результат — вот что важно!",
            "Ты справишься, главное — начать!",
            "План есть — осталось только сделать!"
        ]
        motivation = motivations[task_id % len(motivations)]
        
        await message.answer(
            f"✅ <b>Задача создана!</b>\n\n"
            f"📝 {task_name}\n"
            f"⏰ Дедлайн: {task_time}\n\n"
            f"💪 <i>{motivation}</i>",
            reply_markup=get_main_menu_keyboard()
        )
        
        logger.info(f"Task created: user={message.from_user.id}, id={task_id}")
        
    except Exception as e:
        logger.error(f"Failed to create task: {e}")
        await message.answer(
            "❌ Ошибка сохранения задачи. Попробуйте ещё раз",
            reply_markup=get_main_menu_keyboard()
        )
    
    await state.clear()


@router.message(F.text == "📋 Просмотреть задачи")
async def view_tasks(message: Message):
    """Просмотр всех задач пользователя"""
    try:
        tasks = await db.get_tasks(message.from_user.id)
        
        if not tasks:
            await message.answer(
                "📭 <b>Нет задач</b>\n\n"
                "Отлично! Или пора добавить новую?\n"
                "Используйте кнопку <b>➕ Добавить задачу</b>",
                reply_markup=get_main_menu_keyboard()
            )
            return
        
        # Формируем список задач
        text = f"📋 <b>Ваши задачи ({len(tasks)})</b>\n\n"
        
        for i, task in enumerate(tasks, 1):
            text += f"{i}. <b>{task.name}</b>\n"
            text += f"   ⏰ {task.time}\n"
            text += f"   📅 Создана: {task.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
        
        text += "<i>Нажмите на задачу для удаления:</i>"
        
        await message.answer(
            text,
            reply_markup=get_tasks_keyboard(tasks)
        )
    except Exception as e:
        logger.error(f"Failed to fetch tasks: {e}")
        await message.answer(
            "❌ Ошибка загрузки задач",
            reply_markup=get_main_menu_keyboard()
        )


@router.callback_query(F.data.startswith("delete_task:"))
async def delete_task_callback(callback: CallbackQuery):
    """Удаление задачи по Inline-кнопке"""
    task_id = int(callback.data.split(":")[1])
    
    success = await db.delete_task(task_id, callback.from_user.id)
    
    if success:
        await callback.answer("✅ Задача удалена")
        
        logger.info(f"Task deleted: user={callback.from_user.id}, task_id={task_id}")
        
        # Обновляем список задач
        tasks = await db.get_tasks(callback.from_user.id)
        
        if not tasks:
            await callback.message.edit_text(
                "📭 <b>Все задачи выполнены!</b>\n\n"
                "Отличная работа! 🎉\n"
                "Добавьте новую задачу через главное меню."
            )
        else:
            text = f"📋 <b>Ваши задачи ({len(tasks)})</b>\n\n"
            
            for i, task in enumerate(tasks, 1):
                text += f"{i}. <b>{task.name}</b>\n"
                text += f"   ⏰ {task.time}\n"
                text += f"   📅 {task.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
            
            text += "<i>Нажмите на задачу для удаления:</i>"
            
            await callback.message.edit_text(
                text,
                reply_markup=get_tasks_keyboard(tasks)
            )
    else:
        await callback.answer("❌ Не удалось удалить задачу", show_alert=True)
