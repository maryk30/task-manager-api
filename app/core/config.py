"""
Centralized application configuration.

Why this file exists (separate from everything else):
- Every piece of environment-dependent data (DB URL, secrets, debug flags)
  flows through ONE object: `settings`. Nothing else in the codebase should
  read os.environ directly. This gives us a single source of truth and lets
  Pydantic *validate* config at startup (fail fast) instead of failing
  mysteriously mid-request when a bad value is finally used.
"""

from functools import lru_cache

from pydantic import PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App metadata ---
    APP_NAME: str = "Task Manager API"
    ENVIRONMENT: str = "development"  # development | testing | staging | production
    DEBUG: bool = False
    VERSION: str = "0.1.0"

    # --- Database ---
    # Async driver: postgresql+asyncpg://user:password@host:port/dbname
    DATABASE_URL: PostgresDsn

    # --- Security ---
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # --- CORS (placeholder for later) ---
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]

    @field_validator("ENVIRONMENT")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        allowed = {"development", "testing", "staging", "production"}
        if v not in allowed:
            raise ValueError(f"ENVIRONMENT must be one of {allowed}, got '{v}'")
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    Cached settings accessor.

    Why lru_cache: Settings() re-reads and re-validates the .env file every
    time it's instantiated. We only want that to happen ONCE per process,
    not on every request. FastAPI's dependency injection will call this
    function repeatedly (once per request, if used as a Depends), so caching
    turns repeated calls into a single cheap lookup after the first.

    Why a function instead of a module-level `settings = Settings()`:
    this makes it trivial to override settings in tests via
    `app.dependency_overrides[get_settings] = lambda: TestSettings()`
    without needing to monkeypatch a module-level singleton.
    """
    return Settings()


settings = get_settings()
