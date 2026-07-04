from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openrouter_api_key: str
    openrouter_model: str = "nvidia/nemotron-nano-9b-v2:free"
    max_tokens: int = 1024


settings = Settings()
