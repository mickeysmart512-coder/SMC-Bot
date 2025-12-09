#!/bin/bash
# Start script: run either the API or the bot depending on argument or $SERVICE_TYPE

SERVICE_ARG="$1"
SERVICE_TYPE_ENV="${SERVICE_TYPE:-}" 

SERVICE=${SERVICE_ARG:-$SERVICE_TYPE_ENV}
PORT=${PORT:-8000}

if [ "$SERVICE" = "api" ]; then
  exec gunicorn api.index:app -b 0.0.0.0:$PORT --workers 1
else
  exec python main.py
fi
