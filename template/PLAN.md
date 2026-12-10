# Plan and progress (source of truth for resuming after an interruption)

Goal: a book titled "{{TITLE}}", by {{AUTHOR}}, about the open-source {{SOURCE_NAME}} repository
(`{{SOURCE_URL}}`) at commit `{{COMMIT}}` ({{COMMIT_DATE}}). Outputs: EPUB, PDF, and Word.

## Status

- [ ] Phase 1. Survey: repository map, size, and layering in `research/r00-survey.md`
- [ ] Phase 2. Chapter map below filled in; writing brief FILL sections done
- [ ] Phase 3. Research notes `research/r01` to `rNN` (parallel research agents)
- [ ] Phase 4. Facts sheet `research/FACTS.md` (editor-verified cross-chapter facts)
- [ ] Phase 5. Chapters 0 to 3 written by the editor (they set the voice)
- [ ] Phase 6. Remaining chapters by writer agents, then an editor pass
- [ ] Phase 7. Patterns chapter and glossary (after all other chapters)
- [ ] Phase 8. Adversarial audit (`research/audit-*.md`)
- [ ] Phase 9. Cover (public-domain art, `book.json` cover section)
- [ ] Phase 10. Build EPUB (EPUBCheck 0 errors), PDF, DOCX; visual QA

## Research notes

| Note | Covers |
|---|---|
| r00-survey.md | repository map, size, layering, entry points |

## Chapter map (targets in prose words)

Fill this in during Phase 2. See the claudex-book skill's `references/BOOK-SHAPE.md` for the part
structure and chapter archetypes.

| Ch | File | Title | Words |
|---|---|---|---|
| 0 | ch00-how-to-read.md | How to Read This Book | 1,100 |
| | ch00z-part1.md | Part I. The System and Its Shape | |
| 1 | ch01-what-it-is.md | What {{SOURCE_NAME}} Is | 2,400 |
| 2 | ch02-architecture.md | The Architecture at a Glance | 2,800 |
| 3 | ch03-one-request.md | One Request, End to End | 2,800 |
