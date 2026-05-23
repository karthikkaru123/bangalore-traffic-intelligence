"""Kafka producer for traffic events."""

import json
import logging
from typing import Any

from confluent_kafka import Producer

from shared.config.settings import Settings
from shared.models.traffic_event import TrafficEvent

logger = logging.getLogger(__name__)


class TrafficKafkaProducer:
    """Publishes TrafficEvent records to the raw events topic."""

    def __init__(self, settings: Settings) -> None:
        self._topic = settings.kafka_topic_raw
        self._producer = Producer(
            {
                "bootstrap.servers": settings.kafka_bootstrap_servers,
                "client.id": "btip-ingestion",
                "acks": "all",
                "retries": 3,
                "linger.ms": 50,
            }
        )
    def _delivery_callback(self, err: Any, msg: Any) -> None:
        if err is not None:
            logger.error("Kafka delivery failed: %s", err)
        else:
            logger.debug(
                "Delivered to %s [%s] @ %s",
                msg.topic(),
                msg.partition(),
                msg.offset(),
            )

    def publish(self, event: TrafficEvent) -> None:
        payload = event.model_dump(mode="json")
        value = json.dumps(payload, default=str).encode("utf-8")
        key = event.partition_key().encode("utf-8")

        self._producer.produce(
            topic=self._topic,
            key=key,
            value=value,
            headers={
                "schema_version": b"1",
                "route_id": event.route_id.encode("utf-8"),
            },
            callback=self._delivery_callback,
        )
        self._producer.poll(0)

    def flush(self, timeout: float = 10.0) -> None:
        remaining = self._producer.flush(timeout)
        if remaining > 0:
            logger.warning("Kafka flush: %s messages still pending", remaining)

    def close(self) -> None:
        self.flush()
