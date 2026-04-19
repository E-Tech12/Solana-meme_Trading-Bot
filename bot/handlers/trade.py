from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

router = Router()

class TradeState(StatesGroup):
    waiting_for_ca = State()


@router.callback_query(F.data == "buy")
async def buy_handler(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Send token contract address (CA):")
    await state.set_state(TradeState.waiting_for_ca)


@router.message(TradeState.waiting_for_ca)
async def process_ca(message: Message, state: FSMContext):
    ca = message.text

    # 👇 We plug real trading later
    await message.answer(f"🚀 Buying token: {ca}")

    await state.clear()


@router.callback_query(F.data == "sell")
async def sell_handler(callback: CallbackQuery):
    # 👇 We plug real sell logic later
    await callback.message.answer("🔴 Selling all tokens from all wallets...")