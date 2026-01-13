#!/bin/bash
set -e

echo "Ensuring data directory exists..."
mkdir -p /app/data

echo "Running database migrations..."
alembic upgrade head

echo "Starting application..."
exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --workers ${WORKERS:-4}
