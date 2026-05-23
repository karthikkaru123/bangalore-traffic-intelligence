"""
Bangalore Traffic Intelligence Platform — Streamlit dashboard.

Run: streamlit run services/dashboard/app.py
"""

import time

import pandas as pd
import streamlit as st

from services.dashboard.queries import analytics
from shared.config.settings import get_settings
from shared.models.routes import ROUTES

st.set_page_config(
    page_title="Bangalore Traffic Intelligence",
    page_icon="🚦",
    layout="wide",
)

settings = get_settings()

ROUTE_LABELS = {
    r.route_id: f"{r.source} ↔ {r.destination}" for r in ROUTES
}


@st.cache_data(ttl=settings.dashboard_refresh_seconds)
def load_data() -> dict[str, pd.DataFrame]:
    return {
        "latest": analytics.latest_route_congestion(),
        "trend": analytics.congestion_trend(hours=24),
        "peak": analytics.peak_hour_analysis(days=7),
        "worst": analytics.worst_route_today(),
        "raw": analytics.raw_latest_per_route(),
    }


def render_header() -> None:
    st.title("Bangalore Traffic Intelligence Platform")
    st.caption(
        "Real-time congestion analytics for major Bangalore corridors. "
        f"Data refreshes every {settings.dashboard_refresh_seconds}s."
    )


def render_kpis(data: dict[str, pd.DataFrame]) -> None:
    latest = data["latest"]
    worst = data["worst"]

    col1, col2, col3, col4 = st.columns(4)

    if latest.empty:
        col1.metric("Routes tracked", "0", help="Waiting for Spark aggregates")
        return

    avg_congestion = latest["avg_congestion"].mean()
    max_route = latest.loc[latest["avg_congestion"].idxmax()]
    col1.metric("Routes tracked", len(latest))
    col2.metric("Avg congestion index", f"{avg_congestion:.2f}")
    col3.metric(
        "Busiest corridor",
        ROUTE_LABELS.get(max_route["route_id"], max_route["route_id"]),
        delta=f"{max_route['avg_congestion']:.2f}",
    )

    if not worst.empty:
        w = worst.iloc[0]
        col4.metric(
            "Worst route today",
            ROUTE_LABELS.get(w["route_id"], w["route_id"]),
            delta=f"{w['avg_congestion']:.2f}",
        )
    else:
        col4.metric("Worst route today", "—")


def render_live_table(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Live route congestion")
    df = data["latest"]
    if df.empty:
        st.info("No metrics yet. Start ingestion and Spark streaming.")
        return

    display = df.copy()
    display["corridor"] = display["route_id"].map(ROUTE_LABELS)
    display = display[
        [
            "corridor",
            "avg_congestion",
            "max_congestion",
            "avg_delay_sec",
            "window_start",
        ]
    ]
    display.columns = [
        "Corridor",
        "Avg congestion",
        "Peak congestion",
        "Avg delay (sec)",
        "Last updated",
    ]
    st.dataframe(display, use_container_width=True, hide_index=True)


def render_trends(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("24-hour congestion trend")
    trend = data["trend"]
    if trend.empty:
        st.warning("Trend data will appear after a few ingestion cycles.")
        return

    trend = trend.copy()
    trend["corridor"] = trend["route_id"].map(ROUTE_LABELS)
    chart_df = trend.pivot_table(
        index="window_start",
        columns="corridor",
        values="avg_congestion",
        aggfunc="mean",
    )
    st.line_chart(chart_df, use_container_width=True)


def render_peak_hour(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Peak-hour analysis (IST, last 7 days)")
    peak = data["peak"]
    if peak.empty:
        st.info("Hourly aggregates building…")
        return

    agg = (
        peak.groupby("hour_ist")["avg_congestion"]
        .mean()
        .reset_index()
        .rename(columns={"hour_ist": "Hour (IST)", "avg_congestion": "Avg congestion"})
    )
    st.bar_chart(agg.set_index("Hour (IST)"), use_container_width=True)


def render_raw_snapshot(data: dict[str, pd.DataFrame]) -> None:
    with st.expander("Latest raw events"):
        raw = data["raw"]
        if raw.empty:
            st.text("No raw events in PostgreSQL yet.")
        else:
            st.dataframe(raw, use_container_width=True, hide_index=True)


def main() -> None:
    render_header()

    try:
        data = load_data()
    except Exception as exc:
        st.error(f"Database connection failed: {exc}")
        st.stop()

    render_kpis(data)
    st.divider()
    render_live_table(data)

    left, right = st.columns(2)
    with left:
        render_trends(data)
    with right:
        render_peak_hour(data)

    render_raw_snapshot(data)

    if st.button("Refresh now"):
        load_data.clear()
        st.rerun()

    time.sleep(0.1)


if __name__ == "__main__":
    main()
