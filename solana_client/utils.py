from solana.rpc.async_api import AsyncClient

RPC_URL = "https://api.mainnet-beta.solana.com"

async def get_sol_balance(pubkey: str):
    async with AsyncClient(RPC_URL) as client:
        res = await client.get_balance(pubkey)
        return res.value / 1e9  # lamports → SOL