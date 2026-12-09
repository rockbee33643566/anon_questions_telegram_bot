from dataclasses import dataclass
from os import getenv

from dotenv import load_dotenv

from .paths import get_dotenv_path


@dataclass
class Config:
    telegram_api: str
    admin_user_ids: list[int]


def get_config(dotenv_path: str | None = None) -> Config:
    if dotenv_path is None:
        dotenv_path = get_dotenv_path()
    load_dotenv(dotenv_path=dotenv_path)

    api: str | None = getenv("TELEGRAM_API")
    if not api:
        raise RuntimeError("TELEGRAM_API environment variable is not set")
    adm_ids: list[int] = [
        int(x.strip())
        for x in getenv("ADMIN_USER_IDS", "").split(",")
        if x.strip() and x is not None
    ]
    if not adm_ids:
        raise RuntimeError("ADMIN_USER_IDS environment variable is not set")

    return Config(telegram_api=api, admin_user_ids=adm_ids)
