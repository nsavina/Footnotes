from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings, read from environment variables and the .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = (
        "postgresql+asyncpg://footnotes:footnotes@localhost:5433/footnotes"
    )

    s3_endpoint_url: str = "http://localhost:9000"
    s3_access_key: str = "footnotes"
    s3_secret_key: str = "footnotes-secret"
    s3_bucket: str = "footnotes"
    s3_public_url: str = "http://localhost:9000/footnotes"

    json_logs: bool = False

    jwt_secret: SecretStr = SecretStr("dev-only-secret-change-me-in-production")
    jwt_expire_minutes: int = 60


@lru_cache
def get_settings() -> Settings:
    return Settings()
