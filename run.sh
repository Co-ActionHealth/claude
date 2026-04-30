#!/usr/bin/env bash
# Run the daily bulletin generator.
# Usage: ./run.sh [output-file.html]
set -euo pipefail

OUTPUT="${1:-bulletin.html}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

cd "$SCRIPT_DIR"

# Install deps if needed
if ! python3 -c "import requests" 2>/dev/null; then
  pip3 install -q requests
fi

python3 bulletin.py "$OUTPUT"

# Try to open the result in a browser (works on mac/linux)
if command -v open &>/dev/null; then
  open "$OUTPUT"
elif command -v xdg-open &>/dev/null; then
  xdg-open "$OUTPUT"
fi

echo "Bulletin saved to $SCRIPT_DIR/$OUTPUT"
