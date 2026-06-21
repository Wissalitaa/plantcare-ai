"""Application configuration loaded from environment variables."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent  # Backend/
PROJECT_ROOT = BASE_DIR.parent  # plantcare-ai/


class Settings(BaseSettings):
    """Central settings object. Values come from the environment / .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Application ---
    app_name: str = "PlantCare AI"
    api_v1_prefix: str = "/api"
    debug: bool = True

    # --- Database ---
    postgres_user: str = "plantcare"
    postgres_password: str = "plantcare"
    postgres_db: str = "plantcare"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    # --- Security / JWT ---
    secret_key: str = "CHANGE_ME_super_secret_key_for_jwt_local_only"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24h

    # --- Storage ---
    upload_dir: Path = BASE_DIR / "uploads"
    report_dir: Path = BASE_DIR / "reports"

    # --- AI model paths ---
    cnn_model_path: Path = PROJECT_ROOT / "AI" / "CNN" / "models" / "plant_cnn.h5"
    cnn_labels_path: Path = PROJECT_ROOT / "AI" / "CNN" / "models" / "labels.json"
    ml_model_path: Path = PROJECT_ROOT / "AI" / "ML" / "models" / "symptom_model.joblib"
    knowledge_base_path: Path = PROJECT_ROOT / "AI" / "NLP" / "knowledge_base.json"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.report_dir.mkdir(parents=True, exist_ok=True)
    return settings


settings = get_settings()
