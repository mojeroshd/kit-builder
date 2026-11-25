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
full-image coordinates. A human still eyeballs the numbers at pool stage;
the gate's job is that the comparison exists at all.

v2.9 (harvest-7 fix round 2, items 7/8): the result also
records measurement provenance (source file sha256, region,
tool id) so band-fit can verify the block was measured from
the bound asset; the line count and line pitch (band-fit caps
its margin at half a pitch — audit-5 B-F1); a widow line the
mass floor dropped rejoins the block when it sits within
~1.6 pitches of the block's edge (audit-3 #10); isolated
speckle pixels are removed and near-solid scan-border strips
excluded before projection (audit-5 B-F6 — speckle used to
widen the block to the whole page, and the v2.7 claim that
errors "can only widen" was false: speckle also NARROWED a
side, and a stamp overlapping the text can still pull the
block; that residual stays a human-eyeball item); and when a
region is given, ink touching the region's edge is reported
as "region_edge_ink" with a CLI warning — the region may be
slicing text (audit-5 B-F4).

Usage: measure_text_block.py IMAGE.png [--region X0,Y0,X1,Y1]
Prints the JSON text_block on stdout.
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

from PIL import Image

INK_DROP = 40        # luminance levels below the paper tone
ROW_FLOOR = 0.01     # ink fraction for a row to count as ink
COL_FLOOR = 0.03     # ink fraction (of ink rows) for a column
GAP_FRAC = 0.015     # gaps smaller than this join segments
MASS_FLOOR = 0.05    # segments under this ink-mass share drop
FRAME = 0.0075       # ignored outer frame (scan borders)
BORDER_FRAC = 0.80   # a row/col >= 80% ink at an edge = border
BORDER_CAP = 0.06    # border strips excluded up to 6% per side
WIDOW_PITCHES = 1.6  # a dropped line this close rejoins (v2.9)
TOOL_ID = "measure_text_block/2.9"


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
    source_sha256 = hashlib.sha256(
        Path(path).read_bytes()).hexdigest()
    im = Image.open(path).convert("L")
    w, h = im.size
    full_w, full_h = w, h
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
    # Ink pixels inside the frame, speckle removed (v2.9,
    # B-F6): a pixel with no ink neighbour is a scan speck,
    # not text — unfiltered, dense speckle widened the block
    # to the whole page.
    raw = set()
    for y in range(fy, h - fy):
        for x in range(fx, w - fx):
            if px[x, y] < thresh:
                raw.add((x, y))
    ink = set()
    for (x, y) in raw:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (dx or dy) and (x + dx, y + dy) in raw:
                    ink.add((x, y))
                    break
            else:
                continue
            break
    col_ink = [0] * w
    row_ink = [0] * h
    for (x, y) in ink:
        col_ink[x] += 1
        row_ink[y] += 1
    # Scan-frame strokes are removed from the ink itself
    # (v2.9, B-F6): a near-solid row/column run at an edge
    # (a border stroke is ~100% ink along its length, which
    # no text row or column is) otherwise becomes the
    # measured block — and its cross-strokes push every row
    # of the page over the ink floor, diluting the rest.
    span_w, span_h = max(w - 2 * fx, 1), max(h - 2 * fy, 1)
    cap_x, cap_y = int(w * BORDER_CAP), int(h * BORDER_CAP)
    border_rows, border_cols = set(), set()
    y = fy
    while y < h - fy and row_ink[y] >= BORDER_FRAC * span_w \
            and y - fy < cap_y:
        border_rows.add(y)
        y += 1
    y = h - fy - 1
    while y >= fy and row_ink[y] >= BORDER_FRAC * span_w \
            and (h - fy - 1) - y < cap_y:
        border_rows.add(y)
        y -= 1
    x = fx
    while x < w - fx and col_ink[x] >= BORDER_FRAC * span_h \
            and x - fx < cap_x:
        border_cols.add(x)
        x += 1
    x = w - fx - 1
    while x >= fx and col_ink[x] >= BORDER_FRAC * span_h \
            and (w - fx - 1) - x < cap_x:
        border_cols.add(x)
        x -= 1
    if border_rows or border_cols:
        ink = {(x, y) for (x, y) in ink
               if y not in border_rows and x not in border_cols}
        col_ink = [0] * w
        row_ink = [0] * h
        for (x, y) in ink:
            col_ink[x] += 1
            row_ink[y] += 1
    total = sum(row_ink)
    if not total:
        raise ValueError("no ink found — not a document page?")
    row_flags = [c / w >= ROW_FLOOR for c in row_ink]
    all_row_segs = _segments(row_flags, int(h * GAP_FRAC))
    row_segs = [(a, b) for a, b in all_row_segs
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
    # Widow re-inclusion (v2.9, audit-3 #10): a short final
    # line falls under the mass floor and the measured block
    # silently ends one line early. A dropped segment rejoins
    # when it sits within WIDOW_PITCHES line pitches of the
    # block's edge and its ink overlaps the block's columns.
    if len(row_segs) >= 2:
        starts = [a for a, _ in row_segs]
        pitch = statistics.median(
            [b - a for a, b in zip(starts, starts[1:])])
        kept = list(row_segs)
        for seg in all_row_segs:
            if seg in kept:
                continue
            gap = min(abs(seg[0] - max(b for _, b in kept)),
                      abs(min(a for a, _ in kept) - seg[1]))
            if gap > WIDOW_PITCHES * pitch:
                continue
            xs = [x for (x, y) in ink if seg[0] <= y <= seg[1]]
            if xs and min(xs) <= x1 and max(xs) >= x0:
                kept.append(seg)
        if len(kept) != len(row_segs):
            row_segs = sorted(kept)
            y0 = min(a for a, _ in row_segs)
            y1 = max(b for _, b in row_segs)
    # Line count from a FINE row segmentation (v2.9): the
    # block segmentation merges tightly-leaded lines into
    # one segment, so lines are counted on ink rows inside
    # the final span with a small gap, and the pitch is the
    # median start-to-start distance.
    fine = _segments([row_ink[y] >= max(2, int(0.005 * w))
                      for y in range(y0, y1 + 1)],
                     max(2, int(h * 0.004)))
    lines = max(1, len(fine))
    if lines >= 2:
        starts = [a for a, _ in fine]
        pitch_px = statistics.median(
            [b - a for a, b in zip(starts, starts[1:])])
    else:
        pitch_px = (y1 - y0 + 1) / lines
    out = {"x0": round((ox + x0) / full_w, 4),
           "y0": round((oy + y0) / full_h, 4),
           "x1": round((ox + x1 + 1) / full_w, 4),
           "y1": round((oy + y1 + 1) / full_h, 4),
           "lines": lines,
           "line_pitch": round(pitch_px / full_h, 5),
           "line_pitch_x": round(pitch_px / full_w, 5),
           "source_sha256": source_sha256,
           "region": list(region) if region else None,
           "tool": TOOL_ID}
    if region:
        edges = []
        band = 3
        if any(row_ink[y] / w >= ROW_FLOOR
               for y in range(fy, min(fy + band, h))):
            edges.append("top")
        if any(row_ink[y] / w >= ROW_FLOOR
               for y in range(max(h - fy - band, 0), h - fy)):
            edges.append("bottom")
        if any(col_ink[x] / h >= COL_FLOOR
               for x in range(fx, min(fx + band, w))):
            edges.append("left")
        if any(col_ink[x] / h >= COL_FLOOR
               for x in range(max(w - fx - band, 0), w - fx)):
            edges.append("right")
        if edges:
            out["region_edge_ink"] = edges
    return out


if __name__ == "__main__":
    region = None
    if "--region" in sys.argv:
        i = sys.argv.index("--region")
        region = tuple(float(x) for x in sys.argv[i + 1].split(","))
    block = measure(Path(sys.argv[1]), region)
    if block.get("region_edge_ink"):
        print(f"WARNING: ink touches the region edge "
              f"({', '.join(block['region_edge_ink'])}) — the "
              f"region may be slicing text (audit-5 B-F4)",
              file=sys.stderr)
    print(json.dumps(block))
