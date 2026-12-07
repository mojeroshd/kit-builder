#!/usr/bin/env python3
"""E15 thumbnail typeset — E13/E14 route: NotoSansDisplay-Black, white
fill, black stroke (size//10), fit from 150pt down to max_width, line
height 1.04x, top margin 34px, exact 1280x720 JPG q92.

Fill PICKS with the three chosen Google Flow filenames (one per pair,
from runtime/e15/package/flow/) before running; the plan (lines,
anchor, max_width) is build/gate5/titles-and-thumbnails.md."""
from PIL import Image, ImageDraw, ImageFont
import os
import sys

FONT = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
FLOW = os.path.expanduser("~/workspace/studio-work/runtime/e15/package/flow")
OUT = os.path.expanduser("~/workspace/studio-work/runtime/e15/package")

# (flow filename, lines, anchor, max_width, output name)
PICKS = [
    ("PICK1.jpg", ["18,000", "EXAMINED"], "center", 1000, "T1.jpg"),
    ("PICK2.jpg", ["THE LICENSE", "WAS THE PASS MARK"], "left", 800, "T2.jpg"),
    ("PICK3.jpg", ["READ ALOUD", "NEVER SEEN"], "right", 700, "T3.jpg"),
]
if len(sys.argv) == 4:  # optional: three picked filenames, in pair order
    PICKS = [(sys.argv[i + 1], *rest) for i, (_, *rest) in enumerate(PICKS)]

W, H, TOP, SIDE = 1280, 720, 34, 36

def fit(draw, lines, maxw):
    size = 150
    while size > 10:
        f = ImageFont.truetype(FONT, size)
        sw = size // 10
        if all(draw.textbbox((0, 0), t, font=f, stroke_width=sw)[2] <= maxw for t in lines):
            return f, size, sw
        size -= 2
    raise SystemExit("no fit")

for src, lines, anchor, maxw, outname in PICKS:
    im = Image.open(os.path.join(FLOW, src)).convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f, size, sw = fit(d, lines, maxw)
    widths = [d.textbbox((0, 0), t, font=f, stroke_width=sw)[2] for t in lines]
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
