# Instructions for chapter writers

You are writing chapters of "{{TITLE}}", an EPUB, PDF, and Word book about the open-source
{{SOURCE_NAME}} repository. Project root P = `{{BOOK_PATH}}`. Source C = `{{SOURCE_PATH}}` at
HEAD `{{COMMIT}}` (read only; never pull, build, or edit it).

## Read first

1. `P/assets/WRITING-BRIEF.md`: the full style, accuracy, and rendering contract. Follow it exactly.
2. `P/research/FACTS.md`: facts the editor has already verified. Use them; never contradict them.
3. Your research note(s) in `P/research/`. They are leads, not truth: re-verify every claim you use
   in C (`rg` plus `sed -n` reads of the function bodies) before writing it. Fix the note's errors in
   your chapter and list them in your final reply.
4. Style model: any chapter already finished in `P/book/` (structure and voice), or the reference
   chapter `P/assets/EXAMPLE-CHAPTER.md` if no chapter is finished yet. Do not copy content.
5. Diagram reference: the archify skill (`~/.claude/skills/archify/SKILL.md`); schemas are in
   `~/.claude/skills/archify/schemas/` and one example per type is in
   `~/.claude/skills/archify/examples/`. Supported types: architecture, workflow, sequence, dataflow,
   lifecycle, erd, class, tree, timeline, waterfall.

## The chapter

- One Markdown file per chapter at `P/book/chNN-<slug>.md` with the exact file name given to you.
- Template (mandatory): `# N. Title`, `::: bigidea` box, opening paragraphs, `## The picture` (one
  archify diagram plus a walkthrough paragraph right after the image), teaching H2 sections with H3
  subsections, a `::: status` box where maturity labels or platform limits apply, `## What breaks`
  (pipe table: Symptom | Cause | Check), `## Code map` (pipe table rows exactly
  `| What it is | \`{{SOURCE_KEY}}:path/to/file\` | \`Identifier\` |`, 4 to 8 rows), `## Recall check`
  (five bold questions, each answered in one line on the next line).
- Depth: teach mechanisms with real function and type names, short faithful code excerpts (at most 25
  lines, path named in the sentence before), worked examples (messages, config, event sequences, test
  fixtures), trade-offs ("why this design"), and failure modes. Name design patterns where they apply.
- Length: the target word count given to you, measured by `python3 -I tools/wordcount.py <file>`
  (prose only). Stay within 15 percent of the target.
- Math: where the code computes something (budgets, thresholds, backoff, scores, limits), give the
  formula as display math `$$ ... \tag{N.M} $$` and define every symbol in the next sentence. Use
  inline `$x$` for symbols in prose. Do not force math where nothing is computed.
- Tables: pipe tables only, at most 5 columns, short cells, a sentence before each table saying what
  it compares.
- No em dashes or en dashes anywhere. No raw HTML. No footnotes. H1, H2, H3 only.
- Cross-references to other chapters use "see Chapter N". The chapter map is in `P/PLAN.md`.

## Diagrams (archify only)

1. Write `P/diagrams/src/chNN-<slug>.<type>.json` with
   `"meta": {"title": ..., "output": "diagrams/html/chNN-<slug>.html", "quality_profile": "showcase", "locale": "en"}`.
2. Run `cd P && bash tools/diagram.sh diagrams/src/chNN-<slug>.<type>.json`. It must print `pass`
   and a ratio between 0.55 and 2.2. Then open the PNG in `P/diagrams/png/` and check that every
   label is legible and nothing overlaps. Fix and rerun if not.
3. About 6 to 12 nodes. Labels short (2 to 4 words), sublabels short.
4. In the chapter: `![Full-sentence caption that explains the figure.](diagrams/png/chNN-<slug>.png)`
   as its own paragraph, followed directly by a walkthrough paragraph (never a heading).
5. Each chapter has one diagram in "The picture" and may have one more later.

## Checks and delivery

- Run `cd P && bash tools/check_chapter.sh book/chNN-<slug>.md` for each chapter. It must report no
  dash failures, no missing figures, math OK, and 0 code map failures.
- **Write each chapter file as soon as it is drafted**, then refine it. Do not hold all chapters until
  the end; a crash must not lose finished work.
- Your final reply must be SHORT (under 250 words): files written with word counts, diagrams
  produced, check results, and any research-note errors you found and corrected.
