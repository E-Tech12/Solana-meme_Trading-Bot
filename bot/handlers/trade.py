from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from core.distributor import sweep_sol_to_main

from core.logger import log_info, log_error, log_trade


from database.db import AsyncSessionLocal
from core.trader import execute_buy

from aiogram.fsm.state import State, StatesGroup

from database.db import AsyncSessionLocal
from database.crud import get_wallets
from core.distributor import check_main_wallet_balance, check_wallets_funded

from core.monitor import fetch_token_info
from core.distributor import distribute_sol
from database.db import AsyncSessionLocal

from database.crud import get_open_position, close_position
from core.trader import execute_sell

router = Router()


class TradeState(StatesGroup):
    entering_amount = State()
    waiting_for_ca = State()
    waiting_for_buy_confirm = State()



@router.callback_query(F.data == "buy")
async def buy_handler(callback: CallbackQuery, state: FSMContext):
    async with AsyncSessionLocal() as session:
        wallets = await get_wallets(session)

        if not wallets:
            await callback.message.answer("❌ Wallets not initialized.")
            return

        main_balance = await check_main_wallet_balance()

        if main_balance <= 0:
            await callback.message.answer("❌ Main wallet has no SOL. Fund it first.")
            return

     
        funded = await check_wallets_funded(session)

        if not funded:
            msg = await distribute_sol(session)
            await callback.message.answer(f"💰 Funding wallets...\n\n{msg}")

            await callback.message.answer("✅ Wallets funded. Now send CA:")
            await state.set_state(TradeState.waiting_for_ca)
            return


@router.message(TradeState.waiting_for_ca)
async def process_ca(message: Message, state: FSMContext):
    ca = message.text.strip()

    if len(ca) < 30:
        await message.answer("❌ Invalid contract address.")
        return

    await message.answer("🔍 Fetching token info...")

    token = await fetch_token_info(ca)

    if not token:
        await message.answer("❌ Token not found on Dex.")
        return

    text = (
        f"🚀 Token Found\n\n"
        f"Name: {token['name']}\n"
        f"Symbol: {token['symbol']}\n"
        f"Price: ${token['price']}\n"
        f"Liquidity: ${token['liquidity']}\n"
        f"Market Cap: {token['mc']}\n\n"
        f"Proceeding to buy..."
    )

    await state.update_data(ca=ca)
    await state.set_state(TradeState.waiting_for_buy_confirm)
    return

@router.callback_query(F.data == "buy")
async def buy_handler(callback: CallbackQuery, state: FSMContext):
    async with AsyncSessionLocal() as session:
        success, result = await distribute_sol(session)

    if not success:
        # ❌ stop everything
        await callback.message.answer(result)
        return

    # ✅ only continue if funded
    await callback.message.answer(f"💰 Funding wallets...\n\n{result}")

    await callback.message.answer("Send token contract address (CA):")
    await state.set_state(TradeState.waiting_for_ca)
    



@router.message(TradeState.waiting_for_buy_confirm)
async def confirm_buy(message: Message, state: FSMContext):

    if message.text.upper() != "YES":
        await message.answer("❌ Buy cancelled.")
        await state.clear()
        return

    data = await state.get_data()
    ca = data["ca"]

    async with AsyncSessionLocal() as session:
        result = await execute_buy(session, ca)

    if not result["success"]:
        await message.answer(
            f"❌ Buy failed: {result['error']}"
        )
        await state.clear()
        return

    await message.answer(
        f"✅ Buy Executed\n\n"
        f"Wallets Used: {result['wallets_used']}\n"
        f"Failed: {result['failed']}\n"
        f"Total SOL Spent: {result['spent']}"
    )

    await state.clear()
    
    

@router.callback_query(F.data == "sell")
async def sell_handler(callback: CallbackQuery):

    async with AsyncSessionLocal() as session:

        position = await get_open_position(session)

        if not position:
            await callback.message.answer(
                "❌ No open position to sell."
            )
            return

        await callback.message.answer(
            "🔴 Selling across wallets..."
        )

        result = await execute_sell(session)

        if not result["success"]:
            await callback.message.answer(
                "❌ Sell failed."
            )
            return

        await close_position(session)

        await callback.message.answer(
            f"✅ Position Closed\n\n"
            f"Wallets Sold: {result['sold_wallets']}\n"
            f"Failed: {result['failed']}"
        )