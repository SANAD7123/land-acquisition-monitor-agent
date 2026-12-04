#!/usr/bin/env bash
# One-step setup and start (macOS / Linux)
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
if [ ! -d .venv ]; then
  echo "Creating virtual environment..."
  $PY -m venv .venv
  ./.venv/bin/pip install --quiet --upgrade pip
fi
echo "Checking packages..."
./.venv/bin/pip install --quiet -r requirements.txt
[ -f .env ] || cp .env.example .env
exec ./.venv/bin/python run.py "$@"
