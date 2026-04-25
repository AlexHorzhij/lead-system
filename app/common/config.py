from pydantic_settings import BaseSettings, SettingsConfigDict
import os


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "postgresql+asyncpg://postgres:postgres@127.0.0.1:5432/lead_db"
    )
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")

    # Security
    JWT_SECRET: str = os.getenv("JWT_SECRET")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 1440)

    # Queue
    LEAD_QUEUE_NAME: str = "leads_queue"
    DEDUPLICATION_EXPIRE_SECONDS: int = os.getenv("DEDUPLICATION_EXPIRE_SECONDS", 600)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
