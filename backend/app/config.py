"""
LumenBiz Configuration

Centralized settings management using Pydantic Settings.
Supports environment variables and .env files.
"""

from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ===========================================
    # Core Settings
    # ===========================================
    APP_NAME: str = "LumenBiz"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = Field(default="change-me-in-production")

    # ===========================================
    # Database
    # ===========================================
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:password@localhost:5432/lumenbiz"
    )
    REDIS_URL: str = Field(default="redis://localhost:6379/0")

    # ===========================================
    # Auth Settings
    # ===========================================
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ===========================================
    # LLM Providers
    # ===========================================
    DEFAULT_LLM_PROVIDER: str = "openai"
    DEFAULT_LLM_MODEL: str = "gpt-4o"

    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None

    # Anthropic
    ANTHROPIC_API_KEY: Optional[str] = None

    # Google Gemini
    GEMINI_API_KEY: Optional[str] = None

    # ===========================================
    # Search
    # ===========================================
    SEARXNG_URL: str = "http://localhost:8888"

    # ===========================================
    # CORS
    # ===========================================
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def is_development(self) -> bool:
        return self.APP_ENV == "development"


# Singleton instance
settings = Settings()
