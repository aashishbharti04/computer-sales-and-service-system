"""Centralized, typed configuration loaded from environment / `.env`.

Replaces the original project's hardcoded `passwd="manager"` strings.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "Computer Sales and Service System"
    contact_email: str = "aashish@marketdoctorsonline.com"

    secret_key: str = Field(default="dev-only-do-not-use-in-production", min_length=16)
    flask_env: str = "development"
    flask_debug: bool = True

    database_url: str = f"sqlite:///{PROJECT_ROOT / 'instance' / 'css_system.sqlite3'}"

    admin_username: str = "admin"
    admin_password: str = "change-me"

    @property
    def is_production(self) -> bool:
        return self.flask_env.lower() == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
