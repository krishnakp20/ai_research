"""Application settings loaded from environment variables / .env file."""

from functools import lru_cache
from typing import Annotated, List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- App ---
    APP_NAME: str = "AI Medical Scribe"
    ENV: str = "development"  # development | staging | production
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # --- Security ---
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # --- CORS ---
    # Read from SCRIBE_CORS_ORIGINS, not the generic CORS_ORIGINS: that name is
    # common enough to collide with an unrelated env var already set on the
    # host (machine/user scope), which silently shadows the .env file value.
    # NoDecode: without it, pydantic-settings tries to JSON-parse the raw env
    # string before our validator runs, which breaks on a plain comma list.
    CORS_ORIGINS: Annotated[List[str], NoDecode] = Field(
        default=["http://localhost:5173"], validation_alias="SCRIBE_CORS_ORIGINS"
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def split_cors_origins(cls, value: str | List[str]) -> List[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    # --- Database (MySQL) ---
    DATABASE_URL: str  # e.g. mysql+pymysql://user:pass@host:3306/db?charset=utf8mb4
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # --- Deepgram (real-time STT) ---
    # nova-2-medical is English-only (en/en-US) — no Hindi or code-switching
    # support at all. For Hinglish (Hindi-English code-switching), Deepgram
    # requires nova-3-general with language=multi; this trades away
    # medical-vocabulary tuning for code-switching support.
    DEEPGRAM_API_KEY: str
    DEEPGRAM_MODEL: str = "nova-3-general"
    DEEPGRAM_LANGUAGE: str = "multi"

    # --- OpenAI (clinical extraction) ---
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4.1"
    OPENAI_MAX_TOKENS: int = 2048

    # --- Prescription storage ---
    PRESCRIPTION_STORAGE_DIR: str = "./storage/prescriptions"

    # --- Clinic letterhead (prescription PDF header/footer) ---
    CLINIC_NAME: str = "S.N. Super Speciality Hospital"
    CLINIC_ADDRESS: str = "Hanumangarh-Suratgarh Bypass, Sriganganagar, Rajasthan-335001"
    CLINIC_TAGLINE: str = "A Unit of S N Super Speciality Hospital Private Ltd."


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — env is read once per process."""
    return Settings()  # type: ignore[call-arg]
