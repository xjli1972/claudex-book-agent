#!/usr/bin/env python3
"""Read book.json and print one build artifact. The build scripts call this; you rarely need to.

Usage (from the book root):
    python3 -I assets/bookmeta.py meta        # Pandoc YAML metadata block
    python3 -I assets/bookmeta.py titlepage   # HTML title page for the PDF
    python3 -I assets/bookmeta.py get KEY     # one value, for example: slug, title, author
    python3 -I assets/bookmeta.py roots       # repo-key=path pairs for the code map checker
"""
import html
import json
import os
import sys
from pathlib import Path

BOOK = json.loads(Path("book.json").read_text(encoding="utf-8"))


def q(s: str) -> str:
    """A YAML double-quoted scalar."""
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def sources():
    return BOOK.get("sources", [])


def rights() -> str:
    if BOOK.get("rights"):
        return BOOK["rights"]
    parts = []
    for s in sources():
        parts.append(
            f"An independent technical study of the open-source {s['name']} repository at commit "
            f"{s['commit']}. Not affiliated with or endorsed by {s['owner']}. Code excerpts are from "
            f"the {s['name']} repository, Copyright {s['owner']}, used under the {s['license']}."
        )
    return " ".join(parts)


def meta() -> str:
    lines = ["---",
             f"title: {q(BOOK['title'])}",
             f"subtitle: {q(BOOK.get('subtitle', ''))}",
             f"author: {q(BOOK['author'])}",
             f"date: {q(BOOK.get('date', ''))}",
             f"lang: {BOOK.get('language', 'en-US')}",
             f"rights: {q(rights())}",
             f"description: {q(BOOK.get('description', ''))}",
             "---"]
    return "\n".join(lines) + "\n"


def titlepage() -> str:
    e = html.escape
    pin = BOOK.get("dateline_titlepage") or BOOK.get("cover", {}).get("dateline", "")
    return (
        '<div class="title-page">\n'
        f'  <div class="wordmark">{e(BOOK.get("wordmark", ""))}</div>\n'
        f'  <h1 class="book-title unnumbered">{e(BOOK["title"])}</h1>\n'
        f'  <p class="subtitle">{e(BOOK.get("subtitle", ""))}</p>\n'
        f'  <p class="author">by {e(BOOK["author"])}</p>\n'
        f'  <p class="date">{e(pin)}</p>\n'
        f'  <p class="rights">{e(rights())}</p>\n'
        "</div>\n"
    )


def roots() -> str:
    return ",".join(f"{s['key']}={os.path.expanduser(s['path'])}" for s in sources())


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd = argv[0]
    if cmd == "meta":
        print(meta(), end="")
    elif cmd == "titlepage":
        print(titlepage(), end="")
    elif cmd == "roots":
        print(roots())
    elif cmd == "get" and len(argv) == 2:
        print(BOOK[argv[1]])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
