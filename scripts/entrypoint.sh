#!/bin/sh
# Container start-up: bring the database schema up to date, then start Gunicorn.
set -e

echo "Running database migrations..."
flask db upgrade

echo "Starting Gunicorn on port ${PORT:-8000}..."
exec gunicorn wsgi:app \
    --bind "0.0.0.0:${PORT:-8000}" \
    --workers "${GUNICORN_WORKERS:-2}" \
    --timeout 30 \
    --error-logfile -
