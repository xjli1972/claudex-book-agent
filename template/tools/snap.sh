#!/bin/bash
# Unzip the built EPUB and screenshot chapter files for visual review.
# Usage: bash tools/snap.sh ch001.xhtml [ch002.xhtml ...]   (names as listed by: bash tools/snap.sh)
set -eu
cd "$(dirname "$0")/.."
SLUG=$(python3 -I assets/bookmeta.py get slug)
rm -rf .build/epub && mkdir -p .build/epub .build/snaps
unzip -q -o "dist/$SLUG.epub" -d .build/epub
if [ $# -eq 0 ]; then ls .build/epub/EPUB/text; exit 0; fi
node tools/snap_epub.mjs .build/epub .build/snaps "$@"
