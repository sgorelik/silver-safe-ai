#!/usr/bin/env bash
# Start the Prism mock server from the OpenAPI spec.
#
# Usage:
#   ./scripts/mock-server.sh          # static responses (default)
#   ./scripts/mock-server.sh --dynamic  # randomised example data
#
# Prerequisites:
#   npm install   (installs @stoplight/prism-cli as a dev dependency)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
SPEC="$ROOT_DIR/api/openapi.yaml"
PORT="${PORT:-3000}"

if [ ! -f "$SPEC" ]; then
  echo "Error: OpenAPI spec not found at $SPEC" >&2
  exit 1
fi

PRISM="$ROOT_DIR/node_modules/.bin/prism"
if [ ! -x "$PRISM" ]; then
  echo "Error: Prism not found. Run 'npm install' first." >&2
  exit 1
fi

EXTRA_ARGS=""
if [[ "${1:-}" == "--dynamic" ]]; then
  EXTRA_ARGS="--dynamic"
fi

echo "Starting mock server on port $PORT ..."
echo "Spec: $SPEC"
echo ""

exec "$PRISM" mock "$SPEC" --port "$PORT" --host 0.0.0.0 $EXTRA_ARGS
