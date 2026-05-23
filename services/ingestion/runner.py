"""Single ingestion cycle: fetch all routes and publish to Kafka."""

from __future__ import annotations

import logging
import time

from services.ingestion.fetcher.base import TrafficProvider
from services.ingestion.publisher.kafka_publisher import EventPublisher
from shared.models.routes import ROUTES, RouteDefinition
from shared.models.traffic_event import TrafficEvent

logger = logging.getLogger(__name__)


def run_ingestion_cycle(
    provider: TrafficProvider,
    publisher: EventPublisher,
) -> list[TrafficEvent]:
    """Fetch all corridors; partial failures do not block other routes."""
    events: list[TrafficEvent] = []
    started = time.perf_counter()

    for route in ROUTES:
        try:
            event = _fetch_with_retry(provider, route, max_attempts=3)
            events.append(event)
        except Exception:
            logger.exception("Failed to fetch route %s", route.route_id)

    published = publisher.publish_batch(events)
    elapsed_ms = (time.perf_counter() - started) * 1000
    logger.info(
        "Ingestion cycle complete: fetched=%s published=%s elapsed_ms=%.0f",
        len(events),
        published,
        elapsed_ms,
    )
    return events


def _fetch_with_retry(
    provider: TrafficProvider,
    route: RouteDefinition,
    max_attempts: int = 3,
    backoff_sec: float = 1.0,
) -> TrafficEvent:
    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            return provider.fetch_route(route)
        except Exception as exc:
            last_error = exc
            logger.warning(
                "Fetch attempt %s/%s failed for %s: %s",
                attempt,
                max_attempts,
                route.route_id,
                exc,
            )
            if attempt < max_attempts:
                time.sleep(backoff_sec * attempt)
    raise last_error  # type: ignore[misc]
