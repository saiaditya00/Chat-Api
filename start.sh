#!/usr/bin/env bash
# Small start script for container or VM deployment
set -e

# load .env if present
if [ -f ".env" ]; then
  export $(cat .env | sed 's/#.*//g' | xargs)
fi

# Run uvicorn with recommended production options
exec uvicorn main:app \
  --host 0.0.0.0 \
  --port ${PORT:-8000} \
  --workers ${WORKERS:-2} \
  --proxy-headers
