---
name: typeset-math
description: "Renders LaTeX/TeX math (loss functions, ML and statistics formulas, equations) at TeX quality in documents and books. Pre-renders formulas to self-contained inline SVG with a pinned MathJax 4 for HTML, EPUB and Chrome-printed PDF, validates every formula in Markdown files, and carries the rules for writing math that renders. Use when writing or building Markdown, HTML, EPUB or PDF content that contains math, when a Pandoc build shows raw TeX, or when the user mentions LaTeX, KaTeX, MathJax, equations or formulas in a document."
user-invocable: true
argument-hint: "[check|html|doctor] [file or directory]"
---

# typeset-math

Turns TeX math into TeX-quality output for documents. Each formula becomes one `<svg>` whose glyphs
are paths, so the output has no scripts, fonts, CDN links or network access, and opens offline.
Screen readers get the TeX source through `aria-label`.

Scripts live in `~/.claude/skills/typeset-math/scripts/` after `scripts/setup.sh` links this skill there.
Below, `TM` means that directory.

## Setup, once per machine

```bash
bash ~/.claude/skills/typeset-math/scripts/install.sh    # MathJax 4.1.3, pinned by sha512
node ~/.claude/skills/typeset-math/scripts/typeset-math.js doctor
```

The runtime installs to `~/.local/share/typeset-math/mathjax-4.1.3`, outside the skill folder, so
repositories do not carry its 69 MB. Rerun `install.sh` on a new machine. Every copy of this skill
shares that one runtime.

## Pick the command by output format

| Output | What to run | Math result |
|---|---|---|
| Markdown file | `node TM/typeset-math.js check FILE_OR_DIR` | Validation only. The viewer (GitHub, VS Code, Obsidian) renders it. |
| HTML from Markdown | `pandoc IN.md -s --embed-resources --filter TM/pandoc-filter.js -o OUT.html` | Inline SVG |
| EPUB | `pandoc IN.md --to=epub3 --filter TM/pandoc-filter.js -o OUT.epub`, then `epubcheck OUT.epub` | Inline SVG, epubcheck-clean |
| PDF via Chrome | Build the HTML above, then print it with headless Chrome | Inline SVG in the PDF |
| PDF via LaTeX | `pandoc IN.md --pdf-engine=tectonic -o OUT.pdf` (no filter) | Native TeX |
| DOCX | `pandoc IN.md -o OUT.docx` (no filter) | Native Word equations |
| Hand-written HTML | `node TM/typeset-math.js html --in-place FILE.html` | Inline SVG |

Book builds made by the `claudex-book` skill wire the filter in already (`assets/build_*.sh`).

The filter renders only for HTML and EPUB 3 formats and passes every other format through untouched.

## Writing math that renders

<delimiters>
- **Markdown:** `$...$` inline and `$$...$$` display, with `$$` on its own lines. No space after the
  opening `$` or before the closing `$`. A `$` followed by a digit is a dollar sign, so `$5` stays text.
- **HTML:** `\(...\)` inline, `\[...\]` or `$$...$$` display. Never a single `$`, because reports
  contain dollar amounts. Escape `<` as `&lt;` and `&` as `&amp;` inside formulas, as anywhere in HTML.
- Never put math inside code spans, code blocks, `<pre>` or `<code>`. Those are never typeset.
</delimiters>

<supported>
MathJax 4 TeX with AMS: `aligned`, `cases`, `pmatrix`, `bmatrix`, `\operatorname`, `\mathbb`,
`\mathcal`, `\text`, `\tag{n}`, `\left( ... \right)`, spacing such as `\,` and `\!`.
</supported>

<avoid reason="each formula is rendered on its own, not as part of a LaTeX document">
- `\label` and `\eqref` cross-references. Number equations by hand with `\tag{1}` and refer to "(1)".
- `\usepackage`, TikZ, `\includegraphics` and other document-level LaTeX.
- Unknown macros. They fail the build. In Markdown, define shared macros with `\newcommand` outside
  math at the top of the file; Pandoc expands them. In HTML, write formulas out in full.
</avoid>

<ml_notation>
Use `\operatorname{softmax}`, `\operatorname{ReLU}`, `\mathbb{E}`, `\mathcal{L}`, `^\top` for
transpose, `\lVert x \rVert_2` for norms, `\mid` for conditioning, `\log` and `\exp`. Use `\tfrac`
for small inline fractions and `\left(` / `\right)` around tall content.
</ml_notation>

## When a formula fails

Every command is strict. Exit 2 means at least one formula failed to parse.

- `check` prints `file:line: inline math: <error>` with the TeX. Fix the source and rerun.
- The Pandoc filter lists the failing formulas and Pandoc stops the build.
- `html` lists them and leaves the file unchanged.

`TYPESET_MATH_LENIENT=1` (or `html --lenient`) builds anyway and leaves the failed formulas as TeX
source. Use it only to inspect a draft, never for a final document.

Exit 1 means setup: the runtime is missing or the wrong version. Run `install.sh` (add `--force` to
reinstall).

## Verify after changing this skill

```bash
bash ~/.claude/skills/typeset-math/tests/selftest.sh
```

It runs 33 checks: validation, the filter for HTML/EPUB/DOCX, epubcheck, the HTML mode's skip rules,
idempotence, strict failure and the Chrome PDF.

## Files

- `scripts/typeset-math.js`: renderer and CLI (`check`, `html`, `doctor`)
- `scripts/pandoc-filter.js`: Pandoc JSON filter for HTML and EPUB 3
- `scripts/install.sh`, `scripts/package.json`, `scripts/package-lock.json`: pinned runtime install
- `tests/selftest.sh`, `tests/fixtures/`: regression checks
- [reference.md](reference.md): design decisions, MathJax pitfalls, upgrade procedure
