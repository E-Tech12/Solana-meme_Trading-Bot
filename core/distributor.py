from database.crud import get_wallets
from solana_client.transactions import RPC_URL, send_sol
from config.settings import settings
from core.utils import get_sol_balance
from solders.keypair import Keypair
from solana.rpc.async_api import AsyncClient
from solana_client.client import client

from config.constants import GAS_RESERVE_SOL
from core.logger import logger

from solana_client.client  import get_balance
from config.settings import settings
from database.crud import get_wallets


client = AsyncClient(RPC_URL)



async def check_main_wallet_balance():
    return await get_balance(settings.MAIN_WALLET_PUBLIC_KEY)


async def check_wallets_funded(session):
    wallets = await get_wallets(session)

    for wallet in wallets:
        balance = await get_balance(wallet.public_key)
        if balance <= 0:
            return False

    return True

async def distribute_sol(session):
    wallets = await get_wallets(session)

    if not wallets:
        return False, "No wallets found"

    # ✅ derive main wallet public key
    main_kp = Keypair.from_bytes(settings.MAIN_PRIVATE_KEY_BYTES)
    main_pubkey = str(main_kp.pubkey())

    # ✅ check balance
    balance = await get_sol_balance(client, main_pubkey)

    total_needed = settings.DISTRIBUTION_AMOUNT * len(wallets)

    if balance < total_needed:
        return False, (
            f"❌ Insufficient funds in main wallet"
            f"Balance: {balance:.4f} SOL"
            "Fund your main wallet!"
        )

    results = []
    

    for wallet in wallets:
        try:
            res = await send_sol(
                settings.MAIN_PRIVATE_KEY_BYTES,
                wallet.public_key,
                settings.DISTRIBUTION_AMOUNT
            )
            results.append(f"✅ {wallet.public_key[:6]}... funded")
        except Exception:
            results.append(f"❌ {wallet.public_key[:6]}... failed")

    return True, "\n".join(results)


async def sweep_sol_to_main(session):
    """
    Sweep all available SOL from sub-wallets back to main wallet.
    Leaves GAS_RESERVE_SOL behind.
    """

    from database.crud import get_wallets, get_main_wallet

    wallets = await get_wallets(session)
    main_wallet = await get_main_wallet(session)

    if not main_wallet:
        logger.error("No main wallet found")
        return "No main wallet found"

    swept = 0

    for wallet in wallets:

        balance = float(wallet.balance)

        if balance <= GAS_RESERVE_SOL:
            logger.info(
                f"Skipping {wallet.public_key} (balance too low)"
            )
            continue

        amount_to_send = balance - GAS_RESERVE_SOL

        # Replace later with real Solana transfer
        wallet.balance -= amount_to_send
        swept += amount_to_send

        logger.pro(
            f"Swept {amount_to_send} SOL from {wallet.public_key}"
        )

    main_wallet.balance += swept

    await session.commit()

    logger.trade(
        f"Total swept back to main wallet: {swept} SOL"
    )

    return f"Swept {swept} SOL back to main wallet"