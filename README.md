# Bangalore Traffic Intelligence Platform

Real-time traffic analytics MVP for five major Bangalore corridors. Ingests traffic every 5 minutes, streams through Kafka, processes with PySpark Structured Streaming, stores analytics in PostgreSQL, and visualizes insights in Streamlit.

## Architecture

```
Ingestion (Python) → Kafka → Spark Streaming → PostgreSQL → Streamlit
```

**Corridors tracked:**
- Whitefield ↔ Electronic City
- Marathahalli ↔ Silk Board
- Hebbal ↔ Manyata
- KR Puram ↔ ITPL
- HSR Layout ↔ Bellandur

**Congestion index:** `travel_time / free_flow_time`

## Quick start (Docker)

```bash
cd ~/Projects/bangalore-traffic-intelligence
make seed-env    # creates .env from .env.example
make up          # starts Kafka, Postgres, ingestion, Spark, dashboard
```

| UI | URL | Purpose |
|----|-----|---------|
| Traffic dashboard | [http://localhost:8501](http://localhost:8501) | Streamlit analytics |
| Kafka UI | [http://localhost:8080](http://localhost:8080) | Browse topics, messages, consumer groups |
| PostgreSQL | `localhost:5432` | Use DBeaver / `psql` |

Ingestion runs immediately, then every 5 minutes (mock data by default).

### Kafka UI (browse messages)

1. Open [http://localhost:8080](http://localhost:8080)
2. Go to **Topics** → `traffic.raw.events`
3. Open **Messages** → **Load messages** (or enable live tail)
4. Run `make seed` in another terminal to see new JSON events appear
5. **Consumer groups** shows Spark’s readers and lag

## Local development (recommended)

Fast iteration: **Kafka/Postgres in Docker**, **Python on your Mac**.

```bash
make setup-local    # once: venv + deps + .env.local
source .venv/bin/activate
make infra-up       # Kafka + Postgres only (no image rebuild for app code)
make dev-test       # pytest in seconds
make dev-spark      # Spark in Docker when testing pipeline
make dev-seed       # one ingest cycle from your Mac
make dev-dashboard  # Streamlit on http://localhost:8501
```

Full guide: [docs/LOCAL_DEV.md](docs/LOCAL_DEV.md)



## Traffic data providers

| Provider | Env | Notes |
|----------|-----|-------|
| `mock` (default) | `TRAFFIC_PROVIDER=mock` | No API key; realistic simulated congestion |
| `google` | `TRAFFIC_PROVIDER=google` + `GOOGLE_MAPS_API_KEY` | Google Routes API with traffic-aware routing |

## Project structure

```
shared/                 # Config, models, Kafka, DB helpers
services/ingestion/     # 5-min scheduler + API fetch + Kafka publish
services/spark_streaming/  # Kafka → Postgres aggregations
services/dashboard/     # Streamlit UI
infra/                  # Postgres schema, Kafka topic script
```

## Useful commands

```bash
make logs          # tail ingestion, spark, dashboard
make down          # stop stack
docker compose ps
```

Manual one-shot ingest (with stack running):

```bash
# Recommended (uses Python inside the ingestion container)
make seed
```

Host script (requires Python 3.10+ and `pip install -r services/ingestion/requirements.txt`):

```bash
PYTHONPATH=. KAFKA_BOOTSTRAP_SERVERS=localhost:9092 python3 scripts/seed_one_cycle.py
```

## PostgreSQL tables

- `raw_traffic_events` — event-level history
- `route_metrics_5min` — 5-minute windows per route
- `route_metrics_hourly` — hourly aggregates for peak-hour charts

## Production notes (post-MVP)

- Switch `TRAFFIC_PROVIDER=google` with billing alerts
- Add FastAPI read layer on top of Postgres
- Externalize Spark to a cluster; tune checkpoint storage (S3/HDFS)
- Add Prometheus metrics and alerting on congestion thresholds

## License

MIT (MVP / educational use)


## Cursor model recommendations

Suggested models for working on this project:

| Slot | Model | Mode |
|------|--------|------|
| Daily default | Auto or Composer 2.5 | Ask + Agent |
| Cheap questions | GPT-5 Mini or Gemini Flash | Ask |
| Serious coding | GPT-5.3 Codex or Sonnet | Agent |
| Hard problems only | Opus or GPT-5.5 | Agent (rare) |

**Tips:** Use Ask mode for learning and explanations; use Agent mode when you want code changes. Keep Max Mode off unless you need the full repo in context.

