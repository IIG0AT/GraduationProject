from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "基层医学影像 AI 辅助诊断系统"
    api_prefix: str = "/api"
    base_dir: Path = Path(__file__).resolve().parents[2]
    upload_dir: Path = base_dir / "uploads"
    output_dir: Path = base_dir / "outputs"
    record_store_path: Path = base_dir / "data" / "records.json"
    record_store_backend: str = "json"
    ai_mode: str = "mock"
    model_weights_path: Path = base_dir.parent / "model" / "weights" / "resnet18_chest_xray.pth"
    database_url: str = (
        "mysql+pymysql://medical_ai:medical_ai_password@127.0.0.1:3306/"
        "medical_image_ai?charset=utf8mb4"
    )

    model_config = SettingsConfigDict(env_prefix="MEDICAL_AI_")


settings = Settings()
