"""
FSM-состояния для работы со сделками
"""
from aiogram.fsm.state import State, StatesGroup


class DealStates(StatesGroup):
    waiting_for_name = State()    # Ожидание названия сделки
    waiting_for_amount = State()  # Ожидание суммы сделки
    waiting_for_status = State()  # Ожидание статуса сделки
    waiting_for_new_status = State()  # Ожидание нового статуса при изменении
