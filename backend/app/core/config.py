from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "backend/.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_base_url: str = "http://localhost:8000"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    ollama_base_url: str = "http://localhost:11434"
    ollama_model_text: str = "llama3.1"
    enable_ollama: bool = False

    vision_provider: str = "openai"  # openai | claude
    openai_api_key: str | None = None
    openai_vision_model: str = "gpt-4o-mini"
    anthropic_api_key: str | None = None
    anthropic_vision_model: str = "claude-3-5-sonnet-20241022"

    channel3_base_url: str = "https://api.channel3.ai"
    channel3_search_path: str = "/v0/search"
    channel3_api_key: str | None = None

    storage_mode: str = "local"  # local | s3
    local_upload_dir: str = str(Path("backend/.uploads").resolve())
    s3_bucket_name: str | None = None
    aws_region: str = "us-east-1"


settings = Settings()
Path(settings.local_upload_dir).mkdir(parents=True, exist_ok=True)
