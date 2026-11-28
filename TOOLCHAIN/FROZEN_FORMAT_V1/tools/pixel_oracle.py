#!/usr/bin/env python3
"""v2.11 Batch 5 (Class M3, item a) — the differential pixel
oracle: the independent signal for rendered-pixel questions.

WHY THIS EXISTS. Every pre-v2.11 pixel proof in the library
consumed the builder's own derivation: check_render section
D reconstructs the highlight band's rect from the layout
record (doc.zoom) and measures warmth inside it — when the
record and the paint disagree (E10_37: the record's rect was
the zoom rect, the paint lived in the cam rect), the proof
certifies the record, not the pixels (phantom delta 4.2
against a true 13.7; items 34/35). The chart sweep had the
dual hole: it measured clearance over a registered obstacle
set that omitted axis labels entirely (item 30's D4 shape).

This module consumes RENDERED PIXELS ONLY. Records may say
where to look; the verdict always comes from a differential
between two frames (with/without the element) or from ink
measured in the frame itself. Consumers: H (Batch 7) for the
section D replacement and the chart sweep, I (Batch 8) for
the band/ink perimeter check. The 600-configuration sweep
suite that exercises this oracle at scale is K2b's (Batch
9); this batch ships the oracle and its fixtures.

TOLERANCE CONSTANTS (adjudication-2 item O — a NAMED
constant with its derivation recorded; ledger batch-05 §5):

PIXEL_ORACLE_TOLERANCE_PX = 2 (bounds agreement).
Derivation — planted-offset ladder (fixture O-1): synthetic
bands planted at known rects across opacities 1.0..0.18 are
recovered from the differential with bounds error <= 1 px
(the border ring is painted inside the rect, box-sizing
border-box, so the diff's tight bbox IS the rect, +/- the
anti-aliased edge pixel). 2 px therefore carries the ladder
with margin while staying far below the smallest defect
the oracle must separate: the E10_37-class rect error is
hundreds of px, and item 35's slicing shift is 8 px in the
fixture (half a line pitch is ~15 px at 1080p).

PIXEL_ORACLE_DELTA_TOLERANCE = 1.5 (warmth-delta agreement).
Derivation: across the ladder the oracle's delta (measured
inside its own pixel-derived bounds) tracks the direct
measurement at the planted rect within ~0.4; 1.5 separates
the E10_37 anchors with room to spare — phantom 4.2 vs the
6.0 gate (gap 1.8) and true 13.7 vs the gate (gap 7.7) —
and the E10 corpus anchor (fixture O-4) reproduces both
diagnosis numbers inside this tolerance on real pixels.

ORACLE_CHANNEL_EPS = 3 (per-channel |delta| above which a
pixel counts as changed, 0..255 scale). Derivation: the
weakest true edge on the ladder is the fade-0.18 border
(alpha 0.95*0.18 over the page: max-channel delta ~6);
eps must sit below it with margin, and above the flat-area
re-encode noise floor (~1-2) of frames extracted from the
production H.264 masters.

Status vocabulary: check_runner's (PASS / FAIL /
INCOMPLETE), exit 0 / 1 / 3 on the CLI. A measurement that
cannot be made (no differential signal, no surround for a
warmth delta) is INCOMPLETE, never a guessed PASS or FAIL.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PIXEL_ORACLE_TOLERANCE_PX = 2
PIXEL_ORACLE_DELTA_TOLERANCE = 1.5
ORACLE_CHANNEL_EPS = 3
# The highlight proof's visibility gate (section D's
# threshold). v2.11 Batch 13 (W5): the value's ONE home
# is the deliverable spec — this module's old constant
# copy is deleted; the oracle reads the spec (fail
# closed) via _highlight_min_warmth_delta(). Batch 14:
# the read takes the caller's spec when one is given
# (the PM-B13-4 class — a default-path-only read made
# a caller's --spec invisible to the standalone CLI).
def _highlight_min_warmth_delta(spec_path=None):
    import json as _json
    path = (Path(spec_path) if spec_path is not None
            else Path(__file__).resolve().parent.parent
            / "src" / "deliverable-spec.json")
    sys.path.insert(0, str(Path(__file__).resolve()
                           .parent))
    import deliverable_spec
    doc = deliverable_spec.load_spec(path)
    return float(doc["render_checks"]
                 ["highlight_min_warmth_delta"])
INK_MAX_SUM = 300  # R+G+B below this counts as glyph ink
# on a light page (page bg sums to ~689; ink to ~119)


def _arr(img):
    if isinstance(img, np.ndarray):
        return img.astype(int)
    if isinstance(img, (str, Path)):
        img = Image.open(img)
    return np.asarray(img.convert("RGB")).astype(int)


def _rect(rect):
    if isinstance(rect, dict):
        return (int(rect["x"]), int(rect["y"]),
                int(rect["w"]), int(rect["h"]))
    x, y, w, h = rect
    return int(x), int(y), int(w), int(h)


def diff_mask(img_a, img_b):
    """Boolean mask of pixels that changed between two
    frames (max-channel |delta| > ORACLE_CHANNEL_EPS)."""
    a, b = _arr(img_a), _arr(img_b)
    if a.shape != b.shape:
        raise ValueError(f"frame shapes differ: {a.shape} "
                         f"vs {b.shape}")
    return np.abs(a - b).max(axis=2) > ORACLE_CHANNEL_EPS


def mask_bounds(mask):
    """Bounds of the DENSE region of a diff mask: a row or
    column qualifies when its changed-pixel count reaches
    half the peak row/column count. A raw tight bbox is not
    usable on real renders — on the E10_37 fade pair the
    band's own diff is ~99% dense inside the rect, but a
    residual camera-settle halo (a few thousand sparse edge
    pixels on the text lines neighbouring the band) inflates
    the tight bbox by ~15 px on three sides. The density
    rule keeps the planted ladder exact (a solid planted
    element is its own peak) and rejects the halo."""
    if not mask.any():
        return None
    rows = mask.sum(axis=1)
    cols = mask.sum(axis=0)
    r_ok = np.nonzero(rows >= max(4, 0.5 * rows.max()))[0]
    c_ok = np.nonzero(cols >= max(4, 0.5 * cols.max()))[0]
    if len(r_ok) == 0 or len(c_ok) == 0:
        return None
    return (int(c_ok[0]), int(r_ok[0]),
            int(c_ok[-1]) - int(c_ok[0]) + 1,
            int(r_ok[-1]) - int(r_ok[0]) + 1)


def painted_bounds(img_with, img_without):
    """The bbox of what the with-frame ADDS over the
    without-frame, from the differential alone."""
    bounds = mask_bounds(diff_mask(img_with, img_without))
    if bounds is None:
        return {"status": "INCOMPLETE", "bounds": None,
                "reason": "no differential signal"}
    return {"status": "PASS", "bounds": bounds}


def warmth(img, rect):
    """Section D's R-B warmth delta, rehomed: mean(R-B)
    inside rect minus the mean of the surround strips
    (35% of rect height, above and below, whichever exist;
    the whole-frame mean when neither does)."""
    arr = _arr(img).astype(float)
    rb = arr[:, :, 0] - arr[:, :, 2]
    x, y, w, h = _rect(rect)
    inside = rb[y:y + h, x:x + w].mean()
    strip = max(1, round(h * 0.35))
    parts = []
    if y - strip >= 0:
        parts.append(rb[y - strip:y, x:x + w].mean())
    if y + h + strip <= rb.shape[0]:
        parts.append(rb[y + h:y + h + strip, x:x + w].mean())
    surround = float(np.mean(parts)) if parts else float(
        rb.mean())
    return float(inside - surround)


def measure_band(img_with, img_without, spec_path=None):
    """Bounds from the differential; warmth delta measured
    inside THOSE bounds on the with-frame."""
    pb = painted_bounds(img_with, img_without)
    if pb["status"] != "PASS":
        return {"status": "INCOMPLETE", "bounds": None,
                "delta": None, "visible": None,
                "reason": pb["reason"]}
    delta = warmth(img_with, pb["bounds"])
    return {"status": "PASS", "bounds": pb["bounds"],
            "delta": delta,
            "visible": delta >= _highlight_min_warmth_delta(
                spec_path)}


INK_LINEAR_NORM = 0.14  # Euclidean norm of the
# per-channel LINEAR-light deviation from the page's
# median background (Batch 17, B17-6b)


def ink_mask(img):
    """Glyph ink, page-relative and TWO-SIDED (v2.11
    Batch 16, Class G — the Xingchi light-ink shape):
    ink is a pixel deviating from the given image's
    dominant tone by more than the drop, in EITHER
    direction. The old absolute dark-only rule
    (sum < 300) found NO ink on a dark page with
    light type — the derivation reported no lines
    and every downstream judgement (band
    containment included) went vacuous. PAGE-
    RELATIVE is the caller's framing: callers pass
    the page region (check_render crops to the doc
    bbox; slicing crops to the page's columns and
    the band's rows), so the dominant tone is the
    PAGE's, and a light page in a dark surround
    reads by its own paper, not by the surround.
    (A local-mean background was tried and rejected
    in this batch: dense glyph fields drag the
    blur, and the paper between rows read as ink —
    the Batch 7 D2 replica merged into one
    page-sized line.)

    Batch 17 (B17-6b): the definition is now this
    module's OWN — per-channel sRGB-linear
    deviation from the per-channel median
    background, Euclidean norm >= INK_LINEAR_NORM.
    It deliberately does NOT share
    measure_text_block's definition: the two
    measurers previously shared one gamma-domain
    rule, so the derivation's blind spot (faint
    ink at bright paper: 224 on 246) was also the
    containment check's blind spot, and the band
    'contained' a passage neither of them could
    see. The constants keep the one implication
    the gates rely on: for ACHROMATIC ink the
    derivation fires at linear deviation 0.09,
    whose norm here is sqrt(3) x 0.09 = 0.156 >=
    0.14 — oracle ink is a superset of derivation
    ink on gray pages, and strictly wider on
    chromatic ink a grayscale derivation cannot
    see at all."""
    arr = _arr(img).astype(np.float64) / 255.0
    lin = np.where(arr <= 0.04045, arr / 12.92,
                   ((arr + 0.055) / 1.055) ** 2.4)
    bg = np.median(lin.reshape(-1, lin.shape[2]),
                   axis=0)
    dev = np.sqrt(((lin - bg) ** 2).sum(axis=2))
    return dev >= INK_LINEAR_NORM


def slicing(img_without, bounds, x_range=None):
    """True when glyph ink straddles the bounds' top or
    bottom boundary — ink immediately outside AND inside
    the boundary rows (the band cuts through letters;
    item 35's perimeter shape).

    x_range (v2.11 Batch 15, PM-B15-11): the page
    region's (x0, x1) in frame coordinates. Glyph ink
    lives on the page; a band that extends past the
    page onto a dark surround would otherwise read the
    surround itself as ink straddling every boundary.
    When given, the test is confined to the page's
    columns."""
    x, y, w, h = _rect(bounds)
    if x_range is not None:
        # The mask is computed on the page's own
        # region (its columns, the band's rows), so
        # the ink definition's dominant tone is the
        # page's paper — a light page in a dark
        # surround no longer reads as one ink block
        # (Batch 16, Class G).
        arr = _arr(img_without)
        cx0 = max(0, int(x_range[0]))
        cx1 = min(arr.shape[1], int(x_range[1]))
        ry0 = max(0, y - 2)
        ry1 = min(arr.shape[0], y + h + 2)
        ink = ink_mask(arr[ry0:ry1, cx0:cx1])
        ink = np.pad(ink, ((ry0, arr.shape[0] - ry1),
                           (cx0, arr.shape[1] - cx1)))
    else:
        ink = ink_mask(img_without)
    x1 = min(ink.shape[1], x + w)
    if x_range is not None:
        x = max(x, int(x_range[0]))
        x1 = min(x1, int(x_range[1]))
        if x1 <= x:
            return False

    def straddles(row_out, row_in):
        if row_out < 0 or row_in >= ink.shape[0]:
            return False
        cols = np.nonzero(ink[row_out, x:x1]
                          | ink[row_in, x:x1])[0]
        return len(cols) > 0 and bool(
            (ink[row_out, x:x1] & ink[row_in, x:x1]).any())

    top = straddles(y - 1, y + 1) or (
        y - 1 >= 0 and y < ink.shape[0]
        and bool((ink[y - 1, x:x1] & ink[y, x:x1]).any()))
    yb = y + h - 1  # last inside row; boundary below it
    bottom = (yb + 1 < ink.shape[0]
              and bool((ink[yb, x:x1]
                        & ink[yb + 1, x:x1]).any()))
    return bool(top or bottom)


def clearance(bounds_a, bounds_b):
    """Signed separation of two rects: negative when they
    overlap (the shallower overlap depth), otherwise the
    separating gap along the separating axis."""
    ax, ay, aw, ah = _rect(bounds_a)
    bx, by, bw, bh = _rect(bounds_b)
    dx = max(bx - (ax + aw), ax - (bx + bw))
    dy = max(by - (ay + ah), ay - (by + bh))
    if dx <= 0 and dy <= 0:
        return -float(min(-dx, -dy))
    return float(max(dx, dy))


def band_verdict(img_with, img_without, ink_lines=None,
                 margin=5, spec_path=None, page_x_range=None):
    """The oracle's band proof. FAILS when the painted band
    is not visible at the gate, when it slices the spoken
    lines' glyph ink, or when its painted bounds do not
    CONTAIN the spoken lines' ink bounds expanded by
    `margin` (v2.11 Batch 15, §H F11: containment, not
    bounds-agreement — the derived band's own margin is
    pitch-relative, so agreement within a fixed pixel
    tolerance false-fails honest bands; a band that
    under-covers the ink it highlights is the defect)."""
    m = measure_band(img_with, img_without,
                     spec_path=spec_path)
    if m["status"] != "PASS":
        return {"status": "INCOMPLETE", "problems": [],
                "reason": m["reason"], "bounds": None,
                "delta": None}
    problems = []
    if not m["visible"]:
        problems.append(
            f"band not visible: warmth delta {m['delta']:.2f} "
            f"below the {_highlight_min_warmth_delta(spec_path)} "
            f"gate")
    if slicing(img_without, m["bounds"],
               x_range=page_x_range):
        problems.append(
            "band slices glyph ink at its boundary "
            f"(painted bounds {m['bounds']})")
    if ink_lines is not None:
        ux = min(r[0] for r in ink_lines) - margin
        uy = min(r[1] for r in ink_lines) - margin
        ux1 = max(r[0] + r[2] for r in ink_lines) + margin
        uy1 = max(r[1] + r[3] for r in ink_lines) + margin
        bx, by, bw, bh = m["bounds"]
        if ux < bx or uy < by or ux1 > bx + bw \
                or uy1 > by + bh:
            problems.append(
                f"painted bounds {m['bounds']} do not "
                f"contain the spoken lines' ink bounds "
                f"({ux}, {uy}, {ux1 - ux}x{uy1 - uy}) "
                f"expanded by the {margin}px margin — the "
                f"band under-covers the text it highlights")
    return {"status": "FAIL" if problems else "PASS",
            "problems": problems, "bounds": m["bounds"],
            "delta": m["delta"]}


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Differential pixel oracle (v2.11 M3).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("band")
    p.add_argument("with_img")
    p.add_argument("without_img")
    p.add_argument("--spec", default=None,
                   help="deliverable spec to read the "
                        "warmth gate from (default: the "
                        "sibling src/deliverable-spec.json)")
    p = sub.add_parser("bounds")
    p.add_argument("with_img")
    p.add_argument("without_img")
    p = sub.add_parser("clearance")
    p.add_argument("ax"); p.add_argument("ay")
    p.add_argument("aw"); p.add_argument("ah")
    p.add_argument("bx"); p.add_argument("by")
    p.add_argument("bw"); p.add_argument("bh")
    args = ap.parse_args(argv)
    if args.cmd == "band":
        m = measure_band(args.with_img, args.without_img,
                         spec_path=args.spec)
        if m["status"] != "PASS":
            print(f"INCOMPLETE — {m['reason']}")
            return 3
        print(f"bounds={m['bounds']} delta={m['delta']:.2f} "
              f"visible={m['visible']}")
        print("PASS" if m["visible"] else "FAIL")
        return 0 if m["visible"] else 1
    if args.cmd == "bounds":
        pb = painted_bounds(args.with_img, args.without_img)
        if pb["status"] != "PASS":
            print(f"INCOMPLETE — {pb['reason']}")
            return 3
        print(f"bounds={pb['bounds']}")
        print("PASS")
        return 0
    if args.cmd == "clearance":
        gap = clearance(
            tuple(float(v) for v in
                  (args.ax, args.ay, args.aw, args.ah)),
            tuple(float(v) for v in
                  (args.bx, args.by, args.bw, args.bh)))
        print(f"clearance={gap:.2f}")
        print("PASS" if gap >= 0 else "FAIL")
        return 0 if gap >= 0 else 1
    return 3


if __name__ == "__main__":
    sys.exit(main())
