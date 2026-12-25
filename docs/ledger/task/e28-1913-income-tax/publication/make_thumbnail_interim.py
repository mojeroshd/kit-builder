#!/usr/bin/env python3
"""E28 interim thumbnail (E27 interim method): Hull portrait (p072,
Commons PD) left, Broadway/Wall Street 1913 (p036, Commons PD) right,
bold yellow ONLY 1% with black outline, 1280x720."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).parent / "thumbnail-interim.jpg"
W, H = 1280, 720
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def cover(im, w, h, fx=0.5, fy=0.35):
    im = im.crop((int(im.width * 0.04), int(im.height * 0.05),
                  int(im.width * 0.97), int(im.height * 0.97)))
    scale = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)))
    x = round((im.width - w) * fx); y = round((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))
left = cover(Image.open(ROOT / "runtime/e28/assets/p072.jpg").convert("RGB"), 560, H, fy=0.12)
right = cover(Image.open(ROOT / "runtime/e28/assets/p036.jpg").convert("RGB"), W - 560, H, fy=0.4)
canvas = Image.new("RGB", (W, H)); canvas.paste(left, (0, 0)); canvas.paste(right, (560, 0))
d = ImageDraw.Draw(canvas); d.rectangle([556, 0, 564, H], fill=(10, 10, 10))
line = "ONLY 1%"; size = 260
while size > 40 and d.textlength(line, font=ImageFont.truetype(FONT, size)) > W - 48:
    size -= 4
font = ImageFont.truetype(FONT, size)
w = d.textlength(line, font=font)
d.text(((W - w) / 2, H - 30 - int(size * 1.08)), line, font=font,
       fill=(255, 196, 0), stroke_width=max(4, size // 16), stroke_fill=(0, 0, 0))
canvas.save(OUT, quality=90)
print(OUT, canvas.size, "font", size)
