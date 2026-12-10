#!/bin/bash
# Build dist/<slug>.docx from the same assembled Markdown as the EPUB.
# Math becomes native Word equations (Pandoc converts TeX to OMML); callouts become shaded
# Word styles from assets/reference.docx; each chapter starts on a new page.
# Run after assets/build_epub.sh, which writes .build/book.md and .build/img. Run from anywhere.
set -euo pipefail
cd "$(dirname "$0")/.."
SLUG=$(python3 -I assets/bookmeta.py get slug)
OUT="dist/$SLUG.docx"
[ -s .build/book.md ] || { echo "run assets/build_epub.sh first (.build/book.md missing)"; exit 1; }
[ -e assets/reference.docx ] || python3 -I assets/make_reference_docx.py
mkdir -p dist
rm -f "$OUT"

# Metadata block, then the cover image and a page break, then the chapters.
{
  awk 'NR==1 && /^---$/ {f=1; print; next} f && /^---$/ {print; exit} f {print}' .build/book.md
  printf '\n![](cover.png){width=100%%}\n\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n\n'
  awk 'NR==1 && /^---$/ {f=1; next} f && /^---$/ {f=0; next} !f {print}' .build/book.md
} > .build/book-docx.md

pandoc .build/book-docx.md \
  --from markdown+fenced_divs+pipe_tables+tex_math_dollars+implicit_figures+raw_attribute \
  --to docx \
  --lua-filter assets/docx_filter.lua \
  --reference-doc assets/reference.docx \
  --toc --toc-depth=2 \
  --syntax-highlighting=default \
  --resource-path=.build/img:. \
  -o "$OUT"
python3 -I assets/repair_docx_package.py "$OUT"
ls -la "$OUT"
