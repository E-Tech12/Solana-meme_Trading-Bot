from aiogram import Router
from aiogram.types import Message
from bot.keyboards.inline import main_menu

router = Router()

@router.message(lambda message: message.text == "/start")
async def start_handler(message: Message):
    await message.answer(
        "🚀 Meme Trading Bot\n\nChoose an action:",
        reply_markup=main_menu()
    )