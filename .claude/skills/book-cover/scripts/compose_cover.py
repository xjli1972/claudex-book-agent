#!/usr/bin/env python3
"""Compose a book cover in the modern technical-book layout used by The Codex Book.

Layout: a white page inside a thin gray frame, a red tracked wordmark, a gray date line, a large
black sans-serif title, a colored condensed subtitle, one cut-out hand-colored animal with a soft
shadow, and the author line at the bottom right. Output is 1200 x 1600 px plus a 600 x 800 preview.

Usage:  python3 -I compose_cover.py cover.json      (or a book.json with a "cover" section)
The config format is documented in ../SKILL.md. Paths in the config are relative to the config file.

Art must be public domain (or your own). The cut-out works best on a plate printed on plain paper:
it estimates the paper color from the crop border and keeps everything that differs from it.
"""
from __future__ import annotations

import json
import os
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1200, 1600
RED, INK, GRAY, FRAME = (211, 0, 45), (24, 24, 24), (110, 110, 110), (200, 200, 200)
INSET = 34
FL, FT, FR, FB = INSET, INSET, W - INSET, H - INSET

# (path, face index) candidates per role. The first one that exists wins. Avenir Next ships with
# macOS; the others are common open fonts on Linux and Windows.
FONT_CANDIDATES = {
    "sans": [("/System/Library/Fonts/Avenir Next.ttc", None),
             ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0),
             ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 0),
             ("C:/Windows/Fonts/arial.ttf", 0)],
    "condensed": [("/System/Library/Fonts/Avenir Next Condensed.ttc", None),
                  ("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf", 0),
                  ("/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Regular.ttf", 0),
                  ("C:/Windows/Fonts/arial.ttf", 0)],
}
# Face indexes inside the Avenir Next collections, by weight: 0 bold, 2 medium, 5 regular. For single-face fonts the index is always 0.
AVENIR_FACE = {"bold": 0, "medium": 2, "regular": 5}


def resolve_font(role: str, override: str | None):
    if override:
        return override, None
    for path, idx in FONT_CANDIDATES[role]:
        if os.path.exists(path):
            return path, idx
    sys.exit(f"no {role} font found; set fonts.{role} in the config to a .ttf or .ttc path")


class Fonts:
    def __init__(self, cfg: dict):
        f = cfg.get("fonts", {})
        self.sans = resolve_font("sans", f.get("sans"))
        self.cond = resolve_font("condensed", f.get("condensed"))

    @staticmethod
    def _load(spec, size, weight):
        path, idx = spec
        if idx is None:   # an Avenir Next collection: pick the face by weight
            idx = AVENIR_FACE[weight] if path.endswith(".ttc") else 0
        return ImageFont.truetype(path, size, index=idx)

    def sans_font(self, size, weight="regular"):
        return self._load(self.sans, size, weight)

    def cond_font(self, size, weight="regular"):
        return self._load(self.cond, size, weight)


# ---------------------------------------------------------------- art cut-out

def components(mask: np.ndarray) -> list[np.ndarray]:
    """4-connected components of a small boolean mask, largest first (pure Python BFS)."""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    comps = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        pts, q = [], deque([(y0, x0)])
        seen[y0, x0] = True
        while q:
            y, x = q.popleft()
            pts.append((y, x))
            for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        comps.append(np.array(pts))
    comps.sort(key=len, reverse=True)
    return comps


def fill_holes(mask: np.ndarray) -> np.ndarray:
    """Fill interior holes: flood the background from the border, keep everything else."""
    img = Image.fromarray(np.where(mask, 0, 255).astype(np.uint8))
    h, w = mask.shape
    padded = Image.new("L", (w + 2, h + 2), 255)
    padded.paste(img, (1, 1))
    ImageDraw.floodfill(padded, (0, 0), 128)
    outside = np.asarray(padded)[1:-1, 1:-1] == 128
    return ~outside


def cut_out(art: dict, base: Path) -> Image.Image:
    """Return the animal as RGBA, cropped to its bounding box."""
    im = Image.open(base / art["path"]).convert("RGB")
    if "crop" in art:   # normalized [left, top, right, bottom]
        l, t, r, b = art["crop"]
        im = im.crop((round(l * im.width), round(t * im.height), round(r * im.width), round(b * im.height)))
    if art.get("flip"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if art.get("mode", "paper") == "none":
        rgba = im.convert("RGBA")
        return rgba
    # Work on a small copy for the mask, then scale the mask back up.
    small_w = 700
    k = small_w / im.width
    sm = im.resize((small_w, max(1, round(im.height * k))), Image.LANCZOS)
    a = np.asarray(sm).astype(np.float32)
    border = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3),
                             a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    paper = np.median(border, axis=0)
    dist = np.abs(a - paper).max(axis=2)
    mx, mn = a.max(2), a.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    paper_sat = (paper.max() - paper.min()) / max(paper.max(), 1)
    thr = art.get("threshold", 40)
    mask = (dist > thr) | (sat > paper_sat + art.get("sat_margin", 0.18))
    if art.get("drop_light_gray"):   # treat a light, unsaturated ground wash as paper
        mask &= ~((mn > art.get("gray_min", 150)) & (sat < art.get("gray_sat", 0.12)))
    m = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    mask = np.asarray(m) > 127
    comps = components(mask)
    if not comps:
        sys.exit("cut-out found nothing; lower art.threshold or check art.crop")
    min_px = art.get("min_area", 0.004) * mask.size
    keep_n = art.get("keep", 1)   # number of largest pieces to keep, or "all" above min_area
    chosen = comps if keep_n == "all" else comps[: int(keep_n)]
    out = np.zeros_like(mask)
    for c in chosen:
        if len(c) >= min_px or c is comps[0]:
            out[c[:, 0], c[:, 1]] = True
    if art.get("fill_holes", True):
        out = fill_holes(out)
    alpha = Image.fromarray((out * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS)
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(art.get("color", 1.06))).enhance(1.05)
    rgb.putalpha(alpha)
    return rgb.crop(alpha.point(lambda v: 255 if v > 10 else 0).getbbox())


# ---------------------------------------------------------------- layout

def tracked(draw, xy, text, fnt, fill, tracking=0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def fit(draw, lines, make, size, max_w, floor=20):
    """Largest font at or below `size` at which every line fits in max_w."""
    while size > floor:
        f = make(size)
        if all(draw.textlength(t, font=f) <= max_w for t in lines):
            return f
        size -= 2
    return make(floor)


def compose(cfg: dict, base: Path) -> Image.Image:
    fonts = Fonts(cfg)
    accent = tuple(cfg.get("accent", [204, 98, 40]))
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    left = FL + 70
    wm = fit(d, [cfg["wordmark"]], lambda s: fonts.sans_font(s, "bold"), 40, FR - left - 60)
    tracked(d, (left, FT + 76), cfg["wordmark"], wm, RED, tracking=3)
    if cfg.get("dateline"):
        d.text((left + 2, FT + 126), cfg["dateline"], font=fonts.sans_font(19, "medium"), fill=GRAY)
    title = cfg["title"] if isinstance(cfg["title"], list) else [cfg["title"]]
    t = fit(d, title, lambda s: fonts.sans_font(s, "regular"), cfg.get("title_size", 156), FR - left - 40)
    y = FT + 196
    for line in title:
        d.text((left - 8, y), line, font=t, fill=INK)
        y += round(t.size * 1.08)
    sub = cfg.get("subtitle", [])
    sub = sub if isinstance(sub, list) else [sub]
    st = fit(d, sub or ["x"], lambda s: fonts.cond_font(s, "regular"), 54, FR - left - 60)
    y += 50 - round(t.size * 0.08)
    for line in sub:
        d.text((left, y), line, font=st, fill=accent)
        y += st.size + 10
    animal = cut_out(cfg["art"], base)
    if cfg["art"].get("rotate"):
        animal = animal.rotate(cfg["art"]["rotate"], resample=Image.BICUBIC, expand=True)
        animal = animal.crop(animal.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox())
    top, bottom = y + 40, FB - 150
    max_w = cfg["art"].get("max_width", 980)
    scale = min((bottom - top) / animal.height, max_w / animal.width)
    aw, ah = round(animal.width * scale), round(animal.height * scale)
    animal = animal.resize((aw, ah), Image.LANCZOS)
    ax = (W - aw) // 2 + cfg["art"].get("dx", 20)
    ay = top + (bottom - top - ah) // 2
    # A soft shadow cast down and to the right, so the animal lies on the page.
    shadow = Image.new("L", (W, H), 0)
    shadow.paste(animal.getchannel("A").point(lambda v: v * 0.30), (ax + 14, ay + 22))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    page.paste(Image.new("RGB", (W, H), (110, 90, 80)), (0, 0), shadow)
    page.paste(animal, (ax, ay), animal)
    d = ImageDraw.Draw(page)
    author = cfg.get("author", "")
    authors = author if isinstance(author, list) else [author]
    af = fit(d, authors, lambda s: fonts.sans_font(s, "regular"), 48, FR - FL - 120)
    ya = FB - 120 - (len(authors) - 1) * (af.size + 8)
    for line in authors:
        d.text((FR - 60 - d.textlength(line, font=af), ya), line, font=af, fill=INK)
        ya += af.size + 8
    d.rectangle((FL, FT, FR, FB), outline=FRAME, width=2)
    return page


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    cfg_path = Path(argv[0]).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    base = cfg_path.parent
    if "cover" in cfg:   # a book.json: the cover section, with title and author from the book
        book = cfg
        cfg = {"title": book["title"], "subtitle": book.get("subtitle", ""),
               "author": "by " + book["author"], "wordmark": book.get("wordmark", ""),
               **book["cover"]}
    page = compose(cfg, base)
    out = base / cfg.get("output", "cover.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    page.save(out, optimize=True)
    prev = base / cfg.get("preview", str(Path(cfg.get("output", "cover.png")).with_name("cover-preview.png")))
    page.resize((600, 800), Image.LANCZOS).save(prev, optimize=True)
    print("wrote", out, "and", prev)


if __name__ == "__main__":
    main(sys.argv[1:])
