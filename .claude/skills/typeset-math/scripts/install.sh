#!/usr/bin/env bash
# Install the pinned MathJax runtime for the typeset-math skill.
#
# The runtime (about 69 MB) lives OUTSIDE the skill folder, so repositories and
# copies of the skill folder do not carry it. Every copy of the skill shares one install:
#   ${TYPESET_MATH_HOME:-~/.local/share/typeset-math}/mathjax-<version>/node_modules
#
# Safety:
#   - npm ci installs exactly what package-lock.json lists and checks each tarball
#     against its pinned sha512 integrity. A changed tarball fails the install.
#   - --ignore-scripts: no package lifecycle scripts run.
#   - Registry: the public npm registry. Set TYPESET_MATH_REGISTRY to use a mirror.
#
# Re-run safely; it is a no-op when the pinned version is already installed.
# Use --force to reinstall.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VERSION="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["dependencies"]["mathjax"])' "$SCRIPT_DIR/package.json")"
HOME_DIR="${TYPESET_MATH_HOME:-$HOME/.local/share/typeset-math}"
DEST="$HOME_DIR/mathjax-$VERSION"
REGISTRY="${TYPESET_MATH_REGISTRY:-https://registry.npmjs.org/}"

command -v node >/dev/null || { echo "ERROR: node is not on PATH. Install Node.js 18 or later." >&2; exit 1; }
command -v npm  >/dev/null || { echo "ERROR: npm is not on PATH." >&2; exit 1; }

installed_version() {
  [ -f "$DEST/node_modules/mathjax/package.json" ] || return 1
  python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$DEST/node_modules/mathjax/package.json"
}

if [ "${1:-}" != "--force" ] && [ "$(installed_version 2>/dev/null || true)" = "$VERSION" ]; then
  echo "typeset-math: MathJax $VERSION already installed at $DEST"
  exit 0
fi

mkdir -p "$HOME_DIR"
STAGE="$(mktemp -d "$HOME_DIR/.stage.XXXXXX")"
trap 'rm -rf "$STAGE"' EXIT
cp "$SCRIPT_DIR/package.json" "$SCRIPT_DIR/package-lock.json" "$STAGE/"

echo "typeset-math: installing MathJax $VERSION from $REGISTRY"
(cd "$STAGE" && npm ci --ignore-scripts --no-audit --no-fund --registry "$REGISTRY")

# Swap the staged install into place only after npm ci succeeded.
rm -rf "$DEST.old"
[ -d "$DEST" ] && mv "$DEST" "$DEST.old"
mv "$STAGE" "$DEST"
trap - EXIT
rm -rf "$DEST.old"

got="$(installed_version)"
[ "$got" = "$VERSION" ] || { echo "ERROR: expected MathJax $VERSION, found $got" >&2; exit 1; }

# Smoke test: render one formula.
node "$SCRIPT_DIR/typeset-math.js" doctor
echo "typeset-math: MathJax $VERSION installed at $DEST"
