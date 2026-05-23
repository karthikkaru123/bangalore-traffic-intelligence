"""Google Routes API provider (traffic-aware driving directions)."""

import logging
from datetime import datetime, timezone

import httpx

from services.ingestion.fetcher.base import TrafficProvider
from shared.models.routes import RouteDefinition
from shared.models.traffic_event import TrafficEvent

logger = logging.getLogger(__name__)

ROUTES_API_URL = "https://routes.googleapis.com/directions/v2:computeRoutes"


class GoogleRoutesProvider(TrafficProvider):
    """
    Uses Google Routes API with TRAFFIC_AWARE routing.

    Requires GOOGLE_MAPS_API_KEY with Routes API enabled.
    """

    def __init__(self, api_key: str, timeout_sec: float = 30.0) -> None:
        if not api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY is required for google provider")
        self._api_key = api_key
        self._client = httpx.Client(timeout=timeout_sec)

    def fetch_route(self, route: RouteDefinition) -> TrafficEvent:
        body = {
            "origin": {
                "location": {
                    "latLng": {
                        "latitude": route.origin_lat,
                        "longitude": route.origin_lng,
                    }
                }
            },
            "destination": {
                "location": {
                    "latLng": {
                        "latitude": route.dest_lat,
                        "longitude": route.dest_lng,
                    }
                }
            },
            "travelMode": "DRIVE",
            "routingPreference": "TRAFFIC_AWARE",
            "computeAlternativeRoutes": False,
        }
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self._api_key,
            "X-Goog-FieldMask": (
                "routes.duration,routes.staticDuration,routes.distanceMeters"
            ),
        }

        response = self._client.post(ROUTES_API_URL, json=body, headers=headers)
        response.raise_for_status()
        data = response.json()

        routes = data.get("routes", [])
        if not routes:
            raise RuntimeError(f"No routes returned for {route.route_id}")

        first = routes[0]
        travel_sec = _parse_duration_seconds(first.get("duration", "0s"))
        free_flow_sec = _parse_duration_seconds(
            first.get("staticDuration", first.get("duration", "0s"))
        )
        distance_m = int(first.get("distanceMeters", route.baseline_distance_m))

        if free_flow_sec <= 0:
            free_flow_sec = max(travel_sec, 1)

        return TrafficEvent.from_durations(
            route_id=route.route_id,
            source=route.source,
            destination=route.destination,
            travel_duration_sec=travel_sec,
            free_flow_duration_sec=free_flow_sec,
            distance_m=distance_m,
            provider="google",
            timestamp=datetime.now(timezone.utc),
        )

    def close(self) -> None:
        self._client.close()


def _parse_duration_seconds(duration_str: str) -> int:
    """Parse protobuf duration like '1234s' to integer seconds."""
    if not duration_str:
        return 0
    value = duration_str.rstrip("s")
    try:
        return int(float(value))
    except ValueError:
        logger.warning("Unexpected duration format: %s", duration_str)
        return 0
