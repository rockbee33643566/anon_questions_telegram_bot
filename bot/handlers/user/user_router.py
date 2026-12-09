from typing import Any

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramForbiddenError
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.db.repositories import UserRepo
from bot.keyboards import gen_send_message_keyboard
from bot.states import MessageForm
from bot.utils.telegram.messages import (
    drop_state_and_delete_prompt,
    wait_anon_message,
)

user_router = Router()


@user_router.message(MessageForm.waiting_message)
async def send_anonim_message_handler(
    message: Message,
    user_repo: UserRepo,
    bot: Bot,
    state: FSMContext,
    admin_ids: list[int],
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

    if chat_id in admin_ids:
        text = f"Вам пришло сообщение от: @{message.from_user.username or message.from_user.full_name}"
    else:
        text = "Вам прислали сообщение, оно будет ниже."

    try:
        await bot.send_message(
            chat_id,
            text,
            reply_markup=gen_send_message_keyboard(
                await user_repo.get_user_payload(message.from_user.id),  # type: ignore
                "Ответить",
            ),
        )
    except TelegramForbiddenError:
        await message.answer("Пользаватель заблокировал бота.")
        await user_repo.del_user(chat_id)
        return

    await message.copy_to(chat_id)

    await message.reply(
        "Отправленно!",
        reply_markup=gen_send_message_keyboard(target_payload, "Отправить еще."),
    )

    await user_repo.increment_stat(message.from_user.id, chat_id)


@user_router.callback_query(F.data == "send_message_cancellation")
async def send_message_cancellation(
    callback: CallbackQuery, state: FSMContext, bot: Bot
) -> None:
    await callback.answer("Отправка отменена")

    if not isinstance(callback.message, Message):
        return

    await drop_state_and_delete_prompt(bot, callback.message.chat.id, state)


@user_router.callback_query(F.data.startswith("send_message"))
async def send_message_again(
    callback: CallbackQuery, state: FSMContext, bot: Bot
) -> None:
    if not isinstance(callback.message, Message):
        return
    if callback.data is None:
        return

    await callback.answer()

    await drop_state_and_delete_prompt(bot, callback.message.chat.id, state)

    target_payload = callback.data.split(":")[1]

    await wait_anon_message(callback.message, state, target_payload)
