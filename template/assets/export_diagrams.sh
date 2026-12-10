#!/bin/bash
# Export archify diagram HTML to book PNGs: diagrams/png/<stem>.png (max 2000 px wide).
# Usage (from the project root): bash assets/export_diagrams.sh [diagrams/html/chNN-slug.html ...]
# With no arguments, exports every diagrams/html/*.html that is newer than its PNG.
# Puppeteer comes from the book's node_modules (npm install) or from PUPPETEER_MODULE.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ $# -gt 0 ]; then files=("$@"); else
  files=()
  for h in diagrams/html/*.html; do
    [ -e "$h" ] || continue
    png="diagrams/png/$(basename "$h" .html).png"
    if [ ! -e "$png" ] || [ "$h" -nt "$png" ]; then files+=("$h"); fi
  done
fi
[ ${#files[@]} -eq 0 ] && { echo "diagrams: nothing to export"; exit 0; }
mkdir -p .build diagrams/png
raw=$(mktemp -d .build/archify-raw-XXXXXX)
node assets/archify_export.mjs "$raw" "${files[@]}"
python3 -I - "$raw" <<'PY'
import sys, glob, os
from PIL import Image
raw = sys.argv[1]; bad = []
for f in sorted(glob.glob(os.path.join(raw, "*.png"))):
    im = Image.open(f).convert("RGB")
    w, h = im.size
    if w > 2000:
        im = im.resize((2000, round(h * 2000 / w)), Image.LANCZOS)
    out = os.path.join("diagrams/png", os.path.basename(f))
    im.save(out, optimize=True)
    r = im.size[0] / im.size[1]
    print(f"  {out}  {im.size[0]}x{im.size[1]}  ratio {r:.2f}")
    if not (0.55 <= r <= 2.2):
        bad.append(f"{out} ratio {r:.2f} (keep between 0.55 and 2.2)")
if bad:
    print("ASPECT-RATIO FAILURES:\n  " + "\n  ".join(bad)); sys.exit(1)
PY
rm -rf "$raw"
