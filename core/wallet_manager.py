from solders.keypair import Keypair
import base58

from database.crud import get_wallets, create_wallet

TARGET_WALLETS = 15


def generate_wallet():
    kp = Keypair()

    return {
        "public_key": str(kp.pubkey()),
        "private_key": base58.b58encode(bytes(kp)).decode("utf-8")
    }
    
    
async def ensure_wallets(session):
    wallets = await get_wallets(session)

    if len(wallets) >= TARGET_WALLETS:
        return wallets

    for _ in range(TARGET_WALLETS - len(wallets)):
        data = generate_wallet()
        await create_wallet(
            session,
            data["public_key"],
            data["private_key"]
        )

    return await get_wallets(session)