#!/usr/bin/env python3
"""Measure a document image's text block (v2.7, Group D4).

The band-fit gate compares a DocPage highlight band against
the asset's measured text block — the rectangle the page's
main printed text actually occupies. This tool measures it at
pool stage by ink projection with block segmentation:

  * ink = pixels significantly darker than the page's modal
    luminance (the paper); the outer 0.75% frame is ignored
    (scan borders and edge shadow live there);
  * ink rows/columns group into segments across small gaps;
    segments carrying < 5% of the ink mass (page numbers,
    running heads, footer specks) are dropped;
  * the text block is the bounding box of what remains — for
    a multi-column page, the dominant column block (largest
    ink mass), since a band highlights one passage.

The result is asset-normalized {x0, y0, x1, y1} for the pool
record's text_block field: the block OF THE PASSAGE the
asset's band will highlight (the pool record already binds
the asset to its narration line — the passage is that line's
printed text). A band highlights a passage, not the whole
page, so when the passage is part of a larger page, scope the
measurement with --region X0,Y0,X1,Y1 (asset-normalized) —
the block is measured inside the region and reported in
full-image coordinates. Faint print can only widen the block
slightly, which widens what the band must cover — the safe
direction. A human still eyeballs the numbers at pool stage;
the gate's job is that the comparison exists at all.

Usage: measure_text_block.py IMAGE.png [--region X0,Y0,X1,Y1]
Prints the JSON text_block on stdout.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

INK_DROP = 40        # luminance levels below the paper tone
ROW_FLOOR = 0.01     # ink fraction for a row to count as ink
COL_FLOOR = 0.03     # ink fraction (of ink rows) for a column
GAP_FRAC = 0.015     # gaps smaller than this join segments
MASS_FLOOR = 0.05    # segments under this ink-mass share drop
FRAME = 0.0075       # ignored outer frame (scan borders)


def _segments(flags, gap):
    segs, start = [], None
    blanks = 0
    for i, f in enumerate(flags):
        if f:
            if start is None:
                start = i
            blanks = 0
        elif start is not None:
            blanks += 1
            if blanks > gap:
                segs.append((start, i - blanks))
                start = None
    if start is not None:
        segs.append((start, len(flags) - 1 - blanks))
    return segs


def measure(path, region=None):
    im = Image.open(path).convert("L")
    w, h = im.size
    ox, oy = 0, 0
    if region:
        rx0, ry0, rx1, ry1 = region
        ox, oy = int(rx0 * w), int(ry0 * h)
        im = im.crop((ox, oy, int(rx1 * w), int(ry1 * h)))
        w, h = im.size
    px = im.load()
    hist = im.histogram()
    paper = max(range(256), key=lambda i: hist[i])
    thresh = paper - INK_DROP
    fx, fy = int(w * FRAME), int(h * FRAME)
    col_ink = [0] * w
    row_ink = [0] * h
    for y in range(fy, h - fy):
        for x in range(fx, w - fx):
            if px[x, y] < thresh:
                col_ink[x] += 1
                row_ink[y] += 1
    total = sum(row_ink)
    if not total:
        raise ValueError("no ink found — not a document page?")
    row_flags = [c / w >= ROW_FLOOR for c in row_ink]
    row_segs = [(a, b) for a, b in _segments(row_flags, int(h * GAP_FRAC))
                if sum(row_ink[a:b + 1]) >= MASS_FLOOR * total]
    if not row_segs:
        raise ValueError("no dominant text rows found")
    y0 = min(a for a, _ in row_segs)
    y1 = max(b for _, b in row_segs)
    n_rows = y1 - y0 + 1
    col_flags = [col_ink[x] / n_rows >= COL_FLOOR for x in range(w)]
    col_segs = [(a, b) for a, b in _segments(col_flags, int(w * GAP_FRAC))
                if sum(col_ink[a:b + 1]) >= MASS_FLOOR * total]
    if not col_segs:
        raise ValueError("no dominant text columns found")
    # Dominant column block = largest ink mass.
    x0, x1 = max(col_segs,
                 key=lambda s: sum(col_ink[s[0]:s[1] + 1]))
    full_w, full_h = Image.open(path).size
    return {"x0": round((ox + x0) / full_w, 4),
            "y0": round((oy + y0) / full_h, 4),
            "x1": round((ox + x1 + 1) / full_w, 4),
            "y1": round((oy + y1 + 1) / full_h, 4)}


if __name__ == "__main__":
    region = None
    if "--region" in sys.argv:
        i = sys.argv.index("--region")
        region = tuple(float(x) for x in sys.argv[i + 1].split(","))
    print(json.dumps(measure(Path(sys.argv[1]), region)))
