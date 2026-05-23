-- Bangalore Traffic Intelligence Platform — analytics schema

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS raw_traffic_events (
    event_id          VARCHAR(36) PRIMARY KEY,
    route_id          VARCHAR(64) NOT NULL,
    source            VARCHAR(128),
    destination       VARCHAR(128),
    event_time        TIMESTAMPTZ NOT NULL,
    travel_sec        INTEGER NOT NULL,
    free_flow_sec     INTEGER NOT NULL,
    distance_m        INTEGER,
    delay_sec         INTEGER,
    congestion_index  NUMERIC(6, 3) NOT NULL,
    provider          VARCHAR(32),
    ingested_at       TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS route_metrics_5min (
    route_id          VARCHAR(64) NOT NULL,
    window_start      TIMESTAMPTZ NOT NULL,
    avg_congestion    NUMERIC(6, 3),
    max_congestion    NUMERIC(6, 3),
    avg_delay_sec     INTEGER,
    sample_count      INTEGER,
    PRIMARY KEY (route_id, window_start)
);

CREATE TABLE IF NOT EXISTS route_metrics_hourly (
    route_id          VARCHAR(64) NOT NULL,
    hour_start        TIMESTAMPTZ NOT NULL,
    avg_congestion    NUMERIC(6, 3),
    peak_congestion   NUMERIC(6, 3),
    avg_delay_sec     INTEGER,
    sample_count      INTEGER,
    PRIMARY KEY (route_id, hour_start)
);

CREATE INDEX IF NOT EXISTS idx_raw_events_route_time
    ON raw_traffic_events (route_id, event_time DESC);

CREATE INDEX IF NOT EXISTS idx_metrics_5min_window
    ON route_metrics_5min (window_start DESC);

CREATE INDEX IF NOT EXISTS idx_metrics_hourly_hour
    ON route_metrics_hourly (hour_start DESC);
