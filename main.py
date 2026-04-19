import asyncio
import logging
from database.db import engine, Base, AsyncSessionLocal
from core.wallet_manager import ensure_wallets
from database.db import engine, Base
from aiogram import Bot, Dispatcher
from config.settings import settings
from bot.handlers import register_handlers



async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # 👇 AUTO CREATE WALLETS HERE
    async with AsyncSessionLocal() as session:
        await ensure_wallets(session)
        
async def main():
    logging.basicConfig(level=logging.INFO)

    # Create bot INSIDE main
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()

    # Register handlers
    register_handlers(dp)

    # Start bot
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())