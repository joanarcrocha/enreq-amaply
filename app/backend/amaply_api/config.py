from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration, read from environment variables or app/backend/.env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mongo_url: str = "mongodb://localhost:27017"
    db_name: str = "amaply"
    jwt_secret: str = "dev-secret-change-me"
    jwt_minutes: int = 480
    cors_origins: list[str] = ["http://localhost:5173"]


settings = Settings()
