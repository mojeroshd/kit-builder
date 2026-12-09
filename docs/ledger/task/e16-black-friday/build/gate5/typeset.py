#!/usr/bin/env python3
"""E16 thumbnail typeset — E13/E14/E15 route: NotoSansDisplay-Black,
white fill, black stroke (size//10), fit from 150pt down to max_width,
line height 1.04x, top margin 34px, exact 1280x720 JPG q92.

One deviation, glyph coverage only: NotoSansDisplay-Black has no
U+2192 (→). Pair 2's line "162½ → 133" is drawn in segments — the
digits in the standing font, the arrow in DejaVuSans-Bold at the
same size and stroke — so the specified text is exact and the
weight matches at thumbnail scale.

Picks (viewed at full size; record in the packet's
titles-and-thumbnails.md):
  pair 1 Brokers_crowding_New_York_Gold_c599a5f5.jpg
  pair 2 Treasury_vault_door_opening_945b8d7d.jpg
  pair 3 Financiers_facing_each_other_ove#U2026_00376f45.jpg
         (max_width 470: the two heads fill the top of every
         financiers frame; 470 is the widest block that keeps
         both faces clear — verified on the rendered file)
"""
from PIL import Image, ImageDraw, ImageFont
import os

FONT = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
ARROW_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FLOW = os.path.expanduser("~/workspace/studio-work/runtime/e16/package/flow")
OUT = os.path.expanduser("~/workspace/studio-work/runtime/e16/package")

# (flow filename, lines, anchor, max_width, output name)
PICKS = [
    ("Brokers_crowding_New_York_Gold_c599a5f5.jpg",
     ["15 MILLION", "AGAINST 100 MILLION"], "center", 1000, "T1.jpg"),
    ("Treasury_vault_door_opening_945b8d7d.jpg",
     ["162½ → 133", "IN 15 MINUTES"], "left", 820, "T2.jpg"),
    ("Financiers_facing_each_other_ove#U2026_00376f45.jpg",
     ["THE LETTER", "THAT BROKE IT"], "center", 470, "T3.jpg"),
]

W, H, TOP, SIDE = 1280, 720, 34, 36


def segments(line):
    """Split a line into (text, font_path) runs on the arrow glyph."""
    if "→" not in line:
        return [(line, FONT)]
    out = []
    parts = line.split("→")
    for i, p in enumerate(parts):
        if p:
            out.append((p, FONT))
        if i < len(parts) - 1:
            out.append(("→", ARROW_FONT))
    return out


def line_width(draw, line, size, sw):
    total = 0
    for text, fp in segments(line):
        f = ImageFont.truetype(fp, size)
        total += draw.textbbox((0, 0), text, font=f, stroke_width=sw)[2]
    return total


def fit(draw, lines, maxw):
    size = 150
    while size > 10:
        sw = size // 10
        if all(line_width(draw, t, size, sw) <= maxw for t in lines):
            return size, sw
        size -= 2
    raise SystemExit("no fit")


def draw_line(draw, line, x, y, size, sw):
    for text, fp in segments(line):
        f = ImageFont.truetype(fp, size)
        draw.text((x, y), text, font=f, fill=(255, 255, 255),
                  stroke_width=sw, stroke_fill=(0, 0, 0))
        x += draw.textbbox((0, 0), text, font=f, stroke_width=sw)[2]
    return x


for src, lines, anchor, maxw, outname in PICKS:
    im = Image.open(os.path.join(FLOW, src)).convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    size, sw = fit(d, lines, maxw)
    widths = [line_width(d, t, size, sw) for t in lines]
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
        draw_line(d, t, x, y, size, sw)
        y += size * 1.04
    out = os.path.join(OUT, outname)
    im.save(out, "JPEG", quality=92)
    print(outname, "size", size, "bytes", os.path.getsize(out), "from", src)
    for s, name in ((320, "320"), (160, "160")):
        im.resize((s, int(s * 9 / 16)), Image.LANCZOS).save(
            os.path.join(OUT, f"{outname[:-4]}-{name}.jpg"), "JPEG", quality=90)
print("done")
