# CLAUDE.md: {{TITLE}}

This repository is a book, not a code project. Read `assets/WRITING-BRIEF.md` before editing any
chapter; it is the full style, accuracy, and rendering contract. This file is the short version.

## Ground rules

1. Every behavior claim comes from the {{SOURCE_NAME}} repository at the pinned commit
   `{{COMMIT}}` ({{COMMIT_DATE}}). Read the source before writing.
2. Keep three kinds of numbers apart: read from code (state as fact, with source), stated by a
   document or doc comment about itself (attribute it), and computed by the book (say so). "Read in
   code, not run" is the default evidence class.
3. The book is an independent study of open-source code. Never mention other books. Name roles,
   not contributors. Do not describe private services beyond what the code shows.
4. Code excerpts are short, faithful, and attributed by path ({{LICENSE}}, Copyright {{OWNER}}).

## House style

Conclusion first; one idea per sentence; active voice with a named actor; plain words. No em dashes
or en dashes anywhere in `book/`. Expand each acronym at first use in a chapter.

## Chapter template

`# N. Title`, a `::: bigidea` box, `## The picture` with one archify diagram and a walkthrough, the
teaching sections, a `::: status` box where labels apply, `## What breaks` (symptom, cause, check),
`## Code map` with rows ``| What it is | `{{SOURCE_KEY}}:path` | `Identifier` |``, and `## Recall check`
with five bold questions and one-line answers. Part pages are `# Part N. Title {.part}` plus one line.

## Diagrams and math

Archify only: write `diagrams/src/<chNN-slug>.<type>.json`, then `bash tools/diagram.sh <source>`.
Inspect the PNG. Math is TeX in `$...$` and `$$ ... \tag{N.M} $$`, rendered by the typeset-math filter.

## Refreshing the book

1. Pull the source repository; record the new head in `book.json`, the writing brief, and the README.
2. Run `python3 -I tools/check_codemap.py book/` to find stale rows.
3. Re-verify the affected research note in `research/`, then update the chapter.

## Build

```bash
bash tools/check_chapter.sh book/ch*.md
bash assets/build_epub.sh && bash assets/build_pdf.sh && bash assets/build_docx.sh
```

EPUBCheck must report 0 errors. Outputs land in `dist/`.
