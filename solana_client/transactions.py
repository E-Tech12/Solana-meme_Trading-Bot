from solana.rpc.async_api import AsyncClient
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.system_program import transfer, TransferParams
from solders.transaction import Transaction

import aiohttp
from core.logger import log_info, log_error


PUMPFUN_API = "https://pumpportal.fun/api/trade"


RPC_URL = "https://api.mainnet-beta.solana.com"


async def send_sol(from_private_key: bytes, to_address: str, amount_sol: float):
    async with AsyncClient(RPC_URL) as client:

        # Load sender keypair
        sender = Keypair.from_bytes(from_private_key)

        # Receiver public key
        receiver = Pubkey.from_string(to_address)

        # Convert SOL → lamports
        lamports = int(amount_sol * 1_000_000_000)

        # Build transfer instruction
        ix = transfer(
            TransferParams(
                from_pubkey=sender.pubkey(),
                to_pubkey=receiver,
                lamports=lamports
            )
        )

        # Create transaction
        tx = Transaction().add(ix)

        # Send transaction
        resp = await client.send_transaction(tx, sender)

        return resp   
    
    

async def pump_buy(
    private_key,
    ca,
    amount_sol,
    slippage=10
):
    payload = {
        "action": "buy",
        "mint": ca,
        "amount": amount_sol,
        "slippage": slippage,
        "private_key": private_key
    }

    try:
        async with aiohttp.ClientSession() as session:

            async with session.post(
                PUMPFUN_API,
                json=payload
            ) as resp:

                if resp.status != 200:
                    log_error(
                        f"Buy failed HTTP {resp.status}"
                    )
                    return None

                data = await resp.json()

                tx_sig = data.get("signature")

                if not tx_sig:
                    log_error(
                        "No transaction signature returned"
                    )
                    return None

                log_info(
                    f"Pump buy success {tx_sig}"
                )

                return tx_sig

    except Exception as e:
        log_error(
            f"Pump buy exception: {e}"
        )
        return None



async def pump_sell(
    private_key,
    ca,
    percent=100,
    slippage=10
):
    payload = {
        "action": "sell",
        "mint": ca,
        "percent": percent,
        "slippage": slippage,
        "private_key": private_key
    }

    try:
        async with aiohttp.ClientSession() as session:

            async with session.post(
                PUMPFUN_API,
                json=payload
            ) as resp:

                if resp.status != 200:
                    log_error(
                        f"Sell failed HTTP {resp.status}"
                    )
                    return None

                data = await resp.json()

                tx_sig = data.get("signature")

                if not tx_sig:
                    return None

                log_info(
                    f"Pump sell success {tx_sig}"
                )

                return tx_sig

    except Exception as e:
        log_error(
            f"Pump sell exception: {e}"
        )
        return None