from aiogram.fsm.state import State, StatesGroup


class DemoState(StatesGroup):
    first = State()
    second = State()
