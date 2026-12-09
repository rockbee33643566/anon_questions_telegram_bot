import asyncio

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.db.repositories import UserRepo
from bot.states import AdminBroadcastMessageForm
from bot.utils.telegram.messages import drop_state_and_delete_prompt

admin_router = Router()


@admin_router.message(AdminBroadcastMessageForm.waiting_message)
async def broadcas(
    message: Message, state: FSMContext, user_repo: UserRepo, bot: Bot
) -> None:
    await drop_state_and_delete_prompt(bot, message.chat.id, state)

    sent = 0
    blocked = 0

    user_ids = await user_repo.get_user_ids()

    for uid in user_ids:
        try:
            await message.copy_to(chat_id=uid)
            sent += 1

            await asyncio.sleep(0.05)
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after)
            await message.copy_to(chat_id=uid)
            sent += 1

        except TelegramForbiddenError:
            blocked += 1

        except Exception:  # noqa: S110, BLE001
            pass

    await message.answer(
        f"Рассылка завершена.\nДоставлено: {sent}\nЗаблокировали бота: {blocked}"
    )


@admin_router.callback_query(F.data == "broadcast_cancellation")
async def broadcast_cancellation(
    callback: CallbackQuery, bot: Bot, state: FSMContext
) -> None:
    await callback.answer("Рассылка отменена")

    if not isinstance(callback.message, Message):
        return
    await drop_state_and_delete_prompt(bot, callback.message.chat.id, state)
