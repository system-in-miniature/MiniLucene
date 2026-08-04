#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
UV_CACHE_DIR="${UV_CACHE_DIR:-/tmp/uv-cache}" uv run python -m bench.run "$@"
