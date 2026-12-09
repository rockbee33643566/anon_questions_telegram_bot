import asyncio

from aiogram import Bot, Dispatcher

from bot.db import Database, init_db
from bot.db.repositories import UserRepo
from bot.filters import AdminFilter
from bot.handlers import (
    admin_command_router,
    admin_router,
    user_command_router,
    user_router,
)
from bot.middlewares import AdminIdsMiddleware, DatabaseMiddleware
from bot.utils.config import Config, get_config


async def main() -> None:
    config: Config = get_config()
    database = Database()
    await init_db(database)

    bt = Bot(token=config.telegram_api)
    dp = Dispatcher()

    user_repo = UserRepo(db=database)

    db_middleware = DatabaseMiddleware(user_repo)
    admin_ids_middleware = AdminIdsMiddleware(config.admin_user_ids)
    admin_filter = AdminFilter(config.admin_user_ids)

    admin_router.message.filter(admin_filter)
    admin_router.callback_query.filter(admin_filter)
    admin_command_router.message.filter(admin_filter)
    admin_command_router.callback_query.filter(admin_filter)

    admin_router.message.middleware(db_middleware)

    user_router.message.middleware(db_middleware)
    user_router.message.middleware(admin_ids_middleware)
    user_command_router.message.middleware(db_middleware)

    dp.include_router(admin_command_router)
    dp.include_router(admin_router)

    dp.include_router(user_command_router)
    dp.include_router(user_router)

    await dp.start_polling(bt)


if __name__ == "__main__":
    asyncio.run(main())
