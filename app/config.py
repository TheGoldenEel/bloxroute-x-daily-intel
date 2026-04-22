from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    x_bearer_token: str = os.getenv("X_BEARER_TOKEN", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///bloxroute_x_intel.db")
    timezone: str = os.getenv("TIMEZONE", "UTC")
    daily_run_hour_utc: int = int(os.getenv("DAILY_RUN_HOUR_UTC", "8"))


settings = Settings()
