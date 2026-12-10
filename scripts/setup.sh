#!/usr/bin/env bash
# One-time setup for claudex-book-agent. Safe to rerun.
#
#   bash scripts/setup.sh [--with-stop-slop]
#
# 1. Links this repo's skills and agents into ~/.claude so Claude Code finds them in any folder.
# 2. Installs the archify diagram skill from its upstream repository at a pinned tag.
# 3. Installs the pinned MathJax runtime for typeset-math.
# 4. Optionally installs the stop-slop prose skill from its upstream repository.
# Then run scripts/doctor.sh to check the system tools (Pandoc, Node, Python packages, EPUBCheck).
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
SKILLS="$CLAUDE_DIR/skills"
AGENTS="$CLAUDE_DIR/agents"
ARCHIFY_REPO="${ARCHIFY_REPO:-https://github.com/tt-a1i/archify}"
ARCHIFY_REF="${ARCHIFY_REF:-v3.1.0}"
STOP_SLOP_REPO="${STOP_SLOP_REPO:-https://github.com/hardikpandya/stop-slop}"
mkdir -p "$SKILLS" "$AGENTS"

link() {   # link SOURCE TARGET: never replace a real folder or file the user owns
  local src="$1" dst="$2"
  if [ -L "$dst" ]; then
    ln -sfn "$src" "$dst"
  elif [ -e "$dst" ]; then
    echo "  skip $dst (exists and is not a link; remove it to use this repo's copy)"
    return
  else
    ln -s "$src" "$dst"
  fi
  echo "  linked $dst"
}

echo "== skills and agents"
for s in claudex-book book-cover typeset-math; do
  link "$REPO/.claude/skills/$s" "$SKILLS/$s"
done
for a in "$REPO"/.claude/agents/*.md; do
  link "$a" "$AGENTS/$(basename "$a")"
done

echo "== archify ($ARCHIFY_REF)"
if [ -e "$SKILLS/archify/bin/archify.mjs" ]; then
  echo "  archify already installed at $SKILLS/archify"
else
  tmp="$(mktemp -d)"
  git clone --quiet --depth 1 --branch "$ARCHIFY_REF" "$ARCHIFY_REPO" "$tmp/archify"
  cp -R "$tmp/archify/archify" "$SKILLS/archify"
  rm -rf "$tmp"
  echo "  installed archify $ARCHIFY_REF to $SKILLS/archify"
fi

echo "== typeset-math runtime"
bash "$REPO/.claude/skills/typeset-math/scripts/install.sh"

if [ "${1:-}" = "--with-stop-slop" ]; then
  echo "== stop-slop"
  if [ -e "$SKILLS/stop-slop/SKILL.md" ]; then
    echo "  stop-slop already installed"
  else
    git clone --quiet --depth 1 "$STOP_SLOP_REPO" "$SKILLS/stop-slop"
    echo "  installed stop-slop to $SKILLS/stop-slop"
  fi
fi

echo
echo "Setup done. Now run: bash scripts/doctor.sh"
