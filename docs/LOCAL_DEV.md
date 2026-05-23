# Local development guide

Develop on your Mac **without rebuilding Docker images** on every code change.

## Architecture (local dev)

```
Your Mac (venv)                    Docker (infra only)
─────────────                      ───────────────────
pytest, ingestion, dashboard  →    Kafka, Postgres, Kafka UI
                                   Spark (optional, in Docker)
```

## One-time setup

```bash
cd ~/Projects/bangalore-traffic-intelligence
chmod +x scripts/setup_local.sh
./scripts/setup_local.sh
```

Activate the venv every new terminal:

```bash
source .venv/bin/activate
```

## Daily workflow

### 1. Start infrastructure (once per day)

```bash
make infra-up
```

Starts: Zookeeper, Kafka, Kafka UI (http://localhost:8080), Postgres (localhost:5432).

Does **not** start ingestion, Spark, or dashboard containers.

### 2. Start Spark (when testing Kafka → DB)

```bash
make dev-spark
```

Spark runs in Docker; your ingestion/dashboard code runs on the host.

### 3. Run tests (fast, no Docker)

```bash
make dev-test
```

### 4. Publish one batch to Kafka

```bash
make dev-seed
```

Check messages: http://localhost:8080 → topic `traffic.raw.events`.

### 5. Run dashboard from your Mac

```bash
make dev-dashboard
```

Open http://localhost:8501 (stop Docker dashboard if port conflict: `docker compose stop dashboard`).

### 6. Run ingestion scheduler on your Mac (optional)

```bash
make dev-ingest
```

Polls every 5 minutes and publishes to Kafka.

## Stop infra

```bash
make infra-down
```

Data in Postgres/Kafka volumes is kept unless you add `-v`.

## Full Docker stack (demo / CI)

```bash
make up      # everything in containers
make down
```

## Environment files

| File | Use |
|------|-----|
| `.env.local` | Host dev (`localhost` for Kafka/Postgres) |
| `.env` | Full Docker Compose |

Settings load **`.env.local` first**, then `.env`.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Port 8501 in use | `docker compose stop dashboard` then `make dev-dashboard` |
| Port 5432 in use | Stop other Postgres or change port in compose |
| `dev-seed` connection refused | `make infra-up` and wait for Kafka healthy |
| Dashboard empty | `make dev-spark`, then `make dev-seed`, wait 1–2 min |
| Python 3.9 errors | Install 3.11: `brew install python@3.11` and re-run `setup_local.sh` |
