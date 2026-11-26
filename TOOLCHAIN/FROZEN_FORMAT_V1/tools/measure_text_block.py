#!/usr/bin/env python3
"""Measure a document image's text block (v2.7, Group D4).

The band-fit gate compares a DocPage highlight band against
the asset's measured text block — the rectangle the page's
main printed text actually occupies. This tool measures it at
pool stage. A band highlights a passage, not the whole page,
so when the passage is part of a larger page, scope the
measurement with --region X0,Y0,X1,Y1 (asset-normalized) —
the block is measured inside the region and reported in
full-image coordinates. The result is asset-normalized
{x0, y0, x1, y1} for the pool record's text_block field,
plus measurement provenance (source sha256, region, tool
id), the line count and line pitch, and — since v2.11 —
the line-box inventory the ingest completeness check
judges coverage against (check_ingest_completeness, below).

v2.11 (Class G — shared ink measurement): the derivation is
rebuilt on connected ink components, after the v2.10
projection machinery failed three audited ways (harvest-9
items 27/28/29):

  * Extents and line membership derive from connected ink
    components grouped by line row. Rows group into runs at
    the page's own pitch; the block is the largest-mass run
    and ALL its rows are block rows — there is no per-segment
    mass floor (the floor, scaled by the crop, is what
    collapsed an enclosing region's extent to a sliver of
    the text it enclosed: item 28's shape) and no
    majority-continuation rule (the rule that truncated the
    minority-long-line page at 0.55 against ink to ~0.88:
    item 27's other face).
  * A cross-channel merge happens only across a channel
    that is not a PERSISTENT whitespace gutter: a channel
    blank in every block row whose width exceeds
    CHANNEL_GAP_SCALE x the page's own word-gap scale (the
    median gap between words, words formed at the letter-gap
    scale of the component heights). The old absolute
    CHANNEL_MERGE_FRAC and the _lines_continue majority rule
    are deleted — the two harvest repros need opposite
    answers at similar absolute widths, and scale is the
    distinguisher. Column candidates are the block split at
    gutters; the block is the dominant candidate. THREE OR
    MORE substantial candidates are an aligned form/table —
    genuinely ambiguous — and the measurement REFUSES
    (MeasureRefused; the CLI prints REFUSED and exits 3)
    rather than silently merging or silently picking.
  * Page furniture — frames and table rules, including
    rules touching ascenders — is excluded from the ink
    BEFORE components are derived: a pixel in a horizontal
    or vertical run of at least FURNITURE_RUN_FRAC of the
    crop dimension is furniture, not glyph. Components far
    taller than the page's typical component (stamps,
    photographs, frame bars the run test missed) are
    figure-class: they get a line box for completeness but
    never join a text row or the extent.
  * Partial/edge status derives from the same ink evidence
    in ONE place — this module. A block edge is partial
    when ink exists in the FRAME STRIP itself (the border
    the measurement cannot see into) within the block's
    span and the block's edge reaches the frame's inner
    boundary: a sliced glyph leaves ink in the strip, a
    glyph that merely starts near the edge does not. The
    v2.10 second derivation (the validator re-deriving with
    its own FRAME-vs-tolerance constant, which regions
    wider than ~0.667 of the image could never satisfy) is
    deleted; the validator consumes sliced_edges() below
    and the measurer's recorded evidence only. A region is
    ALWAYS recorded: no --region records the whole image
    [0.0, 0.0, 1.0, 1.0] and the derivation always runs.

The ingest completeness check (Class G's owned deliverable,
consumed by Class I): check_ingest_completeness(path,
block) re-derives the ink with the SAME extraction and
verifies every ink pixel lies inside some recorded
line_boxes entry — a pool record whose boxes under-cover
the page's ink is not a measurement of that page. It
detects under-coverage only; an over-broad box passes it
(the control plan's named residual).

Usage: measure_text_block.py IMAGE.png [--region X0,Y0,X1,Y1]
       measure_text_block.py IMAGE.png --completeness BLOCK.json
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
FRAME = 0.0075       # ignored outer frame (scan borders)
BORDER_FRAC = 0.80   # a row/col >= 80% ink at an edge = border
BORDER_CAP = 0.06    # border strips excluded up to 6% per side
FURNITURE_RUN_FRAC = 0.25  # a straight ink run at least this
# fraction of the crop dimension is furniture, not glyph
WORD_JOIN_FRAC = 0.35  # components closer than this x the
# median component height are letters of one word
CHANNEL_GAP_SCALE = 2.5  # a persistent channel wider than
# this x the page's word-gap scale is a gutter
MASS_FLOOR = 0.05    # a column candidate under this share of
# the block's ink is not substantial
FIGURE_HEIGHT_SCALE = 2.5  # a component taller than this x
# the median component height is figure-class
RUN_GAP_PITCHES = 2.2  # rows further apart than this x the
# median pitch start a new run
TOOL_ID = "measure_text_block/2.11"


class MeasureRefused(ValueError):
    """The page's ink is genuinely ambiguous (an aligned
    form/table): no single text block can be derived, and a
    confident wrong answer is worse than a refusal. A human
    scopes the passage with --region or measures by hand."""


def _extract_ink(im):
    """The ONE ink extraction (measure + completeness):
    returns (measured, strip, furniture_px, w, h) — ink pixel
    sets in crop coordinates: `measured` inside the FRAME,
    `strip` inside the frame border itself (the partial
    derivation's evidence), after speckle removal, scan-
    border strip exclusion and furniture stripping."""
    w, h = im.size
    px = im.load()
    hist = im.histogram()
    paper = max(range(256), key=lambda i: hist[i])
    thresh = paper - INK_DROP
    fx, fy = int(w * FRAME), int(h * FRAME)
    raw = set()
    for y in range(h):
        for x in range(w):
            if px[x, y] < thresh:
                raw.add((x, y))
    # Speckle removal (v2.9, B-F6; strengthened v2.11): a
    # pixel with fewer than TWO ink neighbours is scan
    # noise, peeled twice. The v2.9 rule (any neighbour)
    # let ~8% of a heavy speckle field survive as touching
    # pairs/triples — enough for the component machinery to
    # bridge text rows through speckle rows and widen the
    # block to the speckle field. A real stroke pixel sits
    # in a stroke: along-stroke it has at least two
    # neighbours; a random cluster cannot sustain two
    # neighbours per pixel through two peels.
    ink = raw
    for _peel in range(2):
        support = {}
        for (x, y) in ink:
            n = 0
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if (dx or dy) and (x + dx, y + dy) in ink:
                        n += 1
            support[(x, y)] = n
        ink = {p for p in ink if support[p] >= 2}
        if not ink:
            break
    col_ink = [0] * w
    row_ink = [0] * h
    for (x, y) in ink:
        if fx <= x < w - fx and fy <= y < h - fy:
            col_ink[x] += 1
            row_ink[y] += 1
    # Scan-border strips (v2.9, B-F6): a near-solid row/col
    # run at an edge is a border stroke, not text.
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
    # Furniture stripping: a pixel in a horizontal or
    # vertical run of at least FURNITURE_RUN_FRAC of the
    # crop dimension belongs to a frame or a table rule.
    # Runs are computed on maximal ink runs per row/column;
    # glyph strokes are never this long.
    furniture = set()
    rows = {}
    cols = {}
    for (x, y) in ink:
        rows.setdefault(y, []).append(x)
        cols.setdefault(x, []).append(y)
    min_h = max(2, int(w * FURNITURE_RUN_FRAC))
    min_v = max(2, int(h * FURNITURE_RUN_FRAC))
    for y, xs in rows.items():
        xs.sort()
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prev + 1:
                prev = x
                continue
            if prev - start + 1 >= min_h:
                furniture.update((rx, y)
                                 for rx in range(start, prev + 1))
            if x is not None:
                start = prev = x
    for x, ys in cols.items():
        ys.sort()
        start = prev = ys[0]
        for y in ys[1:] + [None]:
            if y is not None and y == prev + 1:
                prev = y
                continue
            if prev - start + 1 >= min_v:
                furniture.update((x, ry)
                                 for ry in range(start, prev + 1))
            if y is not None:
                start = prev = y
    if furniture:
        ink -= furniture
    measured = {(x, y) for (x, y) in ink
                if fx <= x < w - fx and fy <= y < h - fy}
    strip = ink - measured
    return measured, strip, len(furniture), w, h


def _components(ink):
    """Connected components (8-connectivity) via row-run
    union-find. Each component: {x0, y0, x1, y1, mass,
    rows: {y: [(x0, x1), ...]}} in the ink's coordinates."""
    runs_by_y = {}
    for (x, y) in ink:
        runs_by_y.setdefault(y, []).append(x)
    parent = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    comps = {}
    prev = []  # (x0, x1, root) of the previous row
    prev_y = None
    for y in sorted(runs_by_y):
        if prev_y is None or y != prev_y + 1:
            prev = []
        xs = sorted(runs_by_y[y])
        runs = []
        start = prevx = xs[0]
        for x in xs[1:]:
            if x == prevx + 1:
                prevx = x
            else:
                runs.append((start, prevx))
                start = prevx = x
        runs.append((start, prevx))
        cur = []
        for (a, b) in runs:
            root = (y, a)
            parent[root] = root
            comps[root] = {"x0": a, "y0": y, "x1": b, "y1": y,
                           "mass": b - a + 1, "rows": {y: [(a, b)]}}
            for (pa, pb, proot) in prev:
                if pa <= b + 1 and a <= pb + 1:
                    r1, r2 = find(root), find(proot)
                    if r1 != r2:
                        parent[r2] = r1
                        c1, c2 = comps[r1], comps[r2]
                        c1["x0"] = min(c1["x0"], c2["x0"])
                        c1["y0"] = min(c1["y0"], c2["y0"])
                        c1["x1"] = max(c1["x1"], c2["x1"])
                        c1["y1"] = max(c1["y1"], c2["y1"])
                        c1["mass"] += c2["mass"]
                        for ry, rr in c2["rows"].items():
                            c1["rows"].setdefault(ry, []) \
                                .extend(rr)
                        del comps[r2]
            cur.append((a, b, find(root)))
        prev = cur
        prev_y = y
    return list(comps.values())


def _rows_of(comps, join_gap):
    """Group components into line rows by y-overlap (a
    component joins the open row when its y-interval
    overlaps the row's, or sits within join_gap of it —
    detached diacritics). Rows: {y0, y1, comps, mass}."""
    rows = []
    for c in sorted(comps, key=lambda c: (c["y0"], c["x0"])):
        if rows and c["y0"] <= rows[-1]["y1"] + join_gap:
            r = rows[-1]
            r["y1"] = max(r["y1"], c["y1"])
            r["comps"].append(c)
            r["mass"] += c["mass"]
        else:
            rows.append({"y0": c["y0"], "y1": c["y1"],
                         "comps": [c], "mass": c["mass"]})
    return rows


def sliced_edges(tb):
    """The ONE partial derivation's record consumption
    (v2.11, Class G): the region edges on which the block
    tb was sliced, from the block's RECORDED evidence only.

    A block the measurer marked partial is sliced on its
    recorded edges — a partial block with no edge-ink entry
    still marks sliced (item 29: the guard used to re-derive
    with its own constant and ignore the recorded verdict).
    An unmarked block re-derives from its recorded region +
    region_edge_ink under the FRAME window: the block's edge
    within FRAME x the region span of the region edge on an
    edge-ink side is the region's edge, not the text's (the
    frame is the blind zone the tolerance must cover; the
    deleted second constant could never see inside it)."""
    if not isinstance(tb, dict):
        return []
    order = ("left", "right", "top", "bottom")
    if tb.get("partial"):
        recorded = tb.get("partial_edges") \
            or tb.get("region_edge_ink") or []
        out = [e for e in order if e in recorded]
        return out if out else ["unspecified"]
    edges = tb.get("region_edge_ink") or []
    region = tb.get("region")
    if not edges or not region or len(region) != 4:
        return []
    try:
        rx0, ry0, rx1, ry1 = (float(v) for v in region)
        bx0, by0 = float(tb["x0"]), float(tb["y0"])
        bx1, by1 = float(tb["x1"]), float(tb["y1"])
    except (KeyError, TypeError, ValueError):
        return []
    wx = FRAME * max(rx1 - rx0, 0.0)
    wy = FRAME * max(ry1 - ry0, 0.0)
    eps = 1e-9
    out = []
    if "left" in edges and bx0 <= rx0 + wx + eps:
        out.append("left")
    if "right" in edges and bx1 >= rx1 - wx - eps:
        out.append("right")
    if "top" in edges and by0 <= ry0 + wy + eps:
        out.append("top")
    if "bottom" in edges and by1 >= ry1 - wy - eps:
        out.append("bottom")
    return out


def measure(path, region=None):
    source_sha256 = hashlib.sha256(
        Path(path).read_bytes()).hexdigest()
    im = Image.open(path).convert("L")
    full_w, full_h = im.size
    ox, oy = 0, 0
    region_rec = [0.0, 0.0, 1.0, 1.0]
    if region:
        rx0, ry0, rx1, ry1 = (float(v) for v in region)
        region_rec = [rx0, ry0, rx1, ry1]
        ox, oy = int(rx0 * full_w), int(ry0 * full_h)
        im = im.crop((ox, oy, int(rx1 * full_w),
                      int(ry1 * full_h)))
    ink, strip, furniture_px, w, h = _extract_ink(im)
    if not ink:
        raise ValueError("no ink found — not a document page?")
    fx, fy = int(w * FRAME), int(h * FRAME)
    comps = _components(ink)
    if not comps:
        raise ValueError("no ink found — not a document page?")
    med_h = statistics.median(c["y1"] - c["y0"] + 1
                              for c in comps)
    figures = [c for c in comps
               if c["y1"] - c["y0"] + 1
               > FIGURE_HEIGHT_SCALE * med_h]
    fig_ids = {id(c) for c in figures}
    text_comps = [c for c in comps if id(c) not in fig_ids]
    if figures and not text_comps:
        raise ValueError("no text ink found — only figures?")
    rows = _rows_of(text_comps, max(1, int(0.25 * med_h)))
    if not rows:
        raise ValueError("no text rows found")
    # Runs at the page's own pitch; the block is the
    # largest-mass run, ALL its rows included (no per-row
    # mass floor — see the module docstring).
    if len(rows) >= 2:
        starts = [r["y0"] for r in rows]
        pitch = statistics.median(
            b - a for a, b in zip(starts, starts[1:]))
    else:
        pitch = rows[0]["y1"] - rows[0]["y0"] + 1
    runs, cur = [], [rows[0]]
    for r in rows[1:]:
        if r["y0"] - cur[-1]["y0"] <= RUN_GAP_PITCHES * pitch:
            cur.append(r)
        else:
            runs.append(cur)
            cur = [r]
    runs.append(cur)
    block_rows = max(runs, key=lambda run: sum(r["mass"]
                                               for r in run))
    block_ink = sum(r["mass"] for r in block_rows)
    # Words and the word-gap scale: components closer than
    # WORD_JOIN_FRAC x the median component height are
    # letters of one word; the gaps between words are the
    # page's own rhythm.
    join = WORD_JOIN_FRAC * med_h
    word_gaps = []
    for r in block_rows:
        ivs = sorted((c["x0"], c["x1"]) for c in r["comps"])
        merged = [list(ivs[0])]
        for a, b in ivs[1:]:
            if a - merged[-1][1] - 1 <= join:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        word_gaps.extend(merged[i + 1][0] - merged[i][1] - 1
                         for i in range(len(merged) - 1))
    word_scale = statistics.median(word_gaps) if word_gaps \
        else None
    # Persistent channels: x-intervals blank in EVERY block
    # row, with block ink on both sides (gaps of the x-union
    # of the block rows' ink).
    union = []
    for r in block_rows:
        for c in r["comps"]:
            union.append((c["x0"], c["x1"]))
    union.sort()
    segs = [list(union[0])]
    for a, b in union[1:]:
        if a <= segs[-1][1] + 1:
            segs[-1][1] = max(segs[-1][1], b)
        else:
            segs.append([a, b])
    channels = [(segs[i][1] + 1, segs[i + 1][0] - 1)
                for i in range(len(segs) - 1)]
    if word_scale is None:
        # No multi-word row: no rhythm evidence. A persistent
        # channel on such a page separates columns by
        # construction (named residual, ledger §3).
        gutters = [c for c in channels]
    else:
        gutters = [c for c in channels
                   if c[1] - c[0] + 1
                   > CHANNEL_GAP_SCALE * word_scale]
    # Column candidates: the block split at the gutters.
    all_cuts = sorted({0, w}
                      | {a for (a, _b) in gutters}
                      | {b + 1 for (_a, b) in gutters})
    spans = [(all_cuts[i], all_cuts[i + 1] - 1)
             for i in range(len(all_cuts) - 1)]
    candidates = []
    for (sa, sb) in spans:
        ccomps = [c for r in block_rows for c in r["comps"]
                  if sa <= c["x0"] and c["x1"] <= sb]
        if ccomps:
            candidates.append(
                {"comps": ccomps,
                 "mass": sum(c["mass"] for c in ccomps)})
    if not candidates:
        raise ValueError("no text columns found")
    substantial = [c for c in candidates
                   if c["mass"] >= MASS_FLOOR * block_ink]
    if len(substantial) >= 3:
        raise MeasureRefused(
            f"aligned ink forms {len(substantial)} substantial "
            f"columns across persistent gutters — an aligned "
            f"form/table has no single text block; scope the "
            f"passage with --region or measure by hand "
            f"(v2.11, Class G)")
    block = max(candidates, key=lambda c: c["mass"])
    bcomps = block["comps"]
    bx0 = min(c["x0"] for c in bcomps)
    bx1 = max(c["x1"] for c in bcomps)
    bids = {id(c) for c in bcomps}
    brow_set = [r for r in block_rows
                if any(id(c) in bids for c in r["comps"])]
    by0 = min(r["y0"] for r in brow_set)
    by1 = max(r["y1"] for r in brow_set)
    lines = len(brow_set)
    if lines >= 2:
        starts = [r["y0"] for r in brow_set]
        pitch_px = statistics.median(
            b - a for a, b in zip(starts, starts[1:]))
    else:
        pitch_px = by1 - by0 + 1
    # extent_corrected (kept from v2.10): the final extent
    # crosses a non-gutter channel relative to the dominant
    # word-cluster segment (clusters join across gaps up to
    # the word-gap scale).
    extent_corrected = None
    if word_scale is not None and len(segs) >= 2:
        clusters = [list(segs[0])]
        for a, b in segs[1:]:
            if a - clusters[-1][1] - 1 <= word_scale:
                clusters[-1][1] = max(clusters[-1][1], b)
            else:
                clusters.append([a, b])
        block_all = [c for r in block_rows for c in r["comps"]]
        dom = max(clusters, key=lambda s: sum(
            c["mass"] for c in block_all
            if s[0] <= c["x0"] and c["x1"] <= s[1]))
        if bx0 < dom[0] or bx1 > dom[1]:
            extent_corrected = {
                "from": [round((ox + dom[0]) / full_w, 4),
                         round((ox + dom[1] + 1) / full_w, 4)],
                "to": [round((ox + bx0) / full_w, 4),
                       round((ox + bx1 + 1) / full_w, 4)]}
    # Line boxes: EVERY line segment and figure — the
    # completeness inventory.
    line_boxes = []
    for run in runs:
        for r in run:
            line_boxes.append([
                round((ox + min(c["x0"] for c in r["comps"]))
                      / full_w, 4),
                round((oy + r["y0"]) / full_h, 4),
                round((ox + max(c["x1"] for c in r["comps"])
                       + 1) / full_w, 4),
                round((oy + r["y1"] + 1) / full_h, 4)])
    for c in figures:
        line_boxes.append([
            round((ox + c["x0"]) / full_w, 4),
            round((oy + c["y0"]) / full_h, 4),
            round((ox + c["x1"] + 1) / full_w, 4),
            round((oy + c["y1"] + 1) / full_h, 4)])
    line_boxes.sort(key=lambda b: (b[1], b[0]))
    out = {"x0": round((ox + bx0) / full_w, 4),
           "y0": round((oy + by0) / full_h, 4),
           "x1": round((ox + bx1 + 1) / full_w, 4),
           "y1": round((oy + by1 + 1) / full_h, 4),
           "lines": lines,
           "line_pitch": round(pitch_px / full_h, 5),
           "line_pitch_x": round(pitch_px / full_w, 5),
           "line_boxes": line_boxes,
           "source_sha256": source_sha256,
           "region": region_rec,
           "tool": TOOL_ID}
    if extent_corrected is not None:
        out["extent_corrected"] = extent_corrected
    if furniture_px:
        out["furniture_px"] = furniture_px
    # Edge ink + partial, from the frame strip itself.
    edge_ink = []
    if any(x < fx for (x, _y) in strip):
        edge_ink.append("left")
    if any(x >= w - fx for (x, _y) in strip):
        edge_ink.append("right")
    if any(y < fy for (_x, y) in strip):
        edge_ink.append("top")
    if any(y >= h - fy for (_x, y) in strip):
        edge_ink.append("bottom")
    if edge_ink:
        out["region_edge_ink"] = [e for e in
                                  ("top", "bottom", "left",
                                   "right") if e in edge_ink]
        sliced = []
        if "left" in edge_ink and bx0 <= fx and any(
                x < fx and by0 <= y <= by1 for (x, y) in strip):
            sliced.append("left")
        if "right" in edge_ink and bx1 >= w - fx - 1 and any(
                x >= w - fx and by0 <= y <= by1
                for (x, y) in strip):
            sliced.append("right")
        if "top" in edge_ink and by0 <= fy and any(
                y < fy and bx0 <= x <= bx1 for (x, y) in strip):
            sliced.append("top")
        if "bottom" in edge_ink and by1 >= h - fy - 1 and any(
                y >= h - fy and bx0 <= x <= bx1
                for (x, y) in strip):
            sliced.append("bottom")
        if sliced:
            out["partial"] = True
            out["partial_edges"] = sliced
    return out


def check_ingest_completeness(path, block):
    """The ingest completeness check (v2.11, Class G — the
    owned deliverable consumed by Class I): every ink pixel
    of the page lies inside some measured line box of the
    block record. Returns (ok, uncovered_count, sample) —
    sample is the first uncovered pixel's box in full-image
    fractions, or None. Raises ValueError when the check
    cannot run (the record lacks line_boxes/source_sha256,
    or its recorded source hash does not match the image):
    a check that cannot run fails loud, never silently
    passes. Judges the SAME ink the measurer judged (the
    shared extraction, frame interior); detects
    under-coverage only — an over-broad box passes it."""
    if not isinstance(block, dict) \
            or not block.get("line_boxes") \
            or not block.get("source_sha256"):
        raise ValueError(
            "completeness cannot run: the block records no "
            "line_boxes/source_sha256 (v2.11, Class G)")
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() \
            != block["source_sha256"]:
        raise ValueError(
            "completeness cannot run: the block's recorded "
            "source hash does not match the image "
            "(v2.11, Class G)")
    im = Image.open(path).convert("L")
    full_w, full_h = im.size
    region = block.get("region") or [0.0, 0.0, 1.0, 1.0]
    rx0, ry0, rx1, ry1 = (float(v) for v in region)
    ox, oy = int(rx0 * full_w), int(ry0 * full_h)
    crop = im.crop((ox, oy, int(rx1 * full_w),
                    int(ry1 * full_h)))
    ink, _strip, _furn, _w, _h = _extract_ink(crop)
    boxes = [tuple(float(v) for v in bx)
             for bx in block["line_boxes"]]
    uncovered = 0
    sample = None
    for (x, y) in ink:
        fxr = (ox + x + 0.5) / full_w
        fyr = (oy + y + 0.5) / full_h
        covered = False
        for bx in boxes:
            if bx[0] <= fxr < bx[2] and bx[1] <= fyr < bx[3]:
                covered = True
                break
        if not covered:
            uncovered += 1
            if sample is None:
                sample = [round((ox + x) / full_w, 4),
                          round((oy + y) / full_h, 4),
                          round((ox + x + 1) / full_w, 4),
                          round((oy + y + 1) / full_h, 4)]
    return (uncovered == 0, uncovered, sample)


if __name__ == "__main__":
    args = []
    _skip = False
    for _a in sys.argv[1:]:
        if _skip:
            _skip = False
        elif _a in ("--region", "--completeness"):
            _skip = True
        elif not _a.startswith("--"):
            args.append(_a)
    region = None
    if "--region" in sys.argv:
        i = sys.argv.index("--region")
        region = tuple(float(x) for x in sys.argv[i + 1].split(","))
    if "--completeness" in sys.argv:
        i = sys.argv.index("--completeness")
        rec = json.loads(Path(sys.argv[i + 1]).read_text())
        try:
            ok, uncovered, sample = check_ingest_completeness(
                Path(args[0]), rec)
        except ValueError as e:
            print(f"INCOMPLETE: {e}")
            sys.exit(1)
        if ok:
            print("COMPLETE: every ink pixel lies inside a "
                  "measured line box")
            sys.exit(0)
        print(f"INCOMPLETE: {uncovered} ink pixel(s) outside "
              f"every measured line box (first at {sample})")
        sys.exit(1)
    try:
        block = measure(Path(args[0]), region)
    except MeasureRefused as e:
        print(f"REFUSED: {e}")
        sys.exit(3)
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
