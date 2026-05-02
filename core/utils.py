from solders.pubkey import Pubkey

async def get_sol_balance(client, pubkey_str: str):
    pubkey = Pubkey.from_string(pubkey_str)

    res = await client.get_balance(pubkey)
    return res.value