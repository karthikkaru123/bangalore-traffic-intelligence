#!/usr/bin/env bash
# One-time local dev setup (venv + deps + .env.local)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "==> Bangalore Traffic Intelligence — local setup"
echo "    Project: $ROOT"

# Prefer Python 3.11+ when available
PYTHON=""
for candidate in python3.12 python3.11 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then
    PYTHON="$candidate"
    break
  fi
done

if [[ -z "$PYTHON" ]]; then
  echo "ERROR: python3 not found. Install Python 3.11+: brew install python@3.11"
  exit 1
fi

VER="$("$PYTHON" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
echo "==> Using $PYTHON ($VER)"

if [[ "$(echo "$VER" | cut -d. -f2)" -lt 10 ]] 2>/dev/null; then
  echo "WARN: Python 3.10+ recommended. 3.9 may work after recent fixes."
fi

echo "==> Creating virtualenv .venv"
"$PYTHON" -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate

echo "==> Installing dependencies"
pip install --upgrade pip
pip install -r requirements-local.txt

if [[ ! -f .env.local ]]; then
  cp .env.local.example .env.local
  echo "==> Created .env.local from .env.local.example"
else
  echo "==> .env.local already exists (unchanged)"
fi

echo ""
echo "Done. Next steps:"
echo "  1. source .venv/bin/activate"
echo "  2. make infra-up          # Kafka + Postgres in Docker (no app rebuild)"
echo "  3. make dev-spark         # Spark in Docker only"
echo "  4. make dev-test          # pytest"
echo "  5. make dev-seed          # one ingestion cycle from your Mac"
echo "  6. make dev-dashboard     # Streamlit on http://localhost:8501"
echo ""
echo "See docs/LOCAL_DEV.md for the full workflow."
