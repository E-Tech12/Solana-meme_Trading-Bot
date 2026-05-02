from sqlalchemy.future import select
from database.models import Wallet
from database.models import Position

from core.security import encrypt_private_key


async def create_wallet(session, public_key, private_key):
    wallet = Wallet(
        public_key=public_key,
        private_key=encrypt_private_key(
            private_key
        )
    )
    session.add(wallet)
    await session.commit()
    await session.refresh(wallet)
    return wallet

async def get_wallets(session):
    result = await session.execute(select(Wallet))
    return result.scalars().all()


async def create_position(
    session,
    wallet_id,
    ca,
    token_amount,
    entry_price
):
    pos = Position(
        wallet_id=wallet_id,
        ca=ca,
        token_amount=token_amount,
        entry_price=entry_price,
        status="OPEN"
    )

    session.add(pos)

    await session.commit()



async def get_open_position(
    session,
):
    result = await session.execute(
        select(Position).where(
            Position.status == "OPEN"
        )
    )

    return result.scalar_one_or_none()



async def close_position(
    session,
    wallet_id,
    ca
):
    pos = await get_open_position(
        session,
        wallet_id,
        ca
    )

    if not pos:
        return False

    pos.status = "CLOSED"

    await session.commit()

    return True