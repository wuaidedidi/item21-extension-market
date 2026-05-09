from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "可插拔扩展中心与模块市场"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./data/app.db"
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 60 * 24
    frontend_origin: str = "http://localhost:3000"
    log_level: str = "INFO"

    @field_validator("access_token_expire_minutes")
    @classmethod
    def validate_expire_minutes(cls, value: int) -> int:
        return max(value, 15)


@lru_cache
def get_settings() -> Settings:
    return Settings()
