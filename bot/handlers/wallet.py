from aiogram import Router
from aiogram.types import Message

from database.db import AsyncSessionLocal
from database.crud import create_wallet, get_wallets
from core.wallet_manager import generate_wallet

router = Router()

@router.message(lambda message: message.text == "/wallets")
async def wallet_menu(message: Message):
    async with AsyncSessionLocal() as session:
        wallets = await get_wallets(session)

    if not wallets:
        await message.answer("No wallets yet. Use /create_wallet")
        return

    text = "💼 Your Wallets:\n\n"
    for w in wallets:
        text += f"{w.public_key[:6]}...{w.public_key[-4:]}\n"

    await message.answer(text)


@router.message(lambda message: message.text == "/create_wallet")
async def create_wallet_handler(message: Message):
    data = generate_wallet()

    async with AsyncSessionLocal() as session:
        wallet = await create_wallet(
            session,
            data["public_key"],
            data["private_key"]
        )

    await message.answer(
        f"✅ Wallet Created:\n{wallet.public_key}"
    )