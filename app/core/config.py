# Global application configuration (database URL, environment settings)
from pydantic_settings import BaseSettings, SettingsConfigDict

# TODO: Declare a settings class (BaseSettings) that reads values from the environment / a .env file,
#       so the database URL is never hard-coded in the code that uses it
# TODO: Give DATABASE_URL a sensible local default (sqlite:///./products.db) for development
# TODO: Configure model_config via SettingsConfigDict (env_file=".env", extra="ignore") so unknown .env entries don't crash the app
# TODO: Expose a single shared settings instance that the rest of the app imports
