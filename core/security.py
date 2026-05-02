import os
from cryptography.fernet import Fernet


# Read encryption key from .env
from dotenv import load_dotenv
load_dotenv()
FERNET_KEY = os.getenv("FERNET_KEY")

if not FERNET_KEY:
    raise ValueError(
        "FERNET_KEY missing in .env"
    )


cipher = Fernet(
    FERNET_KEY.encode()
)


def encrypt_private_key(
    private_key: str
):
    encrypted = cipher.encrypt(
        private_key.encode()
    )
    return encrypted.decode()


def decrypt_private_key(
    encrypted_key: str
):
    decrypted = cipher.decrypt(
        encrypted_key.encode()
    )
    return decrypted.decode()