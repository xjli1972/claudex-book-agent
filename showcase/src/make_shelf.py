#!/usr/bin/env python3
"""Arrange six covers on a plain shelf image: showcase/shelf.png.

The first cover is The Codex Book, a real book this agent wrote. The other five are sample covers
for fictional repositories, made with .claude/skills/book-cover from public-domain plates.
Run from showcase/src: python3 -I make_shelf.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

COVERS = [
    ("the-codex-book", "PUBLISHED BOOK  ·  openai/codex"),
    ("agent-loop", "SAMPLE COVER  ·  fictional repo"),
    ("inference-server", "SAMPLE COVER  ·  fictional repo"),
    ("rag-pipeline", "SAMPLE COVER  ·  fictional repo"),
    ("eval-harness", "SAMPLE COVER  ·  fictional repo"),
    ("tokenizer", "SAMPLE COVER  ·  fictional repo"),
]
W, CW, CH = 1320, 528, 704
X0 = (96, 696)
TOP, ROW = 250, 900
H = TOP + 3 * ROW - 60
BG = (246, 245, 242)
SANS = next((p for p in ("/System/Library/Fonts/Avenir Next.ttc",
                         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if os.path.exists(p)), None)


def font(size, idx=5):
    if SANS is None:
        return ImageFont.load_default()
    return ImageFont.truetype(SANS, size, index=idx if SANS.endswith(".ttc") else 0)


def book(cover):
    """Cover with a spine shade on the left edge, as a printed book seen face-on."""
    im = Image.open(cover).convert("RGB").resize((CW, CH), Image.LANCZOS)
    shade = Image.new("L", (CW, CH), 0)
    d = ImageDraw.Draw(shade)
    for x in range(22):   # dark crease near the spine, fading to the right
        d.line([(x, 0), (x, CH)], fill=int(70 * (1 - x / 22) ** 1.6))
    im.paste(Image.new("RGB", (CW, CH), (40, 40, 40)), (0, 0), shade)
    return im


def main():
    page = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(page)
    title = "Books made with claudex-book-agent"
    tf = font(54, 0)
    d.text(((W - d.textlength(title, font=tf)) / 2, 80), title, font=tf, fill=(24, 24, 24))
    sub = "One published book and five sample covers for fictional AI, agent, and LLM repositories"
    sf = font(25, 5)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 158), sub, font=sf, fill=(100, 100, 100))
    cf = font(22, 2)
    for i, (key, caption) in enumerate(COVERS):
        x, y = X0[i % 2], TOP + (i // 2) * ROW
        shadow = Image.new("L", (W, H), 0)
        ImageDraw.Draw(shadow).rectangle((x + 10, y + 18, x + CW + 10, y + CH + 18), fill=120)
        shadow = shadow.filter(ImageFilter.GaussianBlur(18))
        page.paste(Image.new("RGB", (W, H), (120, 115, 108)), (0, 0), shadow)
        page.paste(book(f"../covers/{key}.png"), (x, y))
        d = ImageDraw.Draw(page)
        color = (196, 0, 40) if i == 0 else (110, 110, 110)
        d.text((x + (CW - d.textlength(caption, font=cf)) / 2, y + CH + 38), caption, font=cf, fill=color)
    page.save("../shelf.png", optimize=True)
    print("wrote ../shelf.png", page.size)


if __name__ == "__main__":
    main()
