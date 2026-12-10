# CLAUDE.md: claudex-book-agent

This repository holds an agent that writes books about source repositories. It is not a book itself.

- To write a book, use the `claudex-book` skill (`.claude/skills/claudex-book/SKILL.md`). It scaffolds
  a separate book project with `scripts/new_book.py`; never write chapters inside this repository.
- To change the pipeline, edit `template/`. Existing book projects keep their own copies of the
  scripts, so a template change affects only new books.
- After changing a build script, run a smoke test: scaffold a throwaway book in a temporary folder,
  add one chapter with a diagram, an equation, a table, a code block, and a code map row, then build
  all three formats. EPUBCheck must report 0 errors.
- Keep this repository free of personal data, company names, and private paths. Placeholders such as
  `{{TITLE}}` in `template/` are filled by `new_book.py`.
- Prose style: ASD-STE100 structure, Zinsser voice, no em or en dashes.
