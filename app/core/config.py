from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "AI Study Assistant API"
    APP_VERSION: str = "2.0.0"
    API_V1_PREFIX: str = "/api/v1"

    ANTHROPIC_API_KEY: str
    LLM_MODEL: str = "claude-haiku-4-5-20251001"
    MAX_TOKENS: int = 2000

    MAX_HISTORY_MESSAGES: int = 20
    DATABASE_URL: str


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
