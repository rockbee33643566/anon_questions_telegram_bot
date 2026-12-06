from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from typing import Literal

send_message_keyboad = InlineKeyboardMarkup(
    inline_keyboard=[[
        InlineKeyboardButton(
            text="Отмена X", 
            callback_data="send_message_cancellation"
        ), 
    ], ]
)

def _gen_base_inline_keyboard(
        text: str, callback_data: str
    ) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(
                text=text, 
                callback_data=callback_data
            ), 
        ], ]
    )

def gen_send_message_keyboard(
        target_payload: str,
        text: str
    ) -> InlineKeyboardMarkup:
    return _gen_base_inline_keyboard(
            text=text, 
            callback_data=f"send_message:{target_payload}"
        )