"""Run one ingestion cycle (for Docker: python -m services.ingestion.seed_once)."""

from services.ingestion.fetcher.factory import create_traffic_provider
from services.ingestion.publisher.kafka_publisher import EventPublisher
from services.ingestion.runner import run_ingestion_cycle
from shared.config.settings import get_settings
from shared.kafka.producer import TrafficKafkaProducer
from shared.logging.setup import setup_logging


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level, service_name="seed")
    provider = create_traffic_provider(settings)
    producer = TrafficKafkaProducer(settings)
    publisher = EventPublisher(producer)
    run_ingestion_cycle(provider, publisher)
    producer.close()


if __name__ == "__main__":
    main()
