
import os
from functools import lru_cache


class Settings:
    def __init__(self):
        self.bot_token = self._required("BOT_TOKEN")
        self.database_url = self._required("DATABASE_URL")
        self.redis_url = self._required("REDIS_URL")

        self.app_url = os.getenv("APP_URL", "").rstrip("/")
        self.webhook_secret = self._required("WEBHOOK_SECRET")

        self.environment = os.getenv("ENVIRONMENT", "production")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")

        self.telegram_api_id = os.getenv("TELEGRAM_API_ID")
        self.telegram_api_hash = os.getenv("TELEGRAM_API_HASH")

        self.allowed_origins = [
            origin.strip()
            for origin in os.getenv("ALLOWED_ORIGINS", "").split(",")
            if origin.strip()
        ]

    @staticmethod
    def _required(name: str) -> str:
        value = os.getenv(name)
        if not value:
            raise RuntimeError(
                f"Required environment variable is missing: {name}"
            )
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
