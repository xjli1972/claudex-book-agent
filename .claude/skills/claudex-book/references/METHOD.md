# The method, phase by phase

This is how The Codex Book was made, generalized for any repository. The numbers in brackets are
what that book needed; scale them to the size of your source.

## Phase 1. Survey

Goal: understand the system well enough to draw it on one page.

1. Measure the repository: languages and lines (`rg --files | wc -l`, a line count per top folder),
   workspace members or packages, and which modules depend on which. In Rust, read `Cargo.toml`
   workspace members; in JavaScript, `package.json` workspaces; in Python, the packages under `src/`.
2. Find the entry points: binaries, CLI commands, servers, public APIs, SDKs.
3. Trace one main operation end to end (a request, a command, a turn), naming each function it passes
   through. This trace becomes Chapter 3.
4. Find how the code marks maturity: feature flags with stages, experimental modules, platform-only
   code, deprecations. The writing brief's status labels come from here.
5. Write `research/r00-survey.md`: a map of folders to roles, the main trace, the maturity mechanism,
   and a first sketch of the layers (for Codex: engine, harness, runtime, surfaces).

## Phase 2. Plan

1. Draft the chapter map in `PLAN.md` from [BOOK-SHAPE.md](BOOK-SHAPE.md): parts, chapters, files,
   titles, and prose-word targets [29 chapters, 1,100 to 2,800 words each].
2. Assign each research area to the chapters it feeds. Each area should be one coherent subsystem
   that one agent can read in one session [8 areas].
3. Fill the FILL sections of `assets/WRITING-BRIEF.md`: thesis, reader, length, the term list (one
   term, one meaning, mapped to code types), and how maturity is labeled.
4. Show the user the chapter map and wait for approval. Changing the map later costs far more.

## Phase 3. Research

Start one `book-researcher` agent per area, all in one message. Each writes
`research/rNN-<area>.md` by `assets/RESEARCH-BRIEF.md`: anchored claims (path plus identifier),
worked examples, formulas, diagram candidates, and surprises [about 1,240 anchored facts in total].
Add a row per note to the research table in `PLAN.md`.

## Phase 4. Facts sheet

Read the notes for facts that more than one chapter will state: counts (modules, flags, methods),
defaults that depend on configuration, limits and constants, and anything the notes disagree on.
Re-read each one in the code yourself and write `research/FACTS.md`: one line per fact with its
anchor. This file is the cheapest defense against the worst class of error, a wrong default repeated
in five chapters.

## Phase 5. Voice

Write Chapters 0 to 3 yourself, plus the whole-system architecture diagram in Chapter 2. They set the
voice, the depth, and the terms for every writer. Run `bash tools/check_chapter.sh` on each.
Chapter 0 gives reading paths by role (for example: an engineer who wants to extend it, an operator,
a security reviewer).

## Phase 6. Chapters

Start the `book-writer` agents in one message, each with two or three adjacent chapters, their file
names, titles, and word targets, and the research notes to use [10 writers]. They follow
`assets/WRITER-INSTRUCTIONS.md`, re-verify every claim, draw their diagrams, and run the chapter
checks. When an agent dies (an API error, a time limit), resume it with SendMessage; its finished
files are already on disk.

## Phase 7. Edit

1. Read every chapter in order. Fix contradictions, repeated explanations, and terms used two ways.
   Check each "see Chapter N" reference against `PLAN.md`.
2. Write the patterns chapter: the design patterns that recur across chapters, each with where it
   appears and what problem it solves.
3. Write the glossary last, from the brief's term list and the chapters: term, meaning, chapters.
4. Run `bash tools/check_chapter.sh book/ch*.md`.

## Phase 8. Audit

Start `book-auditor` agents in one message, each with 3 to 5 chapters and an id (`p1`, `p2`, ...)
[7 auditors, about 1,140 claims re-derived, about 100 errors fixed]. They follow
`assets/AUDIT-BRIEF.md`: list the load-bearing claims, try to refute each in the code, fix verified
errors with the smallest edit, and log everything to `research/audit-<id>.md`. Then read the logs:
an error that one auditor found in one chapter often hides in another.

## Phase 9. Cover

Use the `book-cover` skill. Pick an animal whose nature says something true about the system (The
Codex Book used a hermit crab: it lives in a borrowed shell, as Codex runs commands inside a sandbox
borrowed from the operating system). Use only public-domain art, record its source in
`assets/cover-art/SOURCE.txt`, and put the cover settings in the `cover` section of `book.json`.

## Phase 10. Build and visual QA

```bash
bash tools/check_chapter.sh book/ch*.md
bash assets/build_epub.sh     # charts, diagrams, checks, EPUB, EPUBCheck
bash assets/build_pdf.sh      # PDF from the same assembled Markdown
bash assets/build_docx.sh     # Word from the same assembled Markdown
python3 -I tools/check_codemap.py book/
```

EPUBCheck must report 0 errors. Then look at pages: `bash tools/snap.sh` lists the EPUB pages and
`bash tools/snap.sh ch005.xhtml ...` screenshots them to `.build/snaps/`. Check a chapter with a
diagram, one with math, one with a wide table, and the PDF's first pages and outline.

## Known traps

| Symptom | Cause | Fix |
|---|---|---|
| EPUBCheck fails fatally on a chapter | `<placeholder>` text outside backticks reads as an HTML tag | Put it in backticks; `check_chapter.sh` flags it |
| Diagram fails the ratio gate | Too many nodes in one row or column | Split the diagram or change its direction |
| Formula shows as raw TeX | A TeX error, or math inside a code span | `node $TM/typeset-math.js check book/` |
| Code map row fails after a pull | The identifier moved or was renamed | Re-verify the claim, then fix the row and the prose |
| PDF outline titles appear twice | A Chrome outline quirk | `build_pdf.sh` already removes the duplicate |
| Word shows "(N.M)" after equations | Word equations cannot hold `\tag` | Expected: `docx_filter.lua` appends the number as text |
