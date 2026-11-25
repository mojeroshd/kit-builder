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

v2.10 (lab fix round): an aligned word-space channel can
split one column into two segments and the continuation
segment loses the dominant-mass contest, truncating the
block mid-line (F-MEASURE-1: x1=0.5799 against ink to
0.7941); a neighbouring segment now rejoins the block when
the gap is narrower than a plausible gutter and at least
half the block's lines continue into it, recorded as
"extent_corrected". And a block whose own edge runs into
the region edge where ink continues is marked "partial"
with the sliced edges (F-MEASURE-2) — the validator refuses
partial blocks, so a sliced measurement can no longer bind
bands as if it were whole.

Usage: measure_text_block.py IMAGE.png [--region X0,Y0,X1,Y1]
Prints the JSON text_block on stdout.
"""
from __future__ import annotations

import bisect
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
CHANNEL_MERGE_FRAC = 0.025  # widest blank gap that is still a
# word-space channel inside one column, not a gutter (v2.10)
TOOL_ID = "measure_text_block/2.10"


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
    all_col_segs = _segments(col_flags, int(w * GAP_FRAC))
    col_segs = [(a, b) for a, b in all_col_segs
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
    # Same-column merge (v2.10, lab F-MEASURE-1): column
    # segmentation can split ONE column at an aligned
    # word-space channel — a narrow blank stripe where the
    # lines' spaces happen to line up. The continuation
    # segment then loses the dominant-mass contest and the
    # block silently ends mid-line: on the SEC report's p.5
    # footnote this tool returned x1=0.5799 against per-line
    # ink to 0.7941, and on p.118 item 2, x1=0.6697 against
    # ink to 0.7648 (both reproduced in the fix round). A
    # neighbouring segment rejoins the block when BOTH hold:
    # the gap is narrower than any plausible gutter
    # (CHANNEL_MERGE_FRAC of the width — wider than the
    # segment join, far narrower than a text gutter), and at
    # least half of the block's own fine lines carry ink in
    # it (the same lines continuing, not another column's
    # text). The merge is recorded as extent_corrected; a
    # genuine two-column page keeps the documented
    # dominant-column behaviour.
    _pre_merge = (x0, x1)
    _line_cols = [[0] * w for _ in fine]
    _starts = [a for a, _ in fine]
    for (ix, iy) in ink:
        _li = bisect.bisect_right(_starts, iy - y0) - 1
        if 0 <= _li < len(fine) and iy - y0 <= fine[_li][1]:
            _line_cols[_li][ix] += 1

    def _lines_continue(a, b):
        if not fine:
            return False
        hits = sum(1 for lc in _line_cols if any(lc[a:b + 1]))
        return hits * 2 >= len(fine)

    _changed = True
    while _changed:
        _changed = False
        for (a, b) in all_col_segs:
            if a >= x0 and b <= x1:
                continue
            gap = (a - x1) if a > x1 else (x0 - b)
            if gap > int(w * CHANNEL_MERGE_FRAC):
                continue
            if not _lines_continue(a, b):
                continue
            x0, x1 = min(x0, a), max(x1, b)
            _changed = True
    extent_corrected = None
    if (x0, x1) != _pre_merge:
        extent_corrected = {
            "from": [round((ox + _pre_merge[0]) / full_w, 4),
                     round((ox + _pre_merge[1] + 1) / full_w, 4)],
            "to": [round((ox + x0) / full_w, 4),
                   round((ox + x1 + 1) / full_w, 4)]}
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
    if extent_corrected is not None:
        out["extent_corrected"] = extent_corrected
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
            # Partial verdict (v2.10, lab F-MEASURE-2): ink at
            # a region edge is a warning; the block is PARTIAL
            # when its OWN edge runs into that region edge —
            # the region sliced text the block covers, so the
            # block's edge is the region's, not the text's,
            # and the block must not bind bands (the validator
            # refuses it). Ink at an edge the block does not
            # reach is other text and leaves the block whole.
            sliced = []
            if "left" in edges \
                    and out["x0"] <= region[0] + 0.005:
                sliced.append("left")
            if "right" in edges \
                    and out["x1"] >= region[2] - 0.005:
                sliced.append("right")
            if "top" in edges \
                    and out["y0"] <= region[1] + 0.005:
                sliced.append("top")
            if "bottom" in edges \
                    and out["y1"] >= region[3] - 0.005:
                sliced.append("bottom")
            if sliced:
                out["partial"] = True
                out["partial_edges"] = sliced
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
    if block.get("partial"):
        print(f"WARNING: the measured block is PARTIAL — "
              f"the region slices its text on the "
              f"{', '.join(block['partial_edges'])} edge(s); "
              f"the block must not bind bands — re-measure "
              f"with a region that does not cut text "
              f"(v2.10, lab F-MEASURE-2)", file=sys.stderr)
    print(json.dumps(block))
