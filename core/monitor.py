import aiohttp
import asyncio

from core.logger import (
    log_info,
    log_warning
)


from database.db import AsyncSessionLocal
from database.crud import get_wallets

from core.distributor import sweep_sol_to_main


DEX_API = "https://api.dexscreener.com/latest/dex/tokens/"

async def fetch_token_info(ca: str):
    url = DEX_API + ca

    async with aiohttp.ClientSession() as session:
        async with session.get(url) as res:
            if res.status != 200:
                return None

            data = await res.json()

    pairs = data.get("pairs")
    if not pairs:
        return None

    pair = pairs[0]

    return {
        "name": pair["baseToken"]["name"],
        "symbol": pair["baseToken"]["symbol"],
        "price": pair["priceUsd"],
        "liquidity": pair["liquidity"]["usd"],
        "mc": pair.get("fdv", "N/A")
    }
    




# -------------------------
# Mock Dex Price Fetch
# Replace with real Dex/Pump API later
# -------------------------
async def get_current_price(ca):

    # simulated live price
    # replace with DexScreener/Pump later
    return 0.000018



# -------------------------
# Monitor One Position
# -------------------------

async def monitor_position(
    ca,
    entry_price,
    tp_percent
):

    target_price = entry_price * (
        1 + tp_percent / 100
    )

    log_info(
        f"TP armed at {tp_percent}% "
        f"target {target_price}"
    )

    while True:

        current_price = await get_current_price(
            ca
        )

        if current_price >= target_price:

            log_info(
                f"TP HIT for {ca}"
            )

            async with AsyncSessionLocal() as session:

                wallets = await get_wallets(
                    session
                )
            from core.trader import execute_sell
            await execute_sell(
                wallets,
                ca
            )

            break

        await asyncio.sleep(5)
        
    async with AsyncSessionLocal() as session:
        await sweep_sol_to_main(session)



# -------------------------
# Launch Monitor After Buy
# -------------------------
async def start_tp_monitor(
    ca,
    entry_price,
    tp_percent=50
):
    asyncio.create_task(
        monitor_position(
            ca,
            entry_price,
            tp_percent
        )
    )