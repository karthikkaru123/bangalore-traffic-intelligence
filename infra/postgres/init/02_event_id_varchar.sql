-- Fix Spark JDBC writes (strings) for existing volumes created with UUID type
ALTER TABLE raw_traffic_events
    ALTER COLUMN event_id TYPE VARCHAR(36) USING event_id::text;
