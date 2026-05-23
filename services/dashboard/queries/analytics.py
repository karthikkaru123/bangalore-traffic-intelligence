"""SQL helpers for dashboard queries."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pandas as pd
import psycopg2.extras

from shared.db.postgres import get_connection


def _query(sql: str, params: tuple | None = None) -> pd.DataFrame:
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
        return pd.DataFrame(rows) if rows else pd.DataFrame()
    finally:
        conn.close()


def latest_route_congestion() -> pd.DataFrame:
    return _query(
        """
        SELECT DISTINCT ON (route_id)
            route_id,
            window_start,
            avg_congestion,
            max_congestion,
            avg_delay_sec,
            sample_count
        FROM route_metrics_5min
        ORDER BY route_id, window_start DESC
        """
    )


def congestion_trend(hours: int = 24) -> pd.DataFrame:
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    return _query(
        """
        SELECT route_id, window_start, avg_congestion, avg_delay_sec
        FROM route_metrics_5min
        WHERE window_start >= %s
        ORDER BY window_start ASC
        """,
        (since,),
    )


def peak_hour_analysis(days: int = 7) -> pd.DataFrame:
    since = datetime.now(timezone.utc) - timedelta(days=days)
    return _query(
        """
        SELECT
            EXTRACT(HOUR FROM hour_start AT TIME ZONE 'Asia/Kolkata')::int AS hour_ist,
            route_id,
            AVG(avg_congestion) AS avg_congestion
        FROM route_metrics_hourly
        WHERE hour_start >= %s
        GROUP BY hour_ist, route_id
        ORDER BY hour_ist
        """,
        (since,),
    )


def worst_route_today() -> pd.DataFrame:
    return _query(
        """
        SELECT route_id, AVG(avg_congestion) AS avg_congestion
        FROM route_metrics_5min
        WHERE window_start >= date_trunc('day', NOW() AT TIME ZONE 'Asia/Kolkata')
        GROUP BY route_id
        ORDER BY avg_congestion DESC
        LIMIT 1
        """
    )


def raw_latest_per_route() -> pd.DataFrame:
    return _query(
        """
        SELECT DISTINCT ON (route_id)
            route_id, source, destination, event_time,
            travel_sec, free_flow_sec, delay_sec, congestion_index
        FROM raw_traffic_events
        ORDER BY route_id, event_time DESC
        """
    )
