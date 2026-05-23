import pytest

from shared.models.traffic_event import TrafficEvent, compute_traffic_metrics


def test_compute_metrics_basic():
    result = compute_traffic_metrics(
        travel_duration_sec=3600,
        free_flow_duration_sec=1800,
        distance_m=10000,
    )
    assert result["traffic_delay_sec"] == 1800
    assert result["congestion_index"] == 2.0


def test_compute_metrics_caps_outliers():
    result = compute_traffic_metrics(
        travel_duration_sec=20000,
        free_flow_duration_sec=1000,
        distance_m=10000,
        max_congestion_index=5.0,
    )
    assert result["congestion_index"] == 5.0


def test_compute_metrics_rejects_invalid_free_flow():
    with pytest.raises(ValueError):
        compute_traffic_metrics(100, 0, 1000)


def test_traffic_event_from_durations():
    event = TrafficEvent.from_durations(
        route_id="test_route",
        source="A",
        destination="B",
        travel_duration_sec=1200,
        free_flow_duration_sec=600,
        distance_m=5000,
        provider="mock",
    )
    assert event.congestion_index == 2.0
    assert event.traffic_delay_sec == 600
    assert event.partition_key() == "test_route"
