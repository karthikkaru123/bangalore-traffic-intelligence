"""Bangalore corridor definitions for the MVP."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RouteDefinition:
    route_id: str
    source: str
    destination: str
    # Approximate coordinates for API routing (Bangalore)
    origin_lat: float
    origin_lng: float
    dest_lat: float
    dest_lng: float
    # Typical free-flow duration (seconds) and distance (meters) for mock baseline
    baseline_free_flow_sec: int
    baseline_distance_m: int


ROUTES: list[RouteDefinition] = [
    RouteDefinition(
        route_id="whitefield_electronic_city",
        source="Whitefield",
        destination="Electronic City",
        origin_lat=12.9698,
        origin_lng=77.7500,
        dest_lat=12.8456,
        dest_lng=77.6603,
        baseline_free_flow_sec=2700,
        baseline_distance_m=28500,
    ),
    RouteDefinition(
        route_id="marathahalli_silk_board",
        source="Marathahalli",
        destination="Silk Board",
        origin_lat=12.9591,
        origin_lng=77.6974,
        dest_lat=12.9172,
        dest_lng=77.6222,
        baseline_free_flow_sec=1200,
        baseline_distance_m=8500,
    ),
    RouteDefinition(
        route_id="hebbal_manyata",
        source="Hebbal",
        destination="Manyata Tech Park",
        origin_lat=13.0358,
        origin_lng=77.5970,
        dest_lat=13.0478,
        dest_lng=77.6205,
        baseline_free_flow_sec=900,
        baseline_distance_m=5500,
    ),
    RouteDefinition(
        route_id="kr_puram_itpl",
        source="KR Puram",
        destination="ITPL",
        origin_lat=13.0097,
        origin_lng=77.6972,
        dest_lat=12.9858,
        dest_lng=77.7348,
        baseline_free_flow_sec=1500,
        baseline_distance_m=12000,
    ),
    RouteDefinition(
        route_id="hsr_bellandur",
        source="HSR Layout",
        destination="Bellandur",
        origin_lat=12.9116,
        origin_lng=77.6388,
        dest_lat=12.9250,
        dest_lng=77.6762,
        baseline_free_flow_sec=600,
        baseline_distance_m=4500,
    ),
]
