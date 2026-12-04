from dotenv import load_dotenv

from dataclasses import dataclass
from os import getenv

from .utils import get_dotenv_path

@dataclass
class Config: 
    telegram_api: str
    admin_user_id: int

def get_config(dotenv_path: str | None = None) -> Config:
    if dotenv_path is None:
        dotenv_path = get_dotenv_path()
    load_dotenv(dotenv_path=dotenv_path)

    api: str | None = getenv("TELEGRAM_API")
    if not api: 
        raise RuntimeError("TELEGRAM_API environment variable is not set")
    adm_id: str | None = getenv("ADMIN_USER_ID")
    if not adm_id: 
        raise RuntimeError("ADMIN_USER_ID environment variable is not set")
    
    return Config(
        telegram_api=api,
        admin_user_id=int(adm_id)
    )