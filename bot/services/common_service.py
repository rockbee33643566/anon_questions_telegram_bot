from aiogram import Bot
from aiogram.utils.deep_linking import create_start_link

from ..db.repositories import UserRepo
from ..utils.link import generate_unique_payload


async def get_or_create_user_link(
    bot: Bot, user_repo: UserRepo, user_id: int, username: str | None
) -> str:
    if await user_repo.is_user(user_id):
        payload = await user_repo.get_user_payload(user_id)
    else:
        payload = await generate_unique_payload(user_repo)
        await user_repo.add_user(user_id, payload, username)

    return await create_start_link(bot, payload)  # type: ignore[reportArgumentType]


async def add_user_if_not_exists(
    user_id: int, username: str | None, user_repo: UserRepo
) -> None:
    if await user_repo.is_user(user_id):
        return

    await user_repo.add_user(
        user_id, await generate_unique_payload(user_repo), username
    )
