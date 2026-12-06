from aiogram import Router, Bot, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart, CommandObject, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.enums import ParseMode

import asyncio
from typing import Any

from ..states import MessageForm
from ..keyboards import send_message_keyboad, gen_send_message_keyboard
from ..utils import (
    UserRepo, get_or_create_user_link, 
    add_user_if_not_exists, get_ids_fo_chank,
    safely_delete_message, drop_state_and_delete_prompt,
    wait_anon_message
)

user_router = Router()

@user_router.message(CommandStart(deep_link=True))
async def cmd_start_deep_link(
        message: Message, 
        command: CommandObject, 
        user_repo: UserRepo, 
        state: FSMContext,
        bot: Bot
    ) -> None:
    if message.from_user is None: 
        return

    target_payload: str | None = command.args
    if not target_payload:
        await message.answer("Некоректноя ссылка.")
        return

    if await user_repo.get_user_id(target_payload) is None: 
        await message.answer("Пользавателя с такой ссылкой не существует!")
        return

    await drop_state_and_delete_prompt(bot, message.chat.id, state)
    await add_user_if_not_exists(message.from_user.id, user_repo)

    await wait_anon_message(message, state, target_payload)

@user_router.message(CommandStart())
async def cmd_start(
    message: Message, 
    user_repo: UserRepo,
    bot: Bot, 
    state: FSMContext
) -> None:
    if message.from_user is None:
        return

    await drop_state_and_delete_prompt(bot, message.chat.id, state)
    link: str = await get_or_create_user_link(bot, user_repo, message.from_user.id)

    await message.answer(
        f"Привет, это бот для анонимных вопросов, твоя ссылка: `{link}`", 
        parse_mode=ParseMode.MARKDOWN
    )

@user_router.message(Command("help"))
async def cmd_help(message: Message, bot: Bot, state: FSMContext) -> None: 
    await drop_state_and_delete_prompt(bot, message.chat.id, state)

    text = (
        "Команды:\n"
        "/start - старт.\n"
        "/help - список команд.\n"
        "/statistics - статистика\n"
        "/clear - очистка"
    )

    await message.answer(text)

@user_router.message(Command("statistics"))
async def cmd_statistics(
    message: Message, 
    user_repo: UserRepo, 
    bot: Bot, 
    state: FSMContext
) -> None:
    if message.from_user is None: 
        return

    await drop_state_and_delete_prompt(bot, message.chat.id, state)

    user_id: int = message.from_user.id
    sent_stat: str | None = await user_repo.get_messages_sent_stat(user_id)
    received_stat: str | None = await user_repo.get_messages_received_stat(user_id)

    if sent_stat is None or received_stat is None:
        await message.answer(
            "Что-то пошло не так. " 
            "Попробуйте прописать /start . "
            "Если проблема повторится напишите автору [юзернейм автора]"            
        )
        return

    text = (
        "Статистика испльзавания:\n"
        f"Сообщений отправленно: {sent_stat}\n"
        f"Сообщений полученно: {received_stat}"
    )
    await message.answer(text)

@user_router.message(Command("clear"))
async def cmd_clear(message: Message, bot: Bot, state: FSMContext) -> None:
    if message.from_user is None:
        return

    await drop_state_and_delete_prompt(bot, message.chat.id, state)

    await asyncio.gather(*tuple(
        bot.delete_messages(chat_id=message.from_user.id, message_ids=mids)
            for mids in get_ids_fo_chank(message.message_id)
    ), return_exceptions=True)

@user_router.message(MessageForm.waiting_message)
async def send_anonim_message_handler( 
    message: Message, 
    user_repo: UserRepo, 
    bot: Bot, 
    state: FSMContext
) -> None: 
    if message.from_user is None:
        return
    
    data: dict[str, Any] = await state.get_data()
    target_payload = data.get("target_payload")
    if target_payload is None:
        await state.clear()
        await message.answer("Сессия истекла, откройте ссылку еще раз.")
        return

    chat_id = await user_repo.get_user_id(target_payload)
    if chat_id is None:
        await state.clear()
        await message.answer("Пользавателя с такой ссылкой не существует!")
        return

    await drop_state_and_delete_prompt(bot, message.chat.id, state)

    await bot.send_message(
        chat_id, 
        "Вам прислали сообщение, оно будет ниже.", 
        reply_markup=gen_send_message_keyboard(
            await user_repo.get_user_payload(message.from_user.id),  # type: ignore
            "Ответить"
        )
    )
    await message.copy_to(chat_id)

    prompt: Message = await message.reply(
        "Отправленно!", 
        reply_markup=gen_send_message_keyboard(target_payload, "Отправить еще.")
    )

    await state.update_data(prompt_message_id=prompt.message_id)
    await user_repo.increment_stat(message.from_user.id, chat_id)
    
@user_router.callback_query(F.data == "send_message_cancellation")
async def send_message_cancellation(
    callback: CallbackQuery, 
    state: FSMContext, 
    bot: Bot
) -> None:
    await callback.answer("Отправка отменена")

    data = await state.get_data()
    await state.clear()

    if not isinstance(callback.message, Message):
        return
    
    msg_id = callback.message.message_id
    chat_id = callback.message.chat.id
    await callback.message.delete()

    prompt_id = data.get("prompt_message_id")
    if prompt_id != msg_id:
        await safely_delete_message(bot, chat_id, prompt_id)

@user_router.callback_query(F.data.startswith("send_message"))
async def send_message_again(
    callback: CallbackQuery,
    state: FSMContext, 
    bot: Bot
) -> None: 
    if not isinstance(callback.message, Message):
        return
    if callback.data is None: 
        return

    await callback.answer()

    await drop_state_and_delete_prompt(bot, callback.message.chat.id, state)

    target_payload = callback.data.split(":")[1]

    await wait_anon_message(callback.message, state, target_payload)