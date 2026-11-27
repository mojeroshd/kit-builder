#!/usr/bin/env python3
"""v2.11 Batch 5 — Class M3 fixtures: the differential pixel
oracle, scoped draw-path registration (with the ERRATA-1 E-2
coverage test), and the sealed narration alignment artifact
with word_sync cue cross-validation.

Ledger: docs/ledger/task/v211/batch-05.md (fixture plan §4).
Gate split (brief, Batch 5 section): the O-* and R-*
fixtures gate deliverables (a)+(b); the A-* fixtures gate
deliverable (c) separately.

Run: python3 -B scripts/test_v211_batch5.py
Interpreter: default python3 (3.12) with PIL + numpy — the
oracle's own dependencies. The E10 corpus cases (O-4, A-5)
skip loudly when the runtime masters/packets are absent.
"""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
# Corpus/deps root (v2.11 Batch 13, PM-B9-3): the
# corpus and lab/deps trees live in the studio-work
# tree, NOT beside whichever checkout runs this file.
# TAL_CORPUS_ROOT overrides; the standing location is
# the default. (The ROOT.parent derivations are
# deleted — they silently bound the suite to one
# machine's sibling layout.)
CORPUS_ROOT = (Path(os.environ["TAL_CORPUS_ROOT"])
               if os.environ.get("TAL_CORPUS_ROOT")
               else Path.home() / "workspace"
               / "studio-work")
STUDIO = CORPUS_ROOT
MANIFEST_CLI = TOOLS / "build_manifest.mjs"
WORD_SYNC = TOOLS / "word_sync_audit.py"
E10_MASTER = STUDIO / "runtime" / "e10" / "full-render" / "e10-full.mp4"
E10_PACKET = (STUDIO / "kit-wt-e10topic" / "docs" / "ledger"
              / "task" / "e10-silver-thursday")
E10_ASR = STUDIO / "runtime" / "e10" / "scenes" / "asr-corrected.json"
E10_NARRATION_SHA256 = ("55323f1f7cd0672c467ef28f25201a527f3b2"
                        "ce1c7e2c3567ca6d5644d143cf8")
LAB_SHOTLIST = STUDIO / "runtime" / "lab-v29" / "frozen" / "shotlist.json"


def _load(name):
    spec = importlib.util.spec_from_file_location(
        name, TOOLS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def oracle():
    return _load("pixel_oracle")


E10_ASSETS = STUDIO / "runtime" / "e10" / "scenes" / "assets"
LAB_DIR = STUDIO / "runtime" / "lab-v29" / "frozen"
LAB_ASSETS = LAB_DIR / "pool-src-files"
_MEASURE_CACHE = {}

# LAB S7 (pan-h): the shipped crop ends at x1 0.86 while
# the passage's last line's ink reaches 0.847 of the page
# — under the authored band (narrower than the ink) the
# end framings held, but the derived band IS the ink
# (view x 0.07-0.984) and the pan-h end framings no
# longer keep the first/last lines inside the safe
# frame. The Class I authoring answer is the one the
# layout error itself names — re-crop the excerpt so
# the spoken lines sit nearer the centre: same vertical
# window, wider horizontal frame (verified: the shot
# then builds at 1080p and 540p).
LAB_RECROPS = {"S7": {"x0": 0.0, "y0": 0.713,
                      "x1": 0.97, "y1": 0.87}}


def convert_corpus_bands(shotlist, pool, assets_dir):
    """v2.11 Batch 8 (CE-B8-1): convert a corpus packet's
    banded DocPages to the Class I regime in memory — the
    authored band/bandWindow are deleted; the passage is
    recovered from the pool block (E10) or, where the pool
    carries no block (LAB), from the band's full-image
    footprint through the shot's crop; the record is
    derived from the page's measured ink. Batch 5's
    asserted properties (registration space/via/bbox) are
    unaffected: the band element still exists, derived
    from the same lines the authored band covered."""
    mtb = _load("measure_text_block")
    for shot in shotlist["shots"]:
        props = shot.get("props") or {}
        if "band" not in props and "bandWindow" not in props:
            continue
        band = props.pop("band", None)
        props.pop("bandWindow", None)
        asset = pool["assets"][shot["asset_id"]]
        page = assets_dir / asset["file"]
        if page not in _MEASURE_CACHE:
            _MEASURE_CACHE[page] = mtb.measure(page)
        block = _MEASURE_CACHE[page]
        tb = asset.get("text_block") or {}
        if "x0" in tb:
            rect = tb
        else:
            crop = props.get("crop")
            if crop:
                rect = {
                    "x0": crop["x0"] + band["x0"]
                    * (crop["x1"] - crop["x0"]),
                    "y0": crop["y0"] + band["y0"]
                    * (crop["y1"] - crop["y0"]),
                    "x1": crop["x0"] + band["x1"]
                    * (crop["x1"] - crop["x0"]),
                    "y1": crop["y0"] + band["y1"]
                    * (crop["y1"] - crop["y0"])}
            else:
                rect = band
        lbs = block["line_boxes"]
        med_h = sorted(b[3] - b[1] for b in lbs)[len(lbs) // 2]
        rows = [i for i, b in enumerate(lbs)
                if min(b[3], rect["y1"]) - max(b[1], rect["y0"])
                >= 0.4 * (b[3] - b[1])
                and (b[3] - b[1]) >= 0.25 * med_h]
        span = [rows[0], rows[-1]]
        props["passage"] = {"lines": span}
        # the recrop (LAB_RECROPS) applies AFTER the span
        # recovery — the authored band was framed by the
        # ORIGINAL crop — and BEFORE the derivation, whose
        # view is the crop the shot will present.
        if shot["shot_id"] in LAB_RECROPS:
            props["crop"] = dict(LAB_RECROPS[shot["shot_id"]])
        props["band_derived"] = mtb.derive_band(
            page, block, {"lines": span},
            view=props.get("crop"))
    return shotlist


# ----------------------------------------------------------------
# Synthetic frame painting (the templates' own paint values)
# ----------------------------------------------------------------

GOLD = (201, 170, 115)
PAGE_BG = (236, 231, 222)
INK = (43, 40, 36)


def _composite(img, rect, rgb, alpha):
    """Alpha-composite a solid rect onto an RGB image."""
    x, y, w, h = rect
    overlay = Image.new("RGB", (w, h), rgb)
    img.paste(Image.blend(img.crop((x, y, x + w, y + h)),
                          overlay, alpha), (x, y))


def paint_band(img, rect, opacity=1.0, doc_h=900):
    """templates.tsx DocPage band: fill rgba(201,170,115,0.30),
    border max(2, docH*0.004)px rgba(201,170,115,0.95),
    box-sizing border-box (border inside the rect), element
    opacity applied on top."""
    x, y, w, h = rect
    bw = max(2, round(doc_h * 0.004))
    _composite(img, rect, GOLD, 0.30 * opacity)
    _composite(img, (x, y, w, bw), GOLD, 0.95 * opacity)
    _composite(img, (x, y + h - bw, w, bw), GOLD, 0.95 * opacity)
    _composite(img, (x, y, bw, h), GOLD, 0.95 * opacity)
    _composite(img, (x + w - bw, y, bw, h), GOLD, 0.95 * opacity)


def make_page(w, h, line_tops, glyph_h=12):
    """An off-white page with deterministic glyph-block lines.
    Returns (image, ink_bounds_per_line) where ink bounds are
    measured from the painted pixels, not from the plan."""
    img = Image.new("RGB", (w, h), PAGE_BG)
    state = 12345

    def rnd(n):
        nonlocal state
        state = (1103515245 * state + 12345) % (2 ** 31)
        return state % n

    for top in line_tops:
        x = 60
        while x < w - 180:
            gw = 8 + rnd(14)
            _composite(img, (x, top, gw, glyph_h), INK, 1.0)
            x += gw + 5 + rnd(6)
    arr = np.asarray(img).astype(int)
    dark = (np.abs(arr - np.array(INK)).sum(axis=2) < 30)
    bounds = []
    for top in line_tops:
        rows = dark[top:top + glyph_h + 4, :]
        ys, xs = np.nonzero(rows)
        bounds.append((int(xs.min()), top + int(ys.min()),
                       int(xs.max()) - int(xs.min()) + 1,
                       int(ys.max()) - int(ys.min()) + 1))
    return img, bounds


def direct_warmth(img, rect):
    """The fixture's OWN R-B warmth measurement at a rect
    (section D's metric definition, re-implemented here so
    the oracle's plumbing is checked against an independent
    copy; the oracle's independent contribution under test
    is the pixel-derived BOUNDS)."""
    arr = np.asarray(img).astype(float)
    rb = arr[:, :, 0] - arr[:, :, 2]
    x, y, w, h = rect
    strip = max(1, round(h * 0.35))
    inside = rb[y:y + h, x:x + w].mean()
    parts = []
    if y - strip >= 0:
        parts.append(rb[y - strip:y, x:x + w].mean())
    if y + h + strip <= rb.shape[0]:
        parts.append(rb[y + h:y + h + strip, x:x + w].mean())
    return float(inside - np.mean(parts))


def rects_close(a, b, tol):
    return all(abs(a[i] - b[i]) <= tol for i in range(4))


# ----------------------------------------------------------------
# (a) The differential pixel oracle
# ----------------------------------------------------------------

class OracleLadder(unittest.TestCase):
    """O-1: planted-offset ladder — bounds and deltas
    recovered from the differential alone, anchored on the
    E10_37 delta range (phantom 4.2 / true 13.7 / gate 6)."""

    def test_ladder(self):
        po = oracle()
        rects = [(100, 100, 900, 50), (200, 400, 1300, 60),
                 (60, 700, 640, 44)]
        for rect in rects:
            page, _ = make_page(1600, 900, [820])
            for opacity in (1.0, 0.6, 0.42, 0.28, 0.18):
                with_img = page.copy()
                paint_band(with_img, rect, opacity=opacity,
                           doc_h=900)
                m = po.measure_band(with_img, page)
                self.assertEqual(m["status"], "PASS",
                                 f"{rect} op={opacity}: {m}")
                self.assertTrue(
                    rects_close(m["bounds"], rect,
                                po.PIXEL_ORACLE_TOLERANCE_PX),
                    f"bounds {m['bounds']} vs planted {rect} "
                    f"op={opacity}")
                truth = direct_warmth(with_img, rect)
                self.assertLessEqual(
                    abs(m["delta"] - truth),
                    po.PIXEL_ORACLE_DELTA_TOLERANCE,
                    f"delta {m['delta']} vs direct {truth} "
                    f"op={opacity}")
                self.assertEqual(m["visible"], truth >= 6.0,
                                 f"visible class wrong at "
                                 f"op={opacity} (truth {truth})")

    def test_constants_are_the_derived_ones(self):
        po = oracle()
        self.assertEqual(po.PIXEL_ORACLE_TOLERANCE_PX, 2)
        self.assertEqual(po.PIXEL_ORACLE_DELTA_TOLERANCE, 1.5)


class OracleSelfCertifiedBand(unittest.TestCase):
    """O-2 (item 35's shape): the builder's record certifies
    the band over the spoken lines; the PAINTED band is
    shifted and slices the glyphs. The legacy-shape proof
    (warmth at the record's rect) passes; the oracle fails
    it. The correctly placed band passes the oracle."""

    def _frames(self, shift=0):
        page, ink = make_page(1600, 900, [100, 130, 160])
        spoken = ink[:2]
        ux = min(r[0] for r in spoken) - 5
        uy = min(r[1] for r in spoken) - 5
        ux1 = max(r[0] + r[2] for r in spoken) + 5
        uy1 = max(r[1] + r[3] for r in spoken) + 5
        record_rect = (ux, uy, ux1 - ux, uy1 - uy)
        painted = (record_rect[0], record_rect[1] + shift,
                   record_rect[2], record_rect[3])
        with_img = page.copy()
        paint_band(with_img, painted, doc_h=900)
        return page, with_img, ink, record_rect

    def test_shifted_band_caught(self):
        po = oracle()
        page, with_img, ink, record_rect = self._frames(shift=8)
        # Legacy-shape control: warmth at the RECORD rect is
        # still over the gate — the old proof passes this.
        self.assertGreaterEqual(direct_warmth(with_img,
                                              record_rect), 6.0)
        verdict = po.band_verdict(with_img, page,
                                  ink_lines=ink[:2], margin=5)
        self.assertEqual(verdict["status"], "FAIL", verdict)
        reasons = " ".join(verdict["problems"])
        self.assertIn("slic", reasons)
        self.assertIn("bounds", reasons)

    def test_correct_band_passes(self):
        po = oracle()
        page, with_img, ink, _ = self._frames(shift=0)
        verdict = po.band_verdict(with_img, page,
                                  ink_lines=ink[:2], margin=5)
        self.assertEqual(verdict["status"], "PASS", verdict)


class OracleD4BlindSpot(unittest.TestCase):
    """O-3 (item 30's shape): a callout's painted bounds
    overlap an axis label's. The legacy sweep replica —
    clearance over an obstacle set that omits axis labels —
    passes; the oracle's differential clearance fails.
    Both at 1920x1080 and 960x540."""

    def _frames(self, w, h, s, overlap):
        base = Image.new("RGB", (w, h), (26, 24, 22))
        _composite(base, (round(80 * s), round(80 * s),
                          round(1760 * s), round(880 * s)),
                   (34, 32, 29), 1.0)
        callout = base.copy()
        co = (round(500 * s), round(300 * s),
              round(150 * s), round(40 * s))
        _composite(callout, co, GOLD, 1.0)
        label = base.copy()
        lx = 560 if overlap else 1000
        lb = (round(lx * s), round(322 * s),
              round(140 * s), round(30 * s))
        _composite(label, lb, (186, 178, 164), 1.0)
        return base, callout, label

    def test_d4_shape_caught_both_scales(self):
        po = oracle()
        for (w, h, s) in ((1920, 1080, 1.0), (960, 540, 0.5)):
            base, co_img, lb_img = self._frames(w, h, s, True)
            co_b = po.painted_bounds(co_img, base)
            lb_b = po.painted_bounds(lb_img, base)
            self.assertEqual(co_b["status"], "PASS", co_b)
            self.assertEqual(lb_b["status"], "PASS", lb_b)
            gap = po.clearance(co_b["bounds"], lb_b["bounds"])
            self.assertLess(gap, 0,
                            f"scale {s}: oracle clearance "
                            f"{gap} must be negative (overlap)")
            # Legacy replica: the obstacle set WITHOUT the
            # axis label contains nothing to collide with.
            legacy_obstacles = [co_b["bounds"]]
            legacy_gap = min(
                po.clearance(co_b["bounds"], o)
                for o in legacy_obstacles
                if o is not co_b["bounds"]) if len(
                legacy_obstacles) > 1 else None
            self.assertIsNone(legacy_gap)

    def test_separated_pair_passes(self):
        po = oracle()
        base, co_img, lb_img = self._frames(1920, 1080, 1.0,
                                            False)
        co_b = po.painted_bounds(co_img, base)["bounds"]
        lb_b = po.painted_bounds(lb_img, base)["bounds"]
        self.assertGreaterEqual(po.clearance(co_b, lb_b), 4)


E10_SEGB_PREFIX = (STUDIO / "runtime" / "e10" / "scenes"
                   / "render-fix2" / "joined" / "SegB.mp4")


class OracleE1037Anchor(unittest.TestCase):
    """O-4: the E10_37 corpus anchor. The diagnosis's own
    measurement setup: the pre-fix (pan-h) SegB segment,
    frame 5351 = the checker's late probe (segment-local
    shot start 5166 + local 185). Oracle warmth at the TRUE
    rect (the doc's cam record) must reproduce the
    diagnosis's independent 13.7; at the checker's phantom
    rect, its 4.14 (the join reported 4.2 — below the 6.0
    gate). Bounds come from the fade-pair differential
    (frame 5351 at band opacity 0.6 vs 5353 at 0.2, camera
    landed; cropped to the band's region so the credit's
    exit at local 185 cannot pollute the diff)."""

    def test_e10_37(self):
        if not E10_SEGB_PREFIX.exists():
            self.skipTest(f"pre-fix SegB absent: "
                          f"{E10_SEGB_PREFIX}")
        if shutil.which("ffmpeg") is None:
            self.skipTest("ffmpeg absent")
        po = oracle()
        with tempfile.TemporaryDirectory() as td:
            pat = str(Path(td) / "f%02d.png")
            r = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i",
                 str(E10_SEGB_PREFIX), "-vf",
                 "select=eq(n\\,5351)+eq(n\\,5353)",
                 "-vsync", "0", pat],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            f1 = Image.open(Path(td) / "f01.png").convert("RGB")
            f2 = Image.open(Path(td) / "f02.png").convert("RGB")
        true_delta = po.warmth(f1, (0, 332, 1586, 276))
        phantom_delta = po.warmth(f1, (66, 436, 1787, 207))
        self.assertLessEqual(
            abs(true_delta - 13.7),
            po.PIXEL_ORACLE_DELTA_TOLERANCE,
            f"true-rect delta {true_delta}")
        self.assertLessEqual(
            abs(phantom_delta - 4.2),
            po.PIXEL_ORACLE_DELTA_TOLERANCE,
            f"phantom-rect delta {phantom_delta}")
        self.assertLess(phantom_delta, 6.0)
        self.assertGreaterEqual(true_delta, 6.0)
        crop1 = f1.crop((0, 300, 1920, 750))
        crop2 = f2.crop((0, 300, 1920, 750))
        m = po.measure_band(crop1, crop2)
        self.assertEqual(m["status"], "PASS", m)
        self.assertTrue(
            rects_close(m["bounds"], (0, 32, 1586, 276),
                        po.PIXEL_ORACLE_TOLERANCE_PX),
            f"differential bounds {m['bounds']}")
        self.assertLessEqual(
            abs(m["delta"] - 13.7),
            po.PIXEL_ORACLE_DELTA_TOLERANCE,
            f"differential delta {m['delta']}")
        self.assertTrue(m["visible"])


# ----------------------------------------------------------------
# (b) Scoped registration + the ERRATA-1 E-2 coverage test
# ----------------------------------------------------------------

ELEMENT_KINDS = ["photo", "doc", "band", "plate", "text",
                 "credit", "matte", "map", "backdrop", "path",
                 "chart"]
CHART_REG_KINDS = ["chart-label", "chart-callout",
                   "chart-marker", "chart-bar", "chart-line",
                   "chart-connector", "chart-axis",
                   "chart-flow-band", "chart-node",
                   "chart-donut-segment", "chart-cell",
                   "chart-square", "chart-legend-chip",
                   "chart-tick", "chart-milestone"]
# v2.11 Batch 7 (E-2 exit re-run): chart-marker CLOSED —
# the shared MARKER_GEOMETRY definition (chart.mjs) makes
# line-chart markers registrable, so they register exactly
# and the residual is gone. chart-donut-segment stays.
NAMED_RESIDUALS = {"chart-donut-segment"}

_TITLE = {"text": "A CHART TITLE", "reveal": [0.3, 0.9],
          "out": 5.8}
_WIN = {"reveal": [0.4, 2.2], "out": 5.8}

# Canonical chart props, copied verbatim from
# tools/negative_tests.py GOOD_PROPS (the v2.7 suite's
# known-good data) so the coverage corpus exercises the
# same shapes the library already accepts.
GOOD_PROPS = {
    "MoneyFlow": {
        "title": _TITLE,
        "flow": {**_WIN, "sources": [
            {"label": "LOCAL DEPOSITS", "value": 412,
             "valueText": "$412k"},
            {"label": "FARMERS' NOTES", "value": 268,
             "valueText": "$268k"},
            {"label": "BORROWED COIN", "value": 96,
             "valueText": "$96k"}],
            "target": {"label": "JACKSON COUNTY BANK",
                       "value": 776, "valueText": "$776k"}}},
    "BarChart": {
        "title": _TITLE,
        "chart": {**_WIN, "bars": [
            {"label": "1834", "value": 9, "valueText": "9"},
            {"label": "1835", "value": 14, "valueText": "14"},
            {"label": "1836", "value": 23, "valueText": "23"},
            {"label": "1837", "value": 40, "valueText": "40"}],
            "highlight": "1837"}},
    "LineChart": {
        "title": _TITLE,
        "chart": {**_WIN, "points": [
            {"label": "1834", "value": 95, "valueText": "$95M"},
            {"label": "1835", "value": 121},
            {"label": "1836", "value": 140},
            {"label": "1837", "value": 149,
             "valueText": "$149M"},
            {"label": "1838", "value": 116},
            {"label": "1839", "value": 135,
             "valueText": "$135M"}]}},
    "WaterfallChart": {
        "title": _TITLE,
        "chart": {**_WIN,
                  "start": {"label": "SPECIE ON HAND",
                            "value": 100, "valueText": "$100k"},
                  "steps": [
                      {"label": "INSIDER LOANS", "value": -38,
                       "valueText": "-$38k"},
                      {"label": "NOTES REDEEMED", "value": -27,
                       "valueText": "-$27k"},
                      {"label": "NEW DEPOSITS", "value": 19,
                       "valueText": "+$19k"},
                      {"label": "COIN BORROWED", "value": 12,
                       "valueText": "+$12k"}],
                  "total": {"label": "SPECIE LEFT", "value": 66,
                            "valueText": "$66k"}}},
    "SlopeChart": {
        "title": _TITLE,
        "chart": {**_WIN, "beforeLabel": "OPEN · 1837",
                  "afterLabel": "OPEN · 1839",
                  "highlight": "MICHIGAN", "lines": [
                      {"label": "MICHIGAN", "before": 40,
                       "after": 9, "beforeText": "40",
                       "afterText": "9"},
                      {"label": "OHIO", "before": 96, "after": 88,
                       "beforeText": "96", "afterText": "88"},
                      {"label": "INDIANA", "before": 25,
                       "after": 31, "beforeText": "25",
                       "afterText": "31"},
                      {"label": "ILLINOIS", "before": 12,
                       "after": 19, "beforeText": "12",
                       "afterText": "19"}]}},
    "AreaCompare": {
        "title": _TITLE,
        "caption": {"text": "WHAT THE LAW ALLOWED VS WHAT "
                            "THE VAULTS HELD",
                    "reveal": [1.2, 1.8], "out": 5.8},
        "chart": {**_WIN,
                  "before": {"label": "AUTHORIZED CAPITAL",
                             "value": 4000000,
                             "valueText": "$4,000,000"},
                  "after": {"label": "SPECIE IN VAULT",
                            "value": 350000,
                            "valueText": "$350,000"}}},
    "ShareDonut": {
        "title": _TITLE,
        "chart": {**_WIN, "highlight": "LEAD AND NAILS",
                  "segments": [
                      {"label": "REAL COIN", "value": 8,
                       "valueText": "8%"},
                      {"label": "BANKS' NOTES", "value": 21,
                       "valueText": "21%"},
                      {"label": "LEAD AND NAILS", "value": 71,
                       "valueText": "71%"}],
                  "total": {"label": "THE NINE BOXES",
                            "value": 100, "valueText": "100%"}}},
    "TimeBreakdown": {
        "title": _TITLE,
        "chart": {**_WIN, "beforeLabel": "1837",
                  "afterLabel": "1839", "beforeTotal": 100,
                  "afterTotal": 100, "segments": [
                      {"label": "SPECIE", "before": 34,
                       "after": 6, "beforeText": "34%",
                       "afterText": "6%"},
                      {"label": "GOOD NOTES", "before": 41,
                       "after": 22, "beforeText": "41%",
                       "afterText": "22%"},
                      {"label": "LEAD & NAILS", "before": 25,
                       "after": 72, "beforeText": "25%",
                       "afterText": "72%"}]}},
    "UnitGrid": {
        "title": _TITLE,
        "caption": {"text": "SEVENTEEN WERE COIN — THE REST "
                            "WAS PAPER AND LEAD",
                    "reveal": [1.4, 2.0], "out": 5.8},
        "chart": {**_WIN, "total": 100, "highlighted": 17,
                  "countText": "17 OF 100"}},
    "TimelineChart": {
        "title": _TITLE,
        "chart": {**_WIN,
                  "axis": {"from": "1837-01", "to": "1839-12"},
                  "events": [
                      {"label": "FREE BANKING ACT",
                       "from": "1837-03", "to": "1837-09"},
                      {"label": "FIRST EXAMINATIONS",
                       "from": "1837-10", "to": "1838-04"},
                      {"label": "SUSPENSIONS SPREAD",
                       "from": "1838-05", "to": "1838-12"},
                      {"label": "THE FAILURES",
                       "from": "1839-01", "to": "1839-10"}],
                  "milestones": [
                      {"label": "ACT PASSES", "at": "1837-03"},
                      {"label": "FIRST FAILURES",
                       "at": "1839-01"}]}},
}

# The lab's sealed S14, copied from
# tools/fix3_chart_negative_tests.py.
S14_PROPS = {
    "chart": {"reveal": [0.4, 2.4], "out": 6.633, "series": [
        {"name": "SPOT", "points": [
            {"label": "JAN 17", "value": 50.0,
             "valueText": "$50.00"},
            {"label": "JAN 22", "value": 34.0},
            {"label": "MAR 10", "value": 29.75,
             "valueText": "$29.75"},
            {"label": "MAR 25", "value": 20.2},
            {"label": "MAR 26", "value": 15.8},
            {"label": "MAR 27", "value": 10.8,
             "valueText": "$10.80"}]},
        {"name": "FUTURES", "points": [
            {"label": "JAN 17", "value": 44.0,
             "valueText": "$44.00"},
            {"label": "JAN 22", "value": 33.5},
            {"label": "MAR 10", "value": 27.9},
            {"label": "MAR 25", "value": 18.6},
            {"label": "MAR 26", "value": 15.1},
            {"label": "MAR 27", "value": 14.0,
             "valueText": "$14.00"}]}]},
    "source": "SPOT: SEC STAFF REPORT (1982) · FUTURES: "
              "ILLUSTRATIVE CONVERGENCE",
    "title": {"text": "SILVER — SPOT VS FUTURES, 1980",
              "reveal": [0.25, 0.95], "out": 6.633},
    "focal": {"x": 0.5, "y": 0.3}}


def _shot(shot_id, template, props, start, dur=6.0,
          asset=False):
    s = {"shot_id": shot_id, "template": template,
         "start": start, "end": start + dur, "duration_s": dur,
         "narration": {"cue_id": "C1"}, "props": props}
    if asset:
        s["asset_id"] = "A1"
        s["asset"] = {"file": "wide.jpg"}
        s["credit"] = "Public domain"
    return s


def synthetic_shotlist():
    shots = []
    t = 0.0
    for kind, props in GOOD_PROPS.items():
        # layout requires props.source on chart shots (the
        # chart credit renders from it); the validator-suite
        # GOOD_PROPS omit it, so declare it here.
        props = {**props, "source": "FIXTURE DATA SOURCE"}
        shots.append(_shot(f"COV-{kind}", kind, props, t,
                           asset=True))
        t += 6.0
    shots.append(_shot("COV-DualLineChart", "DualLineChart",
                       S14_PROPS, t, dur=6.633, asset=True))
    t += 6.633
    shots.append(_shot(
        "COV-PhotoFull", "PhotoFull",
        {"focal": {"x": 0.5, "y": 0.5},
         "caption": {"text": "A CAPTION", "reveal": [0.4, 1.0],
                     "out": 5.8}}, t, asset=True))
    return {"shots": shots}


def build_manifest(shotlist_obj, w, h, td, env=None):
    sp = Path(td) / "shotlist.json"
    sp.write_text(json.dumps(shotlist_obj))
    out = Path(td) / f"manifest-{w}.json"
    r = subprocess.run(
        ["node", str(MANIFEST_CLI), str(sp), str(out),
         str(w), str(h), "30"],
        capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise AssertionError(
            f"build_manifest {w}x{h} failed: "
            f"{(r.stdout + r.stderr)[-800:]}")
    return json.loads(out.read_text())


def corpus_manifests(td):
    """Synthetic (all chart kinds) + E10 (all element kinds)
    + LAB, at 1080p and 540p."""
    mans = {}
    mans["synthetic"] = synthetic_shotlist()
    for name, path in (("e10", E10_PACKET / "shotlist.json"),
                       ("lab", LAB_SHOTLIST)):
        if path.exists():
            mans[name] = json.loads(path.read_text())
    if "e10" in mans:
        convert_corpus_bands(
            mans["e10"],
            json.loads((E10_PACKET / "pool.json").read_text()),
            E10_ASSETS)
    if "lab" in mans:
        convert_corpus_bands(
            mans["lab"],
            json.loads((LAB_DIR / "pool.json").read_text()),
            LAB_ASSETS)
    out = {}
    for name, sl in mans.items():
        for (w, h) in ((1920, 1080), (960, 540)):
            out[(name, w)] = build_manifest(sl, w, h, td)
    return out


class RegistrationCoverage(unittest.TestCase):
    """R-1 — ERRATA-1 E-2: over Batch 0's drawable kind
    list, every kind is registered XOR a named R3 residual;
    no third state. Re-runnable at Batch 7's exit (the
    residual set then must shrink by chart-marker)."""

    def test_coverage(self):
        with tempfile.TemporaryDirectory() as td:
            mans = corpus_manifests(td)
        registered_kinds = set()
        residual_kinds = set()
        element_kinds_seen = set()
        for (name, w), man in mans.items():
            for shot in man["shots"]:
                self.assertIn("registration", shot,
                              f"{name}@{w} {shot['shot_id']}")
                self.assertIn("registration_residuals", shot)
                reg = shot["registration"]
                ids = [r["id"] for r in reg]
                self.assertEqual(len(ids), len(set(ids)),
                                 "duplicate registration ids")
                # Element completeness: every element the
                # draw path emitted is registered exactly
                # once, under its own id.
                el_ids = [e["id"] for e in shot["elements"]]
                for e in shot["elements"]:
                    element_kinds_seen.add(e["kind"])
                    self.assertEqual(
                        ids.count(e["id"]), 1,
                        f"element {e['id']} registered "
                        f"{ids.count(e['id'])} times")
                for r in reg:
                    registered_kinds.add(r["kind"])
                    self.assertIn("bbox", r)
                    self.assertIn(r["space"],
                                  ("frame", "doc-camera"))
                for res in shot["registration_residuals"]:
                    residual_kinds.add(res["kind"])
                    self.assertTrue(res.get("reason"),
                                    "residual without a reason")
        # Every Batch 0 element kind the corpus draws is
        # registered (element records keep their kind).
        for kind in ELEMENT_KINDS:
            if kind in element_kinds_seen:
                self.assertIn(kind, registered_kinds,
                              f"element kind {kind} drawn but "
                              f"not registered")
        self.assertEqual(element_kinds_seen,
                         set(ELEMENT_KINDS),
                         "corpus must draw every §4.1 kind")
        # Chart kinds: registered XOR named residual.
        for kind in CHART_REG_KINDS:
            self.assertTrue(
                (kind in registered_kinds)
                != (kind in residual_kinds),
                f"{kind}: registered={kind in registered_kinds}"
                f" residual={kind in residual_kinds} — "
                f"must be exactly one")
        self.assertEqual(residual_kinds, NAMED_RESIDUALS)


class RegistrationCorrectness(unittest.TestCase):
    """R-2: registered bounds are the painted bounds —
    band space/via, callout equality, axis-label roles,
    legend-chip renderer formula."""

    def test_band_space_and_via(self):
        with tempfile.TemporaryDirectory() as td:
            man = build_manifest(
                convert_corpus_bands(
                    json.loads((E10_PACKET / "shotlist.json")
                               .read_text()),
                    json.loads((E10_PACKET / "pool.json")
                               .read_text()),
                    E10_ASSETS), 1920, 1080, td)
        found = 0
        for shot in man["shots"]:
            bands = [e for e in shot["elements"]
                     if e["kind"] == "band"]
            if not bands:
                continue
            doc = next(e for e in shot["elements"]
                       if e["kind"] == "doc")
            reg = {r["id"]: r for r in shot["registration"]}
            for b in bands:
                r = reg[b["id"]]
                self.assertEqual(r["space"], "doc-camera")
                self.assertEqual(r["via"], doc["id"])
                self.assertEqual(r["bbox"], b["bbox"])
                found += 1
        self.assertGreater(found, 0)

    def test_callout_bounds_equal_geometry(self):
        with tempfile.TemporaryDirectory() as td:
            man = build_manifest(synthetic_shotlist(), 1920,
                                 1080, td)
        shot = next(s for s in man["shots"]
                    if s["shot_id"] == "COV-DualLineChart")
        chart = next(e for e in shot["elements"]
                     if e["kind"] == "chart")
        reg_callouts = [r for r in shot["registration"]
                        if r["kind"] == "chart-callout"]
        geo = chart["geometry"]["callouts"]
        self.assertEqual(len(reg_callouts), len(geo))
        for g in geo:
            want = (g["x"], g["y"], g["w"], g["h"])
            self.assertTrue(
                any(tuple(r["bbox"][k] for k in
                          ("x", "y", "w", "h")) == want
                    for r in reg_callouts),
                f"callout {want} not registered verbatim")

    def test_axis_label_role(self):
        with tempfile.TemporaryDirectory() as td:
            man = build_manifest(synthetic_shotlist(), 1920,
                                 1080, td)
        shot = next(s for s in man["shots"]
                    if s["shot_id"] == "COV-BarChart")
        roles = {r.get("role") for r in shot["registration"]
                 if r["kind"] == "chart-label"}
        self.assertIn("axis-label", roles)
        self.assertIn("value-label", roles)

    def test_legend_chip_renderer_formula(self):
        with tempfile.TemporaryDirectory() as td:
            man = build_manifest(synthetic_shotlist(), 1920,
                                 1080, td)
        shot = next(s for s in man["shots"]
                    if s["shot_id"] == "COV-ShareDonut")
        chart = next(e for e in shot["elements"]
                     if e["kind"] == "chart")
        rows = chart["geometry"]["legendRows"]
        chips = [r for r in shot["registration"]
                 if r["kind"] == "chart-legend-chip"]
        self.assertEqual(len(chips), len(rows))
        for row, chip in zip(rows, chips):
            b = chip["bbox"]
            self.assertAlmostEqual(b["x"], row["x"], places=2)
            self.assertAlmostEqual(b["y"],
                                   row["y"] - row["chip"] / 2,
                                   places=2)
            self.assertAlmostEqual(b["w"], row["chip"],
                                   places=2)
            self.assertAlmostEqual(b["h"], row["chip"],
                                   places=2)


class RegistrationDefaultOn(unittest.TestCase):
    """R-3: registration is emitted by the plain CLI with a
    scrubbed environment — no flag, no opt-in."""

    def test_cli_default(self):
        import os
        env = {"PATH": os.environ.get("PATH", "")}
        e10 = convert_corpus_bands(
            json.loads((E10_PACKET / "shotlist.json")
                       .read_text()),
            json.loads((E10_PACKET / "pool.json").read_text()),
            E10_ASSETS)
        one = {"shots": [next(
            s for s in e10["shots"]
            if s["template"] == "DocPage")]}
        with tempfile.TemporaryDirectory() as td:
            man = build_manifest(one, 1920, 1080, td, env=env)
        shot = man["shots"][0]
        self.assertIn("registration", shot)
        self.assertGreater(len(shot["registration"]), 0)


# ----------------------------------------------------------------
# (c) The sealed narration alignment artifact + word_sync
# cross-validation (its OWN gate, per the brief's gate split)
# ----------------------------------------------------------------

NA_CLI = TOOLS / "narration_alignment.py"

NARRATION = "The bank held 250 dollars in coin and then closed."
ATOMS = [("the", 0.00, 0.18), ("bank", 0.22, 0.48),
         ("held", 0.52, 0.78), ("two", 0.82, 0.98),
         ("hundred", 0.98, 1.26), ("and", 1.26, 1.40),
         ("fifty", 1.40, 1.66), ("dollars", 1.70, 2.06),
         ("in", 2.10, 2.24), ("coin", 2.28, 2.62),
         ("and", 2.66, 2.80), ("then", 2.84, 3.06),
         ("closed", 3.10, 3.44)]
STATEMENT_WORDS = [("The", 0.00), ("bank", 0.22),
                   ("held", 0.52), ("250", 0.82),
                   ("dollars", 1.70), ("in", 2.10),
                   ("coin", 2.28)]


def _write_case(td, atoms=ATOMS, words=STATEMENT_WORDS,
                narration=NARRATION, shot_end=2.64):
    td = Path(td)
    narr = td / "narration.txt"
    narr.write_text(narration + "\n")
    asr = td / "asr.json"
    asr.write_text(json.dumps({"words": [
        {"word": w, "start": s, "end": e}
        for w, s, e in atoms]}))
    shot = {"shot_id": "T1", "template": "KineticStatement",
            "start": 0.0, "end": shot_end,
            "duration_s": shot_end,
            "narration": {"cue_id": "C1"},
            "props": {"statement": {
                "text": "The bank held 250 dollars in coin",
                "words": [{"text": t, "at": a}
                          for t, a in words]}}}
    sl = td / "shotlist.json"
    sl.write_text(json.dumps({"shots": [shot]}))
    return narr, asr, sl


def _run(args):
    return subprocess.run([sys.executable, "-B"] + args,
                          capture_output=True, text=True)


def _na(*args):
    return _run([str(NA_CLI)] + list(args))


def _ws(sl, asr, *extra):
    return _run([str(WORD_SYNC), str(sl), "--asr", str(asr)]
                + list(extra))


class AlignmentBuildVerify(unittest.TestCase):
    """A-1/A-2: build+verify round-trip; the artifact is
    hash-chained to both sealed inputs; tampering with the
    artifact, the narration, or the seal binding refuses."""

    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as td:
            narr, asr, _ = _write_case(td)
            out = Path(td) / "alignment.json"
            r = _na("build", "--narration", str(narr),
                    "--asr", str(asr), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            art = json.loads(out.read_text())
            self.assertEqual(art["schema"],
                             "narration-alignment/1")
            self.assertEqual(
                art["narration_sha256"],
                hashlib.sha256(narr.read_bytes()).hexdigest())
            self.assertEqual(
                art["asr_sha256"],
                hashlib.sha256(asr.read_bytes()).hexdigest())
            canon = [t["token"] for t in art["tokens"]]
            self.assertEqual(
                canon,
                ["the", "bank", "held", "num<250>", "in",
                 "coin", "and", "then", "closed"])
            num = art["tokens"][3]
            self.assertEqual(num["words"], ["250", "dollars"])
            self.assertEqual(num["atom_first"], 3)
            self.assertEqual(num["atom_last"], 7)
            self.assertAlmostEqual(num["onset"], 0.82)
            self.assertAlmostEqual(num["end"], 2.06)
            for t in art["tokens"]:
                self.assertIsNotNone(t["atom_first"], t)
            r = _na("verify", "--narration", str(narr),
                    "--asr", str(asr), "--alignment", str(out))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_tamper_refusals(self):
        with tempfile.TemporaryDirectory() as td:
            narr, asr, _ = _write_case(td)
            out = Path(td) / "alignment.json"
            r = _na("build", "--narration", str(narr),
                    "--asr", str(asr), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            art = json.loads(out.read_text())
            art["tokens"][3]["onset"] = 1.32
            bad = Path(td) / "alignment-bad.json"
            bad.write_text(json.dumps(art))
            r = _na("verify", "--narration", str(narr),
                    "--asr", str(asr), "--alignment", str(bad))
            self.assertNotEqual(r.returncode, 0,
                                "flipped onset accepted")
            edited = Path(td) / "narration-edited.txt"
            edited.write_text(NARRATION.replace(
                "closed", "opened") + "\n")
            r = _na("verify", "--narration", str(edited),
                    "--asr", str(asr), "--alignment", str(out))
            self.assertNotEqual(r.returncode, 0,
                                "edited narration accepted")
            # The seal binding: episode-state's text_lock
            # sha must equal the artifact's narration hash.
            es = Path(td) / "episode-state.json"
            es.write_text(json.dumps({"stages": {"text_lock": {
                "artifact": "narration.txt",
                "sha256": art["narration_sha256"]}}}))
            r = _na("verify", "--narration", str(narr),
                    "--asr", str(asr), "--alignment", str(out),
                    "--episode-state", str(es))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            es.write_text(json.dumps({"stages": {"text_lock": {
                "artifact": "narration.txt",
                "sha256": "0" * 64}}}))
            r = _na("verify", "--narration", str(narr),
                    "--asr", str(asr), "--alignment", str(out),
                    "--episode-state", str(es))
            self.assertNotEqual(r.returncode, 0,
                                "wrong seal binding accepted")


class AlignmentCrossValidation(unittest.TestCase):
    """A-3/A-4 (+A-3b): a stale cue validated by agreement
    with its own atoms FAILS against the sealed alignment;
    the genuine case passes."""

    def _alignment(self, td, narr, asr):
        out = Path(td) / "alignment.json"
        r = _na("build", "--narration", str(narr),
                "--asr", str(asr), "--out", str(out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return out

    def test_genuine_passes_with_alignment(self):
        with tempfile.TemporaryDirectory() as td:
            narr, asr, sl = _write_case(td)
            al = self._alignment(td, narr, asr)
            r = _ws(sl, asr)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = _ws(sl, asr, "--alignment", str(al))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_joint_corruption_caught(self):
        # The corruption shifts the whole tail of the stream
        # (from "dollars" on) together with the statement's
        # reveal times for those words — atoms and cues stay
        # in perfect mutual agreement, in spoken order.
        shift = 0.8
        atoms2 = [(w, s + (shift if i >= 7 else 0),
                   e + (shift if i >= 7 else 0))
                  for i, (w, s, e) in enumerate(ATOMS)]
        words2 = [(t, a + (shift if t in ("dollars", "in",
                                          "coin") else 0))
                  for t, a in STATEMENT_WORDS]
        with tempfile.TemporaryDirectory() as td:
            narr, asr, sl = _write_case(td)
            al = self._alignment(td, narr, asr)
            # write the corrupted case alongside
            sub = Path(td) / "corrupt"
            sub.mkdir()
            _, asr2, sl2 = _write_case(sub, atoms=atoms2,
                                       words=words2,
                                       shot_end=3.45)
            # Common-mode control: atoms and cues corrupted
            # together still agree with each other.
            r = _ws(sl2, asr2)
            self.assertEqual(r.returncode, 0,
                             "control must pass plain audit: "
                             + r.stdout + r.stderr)
            r = _ws(sl2, asr2, "--alignment", str(al))
            self.assertEqual(r.returncode, 1,
                             r.stdout + r.stderr)
            self.assertIn("alignment",
                          (r.stdout + r.stderr).lower())

    def test_wrong_narration_alignment_caught(self):
        # Same atoms (hash gate passes), but the alignment
        # was sealed against a different narration cut:
        # the token-stream layer must catch it.
        with tempfile.TemporaryDirectory() as td:
            narr, asr, sl = _write_case(td)
            narr2 = Path(td) / "narration2.txt"
            narr2.write_text(NARRATION.replace(
                "250 dollars", "900 dollars") + "\n")
            al2 = Path(td) / "alignment2.json"
            r = _na("build", "--narration", str(narr2),
                    "--asr", str(asr), "--out", str(al2))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = _ws(sl, asr, "--alignment", str(al2))
            self.assertEqual(r.returncode, 1,
                             r.stdout + r.stderr)


class AlignmentE10Corpus(unittest.TestCase):
    """A-5: E10's real inputs — the alignment's narration
    hash equals the value E10's text_lock seal binds, and
    word_sync --alignment returns the plain audit's
    baseline verdict (PASS, recorded in the ledger §2.1)."""

    def test_e10(self):
        narr = E10_PACKET / "narration.md"
        sl = E10_PACKET / "shotlist.json"
        cues = STUDIO / "runtime" / "e10" / "scenes" / "cues.json"
        es = E10_PACKET / "episode-state.json"
        for p in (narr, sl, cues, es, E10_ASR):
            if not p.exists():
                self.skipTest(f"E10 corpus input absent: {p}")
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "alignment.json"
            r = _na("build", "--narration", str(narr),
                    "--asr", str(E10_ASR), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            art = json.loads(out.read_text())
            self.assertEqual(art["narration_sha256"],
                             E10_NARRATION_SHA256)
            r = _na("verify", "--narration", str(narr),
                    "--asr", str(E10_ASR), "--alignment",
                    str(out), "--episode-state", str(es))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = _run([str(WORD_SYNC), str(sl), "--asr",
                      str(E10_ASR), "--cues", str(cues),
                      "--alignment", str(out)])
            self.assertEqual(r.returncode, 0,
                             r.stdout[-1500:] + r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
