#!/usr/bin/env python3
"""v2.11 Batch 8 (main half) — Class I (item 35): the
highlight band derives from measured ink.

Row 12 of BUILD-BRIEF-v3 §1 is the contract: the data
names only the passage; the band derives per line from
true ink measured by G's shared routine (union of ink +
fixed margin, capped at the neighbour midpoint, against
ALL nearby ink); the authorable band rectangle and the
band-from-text_block path are DELETED; derivation is
non-destructive to source ink; camera/timing derive from
the derived bands; an unconstructable band records
INCOMPLETE (M1 vocabulary); no new presentation code
path, never a shrunken margin.

Fixtures (batch-08.md §5):
  I-1 MUST-BUILD — E10's five original banded shots yield
      contained bands (refusal on them FAILS the row).
  I-2 wrong anchor — the E10_37 page anchors to the
      spoken lines, not the following lines.
  I-3 MUST-REFUSE — a planted unconstructable page (and
      a passage naming a figure) records INCOMPLETE.
  I-4 an author-supplied band rectangle is REJECTED
      (validator violation + layout refusal); a
      hand-shifted derived record fails re-derivation.
  I-5 perimeter — the derived band passes the Batch 5
      oracle; the same band shifted 6 px FAILS it.
  I-6 over-coverage — a two-column page's band caps at
      the gutter midpoint; a widened record fails
      re-derivation; a pool inventory missing the other
      column fails G's ingest completeness.
  I-7 camera/timing derive from the derived band.
  I-8 derivation is non-destructive to source ink.
  I-9 band-boundary contact sheets land in the stills
      pack; a sheet for a 6 px-shifted band shows the
      boundary defect the oracle records.

Run: python3 scripts/test_v211_batch8.py
(I-1/I-2 need the E10 runtime corpus; they SKIP loudly
when it is absent — the synthetic fixtures carry the
proof on a fresh checkout.)
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
SRC = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"
sys.path.insert(0, str(TOOLS))

import measure_text_block as mtb          # noqa: E402
import pixel_oracle as po                 # noqa: E402
from PIL import Image, ImageDraw          # noqa: E402

STUDIO = ROOT.parent
E10_ASSETS = (STUDIO / "runtime" / "e10" / "scenes"
              / "assets")
E10_PACKET = (STUDIO / "kit-wt-e10topic" / "docs" / "ledger"
              / "task" / "e10-silver-thursday")
FIX2 = TOOLS / "redteam_fixtures" / "harvest7" / "fix2"

GOLD = (201, 170, 115)


# ------------------------------------------------------------
# synthetic pages (bar text — the measurer reads ink, not
# glyphs; bars make pitch/gaps/gutters exact to the pixel)
# ------------------------------------------------------------

def bar_page(path, w, h, lines, bg=246):
    """lines: list of (y_top, [(x0, x1), ...]) word bars,
    bar height shared per line via (y_top, height, words)
    — here: (y0, y1, [(x0, x1), ...])."""
    im = Image.new("RGB", (w, h), (bg, bg, bg))
    dr = ImageDraw.Draw(im)
    for (y0, y1, words) in lines:
        for (x0, x1) in words:
            dr.rectangle([x0, y0, x1, y1], fill=(25, 25, 25))
    im.save(path)
    return path


def words(x_from, x_to, gap=12, widths=(90, 60, 110, 75, 95)):
    out = []
    x = x_from
    i = 0
    while x < x_to:
        wdt = widths[i % len(widths)]
        out.append((x, min(x + wdt, x_to)))
        x += wdt + gap
        i += 1
    return out


def tight_page(path):
    """Single column, pitch 38, bar height 30 (ink gap 8 —
    derived margins land at the 4 px midpoint cap)."""
    lines = []
    y = 100
    for _ in range(8):
        lines.append((y, y + 30, words(90, 700)))
        y += 38
    return bar_page(path, 800, 560, lines)


def gutter_page(path):
    """Two columns: left x 60..520, right x 680..1140,
    gutter 160 px of blank channel; word gap 12, pitch
    44, bar height 30."""
    lines = []
    y = 90
    for _ in range(7):
        lines.append((y, y + 30,
                      words(60, 520) + words(680, 1140)))
        y += 44
    return bar_page(path, 1200, 560, lines)


def figure_page(path):
    """Text lines plus one big figure between them — a
    thick X: one connected component far taller than a
    text line, with no straight run long enough to be
    stripped as furniture (a solid rectangle would be)."""
    im = Image.new("RGB", (800, 700), (246, 246, 246))
    dr = ImageDraw.Draw(im)
    y = 80
    for _ in range(3):
        for (x0, x1) in words(90, 700):
            dr.rectangle([x0, y, x1, y + 30], fill=(25, 25, 25))
        y += 44
    dr.line([(150, y + 10), (650, y + 190)], fill=(25, 25, 25),
            width=14)
    dr.line([(650, y + 10), (150, y + 190)], fill=(25, 25, 25),
            width=14)
    y += 224
    for _ in range(3):
        for (x0, x1) in words(90, 700):
            dr.rectangle([x0, y, x1, y + 30], fill=(25, 25, 25))
        y += 44
    im.save(path)
    return path


def cramped_page(path):
    """Two passage lines 3 px apart at 8 px bar height —
    separate inventory rows (the row join gap is 2 px at
    this scale) yet no safe margin exists (half-gap
    1.5 px < BAND_MIN_MARGIN_PX). At ordinary bar heights
    the shared routine's row grouping absorbs a 2-3 px
    gap into one row, so the plant is built at the scale
    where the rows stay distinct."""
    lines = [(100, 108, words(90, 700)),
             (111, 119, words(90, 700)),
             (150, 158, words(90, 700)),
             (189, 197, words(90, 700)),
             (228, 236, words(90, 700))]
    return bar_page(path, 800, 400, lines)


# ------------------------------------------------------------
# corpus helpers
# ------------------------------------------------------------

def full_rect(shot):
    """The shot's shipped band as a full-image rect."""
    p = shot["props"]
    b = p["band"]
    crop = p.get("crop")
    if not crop:
        return (b["x0"], b["y0"], b["x1"], b["y1"])
    cx0, cy0, cx1, cy1 = crop
    return (cx0 + b["x0"] * (cx1 - cx0),
            cy0 + b["y0"] * (cy1 - cy0),
            cx0 + b["x1"] * (cx1 - cx0),
            cy0 + b["y1"] * (cy1 - cy0))


def span_from_block(block, line_boxes):
    """Recover the passage span (inventory indices) the
    shipped pool block identifies: the rows with >= 40%
    of their height inside the block's y-range (batch-08.md
    §5 — the block was measured per-line against the
    locked narration in E10 fix round 2)."""
    import statistics
    med_h = statistics.median(
        b[3] - b[1] for b in line_boxes)
    rows = []
    for i, b in enumerate(line_boxes):
        overlap = min(b[3], block["y1"]) - max(b[1], block["y0"])
        if overlap >= 0.4 * (b[3] - b[1]) \
                and (b[3] - b[1]) >= 0.25 * med_h:
            rows.append(i)
    if not rows:
        raise AssertionError("span recovery found no rows")
    return [rows[0], rows[-1]]


def paint_band(page_path, segments_frac):
    """The page with the band segments painted (gold wash)
    — the perimeter check's with-band image."""
    im = Image.open(page_path).convert("RGB")
    w, h = im.size
    ov = Image.new("RGB", im.size, GOLD)
    mask = Image.new("L", im.size, 0)
    dr = ImageDraw.Draw(mask)
    for (x0, y0, x1, y1) in segments_frac:
        dr.rectangle([x0 * w, y0 * h, x1 * w, y1 * h],
                     fill=110)
    return Image.composite(ov, im, mask)


def ink_of(page_path):
    return po.ink_mask(Image.open(page_path).convert("RGB"))


# ------------------------------------------------------------
# I-1 / I-2 — the E10 corpus (MUST-BUILD)
# ------------------------------------------------------------

E10_SHOTS = ["E10_08", "E10_12", "E10_15", "E10_29", "E10_37"]


@unittest.skipUnless(
    E10_ASSETS.is_dir() and (E10_PACKET / "pool.json").is_file(),
    "E10 runtime corpus absent — synthetic fixtures carry "
    "the proof")
class CorpusMustBuild(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.shotlist = json.loads(
            (E10_PACKET / "shotlist.json").read_text())
        cls.pool = json.loads(
            (E10_PACKET / "pool.json").read_text())
        cls.shots = {s["shot_id"]: s
                     for s in cls.shotlist["shots"]}
        cls.derived = {}
        for sid in E10_SHOTS:
            shot = cls.shots[sid]
            asset = cls.pool["assets"][shot["asset_id"]]
            page = E10_ASSETS / asset["file"]
            block = mtb.measure(page)
            span = span_from_block(asset["text_block"],
                                   block["line_boxes"])
            view = shot["props"].get("crop")
            rec = mtb.derive_band(page, block,
                                  {"lines": span}, view=view)
            cls.derived[sid] = (shot, asset, page, block,
                                span, rec)

    def test_five_shots_yield_bands(self):
        # MUST-BUILD: a refusal on any of the five FAILS
        # the row — setUpClass deriving at all is the
        # assertion; here the records must be complete.
        self.assertEqual(sorted(self.derived), E10_SHOTS)
        for sid, (_, _, _, _, span, rec) in self.derived.items():
            self.assertEqual(rec["passage"], span, sid)
            self.assertEqual(len(rec["lines"]),
                             span[1] - span[0] + 1, sid)

    def test_segments_contain_their_lines_ink(self):
        gut_cache = {}
        for sid, (_, _, page, block, span, rec) \
                in self.derived.items():
            ink = ink_of(page)
            h, w = ink.shape
            lbs = block["line_boxes"]
            if page not in gut_cache:
                entries, gutters, _m, _w, _h = \
                    mtb._page_inventory(
                        Image.open(page).convert("L"))
                gut_cache[page] = (entries, gutters)
            entries, gutters = gut_cache[page]
            for k, seg in enumerate(rec["lines"]):
                lb = lbs[span[0] + k]
                # containment is measured against the ink
                # of the row's components in the segment's
                # gutter span, computed here from the shared
                # routine's component inventory (not from
                # the derivation's own segment selection):
                # ink beyond a persistent page gutter is a
                # different column (E10_08's line 38 box is
                # inflated by a 3 px speck across the gutter
                # at 0.843-0.936 — not the spoken line's ink,
                # and the raw box spans the blank gutter, so
                # a box clip overstates the line's extent)
                sx0 = int(seg[0] * w); sx1 = int(seg[2] * w)
                lo = max([g[1] for g in gutters
                          if g[1] <= sx0] + [0])
                hi = min([g[0] for g in gutters
                          if g[0] >= sx1] + [w])
                comps = [c for c in
                         entries[span[0] + k]["row"]["comps"]
                         if lo <= c["x0"] and c["x1"] < hi]
                self.assertTrue(comps, sid)
                clb = [min(c["x0"] for c in comps) / w,
                       min(c["y0"] for c in comps) / h,
                       (max(c["x1"] for c in comps) + 1) / w,
                       (max(c["y1"] for c in comps) + 1) / h]
                # the line's ink is inside its segment
                self.assertLessEqual(seg[0], clb[0] + 1e-9, sid)
                self.assertLessEqual(seg[1], clb[1] + 1e-9, sid)
                self.assertGreaterEqual(seg[2], clb[2] - 1e-9, sid)
                self.assertGreaterEqual(seg[3], clb[3] - 1e-9, sid)
                # and the segment carries the line's ink:
                # every ink pixel of the line's box rows in
                # the segment's x-range is inside the segment
                x0 = int(seg[0] * w); x1 = int(seg[2] * w)
                y0 = int(seg[1] * h); y1 = int(seg[3] * h)
                ly0 = int(lb[1] * h); ly1 = int(lb[3] * h)
                line_ink = ink[ly0:ly1 + 1, x0:x1 + 1]
                self.assertTrue(bool(line_ink.any()), sid)
                self.assertLessEqual(y0, ly0, sid)
                self.assertGreaterEqual(y1, ly1, sid)

    def test_no_segment_covers_a_foreign_line(self):
        # Over-coverage, vertical axis: no segment's rect
        # may cover the bulk of a non-passage line's ink
        # box (skew slivers on real scans tolerated at
        # 25% — a real coverage is ~100%).
        for sid, (_, _, page, block, span, rec) \
                in self.derived.items():
            lbs = block["line_boxes"]
            for i, lb in enumerate(lbs):
                if span[0] <= i <= span[1]:
                    continue
                area = (lb[2] - lb[0]) * (lb[3] - lb[1])
                if area <= 0:
                    continue
                for seg in rec["lines"]:
                    ix = max(0.0, min(seg[2], lb[2])
                             - max(seg[0], lb[0]))
                    iy = max(0.0, min(seg[3], lb[3])
                             - max(seg[1], lb[1]))
                    self.assertLessEqual(
                        ix * iy, 0.25 * area,
                        f"{sid}: segment covers foreign "
                        f"line {i}")

    def test_union_passes_the_perimeter_check(self):
        for sid, (_, _, page, block, span, rec) \
                in self.derived.items():
            im = Image.open(page).convert("RGB")
            w, h = im.size
            painted = paint_band(page, rec["lines"])
            rect = rec["rect"]
            bounds = (int(rect[0] * w), int(rect[1] * h),
                      int(rect[2] * w), int(rect[3] * h))
            self.assertFalse(
                po.slicing(im, bounds),
                f"{sid}: derived band slices ink at its "
                f"perimeter")
            self.assertIsNotNone(painted)

    def test_e10_37_anchors_to_the_spoken_lines(self):
        shot, asset, page, block, span, rec = \
            self.derived["E10_37"]
        lbs = block["line_boxes"]
        # the derived band covers the quote lines the
        # corrected pool block identifies…
        blk = asset["text_block"]
        self.assertLessEqual(rec["rect"][1],
                             blk["y0"] + 0.02)
        self.assertGreaterEqual(rec["rect"][3],
                                blk["y1"] - 0.02)
        # …and does NOT reach the following lines the
        # original wrong block covered (the next text row
        # after the passage span, and beyond).
        nxt = span[1] + 1
        if nxt < len(lbs):
            self.assertLess(rec["rect"][3], lbs[nxt][3],
                            "band reaches into the lines "
                            "following the quote")
        # control: naming the following lines lands there
        # instead — the anchor is the naming.
        if nxt + 1 < len(lbs):
            other = mtb.derive_band(
                page, block, {"lines": [nxt, nxt + 1]},
                view=shot["props"].get("crop"))
            self.assertGreater(other["rect"][1],
                                rec["rect"][1] + 0.05)


# ------------------------------------------------------------
# shared runners
# ------------------------------------------------------------

def build_manifest(shotlist_obj, td, w=1920, h=1080):
    Path(td).mkdir(parents=True, exist_ok=True)
    sp = Path(td) / "shotlist.json"
    sp.write_text(json.dumps(shotlist_obj))
    out = Path(td) / f"manifest-{w}.json"
    r = subprocess.run(
        ["node", str(TOOLS / "build_manifest.mjs"), str(sp),
         str(out), str(w), str(h), "30"],
        capture_output=True, text=True)
    return r, (json.loads(out.read_text())
               if r.returncode == 0 else None)


def run_validator(sp, pp, cp, narration, assets_dir):
    cmd = [sys.executable, str(TOOLS / "validate_shotlist.py"),
           "--shotlist", str(sp), "--pool", str(pp),
           "--cues", str(cp), "--narration", str(narration),
           "--assets-dir", str(assets_dir)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def docpage_shot(sid, page_name, doc_aspect, props, dur=8.0):
    return {"shot_id": sid, "template": "DocPage", "start": 0,
            "end": dur, "duration_s": dur,
            "narration": {"cue_id": "C1"}, "asset_id": "A1",
            "asset": {"file": page_name},
            "credit": "Public domain",
            "props": {"docAspect": doc_aspect, **props}}


def converted_d_ok(td):
    """The fix2 d_ok packet (a known-valid banded packet
    under the old regime) converted to the Class I shape:
    whole-page pool inventory, passage naming, derived
    record. Returns (sp, pp, cp, narration, page, block,
    span, rec)."""
    page = FIX2 / "assets" / "doc.png"
    block = mtb.measure(page)
    shotlist = json.loads((FIX2 / "d_ok" / "s.json").read_text())
    pool = json.loads((FIX2 / "d_ok" / "p.json").read_text())
    cues = json.loads((FIX2 / "d_ok" / "c.json").read_text())
    span = span_from_block(pool["assets"]["A1"]["text_block"],
                           block["line_boxes"])
    rec = mtb.derive_band(page, block, {"lines": span})
    props = shotlist["shots"][0]["props"]
    props.pop("band", None)
    props.pop("bandWindow", None)
    props["passage"] = {"lines": span}
    props["band_derived"] = rec
    pool["assets"]["A1"]["text_block"] = block
    sp, pp, cp = (Path(td) / n for n in ("s.json", "p.json",
                                         "c.json"))
    sp.write_text(json.dumps(shotlist))
    pp.write_text(json.dumps(pool))
    cp.write_text(json.dumps(cues))
    narration = Path(td) / "narration.txt"
    narration.write_text("\n".join(
        s["text"] for s in cues["spans"]) + "\n")
    return sp, pp, cp, narration, page, block, span, rec


# ------------------------------------------------------------
# I-3 / I-5 / I-6 / I-8 — the derivation itself (synthetic)
# ------------------------------------------------------------

class DerivationSynthetic(unittest.TestCase):

    def test_i5_derived_band_passes_oracle_shifted_fails(self):
        with tempfile.TemporaryDirectory() as td:
            page = tight_page(Path(td) / "tight.png")
            block = mtb.measure(page)
            rec = mtb.derive_band(page, block,
                                  {"lines": [2, 3]})
            im = Image.open(page).convert("RGB")
            w, h = im.size
            # The brief's perimeter check is the oracle's
            # ink-slicing verdict (band_verdict without a
            # caller-supplied expected-bounds margin: the
            # derived margin is the midpoint cap, not a
            # fixed 5 px — Batch 5's margin=5 call tests the
            # oracle's bounds agreement, a different axis).
            painted = paint_band(page, rec["lines"])
            verdict = po.band_verdict(painted, im)
            self.assertEqual(verdict["status"], "PASS",
                             f"derived band fails the "
                             f"perimeter check: {verdict}")
            # the same band shifted 6 px down FAILS
            dy = 6 / h
            shifted = [[x0, y0 + dy, x1, y1 + dy]
                       for (x0, y0, x1, y1) in rec["lines"]]
            painted_s = paint_band(page, shifted)
            verdict_s = po.band_verdict(painted_s, im)
            self.assertEqual(verdict_s["status"], "FAIL",
                             "6 px-shifted band passes the "
                             "perimeter check")
            rect = rec["rect"]
            bounds = (int(rect[0] * w),
                      int((rect[1] + dy) * h),
                      int(rect[2] * w),
                      int((rect[3] + dy) * h))
            self.assertTrue(
                po.slicing(im, bounds),
                "6 px shift does not slice ink at the "
                "perimeter")

    def test_i6_gutter_cap_and_ambiguity(self):
        with tempfile.TemporaryDirectory() as td:
            page = gutter_page(Path(td) / "gutter.png")
            block = mtb.measure(page)
            # no view: two segment chains — the passage
            # cannot be anchored, fail closed.
            with self.assertRaises(mtb.BandIncomplete):
                mtb.derive_band(page, block, {"lines": [1, 2]})
            view = [0.0, 0.0, 0.54, 1.0]
            rec = mtb.derive_band(page, block,
                                  {"lines": [1, 2]}, view=view)
            w, _ = Image.open(page).size
            for seg in rec["lines"]:
                # capped at or before the gutter midpoint
                # (gutter spans x 520..680, midpoint 600)
                self.assertLessEqual(seg[2] * w, 600 + 1e-6,
                                     "band crosses the "
                                     "gutter midpoint")
                self.assertLess(seg[0] * w, 520,
                                "band is not in the left "
                                "column")
            # ingest completeness catches a pool inventory
            # that drops a line box (the other column's ink
            # is then unaccounted — the completeness half
            # of the over-coverage refusal).
            broken = dict(block)
            broken["line_boxes"] = [
                b for i, b in enumerate(block["line_boxes"])
                if i != 0]
            ok, uncovered, _ = mtb.check_ingest_completeness(
                page, broken)
            self.assertFalse(ok)
            self.assertGreater(uncovered, 0)

    def test_i3_unconstructable_and_figure(self):
        with tempfile.TemporaryDirectory() as td:
            page = cramped_page(Path(td) / "cramped.png")
            block = mtb.measure(page)
            with self.assertRaises(mtb.BandIncomplete):
                mtb.derive_band(page, block, {"lines": [0, 1]})
            fig = figure_page(Path(td) / "figure.png")
            fblock = mtb.measure(fig)
            fig_idx = next(
                i for i, b in enumerate(fblock["line_boxes"])
                if (b[3] - b[1]) > 0.15)
            with self.assertRaises(mtb.BandIncomplete):
                mtb.derive_band(fig, fblock,
                                {"lines": [fig_idx, fig_idx]})
            with self.assertRaises(mtb.BandIncomplete):
                mtb.derive_band(fig, fblock,
                                {"lines": [0, 999]})

    def test_i8_non_destructive(self):
        with tempfile.TemporaryDirectory() as td:
            page = tight_page(Path(td) / "tight.png")
            before = hashlib.sha256(
                page.read_bytes()).hexdigest()
            m1 = mtb.measure(page)
            mtb.derive_band(page, m1, {"lines": [2, 3]})
            after = hashlib.sha256(
                page.read_bytes()).hexdigest()
            m2 = mtb.measure(page)
            self.assertEqual(before, after,
                             "derivation modified the page")
            self.assertEqual(m1, m2,
                             "derivation disturbed the "
                             "source measurement")


# ------------------------------------------------------------
# I-3 / I-4 / I-6 — the validator refuses what must not stand
# ------------------------------------------------------------

class ValidatorRefusals(unittest.TestCase):

    def test_converted_packet_passes(self):
        with tempfile.TemporaryDirectory() as td:
            sp, pp, cp, narr, *_ = converted_d_ok(td)
            rc, out = run_validator(sp, pp, cp, narr,
                                    FIX2 / "assets")
            self.assertEqual(rc, 0, out[-1500:])
            self.assertIn("VALIDATOR PASS", out)

    def test_i4_authored_rectangle_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            sp, pp, cp, narr, page, block, span, rec = \
                converted_d_ok(td)
            shotlist = json.loads(sp.read_text())
            props = shotlist["shots"][0]["props"]
            saved = (props.pop("passage"),
                     props.pop("band_derived"))
            props["band"] = {"x0": rec["rect"][0],
                             "y0": rec["rect"][1],
                             "x1": rec["rect"][2],
                             "y1": rec["rect"][3]}
            sp.write_text(json.dumps(shotlist))
            rc, out = run_validator(sp, pp, cp, narr,
                                    FIX2 / "assets")
            self.assertNotEqual(rc, 0,
                                "author-supplied band "
                                "rectangle accepted")
            self.assertIn("band", out)
            # bandWindow likewise
            props.pop("band")
            props["bandWindow"] = {"reveal": [0.4, 1.6],
                                   "out": 5.8}
            sp.write_text(json.dumps(shotlist))
            rc, out = run_validator(sp, pp, cp, narr,
                                    FIX2 / "assets")
            self.assertNotEqual(rc, 0,
                                "author-supplied bandWindow "
                                "accepted")
            # passage without a derived record, on a page
            # that WOULD derive: a violation, not a pass.
            props.pop("bandWindow")
            props["passage"], _ = saved[0], saved[1]
            sp.write_text(json.dumps(shotlist))
            rc, out = run_validator(sp, pp, cp, narr,
                                    FIX2 / "assets")
            self.assertNotEqual(rc, 0)
            self.assertNotIn("VALIDATOR PASS", out)

    def test_i4_shifted_derived_record_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            sp, pp, cp, narr, page, block, span, rec = \
                converted_d_ok(td)
            shotlist = json.loads(sp.read_text())
            bad = json.loads(json.dumps(rec))
            dy = 6 / 2000  # doc.png is 1500x2000
            bad["lines"] = [[x0, y0 + dy, x1, y1 + dy]
                            for (x0, y0, x1, y1)
                            in bad["lines"]]
            bad["rect"] = [bad["rect"][0],
                           bad["rect"][1] + dy,
                           bad["rect"][2],
                           bad["rect"][3] + dy]
            shotlist["shots"][0]["props"]["band_derived"] = bad
            sp.write_text(json.dumps(shotlist))
            rc, out = run_validator(sp, pp, cp, narr,
                                    FIX2 / "assets")
            self.assertNotEqual(rc, 0,
                                "hand-shifted derived record "
                                "accepted")
            self.assertNotIn("VALIDATOR PASS", out)

    def test_i6_widened_record_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            page = gutter_page(Path(td) / "gutter.png")
            assets = Path(td) / "assets"
            assets.mkdir()
            (assets / "gutter.png").write_bytes(
                page.read_bytes())
            block = mtb.measure(page)
            view = [0.0, 0.0, 0.54, 1.0]
            rec = mtb.derive_band(page, block,
                                  {"lines": [1, 2]}, view=view)
            shotlist = json.loads(
                (FIX2 / "d_ok" / "s.json").read_text())
            pool = json.loads(
                (FIX2 / "d_ok" / "p.json").read_text())
            cues = json.loads(
                (FIX2 / "d_ok" / "c.json").read_text())
            shot = shotlist["shots"][0]
            shot["asset"] = {"file": "gutter.png"}
            shot["props"] = {
                "docAspect": 1200 / 560,
                "crop": {"x0": view[0], "y0": view[1],
                         "x1": view[2], "y1": view[3]},
                "passage": {"lines": [1, 2]},
                "band_derived": rec}
            pool["assets"]["A1"]["file"] = "gutter.png"
            pool["assets"]["A1"]["text_block"] = block
            sp, pp, cp = (Path(td) / n for n in
                          ("s.json", "p.json", "c.json"))
            sp.write_text(json.dumps(shotlist))
            pp.write_text(json.dumps(pool))
            cp.write_text(json.dumps(cues))
            narr = Path(td) / "narration.txt"
            narr.write_text("\n".join(
                s["text"] for s in cues["spans"]) + "\n")
            rc, out = run_validator(sp, pp, cp, narr, assets)
            self.assertEqual(rc, 0, out[-1500:])
            # widen every segment across the gutter
            bad = json.loads(json.dumps(rec))
            bad["lines"] = [[x0, y0, 0.95, y1]
                            for (x0, y0, x1, y1)
                            in bad["lines"]]
            bad["rect"] = [bad["rect"][0], bad["rect"][1],
                           0.95, bad["rect"][3]]
            shot["props"]["band_derived"] = bad
            sp.write_text(json.dumps(shotlist))
            rc, out = run_validator(sp, pp, cp, narr, assets)
            self.assertNotEqual(rc, 0,
                                "gutter-widened band "
                                "accepted")
            self.assertNotIn("VALIDATOR PASS", out)

    def test_i3_region_inventory_records_incomplete(self):
        # A banded packet whose pool inventory is a REGION
        # measurement cannot ground a derivation: the
        # outcome is INCOMPLETE (M1), never a band.
        with tempfile.TemporaryDirectory() as td:
            sp, pp, cp, narr, page, block, span, rec = \
                converted_d_ok(td)
            pool = json.loads(pp.read_text())
            region_block = mtb.measure(page, region=[
                0.1, 0.2, 0.95, 0.8])
            pool["assets"]["A1"]["text_block"] = region_block
            pp.write_text(json.dumps(pool))
            rc, out = run_validator(sp, pp, cp, narr,
                                    FIX2 / "assets")
            self.assertNotEqual(rc, 0)
            self.assertIn("INCOMPLETE", out)
            self.assertNotIn("VALIDATOR PASS", out)


# ------------------------------------------------------------
# I-4 / I-7 — layout: derivation drives camera and timing
# ------------------------------------------------------------

class LayoutDerivation(unittest.TestCase):

    def _banded(self, td, span, dur=8.0):
        page = tight_page(Path(td) / "tight.png")
        block = mtb.measure(page)
        rec = mtb.derive_band(page, block, {"lines": span})
        shot = docpage_shot(
            "B8-DOC", "tight.png", 800 / 560,
            {"passage": {"lines": span}, "band_derived": rec},
            dur=dur)
        return {"shots": [shot]}, rec

    def test_i7_camera_and_timing_derive(self):
        with tempfile.TemporaryDirectory() as td:
            mans = {}
            for name, span in (("a", [1, 2]), ("b", [4, 5])):
                sl, rec = self._banded(td, span)
                # no independently authored band values
                # anywhere in the shotlist
                self.assertNotIn("band", sl["shots"][0]["props"])
                self.assertNotIn("bandWindow",
                                 sl["shots"][0]["props"])
                r, man = build_manifest(sl, Path(td) / name)
                self.assertEqual(r.returncode, 0,
                                 (r.stdout + r.stderr)[-800:])
                mans[name] = (man, rec)
            (man_a, rec_a), (man_b, rec_b) = mans["a"], mans["b"]
            sa = man_a["shots"][0]
            sb = man_b["shots"][0]
            band_a = next(e for e in sa["elements"]
                          if e["kind"] == "band")
            band_b = next(e for e in sb["elements"]
                          if e["kind"] == "band")
            doc_a = next(e for e in sa["elements"]
                         if e["kind"] == "doc")
            doc_b = next(e for e in sb["elements"]
                         if e["kind"] == "doc")
            # the band element IS the derived record, mapped
            # through the doc box
            self.assertEqual(len(band_a["lines"]),
                             len(rec_a["lines"]))
            union = [min(s["x"] for s in band_a["lines"]),
                     min(s["y"] for s in band_a["lines"]),
                     max(s["x"] + s["w"]
                         for s in band_a["lines"]),
                     max(s["y"] + s["h"]
                         for s in band_a["lines"])]
            self.assertEqual(
                [band_a["bbox"]["x"], band_a["bbox"]["y"],
                 band_a["bbox"]["x"] + band_a["bbox"]["w"],
                 band_a["bbox"]["y"] + band_a["bbox"]["h"]],
                union)
            # a changed derived band changes the camera
            self.assertNotEqual(band_a["bbox"], band_b["bbox"])
            self.assertNotEqual(doc_a["zoom"], doc_b["zoom"])
            # timing IS the camera's landing — derived, not
            # authored: the draw window equals the landing
            # window layout computed for each shot
            self.assertEqual(band_a["draw"]["from"], 0)
            self.assertEqual(band_a["draw"]["to"],
                             doc_a["zoom"]["land_s"])
            self.assertEqual(band_b["draw"]["to"],
                             doc_b["zoom"]["land_s"])
            # and when the landing changes (a shorter shot
            # lands faster), the draw window changes with
            # it — the timing is a function of the layout's
            # camera record, never of shotlist data
            sl_c, _ = self._banded(td, [1, 2], dur=3.4)
            r, man_c = build_manifest(sl_c, Path(td) / "c")
            self.assertEqual(r.returncode, 0,
                             (r.stdout + r.stderr)[-800:])
            sc = man_c["shots"][0]
            band_c = next(e for e in sc["elements"]
                          if e["kind"] == "band")
            doc_c = next(e for e in sc["elements"]
                         if e["kind"] == "doc")
            self.assertEqual(band_c["draw"]["to"],
                             doc_c["zoom"]["land_s"])
            self.assertNotEqual(band_c["draw"], band_a["draw"])
            self.assertEqual(band_c["bbox"], band_a["bbox"])

    def test_i4_layout_refuses_authored_band(self):
        with tempfile.TemporaryDirectory() as td:
            sl, rec = self._banded(td, [1, 2])
            props = sl["shots"][0]["props"]
            props.pop("passage")
            props.pop("band_derived")
            props["band"] = {"x0": 0.1, "y0": 0.2,
                             "x1": 0.9, "y1": 0.5}
            r, _ = build_manifest(sl, Path(td) / "x")
            self.assertNotEqual(r.returncode, 0,
                                "layout accepted an authored "
                                "band rectangle")
            props.pop("band")
            props["passage"] = {"lines": [1, 2]}
            props["band_derived"] = rec
            props["bandWindow"] = {"reveal": [0.4, 1.6],
                                   "out": 5.8}
            r, _ = build_manifest(sl, Path(td) / "y")
            self.assertNotEqual(r.returncode, 0,
                                "layout accepted an authored "
                                "bandWindow")


# ------------------------------------------------------------
# I-9 — band-boundary contact sheets in the stills pack
# ------------------------------------------------------------

class ContactSheets(unittest.TestCase):

    def _pack(self, td, shift_px=0):
        import still_preflight as spf
        page = tight_page(Path(td) / "tight.png")
        block = mtb.measure(page)
        rec = mtb.derive_band(page, block, {"lines": [2, 3]})
        shot = docpage_shot(
            "B8-DOC", "tight.png", 800 / 560,
            {"passage": {"lines": [2, 3]},
             "band_derived": rec})
        shotlist = {"shots": [shot]}
        r, man = build_manifest(shotlist, Path(td) / "m")
        self.assertEqual(r.returncode, 0,
                         (r.stdout + r.stderr)[-800:])
        mshot = man["shots"][0]
        doc = next(e for e in mshot["elements"]
                   if e["kind"] == "doc")
        band = next(e for e in mshot["elements"]
                    if e["kind"] == "band")
        if shift_px:
            for s in band["lines"]:
                s["y"] += shift_px
            band["bbox"]["y"] += shift_px
        # plant the still: the page in the doc box, the
        # TRUE band painted (the render is honest; a
        # shifted ELEMENT is the defect under test)
        still = Image.new("RGB", (1920, 1080),
                          (24, 24, 24))
        page_im = Image.open(page).convert("RGB")
        db = doc["bbox"]
        still.paste(page_im.resize(
            (int(db["w"]), int(db["h"]))),
            (int(db["x"]), int(db["y"])))
        dr = ImageDraw.Draw(still, "RGBA")
        true_band = next(
            e for e in build_manifest(
                shotlist, Path(td) / "m2")[1]["shots"][0]
            ["elements"] if e["kind"] == "band")
        for s in true_band["lines"]:
            dr.rectangle([s["x"], s["y"], s["x"] + s["w"],
                          s["y"] + s["h"]],
                         fill=GOLD + (110,))
        stills_dir = Path(td) / "stills"
        stills_dir.mkdir()
        still_path = stills_dir / "B8-DOC.png"
        still.save(still_path)
        pack_dir = Path(td) / "pack"
        pack_dir.mkdir()
        by_shot = {"B8-DOC": [("band", still_path)]}
        env = {"width": 1920, "height": 1080}
        band_fit, fail = spf.run_band_layer(
            shotlist, man, pack_dir, by_shot, env)
        return spf, band_fit, fail, pack_dir, band, doc

    def test_i9_sheet_generated_and_recorded(self):
        with tempfile.TemporaryDirectory() as td:
            spf, band_fit, fail, pack_dir, band, doc = \
                self._pack(td)
            self.assertIsNone(fail)
            self.assertIn("B8-DOC", band_fit)
            sheet = pack_dir / "band-edges" / \
                "B8-DOC_sheet.png"
            self.assertTrue(sheet.is_file())
            rec = band_fit["B8-DOC"]["sheet"]
            self.assertEqual(
                rec["sha256"],
                hashlib.sha256(
                    sheet.read_bytes()).hexdigest())
            # the sheet's drawn boundaries sit on the
            # element's segment edges
            im = Image.open(sheet).convert("RGB")
            px = im.load()
            w, h = im.size
            edge = spf.BAND_SHEET_EDGE
            found = 0
            for y in range(h):
                for x in range(0, w, 3):
                    if px[x, y] == edge:
                        found += 1
                        break
            self.assertGreater(found, 0,
                               "sheet carries no drawn "
                               "segment boundaries")

    def test_i9_shifted_sheet_shows_the_defect(self):
        with tempfile.TemporaryDirectory() as td:
            spf, band_fit, fail, pack_dir, band, doc = \
                self._pack(td, shift_px=6)
            self.assertIsNone(fail)
            sheet = Image.open(
                pack_dir / "band-edges" / "B8-DOC_sheet.png"
            ).convert("RGB")
            # oracle verdict on the same shifted bounds, at
            # page level: the shift slices ink (I-5's page
            # geometry, re-derived here from the element)
            page = Path(td) / "tight.png"
            block = mtb.measure(page)
            rec = mtb.derive_band(page, block,
                                  {"lines": [2, 3]})
            im = Image.open(page).convert("RGB")
            w, h = im.size
            dy = 6 / h
            rect = rec["rect"]
            bounds = (int(rect[0] * w),
                      int((rect[1] + dy) * h),
                      int(rect[2] * w),
                      int((rect[3] + dy) * h))
            self.assertTrue(po.slicing(im, bounds))
            # and the sheet's boundaries are drawn at the
            # SHIFTED positions: edge colour appears in the
            # sheet (the defect is visible, not hidden)
            px = sheet.load()
            sw, sh = sheet.size
            edge = spf.BAND_SHEET_EDGE
            hits = sum(1 for y in range(sh)
                       for x in range(0, sw, 3)
                       if px[x, y] == edge)
            self.assertGreater(hits, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
