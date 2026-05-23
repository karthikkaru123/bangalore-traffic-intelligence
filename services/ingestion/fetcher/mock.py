"""Mock traffic provider for local development without API keys."""

from __future__ import annotations

import random
from datetime import datetime, timezone

from services.ingestion.fetcher.base import TrafficProvider
from shared.models.routes import RouteDefinition
from shared.models.traffic_event import TrafficEvent


class MockTrafficProvider(TrafficProvider):
    """
    Simulates realistic congestion using per-route baselines.

    Congestion index wanders with a seeded RNG so dashboards show movement.
    """

    def __init__(self, seed: int | None = 42) -> None:
        self._rng = random.Random(seed)

    def fetch_route(self, route: RouteDefinition) -> TrafficEvent:
        # Peak-hour bump: 8-11 and 17-21 IST (~ UTC+5:30)
        now = datetime.now(timezone.utc)
        hour_ist = (now.hour + 5) % 24 + (1 if now.minute >= 30 else 0)
        peak_multiplier = 1.0
        if 8 <= hour_ist <= 11 or 17 <= hour_ist <= 21:
            peak_multiplier = 1.25

        base_index = self._rng.uniform(1.0, 1.8) * peak_multiplier
        congestion_index = min(round(base_index, 3), 5.0)

        free_flow = route.baseline_free_flow_sec
        travel = int(free_flow * congestion_index)

        return TrafficEvent.from_durations(
            route_id=route.route_id,
            source=route.source,
            destination=route.destination,
            travel_duration_sec=travel,
            free_flow_duration_sec=free_flow,
            distance_m=route.baseline_distance_m,
            provider="mock",
            timestamp=now,
        )
