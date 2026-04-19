from sqlalchemy.future import select
from database.models import Wallet

async def create_wallet(session, public_key, private_key):
    wallet = Wallet(
        public_key=public_key,
        private_key=private_key
    )
    session.add(wallet)
    await session.commit()
    await session.refresh(wallet)
    return wallet

async def get_wallets(session):
    result = await session.execute(select(Wallet))
    return result.scalars().all()