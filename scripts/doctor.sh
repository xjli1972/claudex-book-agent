#!/usr/bin/env bash
# Check every tool the book pipeline needs and say how to get what is missing.
#   bash scripts/doctor.sh [book-folder]
# With a book folder, also checks that its npm install (Puppeteer) is done.
set -uo pipefail
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
fail=0
ok()   { echo "  ok    $1"; }
miss() { echo "  MISS  $1"; echo "        fix: $2"; fail=1; }

echo "== commands"
command -v pandoc >/dev/null && ok "pandoc $(pandoc --version | head -1 | awk '{print $2}') (3.8 or later)" \
  || miss pandoc "install Pandoc 3.8+ from https://pandoc.org/installing.html"
command -v node >/dev/null && ok "node $(node --version) (18 or later)" \
  || miss node "install Node.js 18+ from https://nodejs.org"
command -v git >/dev/null && ok "git" || miss git "install Git"
command -v epubcheck >/dev/null && ok "epubcheck" \
  || miss epubcheck "brew install epubcheck, or download the jar from https://github.com/w3c/epubcheck"

echo "== python packages"
for m in PIL numpy fitz matplotlib; do
  if python3 -I -c "import $m" 2>/dev/null; then ok "python: $m"; else
    case $m in PIL) p=pillow;; fitz) p=pymupdf;; *) p=$m;; esac
    miss "python: $m" "install $p for the python3 on PATH (the scripts run python3 -I, which ignores user site-packages): a virtualenv on PATH, or your system package manager"
  fi
done

echo "== skills"
for s in claudex-book book-cover typeset-math archify; do
  [ -e "$CLAUDE_DIR/skills/$s" ] && ok "skill $s" || miss "skill $s" "bash scripts/setup.sh"
done
node "$CLAUDE_DIR/skills/typeset-math/scripts/typeset-math.js" doctor >/dev/null 2>&1 \
  && ok "typeset-math renders a formula" || miss "typeset-math runtime" "bash .claude/skills/typeset-math/scripts/install.sh"

if [ $# -gt 0 ]; then
  echo "== book folder $1"
  if (cd "$1" && node -e "require('puppeteer')" 2>/dev/null); then ok "puppeteer in $1"; else
    miss "puppeteer in $1" "cd $1 && npm install"
  fi
  [ -e "$1/book.json" ] && ok "book.json" || miss "book.json" "create the project with scripts/new_book.py"
fi

echo
[ $fail -eq 0 ] && echo "All checks passed." || echo "Some checks failed; fix them and rerun."
exit $fail
