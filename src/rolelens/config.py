"""Application configuration loaded safely from environment variables."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings for RoleLens."""

    model_config = SettingsConfigDict(
        env_prefix="ROLELENS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: str = Field(default="development", description="Runtime environment name.")
    log_level: str = Field(default="INFO", description="Application log level.")
    api_key: str | None = Field(
        default=None,
        description="Optional API key; never hardcoded.",
    )


def get_settings() -> Settings:
    """Return a validated Settings instance."""
    return Settings()
