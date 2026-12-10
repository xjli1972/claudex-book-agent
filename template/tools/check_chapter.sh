#!/bin/bash
# Run every per-chapter check: dashes, math, figure paths, raw HTML-like text, code map, word count.
# Usage: bash tools/check_chapter.sh book/chNN-*.md [more]
cd "$(dirname "$0")/.."
TM="${TYPESET_MATH_DIR:-$HOME/.claude/skills/typeset-math/scripts}"
mkdir -p .build
status=0
for f in "$@"; do
  echo "== $f"
  if grep -n $'\xe2\x80\x94\|\xe2\x80\x93' "$f"; then echo "FAIL: em or en dash"; status=1; fi
  node "$TM/typeset-math.js" check "$f" > .build/math-check.txt 2>&1 || { cat .build/math-check.txt; status=1; }
  tail -1 .build/math-check.txt
  while read -r p; do
    [ -z "$p" ] || [ -e "$p" ] || { echo "MISSING FIGURE: $p"; status=1; }
  done < <(grep -o '](\(diagrams\|charts\)/png/[^)]*)' "$f" | sed 's/^](//; s/)$//')
  python3 -I - "$f" <<'PY2' || status=1
import re, sys
bad = 0; fence = False
for i, l in enumerate(open(sys.argv[1], encoding="utf-8"), 1):
    if l.startswith("```"): fence = not fence; continue
    if fence: continue
    s = re.sub(r"\$[^$]*\$", "", re.sub(r"`[^`]*`", "", l))
    for m in re.finditer(r"<[A-Za-z/][^>]{0,40}>", s):
        print(f"RAW HTML-LIKE TEXT line {i}: {m.group(0)} (wrap it in backticks; EPUBCheck fails on it)"); bad = 1
sys.exit(bad)
PY2
  python3 -I tools/check_codemap.py "$f" || status=1
  python3 -I tools/wordcount.py "$f"
done
exit $status
