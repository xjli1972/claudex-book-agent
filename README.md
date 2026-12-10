# claudex-book-agent

**A Claude Code agent that writes a complete technical book about any source code repository.**
Point it at a repository and it produces an EPUB, a PDF, and a Word file with the structure, style,
depth, and look of [The Codex Book](https://github.com/xjli1972/the-codex-book-public), which this
agent wrote about the open-source [openai/codex](https://github.com/openai/codex) coding agent.

![The Codex Book and five sample covers made with this agent](showcase/shelf.png)

The first cover is a real book: [read The Codex Book](https://xjli1972.github.io/the-codex-book-public/)
(29 chapters, about 74,000 words, 27 diagrams, 216 PDF pages). The other five are **sample covers for
fictional AI, agent, and LLM repositories**, made with this repository's cover tool to show its range.
No books stand behind them. Every animal is a public-domain plate published between 1785 and 1861; see
[showcase/SOURCE.md](showcase/SOURCE.md).

Inside, every chapter has a diagram, real code excerpts, tables, typeset equations where the code
computes something, and a code map that a script checks against the pinned commit:

![Three pages of The Codex Book: an archify lifecycle diagram, a numbered equation, and a patch grammar excerpt](showcase/pages.png)

## What you get

| Feature | How |
|---|---|
| A book from any repository | The `claudex-book` skill runs a ten-phase method: survey, plan, research, facts sheet, voice, chapters, edit, audit, cover, build |
| Parallel research, writing, and audit | Three Claude Code subagents: `book-researcher`, `book-writer`, `book-auditor` |
| Architecture, sequence, workflow, and data-flow diagrams | [archify](https://github.com/tt-a1i/archify), exported to PNG with a legibility gate |
| TeX-quality math | The `typeset-math` skill: MathJax 4 to inline SVG for EPUB and PDF, native equations in Word |
| Tables, code, callout boxes | Pandoc pipe tables, highlighted code, and five callout styles in all three formats |
| Facts you can check | Anchored research ledgers, a facts sheet, adversarial audit logs, and `check_codemap.py` |
| A royalty-free cover | The `book-cover` skill cuts a public-domain animal plate out of its paper and sets it in the modern technical-book layout |
| EPUB, PDF, and Word | One Markdown source; EPUBCheck validation; a PDF with outline and full-bleed cover |
| House style | ASD-STE100 structure, Zinsser voice, one term one meaning, no em dashes, enforced by checks |

## Quick start

1. Install the tools: [Claude Code](https://claude.com/claude-code), [Pandoc](https://pandoc.org)
   3.8 or later, Node.js 18 or later, Git, Python 3 with `pillow numpy pymupdf matplotlib`, and
   [EPUBCheck](https://github.com/w3c/epubcheck).
2. Fork or clone this repository, then run the setup and the checks:
   ```bash
   git clone https://github.com/xjli1972/claudex-book-agent
   cd claudex-book-agent
   bash scripts/setup.sh        # links the skills and agents into ~/.claude, installs archify and MathJax
   bash scripts/doctor.sh       # tells you what is missing
   ```
3. Start Claude Code anywhere and ask for a book:
   ```text
   /claudex-book https://github.com/<org>/<repo> "The <Repo> Book"
   ```
   The agent scaffolds a book project, shows you a chapter map for approval, and then runs the
   research, writing, audit, cover, and build phases. `PLAN.md` in the book project tracks progress,
   so you can stop and resume.

You can also run the steps by hand:

```bash
python3 -I scripts/new_book.py --repo https://github.com/<org>/<repo> --out ~/books/the-repo-book \
    --title "The Repo Book" --subtitle "Inside the ..." --wordmark "REPO INTERNALS"
cd ~/books/the-repo-book && npm install
# ... write chapters in book/ following assets/WRITING-BRIEF.md ...
python3 -I ~/.claude/skills/book-cover/scripts/compose_cover.py book.json
bash assets/build_epub.sh && bash assets/build_pdf.sh && bash assets/build_docx.sh
```

## How The Codex Book was made

The method in the `claudex-book` skill is the one that produced The Codex Book:

1. **Pin.** The book describes the code at one commit (`081295be9d`). Writers never pull.
2. **Survey and plan.** A map of the code base became 29 chapters in 8 parts, from "What Codex Is"
   to a design-patterns chapter and a glossary.
3. **Research.** Eight research agents wrote anchored claim ledgers: about 1,240 facts, each tied to
   a file path and an identifier.
4. **Facts sheet.** The editor re-verified the facts that many chapters share, such as defaults that
   depend on configuration. These were the most dangerous errors in the notes.
5. **Write.** Ten writer agents each wrote two or three chapters and re-checked every claim in the
   code. They corrected about 45 errors in the research notes.
6. **Audit.** Seven adversarial auditors re-derived about 1,140 load-bearing claims from the code and
   fixed about 100 more errors.
7. **Cover and build.** A public-domain 1828 hermit-crab plate became the cover. The build made an
   EPUB with 0 EPUBCheck errors, a 216-page PDF, and a Word file.

Research notes are leads, not truth: the two verification passes caught about 145 errors between
them. The method is built around that lesson.

## Repository layout

| Path | Holds |
|---|---|
| `.claude/skills/claudex-book/` | The orchestrator skill, the method (`references/METHOD.md`), and the book shape (`references/BOOK-SHAPE.md`) |
| `.claude/agents/` | `book-researcher`, `book-writer`, and `book-auditor` subagents |
| `.claude/skills/book-cover/` | The cover compositor and how to find public-domain art |
| `.claude/skills/typeset-math/` | TeX math to SVG for EPUB and PDF, with a pinned MathJax install and self-test |
| `template/` | The book project skeleton: build scripts, stylesheets, Pandoc filters, checks, briefs, and an example chapter |
| `scripts/` | `setup.sh`, `doctor.sh`, and `new_book.py` (scaffold a book pinned to a commit) |
| `examples/the-codex-book/` | The Codex Book's `book.json` and chapter map, as a worked example |
| `showcase/` | The images above, their configs, and their art sources |

## Use with other agents

The skills are Markdown files with scripts, so other coding agents can follow them too. `AGENTS.md`
points an agent such as Codex CLI at the same method. Diagrams need archify, math needs the
typeset-math runtime, and the builds need Pandoc and a headless Chrome. None of these depend on
Claude Code.

## Licenses and responsible use

- This repository is MIT licensed. The example chapter and the Codex Book images are CC BY-NC-SA 4.0
  with OpenAI's Apache-2.0 code excerpts; see [NOTICE.md](NOTICE.md).
- Books you make describe other people's code. Respect the source license, keep excerpts short and
  attributed, say the book is independent of the code's owners, and use only public-domain or your
  own cover art. NOTICE.md has a checklist.
- archify, MathJax, Pandoc, and the other tools are installed from their own sources under their own
  licenses.
- This project is not affiliated with or endorsed by OpenAI, Anthropic, or O'Reilly Media.
