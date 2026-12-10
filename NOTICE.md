# Notices

## This repository

The code, skills, agent definitions, templates, and documentation in this repository are released
under the MIT License (see `LICENSE`), except for the items listed below.

## Content with other terms

| Item | Terms |
|---|---|
| `template/assets/EXAMPLE-CHAPTER.md`, `template/assets/EXAMPLE-DIAGRAM.lifecycle.json` | Chapter 5 of The Codex Book and its diagram source, by Claudex Agent, licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). They are style references. The code identifiers and excerpts they quote are from [openai/codex](https://github.com/openai/codex), Copyright OpenAI, [Apache License 2.0](https://github.com/openai/codex/blob/main/LICENSE). |
| `showcase/pages.png`, `showcase/covers/the-codex-book.png` | Pages and cover of The Codex Book, CC BY-NC-SA 4.0, with code excerpts Copyright OpenAI under the Apache License 2.0. |
| `showcase/art/*.jpg` and the animals on the showcase covers | Public-domain natural-history plates; sources in `showcase/SOURCE.md`. |

## Dependencies installed from their own sources (not included here)

| Dependency | Use | License | Source |
|---|---|---|---|
| archify | Diagrams | MIT at the pinned tag v3.1.0 (the project later moved to Apache-2.0) | https://github.com/tt-a1i/archify |
| MathJax 4 | TeX math to SVG, through the typeset-math skill | Apache-2.0 | https://www.npmjs.com/package/mathjax |
| stop-slop (optional) | Prose review | MIT | https://github.com/hardikpandya/stop-slop |
| Pandoc | Markdown to EPUB, HTML, and Word | GPL-2.0-or-later (used as a program, not linked) | https://pandoc.org |
| Puppeteer and Chrome for Testing | Diagram export, PDF printing | Apache-2.0 and Chrome's terms | https://pptr.dev |
| EPUBCheck | EPUB validation | BSD-3-Clause | https://github.com/w3c/epubcheck |
| Pillow, NumPy, PyMuPDF, Matplotlib | Images, cover, PDF post-processing, charts | HPND, BSD-3-Clause, AGPL-3.0 (PyMuPDF), PSF-based | PyPI |

PyMuPDF is AGPL-3.0 (or a commercial license from Artifex). The build scripts call it as a separate
tool on your machine; this repository does not include or distribute it.

## Trademarks

OpenAI and Codex are trademarks of OpenAI. Claude and Claude Code are trademarks of Anthropic.
O'Reilly is a trademark of O'Reilly Media; "O'Reilly-style" here describes a general visual
convention (an animal engraving on a plain cover). The covers made by this tool use no O'Reilly
artwork, logos, or trade dress elements such as its colophon or logo band. Other names belong to
their owners. Their use here identifies the projects and implies no affiliation or endorsement.

## Books you make with this agent

A book made with this agent describes someone else's code and may quote it. Before you publish one:

1. Read the source repository's license and keep its attribution with every excerpt.
2. Keep excerpts short and necessary for the explanation.
3. State that the book is an independent study, not affiliated with or endorsed by the code's owners.
4. Use only public-domain or your own art for the cover, and record its source.
5. Choose a license for your book text. The Codex Book uses CC BY-NC-SA 4.0.
