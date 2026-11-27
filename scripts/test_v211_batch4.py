#!/usr/bin/env python3
"""v2.11 Batch 4 (Class G) fixtures: shared ink measurement,
the one-place partial derivation, and the owned ingest
completeness check.

Row 10 of BUILD-BRIEF-v3 + ERRATA-1 E-4. Every fixture here
was run RED against batch-start HEAD a765244 before the fix
(receipt: docs/ledger/task/v211/fixtures-red-batch4.txt) and
must run GREEN after it (fixtures-green-batch4.txt).

Shapes (synthetic PIL bar pages in the fix3_measurer style,
plus the real fix2 doc.png for the end-to-end pair):
  G-a double-space sentence page — MUST-BUILD (true ink)
  G-b minority-long-line page    — MUST-BUILD (true ink)
  G-c1/G-c2 aligned columns across a 45 px / 0.20 in gutter —
      dominant column or refusal, NEVER a silent merge
  G-d enclosing region collapses the extent to a sliver —
      measures true or refuses, never the sliver
  G-e page furniture (frame + rules touching ascenders) is
      excluded before extent derivation
  G-f/G-g sliced blocks mark partial (region slice; the
      1–6 px slice window of item 29)
  G-h aligned 3-column grid — MUST-REFUSE (the named residual)
  G-i ingest completeness: uncovered ink FAILS, covered passes
  G-j a region-less measurement records the whole image
  V-* the validator guard consumes the measurer's recorded
      evidence only (item 29; M2 deletion-proof)
  E-4 the 3 px slice caught END-TO-END through a real
      DocPage packet (ingest -> measurer -> validator)

Run: python3 -B scripts/test_v211_batch4.py
"""
import hashlib
import inspect
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
sys.path.insert(0, str(TOOLS))
import measure_text_block as mtb  # noqa: E402
import validate_shotlist as vs  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

FIX2 = TOOLS / "redteam_fixtures" / "harvest7" / "fix2"
DOC = FIX2 / "assets" / "doc.png"
VALIDATOR = TOOLS / "validate_shotlist.py"

FAILS = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def words(d, x, y, widths, gap=24, hgt=28):
    for wd in widths:
        d.rectangle([x, y, x + wd, y + hgt], fill=0)
        x += wd + gap
    return x - gap


def page(tmp, name, w, h, fn):
    im = Image.new("L", (w, h), 255)
    fn(ImageDraw.Draw(im))
    p = tmp / name
    im.save(p)
    return p


def measure_or_refused(path, region=None):
    """("ok", block) | ("refused", msg) | ("error", msg)."""
    try:
        return "ok", mtb.measure(path, region)
    except Exception as e:  # noqa: BLE001 - verdict routing
        if type(e).__name__ == "MeasureRefused":
            return "refused", str(e)
        return "error", f"{type(e).__name__}: {e}"


with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)

    # ---------- G-a: double-space sentence page -------------
    # Left group ends 486/1200 = 0.405; a 48 px sentence gap
    # (double the 24 px word gap); continuation to 0.741.
    def draw_a(d):
        y = 200
        for _ in range(6):
            assert words(d, 120, y, [90, 80, 70, 54]) == 486
            assert words(d, 534, y, [60, 55, 52, 48, 44]) == 889
            y += 64

    pa = page(tmp, "a.png", 1200, 1600, draw_a)
    st, b = measure_or_refused(pa)
    expect("G-a double-space page measures TRUE ink (x1>=0.72)",
           st == "ok" and b["x1"] >= 0.72,
           f"{st} {b if st != 'ok' else b['x1']}")

    # ---------- G-b: minority long lines --------------------
    # All 8 lines end at 0.55; 2 continue across a 48 px
    # channel to 0.889. The old majority rule truncates.
    def draw_b(d):
        y = 300
        for i in range(8):
            assert words(d, 200, y, [170, 180, 160, 170, 124]) \
                == 1100
            if i in (2, 5):
                assert words(d, 1148, y,
                             [170, 145, 125, 118]) == 1778
            y += 64

    pb = page(tmp, "b.png", 2000, 2600, draw_b)
    st, b = measure_or_refused(pb)
    expect("G-b minority long lines measure TRUE ink (x1>=0.85)",
           st == "ok" and b["x1"] >= 0.85,
           f"{st} {b if st != 'ok' else b['x1']}")

    # ---------- G-c1: 45 px gutter --------------------------
    # Left column ends 0.7055; gutter 45 px; right column to
    # 0.843. Word gaps 14 px. Never a silent merge.
    def draw_c1(d):
        y = 300
        for _ in range(6):
            assert words(d, 200, y, [240, 260, 230, 280, 145],
                         gap=14) == 1411
            assert words(d, 1456, y, [120, 96], gap=14) == 1686
            y += 64

    pc1 = page(tmp, "c1.png", 2000, 2600, draw_c1)
    st, b = measure_or_refused(pc1)
    expect("G-c1 45px gutter: dominant or refusal, never merged",
           st == "refused" or (st == "ok" and b["x1"] <= 0.72),
           f"{st} {b if st != 'ok' else b['x1']}")

    # ---------- G-c2: 0.20 in gutter (40 px @ 200 dpi) ------
    # Item 28's numbers: left ends 0.5753, merged reads 0.9925.
    def draw_c2(d):
        y = 300
        for _ in range(6):
            assert words(d, 150, y, [200, 220, 190, 240, 95],
                         gap=14) == 1151
            assert words(d, 1191, y, [220, 245, 200, 87],
                         gap=14) == 1985
            y += 64

    pc2 = page(tmp, "c2.png", 2000, 2600, draw_c2)
    st, b = measure_or_refused(pc2)
    expect("G-c2 0.20in gutter: dominant or refusal, never merged",
           st == "refused" or (st == "ok" and b["x1"] <= 0.60),
           f"{st} {b if st != 'ok' else b['x1']}")

    # ---------- G-d: enclosing region sliver ----------------
    # A bold headline + 10 light lines. Whole-page: 11 lines.
    # With an enclosing region the old code collapses to 1.
    def draw_s(d):
        words(d, 200, 400, [300, 320, 280, 340, 260], hgt=56)
        y = 514
        for _ in range(10):
            words(d, 200, y, [120, 90])
            y += 58

    ps = page(tmp, "s.png", 2000, 2600, draw_s)
    st, b = measure_or_refused(ps)
    expect("G-d whole-page control measures all 11 lines",
           st == "ok" and b["lines"] == 11,
           f"{st} {b if st != 'ok' else b['lines']}")
    st, b = measure_or_refused(ps, (0.05, 0.13, 0.95, 0.55))
    expect("G-d enclosing region: true extent or refusal, "
           "never the sliver",
           st == "refused" or (st == "ok" and b["lines"] == 11
                               and b["y1"] >= 0.39),
           f"{st} {b if st != 'ok' else (b['lines'], b['y1'])}")

    # ---------- G-e: furniture ------------------------------
    # A printed frame (10 px rules) around the text plus a
    # thin rule touching the first line's ascenders. The
    # extent must be the TEXT bbox: x 350..1274, y 400..684
    # on a 2000x2600 page.
    def draw_e(d):
        y = 400
        for _ in range(5):
            words(d, 350, y, [180, 150, 200, 170, 160], gap=16)
            y += 64
        d.rectangle([200, 330, 1700, 340], fill=0)    # top rule
        d.rectangle([200, 750, 1700, 760], fill=0)    # bottom
        d.rectangle([200, 330, 210, 760], fill=0)     # left bar
        d.rectangle([1690, 330, 1700, 760], fill=0)   # right bar
        d.rectangle([350, 396, 1274, 399], fill=0)    # touching

    pe = page(tmp, "e.png", 2000, 2600, draw_e)
    st, b = measure_or_refused(pe)
    expect("G-e furniture excluded: extent is the text bbox",
           st == "ok" and abs(b["x0"] - 0.175) <= 0.004
           and abs(b["x1"] - 0.637) <= 0.004
           and abs(b["y0"] - 400 / 2600) <= 0.003
           and abs(b["y1"] - 684 / 2600) <= 0.003,
           f"{st} {b if st != 'ok' else (b['x0'], b['x1'], b['y0'], b['y1'])}")

    # ---------- G-f: sliced block at the brief's region -----
    # Text from x=80; region [0.05,0.1,0.85,0.9] left edge at
    # x=100 slices it. Region top/bottom sit in whitespace.
    def draw_f(d):
        y = 300
        for _ in range(6):
            words(d, 80, y, [200, 180, 220, 190], gap=20)
            y += 64

    pf = page(tmp, "f.png", 2000, 2600, draw_f)
    st, b = measure_or_refused(pf, (0.05, 0.1, 0.85, 0.9))
    expect("G-f sliced block at region [0.05,0.1,0.85,0.9] "
           "marks partial (left)",
           st == "ok" and b.get("partial") is True
           and "left" in (b.get("partial_edges") or []),
           f"{st} {b if st != 'ok' else (b.get('partial'), b.get('partial_edges'))}")

    # ---------- G-g: the 1-6 px slice window ----------------
    # Region left edge 3 px inside the text's left edge;
    # region width fraction 0.85 (old 0.005 rule cannot fire).
    def draw_g(d):
        y = 300
        for _ in range(6):
            words(d, 100, y, [200, 180, 220, 190, 150], gap=20)
            y += 64

    pg = page(tmp, "g.png", 2000, 2600, draw_g)
    st, b = measure_or_refused(pg, (0.0515, 0.1, 0.9, 0.9))
    expect("G-g 3px slice at the region edge marks partial",
           st == "ok" and b.get("partial") is True
           and "left" in (b.get("partial_edges") or []),
           f"{st} {b if st != 'ok' else (b.get('partial'), b.get('partial_edges'), b.get('region_edge_ink'))}")

    # ---------- G-h: aligned grid refuses -------------------
    def draw_t(d):
        y = 300
        for _ in range(6):
            words(d, 200, y, [150, 130], gap=16)
            words(d, 800, y, [140, 120], gap=16)
            words(d, 1400, y, [160, 110], gap=16)
            y += 64

    pt = page(tmp, "t.png", 2000, 2600, draw_t)
    st, b = measure_or_refused(pt)
    expect("G-h aligned 3-column grid REFUSES (named residual)",
           st == "refused", f"{st} {b}")
    r = subprocess.run([sys.executable, "-B", str(TOOLS /
                        "measure_text_block.py"), str(pt)],
                       capture_output=True, text=True)
    expect("G-h CLI refusal exits 3 with REFUSED",
           r.returncode == 3 and "REFUSED" in (r.stdout + r.stderr),
           f"rc={r.returncode} out={(r.stdout + r.stderr)[:200]}")

    # ---------- G-j: region default -------------------------
    st, b = measure_or_refused(pa)
    expect("G-j region-less measurement records [0,0,1,1]",
           st == "ok" and b.get("region") == [0.0, 0.0, 1.0, 1.0],
           f"{st} {b if st != 'ok' else b.get('region')}")

    # ---------- G-i: ingest completeness --------------------
    has_cc = hasattr(mtb, "check_ingest_completeness")
    expect("G-i completeness check exists (owned deliverable)",
           has_cc)
    if has_cc:
        def draw_i(d):
            y = 300
            for _ in range(4):
                words(d, 200, y, [200, 180, 220, 190], gap=20)
                y += 64

        pi = page(tmp, "i.png", 2000, 2600, draw_i)
        blk = mtb.measure(pi)
        ok, unc, _s = mtb.check_ingest_completeness(pi, blk)
        expect("G-i fully covered page passes completeness",
               ok and unc == 0, f"ok={ok} uncovered={unc}")
        planted = dict(blk)
        boxes = [bx for bx in blk["line_boxes"]]
        last = max(boxes, key=lambda bx: bx[3])
        planted["line_boxes"] = [bx for bx in boxes if bx != last]
        ok, unc, _s = mtb.check_ingest_completeness(pi, planted)
        expect("G-i ink outside every line box FAILS",
               not ok and unc > 0, f"ok={ok} uncovered={unc}")

        def draw_i2(d):
            draw_i(d)
            words(d, 200, 620, [200, 180, 220, 190], gap=20)

        pi2 = page(tmp, "i2.png", 2000, 2600, draw_i2)
        stale = dict(blk)
        stale["source_sha256"] = hashlib.sha256(
            pi2.read_bytes()).hexdigest()
        ok, unc, _s = mtb.check_ingest_completeness(pi2, stale)
        expect("G-i line added after measuring FAILS",
               not ok and unc > 0, f"ok={ok} uncovered={unc}")
        blk_doc = mtb.measure(DOC)
        ok, unc, _s = mtb.check_ingest_completeness(DOC, blk_doc)
        expect("G-i real page (doc.png) passes completeness",
               ok and unc == 0, f"ok={ok} uncovered={unc}")

    # ---------- V: the guard consumes recorded evidence -----
    def sliced(tb):
        return vs._block_sliced_edges(tb)

    expect("V-1 region_edge_ink ['left'] at x0=0.0075 FAILS "
           "the guard (item 29)",
           sliced({"x0": 0.0075, "y0": 0.1, "x1": 0.6,
                   "y1": 0.5, "region": [0.0, 0.0, 1.0, 1.0],
                   "region_edge_ink": ["left"]}) == ["left"],
           str(sliced({"x0": 0.0075, "y0": 0.1, "x1": 0.6,
                       "y1": 0.5, "region": [0.0, 0.0, 1.0, 1.0],
                       "region_edge_ink": ["left"]})))
    expect("V-2 partial=True with NO edge-ink entry still "
           "marks sliced",
           len(sliced({"x0": 0.3, "y0": 0.3, "x1": 0.6,
                       "y1": 0.6, "region": [0.0, 0.0, 1.0, 1.0],
                       "partial": True})) > 0)
    expect("V-3 recorded partial_edges beat geometry",
           sliced({"x0": 0.3, "y0": 0.3, "x1": 0.6, "y1": 0.6,
                   "region": [0.0, 0.0, 1.0, 1.0],
                   "partial": True,
                   "partial_edges": ["right"]}) == ["right"])
    expect("V-4 control: edge ink the block does not reach "
           "is not a slice",
           sliced({"x0": 0.16, "y0": 0.35, "x1": 0.658,
                   "y1": 0.455, "region": [0.0, 0.0, 1.0, 1.0],
                   "region_edge_ink": ["right"]}) == [])
    src_vs = inspect.getsource(vs._block_sliced_edges)
    src_mtb = (TOOLS / "measure_text_block.py").read_text()
    expect("V-6 M2 deletion-proof: no 0.005 second constant "
           "in either file's partial derivation",
           "0.005" not in src_vs and "0.005" not in src_mtb)

    # ---------- end-to-end packets (fix3 pattern) -----------
    def auto_narration(cues_path):
        spans = json.loads(Path(cues_path).read_text()) \
            .get("spans", [])
        lines = [s.get("text", "") for s in spans
                 if s.get("text")]
        fd, name = tempfile.mkstemp(prefix="narr-", suffix=".txt")
        with os.fdopen(fd, "w") as fh:
            fh.write("\n".join(lines) + "\n")
        return name

    def run_validate(shotlist, pool, cues, assets):
        cmd = [sys.executable, "-B", str(VALIDATOR),
               "--shotlist", str(shotlist), "--pool", str(pool),
               "--cues", str(cues), "--narration",
               auto_narration(cues), "--assets-dir", str(assets)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def variant(tb):
        shotlist = json.loads((FIX2 / "d_ok" / "s.json")
                              .read_text())
        # v2.11 Batch 8 (CE-B8-1): the packet's banded shot
        # converts to the Class I regime — passage recovered
        # from the packet's original block against the
        # measured inventory; the derived record is recorded
        # when the variant block can ground a derivation
        # (region/null/sliced variants cannot, and the
        # validator's verdict on them is what V-5/E-4 test).
        _orig = json.loads((FIX2 / "d_ok" / "p.json")
                           .read_text())["assets"]["A1"][
                               "text_block"]
        _rows = [i for i, b in
                 enumerate(measured_doc["line_boxes"])
                 if min(b[3], _orig["y1"])
                 - max(b[1], _orig["y0"])
                 >= 0.4 * (b[3] - b[1])]
        _props = shotlist["shots"][0]["props"]
        _props.pop("band", None)
        _props.pop("bandWindow", None)
        _props["passage"] = {"lines": [_rows[0], _rows[-1]]}
        try:
            _props["band_derived"] = mtb.derive_band(
                DOC, tb, {"lines": [_rows[0], _rows[-1]]})
        except Exception:
            _props.pop("band_derived", None)
        sp = tmp / "s.json"
        sp.write_text(json.dumps(shotlist))
        pool = json.loads((FIX2 / "d_ok" / "p.json").read_text())
        pool["assets"]["A1"]["text_block"] = tb
        pp = tmp / "p.json"
        pp.write_text(json.dumps(pool))
        return sp, pp, FIX2 / "d_ok" / "c.json"

    measured_doc = mtb.measure(DOC)

    # V-5: region explicitly null records INCOMPLETE.
    tb = dict(measured_doc)
    tb["region"] = None
    rc, out = run_validate(*variant(tb), FIX2 / "assets")
    expect("V-5 region:null block records INCOMPLETE "
           "(was silent PASS)",
           rc == 1 and "INCOMPLETE" in out
           and "VALIDATOR PASS" not in out, out[:300])
    # V-5 control: region key absent — Batch 1's INCOMPLETE.
    tb = {k: v for k, v in measured_doc.items() if k != "region"}
    rc, out = run_validate(*variant(tb), FIX2 / "assets")
    expect("V-5 control: region key absent is INCOMPLETE",
           rc == 1 and "INCOMPLETE" in out
           and "VALIDATOR PASS" not in out, out[:300])

    # ---------- E-4: the 3 px slice, end to end -------------
    x0t, y0t, y1t = (measured_doc["x0"], measured_doc["y0"],
                     measured_doc["y1"])
    region_slice = (x0t + 3 / 1500, y0t - 0.01, 0.97, y1t + 0.01)
    st, tb_sliced = measure_or_refused(DOC, region_slice)
    expect("E-4 sliced measurement records partial (left)",
           st == "ok" and tb_sliced.get("partial") is True
           and "left" in (tb_sliced.get("partial_edges") or []),
           f"{st} {tb_sliced if st != 'ok' else (tb_sliced.get('partial'), tb_sliced.get('partial_edges'), tb_sliced.get('region_edge_ink'))}")
    if st == "ok":
        rc, out = run_validate(*variant(tb_sliced),
                               FIX2 / "assets")
        # v2.11 Batch 8 (CE-B8-2): the outcome class changes
        # FAIL -> INCOMPLETE — Class I deletes region
        # grounding, so a sliced REGION block no longer
        # grounds a band at all and the packet is refused
        # as underivable. Still caught end-to-end, never a
        # PASS: the property E-4 was planted for.
        expect("E-4 DocPage packet with the 3px-sliced block "
               "is refused by the validator (INCOMPLETE, "
               "CE-B8-2)",
               rc == 1 and "INCOMPLETE" in out
               and "VALIDATOR PASS" not in out, out[:300])
    # v2.11 Batch 8 (CE-B8-2): the positive twin is
    # re-planted in the Class I regime — a region block
    # wholly containing the text still cannot ground a
    # derivation (region grounding is deleted); the twin
    # that PASSES is the whole-page measurement of the
    # same page with its derived record.
    rc, out = run_validate(*variant(measured_doc),
                           FIX2 / "assets")
    expect("E-4 positive twin: whole-page block with its "
           "derived record PASSES (CE-B8-2)",
           rc == 0 and "VALIDATOR PASS" in out, out[:300])

print()
if FAILS:
    print(f"BATCH4 FIXTURES: {len(FAILS)} FAILED: {FAILS}")
    sys.exit(1)
print("BATCH4 FIXTURES: ALL PASS")
