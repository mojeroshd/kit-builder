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

v2.11 (Class I — the highlight band derives from measured
ink): derive_band(path, block, passage, view=None) is the
band derivation, built on the SAME extraction/components/
rows as measure(). The data names only the passage —
{"lines": [first, last]}, indices into the whole-page
line-box inventory above, plus the shot's crop as `view`
when the framing is what disambiguates a multi-column
page. Per named line, the band segment is that line's
segment ink (the row split at gutter-scale gaps, the
segment chosen by x-continuity across the passage) plus a
FIXED margin — BAND_MARGIN_PITCH_FRAC x the page's line
pitch — capped at the neighbour midpoint against ALL
nearby ink. A band that cannot be constructed (the naming
cannot be grounded, a passage line is a figure, the
midpoint cap would leave less than BAND_MIN_MARGIN_PX,
neighbour ink interleaves the line's band) raises
BandIncomplete: the gate records INCOMPLETE (M1's
vocabulary) and the author chooses a presentation from
the existing approved set — never a shrunken margin, never
a new code path. The derivation never writes to the image
or the block (non-destructive, fixture-proven in
scripts/test_v211_batch8.py).

Usage: measure_text_block.py IMAGE.png [--region X0,Y0,X1,Y1]
       measure_text_block.py IMAGE.png --completeness BLOCK.json
       measure_text_block.py IMAGE.png --passage FIRST,LAST
           [--view X0,Y0,X1,Y1]   (prints the band_derived
           record, or INCOMPLETE + exit 1)
Prints the JSON text_block on stdout.
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

from PIL import Image

INK_LINEAR_FLOOR = 0.09  # ink = a pixel whose LINEAR-light
# value deviates from the paper tone's by at least this
# (Batch 17, B17-6b — the floor Batch 16 promised when it
# found the blind spot: the old rule, 40 gamma levels,
# is not a constant amount of light — at bright paper
# (246) 40 levels is ~0.30 of linear light, so a
# continuation line printed at 224 on 246, a real 0.17
# of linear deviation, read as NO ink and the derived
# band ended mid-passage). A linear floor is the same
# amount of light at every paper tone; paper noise
# (+-5 levels ~ 0.035 linear at bright paper) stays
# well under it.


def _srgb_linear(v255):
    """The sRGB EOTF for one 0..255 code value."""
    v = v255 / 255.0
    return v / 12.92 if v <= 0.04045 \
        else ((v + 0.055) / 1.055) ** 2.4


_LIN_LUT = [_srgb_linear(v) for v in range(256)]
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
BAND_MARGIN_PITCH_FRAC = 0.5  # the derived band's fixed
# margin, as a fraction of the page's line pitch (v2.11,
# Class I) — capped at the neighbour midpoint, never
# shrunk to fit: a side whose cap leaves less than
# BAND_MIN_MARGIN_PX is unconstructable
BAND_MIN_MARGIN_PX = 2  # px; a band edge closer than this
# to ink cannot be told from the ink by the perimeter
# check (the Batch 5 oracle's own tolerance), so it is
# not a safe margin
TOOL_ID = "measure_text_block/2.11"


class BandIncomplete(Exception):
    """The band cannot be derived from the page's measured
    ink (v2.11, Class I): the naming cannot be grounded in
    the recorded inventory, or no band exists that contains
    the passage's ink with the fixed margin capped at the
    neighbour midpoints. The consuming gate records
    INCOMPLETE (M1's vocabulary — no new status); the
    author then chooses a presentation from the existing
    approved set at authoring time."""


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
    # Batch 16 (Class G, light-ink): the extraction is
    # two-sided — ink deviates from the paper tone in
    # EITHER direction. The one-sided rule found "no
    # ink" on a dark page with light type and the
    # derivation went vacuous. Batch 17: the deviation
    # is measured in LINEAR light against
    # INK_LINEAR_FLOOR (see the constant) — the gamma-
    # level form's blind spot at bright paper is the
    # defect this closes. pixel_oracle.ink_mask does
    # NOT share this definition any more (Batch 17):
    # containment re-measures with its own, wider
    # definition so a derivation blind spot cannot
    # also blind the check that contains it.
    paper_lin = _LIN_LUT[paper]
    fx, fy = int(w * FRAME), int(h * FRAME)
    raw = set()
    for y in range(h):
        for x in range(w):
            if abs(_LIN_LUT[px[x, y]] - paper_lin) \
                    >= INK_LINEAR_FLOOR:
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


def _page_inventory(im):
    """The whole-page line inventory with its row mapping,
    from the SAME extraction/components/rows measure()
    uses: entries in measure()'s recorded line_boxes order
    (every run's rows, then figures, sorted by (y0, x0) on
    the rounded fractions), each {"box": (x0, y0, x1, y1)
    in full-image PIXELS (x1/y1 exclusive), "frac": the
    recorded line box, "kind": "row"|"figure", "row": the
    row dict or None}. Plus the page's word-gap scale over
    ALL rows (the segment-splitting scale) and (w, h)."""
    ink, _strip, _furn, w, h = _extract_ink(im)
    if not ink:
        raise BandIncomplete("no ink found — the page "
                             "cannot ground a derivation")
    comps = _components(ink)
    if not comps:
        raise BandIncomplete("no ink found — the page "
                             "cannot ground a derivation")
    med_h = statistics.median(c["y1"] - c["y0"] + 1
                              for c in comps)
    figures = [c for c in comps
               if c["y1"] - c["y0"] + 1
               > FIGURE_HEIGHT_SCALE * med_h]
    fig_ids = {id(c) for c in figures}
    text_comps = [c for c in comps if id(c) not in fig_ids]
    if not text_comps:
        raise BandIncomplete("no text ink found — only "
                             "figures; no passage can be "
                             "named on this page")
    rows = _rows_of(text_comps, max(1, int(0.25 * med_h)))
    if not rows:
        raise BandIncomplete("no text rows found")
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
    entries = []
    for run in runs:
        for r in run:
            x0 = min(c["x0"] for c in r["comps"])
            x1 = max(c["x1"] for c in r["comps"])
            entries.append({
                "box": (x0, r["y0"], x1 + 1, r["y1"] + 1),
                "frac": [round(x0 / w, 4),
                         round(r["y0"] / h, 4),
                         round((x1 + 1) / w, 4),
                         round((r["y1"] + 1) / h, 4)],
                "kind": "row", "row": r})
    for c in figures:
        entries.append({
            "box": (c["x0"], c["y0"], c["x1"] + 1,
                    c["y1"] + 1),
            "frac": [round(c["x0"] / w, 4),
                     round(c["y0"] / h, 4),
                     round((c["x1"] + 1) / w, 4),
                     round((c["y1"] + 1) / h, 4)],
            "kind": "figure", "row": None})
    entries.sort(key=lambda e: (e["frac"][1], e["frac"][0]))
    # The word-gap scale over ALL rows (measure() computes
    # its own over the block rows for the block record; the
    # segment split is a per-row operation and takes the
    # page-wide rhythm).
    join = WORD_JOIN_FRAC * med_h
    word_gaps = []
    for r in rows:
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
    # Persistent gutters over ALL rows (measure()'s channel
    # derivation, page-wide): x-channels blank in every row,
    # wider than CHANNEL_GAP_SCALE x the word-gap scale.
    union = []
    for r in rows:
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
        gutters = [c for c in channels]
    else:
        gutters = [c for c in channels
                   if c[1] - c[0] + 1
                   > CHANNEL_GAP_SCALE * word_scale]
    return entries, gutters, med_h, w, h


def _row_segments(row, gutters):
    """A row's ink segments: its components split at the
    page's PERSISTENT gutters (channels blank in every
    row — measure()'s own channel derivation). A wide gap
    inside one line only (a right-aligned number, a
    justified space) is NOT a gutter: the line stays one
    segment and the band contains all its ink. Boxes in
    pixels, x1/y1 exclusive, sorted by x0."""
    comps = sorted(row["comps"], key=lambda c: c["x0"])
    groups = {}
    for c in comps:
        span = sum(1 for (g0, _g1) in gutters if _g1 < c["x0"])
        groups.setdefault(span, []).append(c)
    return [(min(c["x0"] for c in s), min(c["y0"] for c in s),
             max(c["x1"] for c in s) + 1,
             max(c["y1"] for c in s) + 1)
            for _k, s in sorted(groups.items())]


def derive_band(path, block, passage, view=None):
    """Derive the highlight band for a named passage
    (v2.11, Class I — see the module docstring). `block`
    is the asset's pool text_block: it must be a WHOLE-PAGE
    measurement by this tool whose recorded inventory a
    fresh measurement reproduces exactly — the naming is
    grounded in that inventory or not at all. `passage`
    is {"lines": [first, last]} (inventory indices);
    `view` is the shot's crop [x0, y0, x1, y1] in
    full-image fractions when the framing disambiguates
    the passage's segment chain, else None.

    Returns the derived record {"tool", "source_sha256",
    "passage", "view", "lines", "rect"} — per-line segment
    boxes and their union, in full-image fractions at the
    measurer's 4-dp rounding. Deterministic: the same
    page + inventory + naming derive the same record, so
    a gate re-derives and compares exactly. Raises
    BandIncomplete when no band can be constructed.
    Never writes to the image or the block."""
    if not isinstance(block, dict) \
            or block.get("tool") != TOOL_ID:
        raise BandIncomplete(
            "the pool text_block is not a measurement by "
            f"{TOOL_ID} — it cannot ground a derivation")
    if [float(v) for v in (block.get("region")
                           or [])] != [0.0, 0.0, 1.0, 1.0]:
        raise BandIncomplete(
            "the pool text_block is not a whole-page "
            "measurement — a region inventory cannot "
            "ground a derivation; re-measure the whole "
            "page (v2.11, Class I)")
    if not block.get("line_boxes"):
        raise BandIncomplete(
            "the pool text_block records no line inventory "
            "— it cannot ground a derivation")
    try:
        fresh = measure(path)
    except MeasureRefused as e:
        raise BandIncomplete(
            f"the page's own measurement refuses: {e}")
    except ValueError as e:
        raise BandIncomplete(
            f"the page cannot be measured: {e}")
    if fresh["source_sha256"] != block.get("source_sha256"):
        raise BandIncomplete(
            "the pool text_block's recorded source hash "
            "does not match the bound page — the naming "
            "cannot be grounded")
    if fresh["line_boxes"] != [list(b) for b in
                               block["line_boxes"]]:
        raise BandIncomplete(
            "the recorded line inventory does not match a "
            "fresh measurement of the page — the naming "
            "cannot be grounded")
    for _k in ("x0", "y0", "x1", "y1", "lines",
               "line_pitch", "line_pitch_x"):
        if block.get(_k) != fresh.get(_k):
            raise BandIncomplete(
                f"the recorded block's {_k} does not match "
                f"a fresh measurement of the page — the "
                f"record must be the measurer's own output, "
                f"not an edited copy")
    # region_edge_ink is deliberately NOT compared: it is
    # legacy region bookkeeping, not a derivation input,
    # and the fix3 D9 control case plants a non-slicing
    # value that must not refuse the packet. Slice
    # evidence is the fresh partial record compared here
    # plus the validator's own _block_sliced_edges.
    if bool(block.get("partial")) != bool(fresh.get(
            "partial")) \
            or (block.get("partial_edges") or []) != (
                fresh.get("partial_edges") or []):
        raise BandIncomplete(
            "the recorded block's partial evidence does "
            "not match a fresh measurement of the page — "
            "the naming cannot be grounded")
    lines_idx = (passage or {}).get("lines") \
        if isinstance(passage, dict) else None
    if not isinstance(lines_idx, (list, tuple)) \
            or len(lines_idx) != 2 \
            or not all(isinstance(v, int)
                       and not isinstance(v, bool)
                       for v in lines_idx):
        raise BandIncomplete(
            "the passage naming is malformed — it must be "
            "{'lines': [first, last]} with inventory "
            "indices (v2.11, Class I)")
    first, last = int(lines_idx[0]), int(lines_idx[1])
    im = Image.open(path).convert("L")
    entries, gutters, med_h, w, h = _page_inventory(im)
    if [e["frac"] for e in entries] != fresh["line_boxes"]:
        raise BandIncomplete(
            "the page's line inventory could not be "
            "rebuilt consistently — the naming cannot be "
            "grounded")
    if first < 0 or last < first or last >= len(entries):
        raise BandIncomplete(
            f"the passage span [{first}, {last}] names no "
            f"lines of this page's {len(entries)}-line "
            f"inventory")
    span = entries[first:last + 1]
    for e in span:
        if e["kind"] != "row":
            raise BandIncomplete(
                "the passage names a figure-class line — "
                "a highlight band covers printed lines; "
                "choose a presentation from the approved "
                "set (v2.11, Class I)")
    # Partial evidence: a passage line whose ink the
    # measurement frame may slice cannot be certified.
    if fresh.get("partial"):
        fx, fy = int(w * FRAME), int(h * FRAME)
        edges = set(fresh.get("partial_edges") or [])
        for e in span:
            x0, y0, x1, y1 = e["box"]
            if ("top" in edges and y0 <= fy) \
                    or ("bottom" in edges and y1 >= h - fy) \
                    or ("left" in edges and x0 <= fx) \
                    or ("right" in edges and x1 >= w - fx):
                raise BandIncomplete(
                    "a passage line's ink touches the "
                    "measurement frame on a sliced edge — "
                    "its full ink cannot be certified "
                    "(v2.11, Class I)")
    seg_lists = [_row_segments(e["row"], gutters)
                 for e in span]
    # Segment chains: one segment per passage row, each
    # x-overlapping the previous — a column of the page.
    chains = [[s] for s in seg_lists[0]]
    for segs in seg_lists[1:]:
        nxt = []
        for ch in chains:
            last_box = ch[-1]
            cands = [s for s in segs
                     if min(s[2], last_box[2])
                     - max(s[0], last_box[0]) > 0]
            if not cands:
                continue
            best = max(cands, key=lambda s: (
                min(s[2], last_box[2])
                - max(s[0], last_box[0]), -s[0]))
            nxt.append(ch + [best])
        chains = nxt
        if not chains:
            break
    chains = [c for c in chains if len(c) == len(span)]
    seen = set()
    uniq = []
    for c in chains:
        key = tuple(c)
        if key not in seen:
            seen.add(key)
            uniq.append(c)
    chains = uniq
    view_rec = None
    if view is not None:
        if isinstance(view, dict):
            # the shotlist crop shape {x0, y0, x1, y1}
            view = [view.get("x0"), view.get("y0"),
                    view.get("x1"), view.get("y1")]
        try:
            view_rec = [float(v) for v in view]
            vx0, vy0 = view_rec[0] * w, view_rec[1] * h
            vx1, vy1 = view_rec[2] * w, view_rec[3] * h
        except (TypeError, ValueError, IndexError):
            raise BandIncomplete(
                "the view (shot crop) is malformed — the "
                "passage's segment chain cannot be chosen")
        chains = [c for c in chains
                  if min(max(s[2] for s in c), vx1)
                  - max(min(s[0] for s in c), vx0) > 0
                  and min(max(s[3] for s in c), vy1)
                  - max(min(s[1] for s in c), vy0) > 0]
    if len(chains) != 1:
        raise BandIncomplete(
            f"the passage's segment chain is not uniquely "
            f"determined ({len(chains)} candidate(s)) — "
            f"the naming plus framing must pick exactly "
            f"one column of the page (v2.11, Class I)")
    chosen = chains[0]
    pitch_px = float(block["line_pitch"]) * h
    margin_m = BAND_MARGIN_PITCH_FRAC * pitch_px
    out_lines = []
    for k, seg in enumerate(chosen):
        entry = span[k]
        row_segs = seg_lists[k]
        sx0, sy0, sx1, sy1 = seg
        # Horizontal caps: the same row's other segments.
        lefts = [s for s in row_segs if s[2] <= sx0]
        rights = [s for s in row_segs if s[0] >= sx1]
        if lefts:
            gap = sx0 - max(s[2] for s in lefts)
            m = min(margin_m, gap / 2)
            if m < BAND_MIN_MARGIN_PX:
                raise BandIncomplete(
                    "the gutter beside a passage line "
                    "leaves no safe margin — the band is "
                    "unconstructable (v2.11, Class I)")
            ex0 = sx0 - m
        else:
            ex0 = max(0.0, sx0 - margin_m)
        if rights:
            gap = min(s[0] for s in rights) - sx1
            m = min(margin_m, gap / 2)
            if m < BAND_MIN_MARGIN_PX:
                raise BandIncomplete(
                    "the gutter beside a passage line "
                    "leaves no safe margin — the band is "
                    "unconstructable (v2.11, Class I)")
            ex1 = sx1 + m
        else:
            ex1 = min(float(w), sx1 + margin_m)
        # Vertical caps: ALL nearby ink — every inventory
        # entry whose box x-meets the expanded segment.
        above, below = [], []
        for e in entries:
            if e is entry:
                continue
            bx0, by0, bx1, by1 = e["box"]
            if min(bx1, ex1) - max(bx0, ex0) <= 0:
                continue
            if by1 <= sy0:
                above.append(e)
            elif by0 >= sy1:
                below.append(e)
            else:
                raise BandIncomplete(
                    "neighbour ink interleaves a passage "
                    "line's band — no horizontal band "
                    "contains the line without the "
                    "neighbour (v2.11, Class I)")
        if above:
            gap = sy0 - max(e["box"][3] for e in above)
            m = min(margin_m, gap / 2)
            if m < BAND_MIN_MARGIN_PX:
                raise BandIncomplete(
                    "the lines above a passage line leave "
                    "no safe margin — the band is "
                    "unconstructable (v2.11, Class I)")
            ey0 = sy0 - m
        else:
            ey0 = max(0.0, sy0 - margin_m)
        if below:
            gap = min(e["box"][1] for e in below) - sy1
            m = min(margin_m, gap / 2)
            if m < BAND_MIN_MARGIN_PX:
                raise BandIncomplete(
                    "the lines below a passage line leave "
                    "no safe margin — the band is "
                    "unconstructable (v2.11, Class I)")
            ey1 = sy1 + m
        else:
            ey1 = min(float(h), sy1 + margin_m)
        out_lines.append([round(ex0 / w, 4),
                          round(ey0 / h, 4),
                          round(ex1 / w, 4),
                          round(ey1 / h, 4)])
    rect = [min(s[0] for s in out_lines),
            min(s[1] for s in out_lines),
            max(s[2] for s in out_lines),
            max(s[3] for s in out_lines)]
    return {"tool": TOOL_ID,
            "source_sha256": fresh["source_sha256"],
            "passage": [first, last],
            "view": view_rec,
            "lines": out_lines,
            "rect": rect}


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
        elif _a in ("--region", "--completeness",
                    "--passage", "--view"):
            _skip = True
        elif not _a.startswith("--"):
            args.append(_a)
    region = None
    if "--region" in sys.argv:
        i = sys.argv.index("--region")
        region = tuple(float(x) for x in sys.argv[i + 1].split(","))
    if "--passage" in sys.argv:
        i = sys.argv.index("--passage")
        _fl = [int(x) for x in sys.argv[i + 1].split(",")]
        _view = None
        if "--view" in sys.argv:
            j = sys.argv.index("--view")
            _view = [float(x)
                     for x in sys.argv[j + 1].split(",")]
        try:
            _block = measure(Path(args[0]))
        except MeasureRefused as e:
            print(f"REFUSED: {e}")
            sys.exit(3)
        try:
            _rec = derive_band(Path(args[0]), _block,
                               {"lines": _fl}, view=_view)
        except BandIncomplete as e:
            print(f"INCOMPLETE: {e}")
            sys.exit(1)
        print(json.dumps(_rec))
        sys.exit(0)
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
