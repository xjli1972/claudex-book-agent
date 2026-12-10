#!/usr/bin/env python3
"""Create a new book project from template/, pinned to one commit of a source repository.

Usage:
    python3 -I scripts/new_book.py --repo https://github.com/org/project --out ~/books/the-project-book \\
        --title "The Project Book" --subtitle "Inside the Engine of ..." [--author "Claudex Agent"]

--repo takes a Git URL or a local checkout. A URL is cloned to --src (default ~/src/<name>).
The script records the HEAD commit, its date, and the license it detects, copies the template,
fills every {{PLACEHOLDER}}, and writes book.json. It never pushes anything anywhere.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "template"
TEXT_SUFFIXES = {".md", ".json", ".html"}   # files that may hold {{PLACEHOLDERS}}

LICENSES = [  # (pattern in the first 40 lines of LICENSE, name used in the book)
    (r"Apache License\s*\n?\s*Version 2\.0", "Apache License 2.0"),
    (r"\bMIT License\b|Permission is hereby granted, free of charge", "MIT License"),
    (r"BSD 3-Clause|Redistribution and use in source and binary forms", "BSD License"),
    (r"Mozilla Public License,? (v\. |Version )?2\.0", "Mozilla Public License 2.0"),
    (r"GNU AFFERO GENERAL PUBLIC LICENSE", "GNU AGPL"),
    (r"GNU LESSER GENERAL PUBLIC LICENSE", "GNU LGPL"),
    (r"GNU GENERAL PUBLIC LICENSE", "GNU GPL"),
]


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def detect_license(repo: Path) -> str:
    for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "LICENSE-APACHE", "LICENSE-MIT"):
        f = repo / name
        if f.exists():
            head = "\n".join(f.read_text(encoding="utf-8", errors="replace").splitlines()[:40])
            for pat, lic in LICENSES:
                if re.search(pat, head, re.I):
                    return lic
            return f"the license in {name} (check it by hand)"
    return "UNKNOWN LICENSE (check before you publish anything)"


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True, help="Git URL or local checkout of the source repository")
    ap.add_argument("--out", required=True, help="new book project folder (must not exist or be empty)")
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--author", default="Claudex Agent")
    ap.add_argument("--name", help="project name as the book writes it (default: repo folder name)")
    ap.add_argument("--owner", help="copyright holder of the source code (default: GitHub org)")
    ap.add_argument("--key", help="short repo key for code map rows (default: slug of --name)")
    ap.add_argument("--wordmark", default="", help="red top line on the cover, ALL CAPS")
    ap.add_argument("--src", help="where to clone a URL (default: ~/src/<name>)")
    a = ap.parse_args(argv)

    url = a.repo
    if re.match(r"^(https?://|git@)", url):
        name = a.name or re.sub(r"\.git$", "", url.rstrip("/").split("/")[-1])
        src = Path(a.src or Path.home() / "src" / slugify(name)).expanduser()
        if not src.exists():
            src.parent.mkdir(parents=True, exist_ok=True)
            print("cloning", url, "->", src)
            subprocess.run(["git", "clone", "--filter=blob:none", url, str(src)], check=True)
        web = re.sub(r"\.git$", "", url.replace("git@github.com:", "https://github.com/"))
    else:
        src = Path(url).expanduser().resolve()
        name = a.name or src.name
        try:
            web = git(src, "remote", "get-url", "origin")
            web = re.sub(r"\.git$", "", web.replace("git@github.com:", "https://github.com/"))
        except subprocess.CalledProcessError:
            web = str(src)
    if not (src / ".git").exists():
        sys.exit(f"{src} is not a Git checkout")

    commit = git(src, "rev-parse", "--short=10", "HEAD")
    commit_date = git(src, "log", "-1", "--format=%cs", "HEAD")
    owner = a.owner or (web.rstrip("/").split("/")[-2] if "github.com" in web else "its authors")
    key = a.key or slugify(name)
    lic = detect_license(src)

    out = Path(a.out).expanduser().resolve()
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} exists and is not empty")
    shutil.copytree(TEMPLATE, out, dirs_exist_ok=True)
    (out / "gitignore").rename(out / ".gitignore")

    slug = slugify(a.title)
    values = {
        "TITLE": a.title, "SUBTITLE": a.subtitle, "AUTHOR": a.author, "SLUG": slug,
        "SOURCE_NAME": name, "SOURCE_KEY": key, "SOURCE_URL": web, "SOURCE_PATH": str(src),
        "COMMIT": commit, "COMMIT_DATE": commit_date, "LICENSE": lic, "OWNER": owner,
        "BOOK_PATH": str(out),
    }
    for f in out.rglob("*"):
        if f.is_file() and f.suffix in TEXT_SUFFIXES and f.name != "EXAMPLE-CHAPTER.md":
            text = f.read_text(encoding="utf-8")
            new = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: values.get(m.group(1), m.group(0)), text)
            if new != text:
                f.write_text(new, encoding="utf-8")

    book = {
        "slug": slug,
        "title": a.title,
        "subtitle": a.subtitle,
        "author": a.author,
        "wordmark": a.wordmark or f"{name.upper()} INTERNALS",
        "date": commit_date,
        "language": "en-US",
        "description": f"How the open-source {name} repository works inside, as of commit {commit}.",
        "sources": [{"key": key, "name": name, "url": web, "path": str(src), "commit": commit,
                     "commit_date": commit_date, "license": lic, "owner": owner}],
        "cover": {
            "output": "cover.png",
            "preview": "cover-preview.png",
            "dateline": f"AS OF COMMIT {commit}",
            "accent": [204, 98, 40],
            "art": {"path": "assets/cover-art/FILL.jpg", "crop": [0.05, 0.05, 0.95, 0.95]},
        },
    }
    (out / "book.json").write_text(json.dumps(book, indent=2) + "\n", encoding="utf-8")
    (out / "assets" / "cover-art").mkdir(exist_ok=True)
    for sh in list(out.glob("assets/*.sh")) + list(out.glob("tools/*.sh")):
        sh.chmod(0o755)

    print(f"book project: {out}")
    print(f"source: {name} at {commit} ({commit_date}), license: {lic}, owner: {owner}")
    if "UNKNOWN" in lic or "check" in lic:
        print("WARNING: confirm the source license before quoting code or publishing the book.")
    print("next: cd into the project, run npm install, then follow the claudex-book skill phases.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
