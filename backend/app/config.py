from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str

    keitaro_base_url: str
    keitaro_api_key: str
    keitaro_domain_id: int = 1813
    keitaro_group_id: int = 10332
    keitaro_source_id: int = 836


settings = Settings()


