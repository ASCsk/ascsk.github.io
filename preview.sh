#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

"$ROOT/build.sh"

# shellcheck source=/dev/null
source .venv/bin/activate

echo "Open http://localhost:8080 (Ctrl+C to stop)"
python -m http.server 8080