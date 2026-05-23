"""Abstract traffic data provider interface."""

from abc import ABC, abstractmethod

from shared.models.routes import RouteDefinition
from shared.models.traffic_event import TrafficEvent


class TrafficProvider(ABC):
    """Fetches live traffic metrics for a single corridor."""

    @abstractmethod
    def fetch_route(self, route: RouteDefinition) -> TrafficEvent:
        """Return a normalized traffic event for the given route."""
