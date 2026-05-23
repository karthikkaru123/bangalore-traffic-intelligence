"""Factory for traffic provider selection."""

from services.ingestion.fetcher.base import TrafficProvider
from services.ingestion.fetcher.google_routes import GoogleRoutesProvider
from services.ingestion.fetcher.mock import MockTrafficProvider
from shared.config.settings import Settings


def create_traffic_provider(settings: Settings) -> TrafficProvider:
    provider = settings.traffic_provider

    if provider == "mock":
        return MockTrafficProvider()

    if provider == "google":
        return GoogleRoutesProvider(api_key=settings.google_maps_api_key or "")

    raise ValueError(
        f"Unsupported TRAFFIC_PROVIDER={provider}. Use mock or google for MVP."
    )
