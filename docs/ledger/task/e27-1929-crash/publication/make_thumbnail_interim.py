#!/usr/bin/env python3
"""E27 interim thumbnail typeset (E26 interim method): period photo
full-bleed, bold yellow text with black outline, 1280x720.
Split: Mitchell portrait (e27-001-n101, Commons PD) left, 1929 NYSE
crowd (e27-082-c002, Commons PD) right — packaging.md concept.
Text: SUNSHINE CHARLIE'S CRASH (owner-approved thumbnail text)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).parent / "thumbnail-interim.jpg"
W, H = 1280, 720
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def cover(im, w, h, fx=0.5, fy=0.35):
    scale = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)))
    x = round((im.width - w) * fx)
    y = round((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


left = cover(Image.open(ROOT / "runtime/e27/assets/e27-001-n101.jpg")
             .convert("RGB"), 560, H, fx=0.5, fy=0.15)
right = cover(Image.open(ROOT / "runtime/e27/assets/e27-082-c002.jpg")
              .convert("RGB"), W - 560, H, fx=0.5, fy=0.4)
canvas = Image.new("RGB", (W, H))
canvas.paste(left, (0, 0))
canvas.paste(right, (560, 0))
d = ImageDraw.Draw(canvas)
d.rectangle([556, 0, 564, H], fill=(10, 10, 10))

lines = ["SUNSHINE", "CHARLIE'S CRASH"]
size = 150
while size > 40:
    font = ImageFont.truetype(FONT, size)
    if all(d.textlength(s, font=font) <= W - 48 for s in lines):
        break
    size -= 4
y = H - 24 - 2 * int(size * 1.08)
for s in lines:
    w = d.textlength(s, font=font)
    d.text(((W - w) / 2, y), s, font=font, fill=(255, 196, 0),
           stroke_width=max(4, size // 16), stroke_fill=(0, 0, 0))
    y += int(size * 1.08)
canvas.save(OUT, quality=90)
print(OUT, canvas.size, "font", size)
