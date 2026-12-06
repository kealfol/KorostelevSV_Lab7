from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FastAPI Async Lab"
    redis_url: str = "redis://127.0.0.1:6379/0"
    task_ttl_seconds: int = Field(default=3600, ge=1)
    redis_key_prefix: str = Field(default="lab7:task:", min_length=1)

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
