"""
Traffic data ingestion service entry point.

Polls traffic APIs every N minutes and publishes events to Kafka.
"""

import logging
import signal
import sys
import time

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger

from services.ingestion.fetcher.factory import create_traffic_provider
from services.ingestion.publisher.kafka_publisher import EventPublisher
from services.ingestion.runner import run_ingestion_cycle
from shared.config.settings import get_settings
from shared.kafka.producer import TrafficKafkaProducer
from shared.logging.setup import setup_logging

logger = logging.getLogger(__name__)

_shutdown_requested = False


def _handle_shutdown(signum: int, frame: object) -> None:
    global _shutdown_requested
    logger.info("Shutdown signal received (%s)", signum)
    _shutdown_requested = True


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level, service_name="ingestion")
    logger.info(
        "Starting ingestion provider=%s interval_min=%s kafka=%s topic=%s",
        settings.traffic_provider,
        settings.ingest_interval_minutes,
        settings.kafka_bootstrap_servers,
        settings.kafka_topic_raw,
    )

    signal.signal(signal.SIGTERM, _handle_shutdown)
    signal.signal(signal.SIGINT, _handle_shutdown)

    provider = create_traffic_provider(settings)
    kafka_producer = TrafficKafkaProducer(settings)
    publisher = EventPublisher(kafka_producer)

    # Run immediately on startup, then on schedule
    run_ingestion_cycle(provider, publisher)

    scheduler = BlockingScheduler()
    scheduler.add_job(
        func=lambda: run_ingestion_cycle(provider, publisher),
        trigger=IntervalTrigger(minutes=settings.ingest_interval_minutes),
        id="traffic_ingestion",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        scheduler.shutdown(wait=False)
        if hasattr(provider, "close"):
            provider.close()  # type: ignore[attr-defined]
        kafka_producer.close()
        logger.info("Ingestion service stopped")
        sys.exit(0)


if __name__ == "__main__":
    main()
