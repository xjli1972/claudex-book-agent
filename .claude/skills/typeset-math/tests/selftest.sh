#!/usr/bin/env bash
# Self-test for typeset-math. Run after install.sh, or after any change to the scripts.
#   bash tests/selftest.sh
# Exits non-zero on the first failed assertion. Writes only to a temporary directory.
set -uo pipefail

SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TM="$SKILL_DIR/scripts/typeset-math.js"
FILTER="$SKILL_DIR/scripts/pandoc-filter.js"
FIX="$SKILL_DIR/tests/fixtures"
OUT="$(mktemp -d /tmp/typeset-math-selftest.XXXXXX)"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
[ -x "$CHROME" ] || CHROME="$(command -v google-chrome || command -v chromium || command -v chromium-browser || true)"
pass=0

ok()   { pass=$((pass + 1)); echo "  ok   $1"; }
fail() { echo "  FAIL $1"; echo "selftest: outputs kept in $OUT"; exit 1; }
expect_eq() { [ "$2" = "$3" ] && ok "$1 ($2)" || fail "$1: expected $3, got $2"; }

echo "typeset-math selftest -> $OUT"

node "$TM" doctor >/dev/null 2>&1 && ok "doctor renders a test formula" || fail "doctor (run scripts/install.sh?)"

# 1. Validation pass on Markdown.
node "$TM" check "$FIX/ml.md" 2>"$OUT/check-good.txt"; expect_eq "check good Markdown exit" "$?" 0
grep -q '0 failed' "$OUT/check-good.txt" && ok "good Markdown has 0 failures" || fail "good Markdown summary"
node "$TM" check "$FIX/bad.md" 2>"$OUT/check-bad.txt"; expect_eq "check bad Markdown exit" "$?" 2
grep -q 'bad.md:3: inline math: Missing close brace' "$OUT/check-bad.txt" && ok "reports file:line for a missing brace" || fail "missing-brace report"
grep -q 'Undefined control sequence \\foo' "$OUT/check-bad.txt" && ok "reports an undefined macro" || fail "undefined-macro report"

# 2. Pandoc filter: HTML and EPUB get SVG; DOCX keeps native equations.
pandoc "$FIX/ml.md" -s --embed-resources --filter "$FILTER" -o "$OUT/ml.html" 2>"$OUT/filter-html.txt" \
  && ok "pandoc --filter builds HTML" || fail "HTML build: $(cat "$OUT/filter-html.txt")"
expect_eq "formulas rendered in HTML" "$(grep -oE 'class="math (inline|display)"( style="[^"]*")?><svg' "$OUT/ml.html" | wc -l | tr -d ' ')" 8
expect_eq "script tags in HTML" "$(grep -c '<script' "$OUT/ml.html")" 0
expect_eq "external URLs in HTML" "$(grep -oE '(src|href)="https?://' "$OUT/ml.html" | wc -l | tr -d ' ')" 0
grep -q '\$x^2\$' "$OUT/ml.html" && ok "code block left as code" || fail "code block was altered"
grep -q 'costs \$5 and \$10' "$OUT/ml.html" && ok "plain dollars left as text" || fail "dollar amounts were typeset"
grep -q 'aria-label="\\mathcal{L}_{\\text{CE}} = -\\sum_{i=1}^{C} y_i \\log \\hat{y}_i"' "$OUT/ml.html" \
  && ok "long inline formula is one complete SVG" || fail "inline formula truncated or unlabeled"

pandoc "$FIX/ml.md" --filter "$FILTER" -o "$OUT/ml.epub" 2>/dev/null && ok "pandoc --filter builds EPUB" || fail "EPUB build"
if command -v epubcheck >/dev/null; then
  epubcheck "$OUT/ml.epub" >"$OUT/epubcheck.txt" 2>&1
  grep -q '0 fatals / 0 errors / 0 warnings' "$OUT/epubcheck.txt" && ok "epubcheck clean" || fail "epubcheck: $(grep -E 'ERROR|FATAL' "$OUT/epubcheck.txt" | head -3)"
else
  echo "  skip epubcheck (not installed)"
fi

pandoc "$FIX/ml.md" --filter "$FILTER" -o "$OUT/ml.docx" 2>/dev/null && ok "pandoc --filter builds DOCX" || fail "DOCX build"
docx_eq="$(unzip -p "$OUT/ml.docx" word/document.xml | grep -o '<m:oMath>' | wc -l | tr -d ' ')"
[ "$docx_eq" -ge 8 ] && ok "DOCX keeps native Word equations ($docx_eq)" || fail "DOCX equations: $docx_eq"

pandoc "$FIX/bad.md" --filter "$FILTER" -o "$OUT/bad.html" 2>"$OUT/filter-bad.txt"
[ $? -ne 0 ] && ok "filter fails the build on bad math" || fail "bad math did not fail the build"
TYPESET_MATH_LENIENT=1 pandoc "$FIX/bad.md" --filter "$FILTER" -o "$OUT/bad-lenient.html" 2>/dev/null \
  && ok "TYPESET_MATH_LENIENT=1 builds anyway" || fail "lenient build"

# 3. HTML mode for hand-written reports.
node "$TM" html "$FIX/report.html" -o "$OUT/report.html" 2>"$OUT/html.txt"; expect_eq "html exit" "$?" 0
grep -q '4 formula(s) rendered (2 inline, 2 display)' "$OUT/html.txt" && ok "html renders 4 formulas" || fail "html count: $(cat "$OUT/html.txt")"
for s in '<title>Math \(not here\)</title>' 'content: "\(css\)"' '<pre>\(pre is never typeset\)</pre>' \
         '<code>$$code is never typeset$$</code>' 'title="\(attr\)"' '"\\(script is never typeset\\)"' 'costs $5 to run'; do
  grep -qF "$s" "$OUT/report.html" && ok "untouched: $s" || fail "altered: $s"
done
grep -qF 'aria-label="a &lt; b"' "$OUT/report.html" && ok "entities decoded before rendering" || fail "entity handling"
cp "$OUT/report.html" "$OUT/report-again.html"
node "$TM" html --in-place "$OUT/report-again.html" 2>/dev/null
cmp -s "$OUT/report.html" "$OUT/report-again.html" && ok "second html pass is a no-op" || fail "html pass is not idempotent"
printf '<p>Broken \\(\\frac{a}{b\\) math</p>\n' >"$OUT/bad-report.html"
cp "$OUT/bad-report.html" "$OUT/bad-report.orig"
node "$TM" html --in-place "$OUT/bad-report.html" 2>/dev/null; expect_eq "html exit on bad math" "$?" 2
cmp -s "$OUT/bad-report.html" "$OUT/bad-report.orig" && ok "bad HTML left unchanged" || fail "bad HTML was modified"

# 4. Chrome PDF (optional).
if [ -x "$CHROME" ]; then
  "$CHROME" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$OUT/ml.pdf" "file://$OUT/ml.html" >/dev/null 2>&1
  [ -s "$OUT/ml.pdf" ] && ok "Chrome prints the HTML to PDF" || fail "Chrome PDF"
else
  echo "  skip Chrome PDF (Chrome not found)"
fi

echo "selftest: $pass checks passed. Outputs in $OUT"
