# Writing Brief: {{TITLE}} (snapshot at {{SOURCE_KEY}} `{{COMMIT}}`)

Read this before writing or editing any chapter. Project root P = the folder that holds this
`assets/` directory. Source root C = `{{SOURCE_PATH}}` (read only: never pull, build, or edit it).

## 1. The book and its reader

- **Title:** {{TITLE}}. **Subtitle:** {{SUBTITLE}}. **Author:** {{AUTHOR}} (cover and title page
  read "by {{AUTHOR}}").
- **Basis:** the open-source {{SOURCE_NAME}} repository (`{{SOURCE_URL}}`, {{LICENSE}}) at commit
  `{{COMMIT}}` ({{COMMIT_DATE}}). Every claim describes the code at that commit.
- **Thesis:** FILL during planning: two or three sentences that say what the system is, how it is
  layered, and the one idea that ties the chapters together. Example from The Codex Book: "Codex is a
  coding agent built as a Rust engine wrapped by a harness and served to many surfaces through one
  JSON-RPC runtime. The book explains the engine, the harness, and the runtime as one system, and
  names the seam wherever a boundary sits."
- **Reader:** one software engineer who wants to understand, extend, operate, or build something like
  this system. Address them as "you". FILL: which languages they can read, and what they need not know.
- **Length:** FILL (The Codex Book: about 74,000 prose words in 29 chapters). Cut lists and history
  before cutting explanation.
- **Self-contained and independent:** describe the code. Never mention other books. The book is an
  independent study; it is not affiliated with or endorsed by {{OWNER}}. Do not speculate about
  private services beyond what the open-source code shows.
- **Format:** EPUB first, plus a print PDF and a Word file from the same sources. Figures stay legible
  at phone width.

## 2. Depth standard

1. **Teach, do not list.** For each key concept: plain definition; intuition; mechanism step by step
   (the code path, with function and type names); a worked example (a message, an event, a config
   snippet, a log line, a code excerpt); where it breaks; what a practitioner decides.
2. **Paragraphs carry the explanation.** Three to six connected sentences. Bullets only for true lists.
3. **Survive three follow-ups:** how does it work, why this design and not the alternative, what breaks.
4. **Name the design pattern** when one is at work (actor with a queue, event sourcing, builder,
   strategy, registry, policy object, and so on), and say what problem it solves here.

## 3. House style (mandatory)

Structure from ASD-STE100, voice from Zinsser. Accuracy outranks both.

1. Conclusion first, then evidence, then caveats.
2. One idea per sentence; about 25 words or fewer in explanation. Vary length.
3. One topic per paragraph, six sentences at most.
4. Active voice with a named actor ("`Session::spawn_task` aborts the running task first").
5. One term, one meaning, for the whole book. FILL the term list during planning; each entry names the
   word, its one meaning, and the code type it maps to. The glossary chapter repeats this list.
6. Expand each acronym at first use in each chapter.
7. Tables compare more than two things; numbered lists are for steps.
8. **No em dashes (U+2014) and no en dashes (U+2013).** Ranges use "to".
9. No throat-clearing, no "not X, it's Y" reversals, no padding adverbs, no hype words ("powerful",
   "seamless", "robust", "elegant", "leverage").

## 4. Accuracy rules (override style)

1. Every behavior claim comes from a source read in C at the pinned commit, or from a research note in
   `P/research/` that cites such a source. Never invent a number, date, PR, quote, constant, or type name.
2. Status labels come from the code, stated at the pinned commit. FILL: how this repository marks
   maturity (feature flags and their stages, experimental modules, platform-only code). Other labels:
   IMPLEMENTED (wired into a shipping path), PLATFORM-SPECIFIC (one OS only), TEST-ONLY.
3. A number that a README, doc comment, or PR states about itself is a claim: "the doc comment states".
4. Separate measured from inferred and say which is which. "Read in code, not run" is the default
   evidence class. Keep hedges. Never round identifiers or rename types.
5. When a doc comment disagrees with the code below it, the code wins; say so if it matters.
6. Do not name individual contributors; use roles ("the maintainers").
7. Code excerpts are from the {{SOURCE_NAME}} repository, Copyright {{OWNER}}, {{LICENSE}}. Keep them
   short and faithful; trim with `// ...` (or the language's comment marker).

## 5. Source repository (pinned head)

| Key | Path | HEAD |
|---|---|---|
| `{{SOURCE_KEY}}` | `{{SOURCE_PATH}}` | `{{COMMIT}}` ({{COMMIT_DATE}}) |

Code map paths are repository-relative.

## 6. Rendering rules

### Markdown
- Chapter title is the only H1: `# N. Title`. H2 sections, H3 subsections, never deeper.
- Pipe tables only, at most 5 columns, short cells. No raw HTML. No footnotes.
- Any `<placeholder>` text outside backticks breaks EPUBCheck; put it in backticks.
- Cross-references: "see Chapter 7".

### Callout boxes (Pandoc fenced divs; never nest)
```text
::: bigidea
One or two sentences: the chapter's big idea. Every chapter opens with one, right after the H1.
:::
::: status
**Status at commit `{{COMMIT}}`.** Labeled facts (STABLE, EXPERIMENTAL, ...).
:::
::: note
**In practice.** A practitioner's decision or a source detail worth knowing.
:::
::: pitfall
**Pitfall.** A common mistake and its fix.
:::
::: tryit
**Try it.** A short command sequence the reader can run.
:::
```

### Code
- Fenced with a language tag (`rust`, `python`, `typescript`, `go`, `json`, `toml`, `yaml`, `bash`, `text`).
- At most 25 lines per block. Excerpts are trimmed with a `// ...` marker and stay faithful to source.
- Put the path in the sentence before the block.

### Math
- Use TeX math where a quantity is computed: inline `$x$`, display `$$ ... \tag{N.M} $$` numbered per
  chapter. Define every symbol in the next sentence. The `typeset-math` filter renders SVG for EPUB and
  PDF; Word gets native equations. Do not force math where nothing is computed.

### Charts
- Only for real numbers (from the code, a test, or a computation the book shows). Write
  `charts/chNN-<slug>.py` with `assets/chartkit.py`; the build renders `charts/png/chNN-<slug>.png`.

### Diagrams: archify only (no Mermaid)
1. Source `diagrams/src/chNN-<slug>.<type>.json`, `meta.output` = `diagrams/html/chNN-<slug>.html`,
   `meta.quality_profile` = `"showcase"`.
2. Build and export: `bash tools/diagram.sh diagrams/src/chNN-<slug>.<type>.json`. Open the PNG and
   check legibility. Ratio gate 0.55 to 2.2.
3. Phone-legible: about 12 nodes max (the whole-system diagram in Chapter 2 is the one exception).
4. In the chapter: `![Full-sentence caption.](diagrams/png/chNN-<slug>.png)` as its own paragraph,
   then a walkthrough paragraph.

## 7. Chapter template

```text
# N. Title
::: bigidea :::
Opening paragraphs: why this matters and what the chapter covers.
## The picture            (an archify diagram and its walkthrough)
## H2 sections that teach  (H3 subsections; code excerpts, tables, worked examples)
::: status ::: where labels apply
## What breaks             (table: Symptom | Cause | Check)
## Code map                (table: What it is | `{{SOURCE_KEY}}:path` | `Identifier`; 4 to 8 rows; checked)
## Recall check            (5 bold questions, each answered on the next line)
```

Part pages are `# Part N. Title {.part}` plus one line.

## 8. Checks before a chapter is done

`bash tools/check_chapter.sh book/chNN-*.md` (dashes, figure paths, math, raw HTML, code map, words).
