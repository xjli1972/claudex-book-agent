#!/usr/bin/env python3
"""Check every Code map row in the book against the source repositories.

A Code map is the table under a chapter's "## Code map" heading. Each data row has three cells:
    | What it is | `repo-key:relative/path` | `Identifier` |
The path must exist under the repository root for its key, and the identifier text must appear in
that file (or, for a directory, in some file below it). Usage:
    python3 -I tools/check_codemap.py book/ch04-engine.md [more files or directories]
Repository roots come from the "sources" list in book.json (key and path).
Override them with BOOK_REPO_ROOTS="key=/path,key=/path".
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOTS: dict[str, str] = {}
if Path("book.json").exists():
    for src in json.loads(Path("book.json").read_text(encoding="utf-8")).get("sources", []):
        ROOTS[src["key"]] = src["path"]
for pair in filter(None, os.environ.get("BOOK_REPO_ROOTS", "").split(",")):
    k, _, v = pair.partition("=")
    ROOTS[k.strip()] = v.strip()

ROW = re.compile(r"^\|(?P<what>[^|]+)\|\s*`(?P<key>[a-z0-9_-]+):(?P<path>[^`]+)`\s*\|\s*`(?P<ident>[^`]+)`\s*\|\s*$")
SKIP_DIRS = {"node_modules", "bin", "obj", ".git", ".worktrees", "target"}


def contains(path: Path, ident: str) -> bool:
    if path.is_file():
        try:
            return ident in path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return False
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if contains(Path(dirpath) / name, ident):
                return True
    return False


def check_file(md: Path) -> tuple[int, list[str]]:
    rows, in_map = 0, False
    errors: list[str] = []
    for n, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            in_map = line.strip() == "## Code map"
            continue
        if not in_map or not line.startswith("|") or set(line) <= set("|-: "):
            continue
        m = ROW.match(line)
        if not m:
            if "`" in line:
                errors.append(f"{md.name}:{n}: row does not match `key:path` | `Identifier`")
            continue
        rows += 1
        key, rel, ident = m["key"], m["path"].strip(), m["ident"].strip()
        if key not in ROOTS:
            errors.append(f"{md.name}:{n}: unknown repo key {key}")
            continue
        target = Path(os.path.expanduser(ROOTS[key])) / rel
        if not target.exists():
            errors.append(f"{md.name}:{n}: missing path {key}:{rel}")
        elif not contains(target, ident):
            errors.append(f"{md.name}:{n}: identifier {ident!r} not found in {key}:{rel}")
    return rows, errors


def main(argv: list[str]) -> int:
    files: list[Path] = []
    for a in argv or ["book"]:
        p = Path(a)
        files += sorted(p.glob("ch*.md")) if p.is_dir() else [p]
    total = 0
    bad: list[str] = []
    for f in files:
        n, errs = check_file(f)
        total += n
        bad += errs
    for e in bad:
        print("FAIL", e)
    print(f"codemap: {total} rows checked in {len(files)} files, {len(bad)} failures")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
