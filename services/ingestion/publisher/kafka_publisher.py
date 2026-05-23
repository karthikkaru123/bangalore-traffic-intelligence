"""Thin wrapper around Kafka producer for ingestion runs."""

import logging

from shared.kafka.producer import TrafficKafkaProducer
from shared.models.traffic_event import TrafficEvent

logger = logging.getLogger(__name__)


class EventPublisher:
    def __init__(self, producer: TrafficKafkaProducer) -> None:
        self._producer = producer

    def publish_batch(self, events: list[TrafficEvent]) -> int:
        published = 0
        for event in events:
            try:
                self._producer.publish(event)
                published += 1
                logger.info(
                    "Published route=%s congestion=%.2f delay_sec=%s",
                    event.route_id,
                    event.congestion_index,
                    event.traffic_delay_sec,
                )
            except Exception:
                logger.exception("Failed to publish event for %s", event.route_id)
        self._producer.flush()
        return published
