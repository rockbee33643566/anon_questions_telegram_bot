from aiogram import Router, Bot, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart, CommandObject, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest

import asyncio
from typing import Any

from ..states import MessageForm
from ..keyboards import send_message_keyboad
from ..utils import (
    UserRepo, get_or_create_user_link, 
    add_user_if_not_exists, get_ids_fo_chank
)

user_router = Router()

@user_router.message(MessageForm.waiting_message, F.text.startswith("/"))
async def cancel_by_command(state: FSMContext) -> None:
    await state.clear()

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
    bot: Bot
) -> None:
    if message.from_user is None:
        return
    link: str = await get_or_create_user_link(bot, user_repo, message.from_user.id)

    await message.answer(
        f"Привет, это бот для анонимных вопросов, твоя ссылка: `{link}`", 
        parse_mode=ParseMode.MARKDOWN
    )

@user_router.message(Command("help"), StateFilter("*"))
async def cmd_help(message: Message) -> None: 
    text = (
        "Команды:\n"
        "/start - старт.\n"
        "/help - список команд.\n"
        "/statistics - статистика\n"
        "/clear - очистка"
    )

    await message.answer(text)

@user_router.message(Command("statistics"))
async def cmd_statistics(message: Message, user_repo: UserRepo) -> None:
    if message.from_user is None: 
        return

    user_id: int = message.from_user.id
    sent_stat: str | None = await user_repo.get_messages_sent_stat(user_id)
    received_stat: str | None = await user_repo.get_messages_received_stat(user_id)

    if sent_stat is None or received_stat is None:
        await message.answer(
            "Что-то пошло не так." 
            "Попробуйте прописать /start . "
            "Если проблема повторится напишите авторы [юзернейм автора]"            
        )
        return

    text = (
        "Статистика испльзавания:\n"
        f"Сообщений отправленно: {sent_stat}\n"
        f"Сообщений полученно: {received_stat}\n"
    )
    await message.answer(text)

@user_router.message(Command("clear"))
async def cmd_clear(message: Message, bot: Bot) -> None:
    try:
        await asyncio.gather(*tuple(
            bot.delete_messages(chat_id=message.from_user.id, message_ids=mids) # type: ignore
                for mids in get_ids_fo_chank(message.message_id)
        ))
    except TelegramBadRequest: 
        ...

@user_router.message(MessageForm.waiting_message)
async def send_anonim_message( 
    message: Message, 
    user_repo: UserRepo, 
    bot: Bot, 
    state: FSMContext
) -> None: 
    if message.from_user is None:
        return
    if message.text is None: 
        return
    data: dict[str, Any] = await state.get_data()
    chat_id: int | None = await user_repo.get_user_id(data["target_payload"])

    if chat_id is None:
        await message.answer("Пользавателя с такой ссылкой не существует!")
        return

    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id - 1)

    await bot.send_message(chat_id=chat_id, text=message.text)
    await message.reply("Отправленно! Вы можете отправить еще:", reply_markup=send_message_keyboad)

    await user_repo.increment_stat(message.from_user.id, chat_id) # type: ignore
    
@user_router.callback_query(F.data == "send_message_cancellation")
async def send_message_cancellation(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer("Отправка отменена")
    await callback.message.delete() # type: ignore
    await state.clear()