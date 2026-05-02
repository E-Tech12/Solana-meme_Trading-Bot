import asyncio
import logging

from bot.bot import bot, dp
from bot.handlers import register_handlers

from database.db import engine, Base, AsyncSessionLocal
from core.wallet_manager import ensure_wallets


async def init_db():
    # ✅ CREATE TABLES
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # ✅ CREATE WALLETS
    async with AsyncSessionLocal() as session:
        await ensure_wallets(session)


async def main():
    logging.basicConfig(level=logging.INFO)

    await init_db()  

    register_handlers(dp)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())