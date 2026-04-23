from functools import lru_cache
import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # === CORE ===
    app_env: str = os.getenv("APP_ENV", "production")

    # === DATABASE ===
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5432/schedule_ai"
    )

    # === FRONTEND ===
    frontend_url: str = os.getenv(
        "FRONTEND_URL",
        "https://frontend-domain.infinityfreeapp.com"
    )

    # === APP SETTINGS ===
    default_slots_per_day: int = int(os.getenv("DEFAULT_SLOTS_PER_DAY", 6))
    default_working_days: int = int(os.getenv("DEFAULT_WORKING_DAYS", 5))

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
