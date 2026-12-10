# typeset-math reference

Read this when changing the scripts, upgrading MathJax, or judging whether a different engine fits.

## Why inline SVG from MathJax 4

Measured on 2026-11-03 with Pandoc 3.8.3 and Chrome on macOS:

| Option | Result |
|---|---|
| Pandoc defaults | HTML and EPUB showed raw TeX ("Could not convert TeX math"). |
| Pandoc `--mathml` | Renders in Chrome, but visibly worse than TeX: cramped spacing, oversized hats, display fractions at text size. |
| `--mathjax` / `--katex` | Load JavaScript from a CDN at view time. Breaks offline use and the no-script rule. |
| KaTeX pre-rendered | TeX quality, but each file must embed KaTeX CSS and about 20 font files. Narrower LaTeX coverage. |
| MathJax 4 SVG (chosen) | TeX quality, one self-contained `<svg>` per formula, works in HTML, EPUB 3 and Chrome PDF. |
| tectonic | True LaTeX PDF. Replaces the CSS print design, and downloads TeX packages on first use. |

DOCX needs no filter: Pandoc already writes native Word equations (OMML).

Output costs about 4 to 5 KB of SVG per formula, because each formula carries its own glyph paths.

## MathJax 4 pitfalls the code handles

Each one surfaced as a real failure while building this skill. Keep all of them.

1. **Inline line breaking truncates formulas.** MathJax 4 splits long inline math into several `<svg>`
   pieces. Keeping one piece cut `\mathcal{L}_{CE} = -\sum ...` down to `\mathcal{L}_{CE}`. Fix:
   `svg.linebreaks.inline = false`, and assert exactly one `<svg>` per formula.
2. **Undefined macros do not fail.** The `noundefined` package draws `\foo` in red. Fix: remove that
   package and throw from `formatError`.
3. **Empty paths break EPUB.** Invisible operators such as U+2061 become `<path d="" />`. Pandoc's
   EPUB writer reserializes `d=""` as a bare `d`, which is invalid XML. Fix: drop empty paths.
4. **Uppercase data attributes break EPUB.** `\tag` adds `data-mjx-viewBox`, and EPUB rejects
   uppercase in `data-*` names. Fix: strip all `data-*` attributes (they are debug metadata).
5. **Display math is inline in Pandoc's AST.** A `<div>` inside a paragraph is invalid XHTML. Fix:
   wrap display math in a `span` styled `display:block`.

`fontCache: 'none'` keeps every `<svg>` free of `<use>` references, so each one stands alone.

## HTML mode rules

`typeset-math.js html` edits only text outside markup. It never touches tags, attributes, comments,
or the content of `pre`, `code`, `kbd`, `samp`, `svg`, `math`, `script`, `style`, `textarea`,
`title` and `noscript`. Delimiters are `\(...\)`, `\[...\]` and `$$...$$`. A formula cannot span a
tag. HTML entities inside a formula are decoded before rendering. A second pass changes nothing.

## Supply chain

- `package.json` pins `mathjax` 4.1.3 exactly. Its only dependency is `@mathjax/mathjax-newcm-font`
  4.1.3.
- `package-lock.json` pins SHA-512 hashes computed on 2026-11-03. Treat them as trust-on-first-use.
  If the public tarballs differ, `npm ci` stops with `EINTEGRITY` and installs nothing; regenerate the
  lockfile with the upgrade steps below.
- `install.sh` runs `npm ci --ignore-scripts`. A changed tarball fails with `EINTEGRITY` (tested).
- The runtime makes no network calls when rendering.

## Upgrading MathJax

1. Change the version in `scripts/package.json`.
2. Regenerate the lockfile in an empty directory:
   `npm install --package-lock-only --ignore-scripts`
3. Download each tarball named in the lockfile, compute `openssl dgst -sha512 -binary FILE | base64`,
   and replace each `integrity` value with `sha512-<hash>`.
4. Run `install.sh` and `tests/selftest.sh`. Look at a screenshot of the HTML output.

## Not verified

- Kindle, Kobo and Apple Books display of inline SVG. EPUB 3 requires SVG support, and epubcheck
  passes, but Kindle conversion may not keep inline SVG.
- Spoken math for screen readers. They read the TeX source from `aria-label`.
- EPUB 2, which cannot hold inline SVG. The filter warns and leaves math as TeX.
