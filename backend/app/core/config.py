"""Environment-based settings. No secrets or connection strings live in code."""
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    mongodb_uri: str
    mongodb_db: str = "chest_xray_app"
    jwt_secret: str = Field(min_length=32)
    access_token_minutes: int = 60
    cors_origins: str = "http://localhost:5173"
    storage_dir: str = "storage"
    model_dir: str = "ml/model_files"
    max_upload_mb: int = 10
    web_dir: str = ""  # built website to serve; empty during development
    app_name: str = "ChestVision AI"

    def resolve(self, value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else BACKEND_DIR / path

    @property
    def storage_path(self) -> Path:
        return self.resolve(self.storage_dir)

    @property
    def model_path(self) -> Path:
        return self.resolve(self.model_dir)

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]
