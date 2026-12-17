# Global application configuration (database URL, environment settings)
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Default SQLite database file for local development (overridable via .env)
    DATABASE_URL: str = "sqlite:///./practice_products.db"

    # Load from .env if present and ignore extra environment variables
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# Single shared settings instance imported across the application
settings = Settings()
