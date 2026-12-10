#!/bin/bash
# Build dist/<slug>.pdf from the same assembled Markdown as the EPUB.
# Pandoc writes one self-contained HTML file (math as inline SVG through the typeset-math filter,
# figures embedded), then headless Chrome prints it with assets/print.css page rules.
# Run after assets/build_epub.sh, which writes .build/book.md and .build/img. Run from anywhere.
# Chrome: set CHROME to a Chrome or Chromium binary; otherwise the build uses Puppeteer's browser.
set -euo pipefail
cd "$(dirname "$0")/.."
TM="${TYPESET_MATH_DIR:-$HOME/.claude/skills/typeset-math/scripts}"
SLUG=$(python3 -I assets/bookmeta.py get slug)
OUT="dist/$SLUG.pdf"
HTML=.build/print.html
if [ -z "${CHROME:-}" ]; then
  CHROME=$(node -e "console.log(require(process.env.PUPPETEER_MODULE || 'puppeteer').executablePath())" 2>/dev/null || true)
fi
[ -s .build/book.md ] || { echo "run assets/build_epub.sh first (.build/book.md missing)"; exit 1; }
[ -n "$CHROME" ] && [ -x "$CHROME" ] || { echo "no Chrome found: run npm install, or set CHROME=/path/to/chrome"; exit 1; }
mkdir -p dist
rm -f "$OUT" "$HTML"
python3 -I assets/bookmeta.py titlepage > .build/title-page.html

pandoc .build/book.md \
  --from markdown+fenced_divs+pipe_tables+tex_math_dollars+implicit_figures \
  --to html5 --standalone --embed-resources \
  --lua-filter assets/breaks.lua \
  --filter "$TM/pandoc-filter.js" \
  --css assets/epub.css --css assets/print.css \
  --include-before-body .build/title-page.html \
  --toc --toc-depth=1 \
  --syntax-highlighting=default \
  --resource-path=.build/img:. \
  -o "$HTML"

"$CHROME" --headless --disable-gpu --no-sandbox \
  --no-pdf-header-footer \
  --generate-pdf-document-outline \
  --virtual-time-budget=30000 \
  --print-to-pdf="$OUT" \
  "file://$PWD/$HTML" 2>/dev/null

# Put the cover in as its own full-bleed first page. Chrome scales an oversized element on a
# named zero-margin page, so the cover is added to the printed PDF instead of the HTML.
python3 -I - "$OUT" cover.png "$(python3 -I assets/bookmeta.py get title)" "$(python3 -I assets/bookmeta.py get author)" <<'PY'
import io, sys
import fitz
from PIL import Image
pdf_path, cover_path, title, author = sys.argv[1:5]
doc = fitz.open(pdf_path)
w, h = doc[0].rect.width, doc[0].rect.height
im = Image.open(cover_path).convert("RGB")
target_h = round(im.width * h / w)
top = max(0, (im.height - target_h) // 2)
im = im.crop((0, top, im.width, top + min(target_h, im.height)))
buf = io.BytesIO()
im.save(buf, format="PNG", optimize=True)
toc = doc.get_toc(simple=False)
page = doc.new_page(pno=0, width=w, height=h)
page.insert_image(page.rect, stream=buf.getvalue(), keep_proportion=False)
def undouble(t):
    # Chrome writes some outline titles twice ("Code mapCode map"); keep one copy.
    n = len(t) // 2
    return t[:n] if len(t) % 2 == 0 and t[:n] == t[n:] else t
doc.set_toc([[lvl, undouble(t), pno + 1, *rest] for lvl, t, pno, *rest in toc])
doc.set_metadata({**doc.metadata, "title": title, "author": author})
doc.save(pdf_path + ".tmp", garbage=3, deflate=True)
doc.close()
PY
mv "$OUT.tmp" "$OUT"
ls -la "$OUT"
