from aiogram.fsm.state import State, StatesGroup


class MessageForm(StatesGroup):
    waiting_message = State()


class AdminBroadcastMessageForm(StatesGroup):
    waiting_message = State()
