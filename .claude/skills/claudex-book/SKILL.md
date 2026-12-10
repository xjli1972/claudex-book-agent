---
name: claudex-book
description: Write a complete technical book (EPUB, PDF, and Word) about any source code repository, in the format, style, structure, and depth of The Codex Book. Pins a commit, maps the code, runs parallel research agents, writes chapters with archify diagrams, typeset math, tables, and checked code maps, audits every load-bearing claim against the code, composes a classic animal-engraving cover from public-domain art, and builds the three formats. Use when the user asks to write, generate, or produce a book, guide, or deep-dive about a GitHub repository or local code base, or to refresh such a book after the code changed.
user-invocable: true
argument-hint: "<repo URL or path> [book title]"
---

# claudex-book

Turns one source repository into a book like [The Codex Book](https://github.com/xjli1972/the-codex-book-public):
29 chapters in 8 parts, about 74,000 words, 27 diagrams, numbered equations, and a code map in every
chapter whose rows a script checks against the code. The method below produced that book. Follow it
in order and keep `PLAN.md` current, so any session can resume after an interruption.

Paths: `AGENT` is the claudex-book-agent repository (where `scripts/new_book.py` lives). `P` is the
new book project. `C` is the source checkout, read only.

## The method in one table

| Phase | Who | Output | Gate |
|---|---|---|---|
| 0. Intake | you | `P/` from the template, `book.json`, pinned commit | doctor passes, license known |
| 1. Survey | you | `research/r00-survey.md` | you can draw the whole system |
| 2. Plan | you | chapter map in `PLAN.md`, FILL sections of the brief | user approves the map |
| 3. Research | 5 to 8 `book-researcher` agents in parallel | `research/rNN-*.md` ledgers | every row anchored |
| 4. Facts sheet | you | `research/FACTS.md` | each fact re-read in code |
| 5. Voice | you | Chapters 0 to 3 and the whole-system diagram | checks pass |
| 6. Chapters | 6 to 10 `book-writer` agents in parallel, 2 to 3 chapters each | `book/chNN-*.md`, diagrams | `check_chapter.sh` passes |
| 7. Edit | you | consistency pass, patterns chapter, glossary | one term, one meaning |
| 8. Audit | 5 to 7 `book-auditor` agents in parallel | `research/audit-*.md`, fixes | logs written, checks pass |
| 9. Cover | you, with the `book-cover` skill | `cover.png` | art is public domain, source recorded |
| 10. Build | you | `dist/*.epub`, `*.pdf`, `*.docx` | EPUBCheck 0 errors, visual QA |

Read [references/METHOD.md](references/METHOD.md) for each phase in detail, and
[references/BOOK-SHAPE.md](references/BOOK-SHAPE.md) for the part structure and chapter archetypes.

## Phase 0. Intake

1. Ask for anything missing: the repository (URL or path), the title and subtitle, the author line
   (default "Claudex Agent"), and the cover wordmark (a short ALL CAPS category, such as
   "CODING AGENT INTERNALS"). Propose a title if the user has none: "The <Project> Book".
2. Run `bash AGENT/scripts/doctor.sh`. If a check fails, fix it or tell the user what to install.
3. Scaffold and pin:
   ```bash
   python3 -I AGENT/scripts/new_book.py --repo <url-or-path> --out <P> \
       --title "<Title>" --subtitle "<Subtitle>" --wordmark "<WORDMARK>"
   cd <P> && npm install && git init
   ```
4. Read the license line the script printed. If it is unknown, or if the license forbids
   redistribution of excerpts, stop and ask the user before quoting any code.

## Phases 1 to 10

Follow METHOD.md. The rules that matter most:

- **Pin and never move.** Every claim describes the code at the commit in `book.json`. Never pull,
  build, or edit `C` during writing.
- **Research notes are leads, not truth.** Writers re-verify every claim they use. In The Codex Book,
  writers corrected about 45 note errors and the audit found about 100 more.
- **A facts sheet stops cross-chapter drift.** The most dangerous errors are shared defaults that one
  note got wrong. Verify those once, write them in `research/FACTS.md`, and give the file to every
  writer and auditor.
- **Write files as you go.** Every agent writes its file as soon as it has a draft. A crashed agent
  must not lose finished work; resume it with SendMessage rather than starting over.
- **Agents report briefly.** Each agent returns a short summary (under 250 words) and leaves the
  substance in files.
- **Diagrams with archify, math with typeset-math, no Mermaid, no raw HTML.**
- **No em or en dashes in `book/`.** `tools/check_chapter.sh` enforces it.

## Spawning agents

The agents live in `.claude/agents/` (linked into `~/.claude/agents` by `scripts/setup.sh`):
`book-researcher`, `book-writer`, and `book-auditor`. Start the agents of one phase in a single message
so they run in parallel. Give each one only:

- the project root `P` and its exact assignment (note file, or chapter files with titles and word
  targets, or chapters to audit with an auditor id);
- the brief it must follow (`assets/RESEARCH-BRIEF.md`, `assets/WRITER-INSTRUCTIONS.md`, or
  `assets/AUDIT-BRIEF.md`).

Do not paste the brief into the prompt; the agent reads it. Do not tell an auditor what you expect
it to find.

## When the user asks to refresh a book

1. Pull `C`, then update the commit and date everywhere the scaffold wrote them: `book.json`,
   `CLAUDE.md`, `PLAN.md`, `README.md`, and the four briefs in `assets/` (`grep -rn <old-commit> .`).
2. Run `python3 -I tools/check_codemap.py book/`. Each failing row marks a claim that may be stale.
3. Re-verify the affected research notes, edit the chapters, and run Phases 8 and 10 on them.

## Output for the user

Finish with the paths of the three files, the page count of the PDF, the EPUBCheck result, total
words, diagrams, and the number of claims audited and fixed. Say what you did not verify.
