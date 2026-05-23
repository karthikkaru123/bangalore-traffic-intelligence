.PHONY: up down logs build test seed-env seed \
	infra-up infra-down dev-spark dev-test dev-seed dev-dashboard dev-ingest setup-local

# --- Full stack (all services in Docker) ---
up:
	cp -n .env.example .env 2>/dev/null || true
	docker compose --profile full up -d --build

down:
	docker compose --profile full down

logs:
	docker compose logs -f ingestion spark dashboard

build:
	docker compose --profile full build

test:
	PYTHONPATH=. python -m pytest tests/ -v

seed-env:
	cp -n .env.example .env && echo ".env ready"

seed:
	docker compose --profile full exec ingestion python -m services.ingestion.seed_once

# --- Local dev: infra in Docker, apps on your Mac ---
setup-local:
	chmod +x scripts/setup_local.sh
	./scripts/setup_local.sh

infra-up:
	docker compose up -d zookeeper kafka kafka-init kafka-ui postgres
	@echo "Infra ready: Kafka UI http://localhost:8080 | Postgres localhost:5432"

infra-down:
	docker compose stop zookeeper kafka kafka-ui postgres

dev-spark:
	docker compose --profile full up -d spark
	@echo "Spark streaming started (Docker). Logs: docker compose logs -f spark"

dev-test:
	@test -d .venv || (echo "Run: make setup-local" && exit 1)
	. .venv/bin/activate && PYTHONPATH=. python -m pytest tests/ -v

dev-seed:
	@test -d .venv || (echo "Run: make setup-local" && exit 1)
	. .venv/bin/activate && PYTHONPATH=. python -m services.ingestion.seed_once

dev-dashboard:
	@test -d .venv || (echo "Run: make setup-local" && exit 1)
	. .venv/bin/activate && PYTHONPATH=. streamlit run services/dashboard/app.py \
		--server.port=8501 --server.address=127.0.0.1

dev-ingest:
	@test -d .venv || (echo "Run: make setup-local" && exit 1)
	. .venv/bin/activate && PYTHONPATH=. python -m services.ingestion.main
