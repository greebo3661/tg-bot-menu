"""
FSM-состояния для работы с задачами
"""
from aiogram.fsm.state import State, StatesGroup


class TaskStates(StatesGroup):
    waiting_for_name = State()  # Ожидание названия задачи
    waiting_for_time = State()  # Ожидание времени выполнения
