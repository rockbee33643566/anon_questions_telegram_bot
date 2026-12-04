from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

send_message_keyboad = InlineKeyboardMarkup(
    inline_keyboard=[[
        InlineKeyboardButton(
            text="Отмена X", 
            callback_data="send_message_cancellation"
        ), 
    ], ]
)