---
name: book-cover
description: Compose a royalty-free technical book cover in the classic animal-engraving style (1200 x 1600 PNG plus a preview) from a public-domain natural-history plate. The animal is cut out of its paper background automatically and set on a white page with a red wordmark, a large sans-serif title, a colored subtitle, and the author line. Use when a claudex-book project needs its cover, or when the user asks for a technical book cover in this style.
user-invocable: true
argument-hint: "<book.json or cover.json>"
---

# book-cover

Renders the cover layout of The Codex Book from a JSON config:

```bash
python3 -I ~/.claude/skills/book-cover/scripts/compose_cover.py book.json
```

In a claudex-book project, the `cover` section of `book.json` holds the settings, and the title,
subtitle, author, and wordmark come from the top of the same file. A standalone `cover.json` holds
everything itself. Paths are relative to the config file. Requires Python 3 with Pillow and NumPy.

## Config

```json
{
  "title": ["The Agent", "Loop Book"],
  "subtitle": ["Planning, Tool Calls, and Memory", "in an Open-Source Agent Framework"],
  "author": "by Claudex Agent",
  "wordmark": "AGENT FRAMEWORK INTERNALS",
  "dateline": "AS OF COMMIT 1a2b3c4d5e",
  "accent": [196, 72, 32],
  "output": "cover.png",
  "preview": "cover-preview.png",
  "art": {
    "path": "assets/cover-art/goldfish.jpg",
    "crop": [0.06, 0.12, 0.96, 0.92],
    "keep": 1,
    "threshold": 40,
    "rotate": 0,
    "flip": false
  }
}
```

| Key | Meaning |
|---|---|
| `title`, `subtitle`, `author` | A string or a list of lines. Font sizes shrink to fit. |
| `wordmark` | Red tracked line at the top, ALL CAPS. |
| `dateline` | Small gray line under the wordmark, such as the pinned commit. |
| `accent` | RGB of the subtitle. Pick a color from the animal. |
| `art.crop` | Normalized `[left, top, right, bottom]`. Crop away plate captions, numbers, and borders. |
| `art.keep` | How many of the largest pieces to keep (`1` for one animal), or `"all"` with `art.min_area`. |
| `art.threshold` | How different from the paper a pixel must be to count as art (default 40). |
| `art.drop_light_gray` | `true` drops a light gray ground wash (common in 19th-century lithographs). |
| `art.fill_holes` | `false` keeps gaps open, for branching plants and open compositions. |
| `art.mode` | `"paper"` (default) cuts the art out; `"none"` uses the crop as is. |
| `art.rotate`, `art.flip`, `art.dx`, `art.max_width` | Placement adjustments. |
| `fonts.sans`, `fonts.condensed` | Font file paths. Default: Avenir Next on macOS, else DejaVu or Liberation. |

## Choosing the art

1. Pick an animal whose nature says something true about the system, and write the reason down. The
   Codex Book used a hermit crab: it lives in a borrowed shell, as Codex runs commands inside a
   sandbox borrowed from the operating system.
2. Use only public-domain art. Safe sources: plates published before 1900 from Wikimedia Commons
   (check that the file page says "Public domain"), the Internet Archive, and the Biodiversity
   Heritage Library. See [references/finding-art.md](references/finding-art.md).
3. Do not use AI-generated art, stock photos, art from other book covers, or logos.
4. Save the image in `assets/cover-art/` and record its source in `assets/cover-art/SOURCE.txt`:
   title, artist, year, URL, and license status.
5. Run the script, then open `cover-preview.png`. Adjust the crop and threshold until the cut-out is
   clean: no plate text, no stray paper patches, no missing fins or feet.
