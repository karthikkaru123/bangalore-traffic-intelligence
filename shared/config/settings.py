"""Central configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings (12-factor: env vars + optional .env file)."""

    model_config = SettingsConfigDict(
        # .env.local = host dev (localhost); .env = Docker Compose
        env_file=(".env.local", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Kafka
    kafka_bootstrap_servers: str = Field(
        default="localhost:9092",
        validation_alias="KAFKA_BOOTSTRAP_SERVERS",
    )
    kafka_topic_raw: str = Field(
        default="traffic.raw.events",
        validation_alias="KAFKA_TOPIC_RAW",
    )

    # PostgreSQL
    postgres_host: str = Field(default="localhost", validation_alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, validation_alias="POSTGRES_PORT")
    postgres_db: str = Field(
        default="traffic_analytics",
        validation_alias="POSTGRES_DB",
    )
    postgres_user: str = Field(default="traffic", validation_alias="POSTGRES_USER")
    postgres_password: str = Field(
        default="changeme",
        validation_alias="POSTGRES_PASSWORD",
    )

    # Ingestion
    ingest_interval_minutes: int = Field(
        default=5,
        validation_alias="INGEST_INTERVAL_MINUTES",
    )
    traffic_provider: Literal["mock", "google", "tomtom"] = Field(
        default="mock",
        validation_alias="TRAFFIC_PROVIDER",
    )
    google_maps_api_key: Optional[str] = Field(
        default=None,
        validation_alias="GOOGLE_MAPS_API_KEY",
    )
    tomtom_api_key: Optional[str] = Field(
        default=None,
        validation_alias="TOMTOM_API_KEY",
    )

    # Spark
    spark_checkpoint_dir: str = Field(
        default="/checkpoints/traffic",
        validation_alias="SPARK_CHECKPOINT_DIR",
    )
    spark_trigger_interval: str = Field(
        default="1 minute",
        validation_alias="SPARK_TRIGGER_INTERVAL",
    )

    # Dashboard
    dashboard_refresh_seconds: int = Field(
        default=60,
        validation_alias="DASHBOARD_REFRESH_SECONDS",
    )

    # Logging
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")

    @property
    def postgres_jdbc_url(self) -> str:
        return (
            f"jdbc:postgresql://{self.postgres_host}:{self.postgres_port}/"
            f"{self.postgres_db}"
        )

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
