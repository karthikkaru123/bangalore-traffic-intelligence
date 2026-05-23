#!/bin/bash
set -euo pipefail

BOOTSTRAP="${KAFKA_BOOTSTRAP:-kafka:29092}"
TOPIC="${KAFKA_TOPIC_RAW:-traffic.raw.events}"

echo "Waiting for Kafka at ${BOOTSTRAP}..."
cub kafka-ready -b "${BOOTSTRAP}" 1 60

kafka-topics --bootstrap-server "${BOOTSTRAP}" \
  --create \
  --if-not-exists \
  --topic "${TOPIC}" \
  --partitions 6 \
  --replication-factor 1

echo "Topic ${TOPIC} ready."
