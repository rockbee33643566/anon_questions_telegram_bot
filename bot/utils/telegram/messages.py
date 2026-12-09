from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.keyboards import send_message_keyboad
from bot.states import MessageForm


async def wait_anon_message(
    message: Message, state: FSMContext, target_payload: str
) -> None:
    promt: Message = await message.answer(
        (
            "Здесь можно отправить анонимное сообщение человеку который "
            "опубликовал эту ссылку. Пока что потдерживается только текст."
        ),
        reply_markup=send_message_keyboad,
    )

    await state.set_state(MessageForm.waiting_message)
    await state.update_data(
        target_payload=target_payload, prompt_message_id=promt.message_id
    )


async def safely_delete_message(bot: Bot, chat_id: int, message_id: int | None) -> None:
    if message_id is None:
        return

    try:
        await bot.delete_message(chat_id, message_id)
    except TelegramBadRequest:
        ...


async def drop_state_and_delete_prompt(
    bot: Bot, chat_id: int, state: FSMContext
) -> None:
    prompt_message_id = await state.get_value("prompt_message_id")
    await state.clear()
    await safely_delete_message(bot, chat_id, prompt_message_id)
