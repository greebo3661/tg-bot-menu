"""
Конфигурация бота из переменных окружения
"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Telegram
    TELEGRAM_TOKEN: str = Field(..., env="TELEGRAM_TOKEN")
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://sales_bot:sales_bot_pass@postgres:5432/sales_bot_db",
        env="DATABASE_URL"
    )
    DATABASE_HOST: str = Field(default="postgres", env="DATABASE_HOST")
    DATABASE_PORT: int = Field(default=5432, env="DATABASE_PORT")
    DATABASE_USER: str = Field(default="sales_bot", env="DATABASE_USER")
    DATABASE_PASSWORD: str = Field(default="sales_bot_pass", env="DATABASE_PASSWORD")
    DATABASE_NAME: str = Field(default="sales_bot_db", env="DATABASE_NAME")
    
    # Redis
    REDIS_URL: str = Field(default="redis://redis:6379/0", env="REDIS_URL")
    
    # LLM
    LLM_URL: str = Field(..., env="LLM_URL")
    LLM_MODEL: str = Field(default="qwen3-14b", env="LLM_MODEL")
    LLM_API_KEY: str = Field(default="", env="LLM_API_KEY")
    LLM_TEMPERATURE: float = Field(default=0.75, env="LLM_TEMPERATURE")
    LLM_MAX_TOKENS: int = Field(default=2000, env="LLM_MAX_TOKENS")
    
    # Web App
    WEBAPP_URL: str = Field(default="http://localhost", env="WEBAPP_URL")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
