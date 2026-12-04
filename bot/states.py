from aiogram.fsm.state import StatesGroup, State

class MessageForm(StatesGroup):
    waiting_message = State()