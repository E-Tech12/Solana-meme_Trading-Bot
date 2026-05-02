from solders.keypair import Keypair
import base58

kp = Keypair()

private_key_bytes = bytes(kp)
private_key_base58 = base58.b58encode(private_key_bytes).decode()

print("PUBLIC KEY:", kp.pubkey())
print("PRIVATE KEY (base58):", private_key_base58)