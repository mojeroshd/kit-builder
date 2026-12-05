#!/usr/bin/env python3
"""E14 thumbnail typeset — E13 route: NotoSansDisplay-Black, white fill,
black stroke (size//10), fit from 150pt down to max_width, line height
1.04x, top margin 34px, exact 1280x720 JPG q92."""
from PIL import Image, ImageDraw, ImageFont
import os

FONT = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
FLOW = os.path.expanduser("~/workspace/studio-work/runtime/e14/package/flow")
OUT = os.path.expanduser("~/workspace/studio-work/runtime/e14/package")

JOBS = [
    ("Gold_vault_interior_with_coins_8932e14d.jpg", ["DOWN TO", "$41,340,181"], "center", 1000, "T1.jpg"),
    ("Exchanging_gold_coin_at_counter_e7d307c0.jpg", ["THE NOTE", "NEVER DIED"], "left", 700, "T2.jpg"),
    ("Depositors_waiting_outside_close#U2026_db24d716.jpg", ["SUSPENDED", "NOT FAILED"], "right", 700, "T3.jpg"),
]
W, H, TOP, SIDE = 1280, 720, 34, 36

def fit(draw, lines, maxw):
    size = 150
    while size > 10:
        f = ImageFont.truetype(FONT, size)
        sw = size // 10
        if all(draw.textbbox((0,0), t, font=f, stroke_width=sw)[2] <= maxw for t in lines):
            return f, size, sw
        size -= 2
    raise SystemExit("no fit")

for src, lines, anchor, maxw, outname in JOBS:
    im = Image.open(os.path.join(FLOW, src)).convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f, size, sw = fit(d, lines, maxw)
    widths = [d.textbbox((0,0), t, font=f, stroke_width=sw)[2] for t in lines]
    block_w = max(widths)
    if anchor == "center":
        x0 = (W - block_w) / 2
    elif anchor == "left":
        x0 = SIDE
    else:
        x0 = W - SIDE - block_w
    y = TOP
    for t, tw in zip(lines, widths):
        if anchor == "center":
            x = (W - tw) / 2
        elif anchor == "left":
            x = x0
        else:
            x = W - SIDE - tw
        d.text((x, y), t, font=f, fill=(255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0))
        y += size * 1.04
    out = os.path.join(OUT, outname)
    im.save(out, "JPEG", quality=92)
    print(outname, "size", size, "bytes", os.path.getsize(out), "from", src)
    for s, name in ((320, "320"), (160, "160")):
        im.resize((s, int(s * 9 / 16)), Image.LANCZOS).save(os.path.join(OUT, f"{outname[:-4]}-{name}.jpg"), "JPEG", quality=90)
print("done")
