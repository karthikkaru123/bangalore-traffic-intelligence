"""Canonical traffic event schema for Kafka and downstream processing."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


def compute_traffic_metrics(
    travel_duration_sec: int,
    free_flow_duration_sec: int,
    distance_m: int,
    max_congestion_index: float = 5.0,
) -> dict[str, int | float]:
    """
    Compute delay and congestion index.

    Congestion Index = travel_time / free_flow_time (capped for outliers).
    """
    if free_flow_duration_sec <= 0:
        raise ValueError("free_flow_duration_sec must be positive")

    delay = max(0, travel_duration_sec - free_flow_duration_sec)
    raw_index = travel_duration_sec / free_flow_duration_sec
    congestion_index = round(min(raw_index, max_congestion_index), 3)

    return {
        "traffic_delay_sec": delay,
        "congestion_index": congestion_index,
        "distance_m": distance_m,
    }


class TrafficEvent(BaseModel):
    """Normalized event published to Kafka."""

    event_id: str = Field(default_factory=lambda: str(uuid4()))
    route_id: str
    source: str
    destination: str
    timestamp: datetime
    travel_duration_sec: int = Field(ge=0)
    free_flow_duration_sec: int = Field(gt=0)
    distance_m: int = Field(ge=0)
    traffic_delay_sec: int = Field(ge=0)
    congestion_index: float = Field(ge=0)
    provider: Literal["mock", "google", "tomtom"] = "mock"
    ingested_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
    )

    @field_validator("timestamp", "ingested_at", mode="before")
    @classmethod
    def ensure_utc(cls, value: datetime | str) -> datetime:
        if isinstance(value, str):
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    @classmethod
    def from_durations(
        cls,
        route_id: str,
        source: str,
        destination: str,
        travel_duration_sec: int,
        free_flow_duration_sec: int,
        distance_m: int,
        provider: Literal["mock", "google", "tomtom"] = "mock",
        timestamp: datetime | None = None,
    ) -> "TrafficEvent":
        metrics = compute_traffic_metrics(
            travel_duration_sec,
            free_flow_duration_sec,
            distance_m,
        )
        return cls(
            route_id=route_id,
            source=source,
            destination=destination,
            timestamp=timestamp or datetime.now(timezone.utc),
            travel_duration_sec=travel_duration_sec,
            free_flow_duration_sec=free_flow_duration_sec,
            distance_m=metrics["distance_m"],
            traffic_delay_sec=metrics["traffic_delay_sec"],
            congestion_index=metrics["congestion_index"],
            provider=provider,
        )

    def partition_key(self) -> str:
        return self.route_id
