from .admin import admin_command_router, admin_router
from .user import user_command_router, user_router

__all__ = [
    "admin_command_router",
    "admin_router",
    "user_command_router",
    "user_router",
]
