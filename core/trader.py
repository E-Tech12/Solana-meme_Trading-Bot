import asyncio
import uuid
from config.constants import GAS_RESERVE_SOL
from database.crud import get_wallets
from solana_client.client import get_balance




from database.db import AsyncSessionLocal
from database.crud import create_position

from solana_client.transactions import pump_buy,pump_sell

from core.security import decrypt_private_key


from database.crud import (
   get_open_position,
   close_position
)



from core.logger import (
    log_info,
    log_warning,
    log_error,
    log_trade
)


GAS_RESERVE = 0.005
MIN_REQUIRED = 0.015


async def has_open_position(
    wallet,
    ca
):
    async with AsyncSessionLocal() as session:

        pos = await get_open_position(
            session,
            wallet.id,
            ca
        )

        return pos is not None





async def buy_wallet(wallet, ca):

    # leave gas for future sell
    spendable = float(wallet.balance) - GAS_RESERVE_SOL

    if spendable <= 0:
        log_warning(
            f"Wallet {wallet.id} skipped, insufficient balance."
        )
        return False

    trade_id = str(uuid.uuid4())[:8]

    log_info(
        f"Wallet {wallet.id} buying {ca} "
        f"with {spendable} SOL"
    )

    # Pump execution (must return swap result)
    # expected shape:
    # {
    #   "tx_sig": "...",
    #   "tokens_received": 12345,
    #   "fill_price": 0.0000123
    # }
    swap_result = await pump_buy(
        private_key=decrypt_private_key(
            wallet.private_key
        ),
        ca=ca,
        amount_sol=spendable
    )

    if not swap_result:
        log_error(
            f"Wallet {wallet.id} failed to buy {ca}"
        )
        return False

    tx_sig = swap_result.get("tx_sig")
    tokens_received = swap_result.get(
        "tokens_received", 0
    )
    fill_price = swap_result.get(
        "fill_price", 0
    )

    if not tx_sig or tokens_received <= 0:
        log_error(
            f"Wallet {wallet.id} returned invalid swap result"
        )
        return False

    # only create position AFTER confirmed swap response
    async with AsyncSessionLocal() as session:
        await create_position(
            session=session,
            wallet_id=wallet.id,
            ca=ca,
            token_amount=tokens_received,
            entry_price=fill_price
        )

    # reflect spent SOL locally
    wallet.balance = GAS_RESERVE_SOL

    log_trade(
        trade_id=trade_id,
        wallet=wallet.id,
        ca=ca,
        action="BUY",
        amount=spendable,
        price=fill_price,
        tx_sig=tx_sig
    )

    return True


# -------------------------
# Concurrent Multi Wallet Buy
# -------------------------d
async def execute_buy(wallets, ca):

    log_info(
        f"Launching buy across {len(wallets)} wallets"
    )

    results = await asyncio.gather(
        *[
            buy_wallet(w, ca)
            for w in wallets
        ]
    )

    success = sum(
        1 for r in results if r
    )

    if success == 0:
        log_error("All wallet buys failed.")
        return False

    log_info(
        f"Buy complete. {success} wallets filled."
    )

    return True


async def sell_wallet(wallet, ca):
    
    open_pos = await has_open_position(
        wallet,
        ca
    )
    if not open_pos:
        log_warning(
            f"Wallet {wallet.id} has no open position."
        )
        return False

    trade_id = str(uuid.uuid4())[:8]

    log_info(
        f"Wallet {wallet.id} selling {ca}"
    )

    # expected return shape:
    # {
    #   "tx_sig": "...",
    #   "exit_price": 0.000017,
    #   "pnl_percent": 41,
    #   "sol_received": 1.24
    # }
    swap_result = await pump_sell(
        private_key=decrypt_private_key(
            wallet.private_key
        ),
        ca=ca,
        percent=100
    )

    if not swap_result:
        log_error(
            f"Wallet {wallet.id} failed to sell {ca}"
        )
        return False

    tx_sig = swap_result.get("tx_sig")
    exit_price = swap_result.get(
        "exit_price", 0
    )
    pnl_percent = swap_result.get(
        "pnl_percent", 0
    )
    sol_received = swap_result.get(
        "sol_received", 0
    )

    if not tx_sig:
        log_error(
            f"Wallet {wallet.id} returned invalid sell result"
        )
        return False

    # close only AFTER confirmed sell response
    async with AsyncSessionLocal() as session:
        await close_position(
            session,
            wallet.id,
            ca
        )

    # reflect returned SOL locally
    wallet.balance = float(wallet.balance) + sol_received

    log_trade(
        trade_id=trade_id,
        wallet=wallet.id,
        ca=ca,
        action="SELL",
        amount="FULL_POSITION",
        price=exit_price,
        tx_sig=tx_sig,
        pnl=f"+{pnl_percent}%"
    )

    return True



# -------------------------
# Concurrent Sell
# -------------------------
async def execute_sell(wallets, ca):

    log_info(
        f"Launching sell across {len(wallets)} wallets"
    )

    results = await asyncio.gather(
        *[
            sell_wallet(w, ca)
            for w in wallets
        ]
    )

    success = sum(
        1 for r in results if r
    )

    if success == 0:
        log_warning(
            "Sell blocked — no open positions."
        )
        return False

    log_info(
        f"Sell complete. {success} wallets exited."
    )

    return True