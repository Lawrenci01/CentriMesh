#!/usr/bin/env sh
set -eu

PORT="${PORT:-8000}"

alembic upgrade head

if [ "${SEED_DEMO_DATA:-false}" = "true" ]; then
  python scripts/seed_demo_data.py
fi

exec uvicorn app.main:app --host 0.0.0.0 --port "$PORT"
