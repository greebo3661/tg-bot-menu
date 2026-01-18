"""
Конфигурация бота из .env
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Telegram
    TELEGRAM_TOKEN: str

    # LLM Orchestra
    LLM_URL: str
    LLM_API_KEY: str
    LLM_MODEL: str = "qwen3-14b"
    LLM_TEMPERATURE: float = 0.75
    LLM_MAX_TOKENS: int = 1500

    # PostgreSQL
    DATABASE_URL: str

    # Redis
    REDIS_URL: str

    # Logging
    LOG_LEVEL: str = "INFO"


settings = Settings()
