"""
PySpark Structured Streaming: Kafka -> PostgreSQL.

Single micro-batch pipeline writes raw events plus 5-minute and hourly aggregates.
"""

from __future__ import annotations

import logging
import os
from typing import Dict

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

EVENT_SCHEMA = StructType(
    [
        StructField("event_id", StringType(), True),
        StructField("route_id", StringType(), False),
        StructField("source", StringType(), True),
        StructField("destination", StringType(), True),
        StructField("timestamp", StringType(), False),
        StructField("travel_duration_sec", IntegerType(), False),
        StructField("free_flow_duration_sec", IntegerType(), False),
        StructField("distance_m", IntegerType(), True),
        StructField("traffic_delay_sec", IntegerType(), True),
        StructField("congestion_index", DoubleType(), False),
        StructField("provider", StringType(), True),
        StructField("ingested_at", StringType(), True),
    ]
)


def build_spark(app_name: str = "btip-traffic-streaming") -> SparkSession:
    return (
        SparkSession.builder.appName(app_name)
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )


def read_kafka_stream(spark: SparkSession) -> DataFrame:
    bootstrap = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
    topic = os.environ.get("KAFKA_TOPIC_RAW", "traffic.raw.events")

    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", bootstrap)
        .option("subscribe", topic)
        .option("startingOffsets", "earliest")
        .option("failOnDataLoss", "false")
        .load()
    )

    return (
        raw.select(F.col("value").cast("string"))
        .select(F.from_json(F.col("value"), EVENT_SCHEMA).alias("event"))
        .select("event.*")
        .withColumn("event_time", F.to_timestamp("timestamp"))
        .withColumn("ingested_time", F.to_timestamp("ingested_at"))
        .filter(F.col("route_id").isNotNull())
    )


def _jdbc_props() -> Dict[str, str]:
    return {
        "user": os.environ["POSTGRES_USER"],
        "password": os.environ["POSTGRES_PASSWORD"],
        "driver": "org.postgresql.Driver",
    }


def _write_jdbc(df: DataFrame, table: str) -> None:
    df.write.jdbc(
        url=os.environ["POSTGRES_JDBC_URL"],
        table=table,
        mode="append",
        properties=_jdbc_props(),
    )


def process_batch(batch_df: DataFrame, epoch_id: int) -> None:
    if batch_df.rdd.isEmpty():
        return

    logger.info("Processing epoch=%s rows=%s", epoch_id, batch_df.count())

    raw_out = batch_df.select(
        F.col("event_id"),
        F.col("route_id"),
        F.col("source"),
        F.col("destination"),
        F.col("event_time"),
        F.col("travel_duration_sec").alias("travel_sec"),
        F.col("free_flow_duration_sec").alias("free_flow_sec"),
        F.col("distance_m"),
        F.col("traffic_delay_sec").alias("delay_sec"),
        F.col("congestion_index"),
        F.col("provider"),
        F.col("ingested_time").alias("ingested_at"),
    )
    _write_jdbc(raw_out, "raw_traffic_events")

    five_min = (
        batch_df.groupBy(
            F.col("route_id"),
            F.window("event_time", "5 minutes"),
        )
        .agg(
            F.avg("congestion_index").alias("avg_congestion"),
            F.max("congestion_index").alias("max_congestion"),
            F.avg("traffic_delay_sec").cast("int").alias("avg_delay_sec"),
            F.count("*").alias("sample_count"),
        )
        .select(
            F.col("route_id"),
            F.col("window.start").alias("window_start"),
            F.round("avg_congestion", 3).alias("avg_congestion"),
            F.round("max_congestion", 3).alias("max_congestion"),
            "avg_delay_sec",
            "sample_count",
        )
    )
    _write_jdbc(five_min, "route_metrics_5min")

    hourly = (
        batch_df.groupBy(
            F.col("route_id"),
            F.window("event_time", "1 hour"),
        )
        .agg(
            F.avg("congestion_index").alias("avg_congestion"),
            F.max("congestion_index").alias("peak_congestion"),
            F.avg("traffic_delay_sec").cast("int").alias("avg_delay_sec"),
            F.count("*").alias("sample_count"),
        )
        .select(
            F.col("route_id"),
            F.col("window.start").alias("hour_start"),
            F.round("avg_congestion", 3).alias("avg_congestion"),
            F.round("peak_congestion", 3).alias("peak_congestion"),
            "avg_delay_sec",
            "sample_count",
        )
    )
    _write_jdbc(hourly, "route_metrics_hourly")


def main() -> None:
    spark = build_spark()
    parsed = read_kafka_stream(spark)

    checkpoint = os.path.join(
        os.environ.get("SPARK_CHECKPOINT_DIR", "/checkpoints/traffic"),
        "unified",
    )

    query = (
        parsed.writeStream.foreachBatch(process_batch)
        .option("checkpointLocation", checkpoint)
        .trigger(processingTime=os.environ.get("SPARK_TRIGGER_INTERVAL", "1 minute"))
        .start()
    )

    logger.info("Traffic streaming job started (checkpoint=%s)", checkpoint)
    query.awaitTermination()


if __name__ == "__main__":
    main()
