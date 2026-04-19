from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🟢 Buy Token", callback_data="buy"),
                InlineKeyboardButton(text="🔴 Sell All", callback_data="sell"),
            ]
        ]
    )