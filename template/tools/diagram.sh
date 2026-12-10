#!/bin/bash
# Finalize one archify source and export its book PNG.
# Usage (from anywhere): bash tools/diagram.sh diagrams/src/chNN-slug.<type>.json
# A rerun after a browser check writes receipts to diagrams/html/review-<slug>-<n>.
set -eu
cd "$(dirname "$0")/.."
ARCHIFY="${ARCHIFY_HOME:-$HOME/.claude/skills/archify}"
src="$1"
base=$(basename "$src" .json)
type="${base##*.}"
stem="${base%.*}"
html="diagrams/html/$stem.html"
mkdir -p .build diagrams/html diagrams/png
args=""
if [ -e "diagrams/html/$stem.browser-check.json" ]; then
  n=2
  while [ -e "diagrams/html/review-$stem-$n" ]; do n=$((n + 1)); done
  args="--out-dir diagrams/html/review-$stem-$n"
fi
node "$ARCHIFY/bin/archify.mjs" finalize "$type" "$src" "$html" --quality showcase --json $args > ".build/finalize-$stem.json" 2>&1 || true
python3 -I tools/finalize_summary.py ".build/finalize-$stem.json"
bash assets/export_diagrams.sh "$html" 2>&1 | tail -1
