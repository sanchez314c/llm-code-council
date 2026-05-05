#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

if [ ! -d .venv ]; then
  echo "[llm-code-council] Creating virtual environment..."
  python3 -m venv .venv
  .venv/bin/pip install --quiet -r requirements.txt
  echo "[llm-code-council] Dependencies installed."
fi

exec .venv/bin/python -m council.orchestrator "$@"
