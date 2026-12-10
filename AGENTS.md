# AGENTS.md

Instructions for coding agents other than Claude Code (for example Codex CLI).

To write a book about a source repository, follow `.claude/skills/claudex-book/SKILL.md` and its
`references/METHOD.md` exactly. Where the method says to start a `book-researcher`, `book-writer`, or
`book-auditor` agent, use your own subagent mechanism with the matching file in `.claude/agents/` as
its instructions, or do the work yourself one assignment at a time.

Setup: `bash scripts/setup.sh` installs archify and the MathJax runtime under `~/.claude/skills/`.
If your agent keeps skills elsewhere, set `ARCHIFY_HOME` and `TYPESET_MATH_DIR` (the folder holding
`typeset-math.js`) before you run the build scripts in a book project.

Do not commit chapters, research notes, or build outputs to this repository; they belong in the book
project that `scripts/new_book.py` creates.
