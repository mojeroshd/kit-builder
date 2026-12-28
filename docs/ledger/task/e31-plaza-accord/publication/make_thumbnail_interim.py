#!/usr/bin/env python3
"""E31 interim thumbnail: burning Anacostia camp (c050, NARA PD) left,
Bonus Army Capitol crowd (c027, Commons PD) right, THE PLAZA TRAP, 1280x720."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).parent / "thumbnail-interim.jpg"
W, H = 1280, 720
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def cover(im, w, h, fx=0.5, fy=0.35):
    scale = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)))
    x = round((im.width - w) * fx); y = round((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))
left = cover(Image.open(ROOT / "runtime/e31/assets/c002.jpg").convert("RGB"), 640, H, fy=0.4)
right = cover(Image.open(ROOT / "runtime/e31/assets/c102.jpg").convert("RGB"), W - 640, H, fy=0.3)
canvas = Image.new("RGB", (W, H)); canvas.paste(left, (0, 0)); canvas.paste(right, (640, 0))
d = ImageDraw.Draw(canvas); d.rectangle([636, 0, 644, H], fill=(10, 10, 10))
line = "THE PLAZA TRAP"; size = 240
while size > 40 and d.textlength(line, font=ImageFont.truetype(FONT, size)) > W - 48:
    size -= 4
font = ImageFont.truetype(FONT, size)
w = d.textlength(line, font=font)
d.text(((W - w) / 2, H - 30 - int(size * 1.08)), line, font=font,
       fill=(255, 196, 0), stroke_width=max(4, size // 16), stroke_fill=(0, 0, 0))
canvas.save(OUT, quality=90)
print(OUT, canvas.size, "font", size)
