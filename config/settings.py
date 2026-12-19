from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Application
    app_name: str = "InsightForge"
    app_env: str = "development"
    debug: bool = True

    # Execution configuration
    execution_mode: Literal["local", "agentcore"] = "local"
    llm_provider: Literal["gemini", "bedrock"] = "gemini"
    llm_temperature: float = Field(
        default=0.2, ge=0.0, le=1.0
    )

    # Google Gemini
    google_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"

    # Tavily
    tavily_api_key: str = ""
    tavily_max_results: int = Field(
        default=5, ge=1, le=20
    )

    # AWS
    aws_region: str = "us-east-1"
    bedrock_model_id: str = ""
    agentcore_runtime_arn: str = ""

    # Research configuration
    max_research_tasks: int = Field(
        default=5, ge=1, le=10
    )

    max_research_revisions: int = Field(
        default=2, ge=0, le=5
    )

    # Database
    database_url: str = "sqlite:///./data/insightforge.db"

    # Backend
    api_host: str = "127.0.0.1"
    api_port: int = 8000

    # Storage
    upload_dir: str = "storage/uploads"
    report_dir: str = "storage/reports"
    chart_dir: str = "storage/charts"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()