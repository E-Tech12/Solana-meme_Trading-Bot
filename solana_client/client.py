from solana.rpc.async_api import AsyncClient
from solana.rpc.async_api import AsyncClient
from solders.pubkey import Pubkey
from config.settings import settings

RPC_URL = "https://api.mainnet-beta.solana.com"

client = AsyncClient(RPC_URL)


async def get_balance(public_key: str):
    client = AsyncClient(settings.RPC_URL)

    pubkey = Pubkey.from_string(public_key)
    resp = await client.get_balance(pubkey)

    lamports = resp.value
    return lamports / 1_000_000_000