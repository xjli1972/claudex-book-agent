#!/bin/bash
# Build dist/<slug>.epub from book/*.md.
# Steps: run chart scripts, export archify diagrams, check figure paths and math, Pandoc to EPUB 3
# (the typeset-math filter renders TeX to SVG), then EPUBCheck. Run from anywhere.
set -euo pipefail
cd "$(dirname "$0")/.."
TM="${TYPESET_MATH_DIR:-$HOME/.claude/skills/typeset-math/scripts}"
SLUG=$(python3 -I assets/bookmeta.py get slug)
OUT="dist/$SLUG.epub"
mkdir -p dist .build
[ -e cover.png ] || { echo "cover.png missing: run python3 -I ~/.claude/skills/book-cover/scripts/compose_cover.py book.json"; exit 1; }

echo "== charts"
for f in charts/*.py; do
  [ -e "$f" ] || continue
  png="charts/png/$(basename "$f" .py).png"
  if [ ! -e "$png" ] || [ "$f" -nt "$png" ] || [ assets/chartkit.py -nt "$png" ]; then
    python3 -I "$f" >/dev/null
  fi
done

echo "== diagrams"
bash assets/export_diagrams.sh

echo "== text checks"
if grep -n $'\xe2\x80\x94\|\xe2\x80\x93' book/*.md; then echo "FAIL: em or en dashes found"; exit 1; fi
missing=0
while IFS= read -r p; do
  [ -e "$p" ] || { echo "MISSING FIGURE: $p"; missing=1; }
done < <(grep -oh '](\(diagrams\|charts\)/png/[^)]*)' book/*.md | sed 's/^](//; s/)$//' | sort -u)
[ $missing -eq 0 ] || exit 1
node "$TM/typeset-math.js" check book/

echo "== optimize images (palette PNG copies in .build/img)"
python3 -I - <<'PY'
import glob, os
from PIL import Image
for src in glob.glob("diagrams/png/*.png") + glob.glob("charts/png/*.png"):
    dst = os.path.join(".build/img", src)
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src).convert("RGB")
    if im.size[0] > 1800:
        im = im.resize((1800, round(im.size[1] * 1800 / im.size[0])), Image.LANCZOS)
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(dst, optimize=True)
PY

echo "== assemble"
python3 -I assets/bookmeta.py meta > .build/meta.yaml
files=$(ls book/ch*.md | sort)
{ cat .build/meta.yaml; for f in $files; do echo; cat "$f"; echo; done; } > .build/book.md

echo "== pandoc"
pandoc .build/book.md \
  --from markdown+fenced_divs+pipe_tables+tex_math_dollars+implicit_figures \
  --to epub3 \
  --lua-filter assets/breaks.lua \
  --filter "$TM/pandoc-filter.js" \
  --epub-cover-image=cover.png \
  --css assets/epub.css \
  --toc --toc-depth=2 --split-level=1 \
  --syntax-highlighting=default \
  --resource-path=.build/img:. \
  -o "$OUT"

echo "== epubcheck"
if command -v epubcheck >/dev/null; then
  epubcheck "$OUT" 2>&1 | tail -4
else
  echo "epubcheck not found: install it to validate (brew install epubcheck, or the Java jar)"
fi
ls -la "$OUT"
