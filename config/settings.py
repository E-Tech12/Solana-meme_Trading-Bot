from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    BOT_TOKEN: str 
    ENV: str = "dev"
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()