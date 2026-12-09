from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.keyboards import broadcast_keyboad
from bot.middlewares import DropAwaitMiddleware
from bot.states import AdminBroadcastMessageForm

admin_command_router = Router()
admin_command_router.message.middleware(DropAwaitMiddleware())


@admin_command_router.message(Command("admin"))
async def cmd_admin(message: Message) -> None:
    text = "Админ-панель:\n/broadcast - отправить сообщение пользователям бота"

    await message.answer(text)


@admin_command_router.message(Command("broadcast"))
async def cmd_broadcast(message: Message, state: FSMContext) -> None:
    prompt = await message.answer(
        "Введите сообщение, которое хотели бы отправить всем, кто есть в базе.",
        reply_markup=broadcast_keyboad,
    )

    await state.set_state(AdminBroadcastMessageForm.waiting_message)
    await state.update_data(prompt_message_id=prompt.message_id)
