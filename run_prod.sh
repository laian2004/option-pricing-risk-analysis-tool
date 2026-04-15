#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"
source venv/bin/activate
exec streamlit run app.py --server.address="${STREAMLIT_SERVER_ADDRESS:-0.0.0.0}" --server.port="${STREAMLIT_SERVER_PORT:-8501}" --server.headless=true
