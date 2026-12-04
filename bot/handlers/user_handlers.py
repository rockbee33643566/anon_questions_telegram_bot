import stat
from typing import Any

from aiogram import Router, Bot, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, CommandObject
from aiogram.utils.deep_linking import create_start_link
from aiogram.fsm.context import FSMContext
from aiogram.enums import ParseMode

from ..states import MessageForm
from ..keyboards import send_message_keyboad
from ..utils import UserRepo, get_or_create_user_link, add_user_if_not_exists

user_router = Router()

@user_router.message(CommandStart(deep_link=True))
async def cmd_start_deep_link(
    message: Message, 
    command: CommandObject, 
    user_repo: UserRepo, 
    state: FSMContext
) -> None:
    if message.from_user is None: 
        return

    target_payload = command.args
    await add_user_if_not_exists(message.from_user.id, user_repo)
    
    await state.set_state(MessageForm.waiting_message)
    await state.update_data(target_payload=target_payload)

    await message.answer(
        ("Здесь можно отправить анонимное сообщение человеку который "
        "опубликовал эту ссылку. Пока что потдерживается только текст."),
        reply_markup=send_message_keyboad)

@user_router.message(CommandStart())
async def cmd_start(
    message: Message, 
    user_repo: UserRepo,
    bot: Bot, 
    state: FSMContext 
) -> None:
    if message.from_user is None:
        return
    link = await get_or_create_user_link(bot, user_repo, message.from_user.id)

    await state.clear()

    await message.answer(
        f"Привет, это бот для анонимных вопросов, твоя ссылка: `{link}`", 
        parse_mode=ParseMode.MARKDOWN
    )

@user_router.message(MessageForm.waiting_message)
async def send_anonim_message(
    message: Message, 
    user_repo: UserRepo, 
    bot: Bot, 
    state: FSMContext
) -> None: 
    if message.text is None: 
        return
    data: dict[str, Any] = await state.get_data()
    chat_id = await user_repo.get_user_id(data["target_payload"])
    if chat_id is None:
        await state.clear()
        await message.answer("Пользавателя с такой ссылко не существует!")
        return

    await bot.send_message(chat_id=chat_id, text=message.text)
    await state.clear()
    await message.answer("Отправленно!")

@user_router.callback_query(F.data == "send_message_cancellation")
async def send_message_cancellation(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer("Отправка отменена")
    await state.clear()