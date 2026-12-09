import asyncio

from aiogram import Bot, Router
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.db.repositories import UserRepo
from bot.middlewares import DropAwaitMiddleware
from bot.services.common_service import add_user_if_not_exists, get_or_create_user_link
from bot.utils.common import get_ids_fo_chank
from bot.utils.telegram.messages import wait_anon_message

user_command_router = Router()
user_command_router.message.middleware(DropAwaitMiddleware())


@user_command_router.message(CommandStart(deep_link=True))
async def cmd_start_deep_link(
    message: Message,
    command: CommandObject,
    user_repo: UserRepo,
    state: FSMContext,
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

    await add_user_if_not_exists(
        message.from_user.id, message.from_user.username, user_repo
    )
    await wait_anon_message(message, state, target_payload)


@user_command_router.message(CommandStart())
async def cmd_start(
    message: Message,
    user_repo: UserRepo,
    bot: Bot,
) -> None:
    if message.from_user is None:
        return

    link: str = await get_or_create_user_link(
        bot, user_repo, message.from_user.id, message.from_user.username
    )

    await message.answer(
        f"Привет, это бот для анонимных вопросов, твоя ссылка: `{link}`",
        parse_mode=ParseMode.MARKDOWN,
    )


@user_command_router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    text = (
        "Команды:\n"
        "/start - старт.\n"
        "/help - список команд.\n"
        "/statistics - статистика\n"
        "/clear - очистка"
    )

    await message.answer(text)


@user_command_router.message(Command("statistics"))
async def cmd_statistics(message: Message, user_repo: UserRepo) -> None:
    if message.from_user is None:
        return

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


@user_command_router.message(Command("clear"))
async def cmd_clear(message: Message, bot: Bot, state: FSMContext) -> None:
    if message.from_user is None:
        return

    await asyncio.gather(
        *tuple(
            bot.delete_messages(chat_id=message.from_user.id, message_ids=mids)
            for mids in get_ids_fo_chank(message.message_id)
        ),
        return_exceptions=True,
    )
