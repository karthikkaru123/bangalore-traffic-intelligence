from services.ingestion.fetcher.mock import MockTrafficProvider
from shared.models.routes import ROUTES


def test_mock_provider_returns_valid_event():
    provider = MockTrafficProvider(seed=99)
    route = ROUTES[0]
    event = provider.fetch_route(route)

    assert event.route_id == route.route_id
    assert event.source == route.source
    assert event.congestion_index >= 1.0
    assert event.travel_duration_sec >= event.free_flow_duration_sec
    assert event.provider == "mock"
