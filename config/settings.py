from pydantic_settings import BaseSettings,SettingsConfigDict




class Settings(BaseSettings):
    RPC_URL: str = "https://api.mainnet-beta.solana.com"
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )
    BOT_TOKEN: str

    MAIN_PRIVATE_KEY: str  # base58 string

    DISTRIBUTION_AMOUNT: float = 0.01  # per wallet

    @property
    def MAIN_PRIVATE_KEY_BYTES(self):
        import base58
        return base58.b58decode(self.MAIN_PRIVATE_KEY)
    
    @property
    def MAIN_WALLET_PUBLIC_KEY(self):
        from solders.keypair import Keypair
        kp = Keypair.from_bytes(self.MAIN_PRIVATE_KEY_BYTES)
        return str(kp.pubkey())


settings = Settings()