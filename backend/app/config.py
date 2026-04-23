from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # === CORE ===
    app_env: str = "production"

    # === DATABASE ===
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/schedule_ai"

    # === FRONTEND ===
    frontend_url: str = "https://frontend-domain.infinityfreeapp.com"

    # === APP SETTINGS ===
    default_slots_per_day: int = 6
    default_working_days: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
