from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ExecuBrain API"
    environment: str = "local"
    database_url: str = Field(
        default="postgresql+psycopg://execubrain:execubrain@localhost:5432/execubrain"
    )
    log_level: str = "INFO"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"
    whisperx_model: str = "large-v3"
    whisperx_device: str = "cpu"
    whisperx_compute_type: str = "int8"
    whisperx_language: str | None = None
    huggingface_token: str | None = None
    openai_api_key: str | None = None
    openai_extraction_model: str = "gpt-4o"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
