from secrets import token_urlsafe

from bot.db.repositories import UserRepo


def generate_payload() -> str:
    return token_urlsafe(8)


async def generate_unique_payload(user_repo: UserRepo) -> str:
    payload: str = generate_payload()
    while await user_repo.is_payload(payload):
        payload = generate_payload()

    return payload
