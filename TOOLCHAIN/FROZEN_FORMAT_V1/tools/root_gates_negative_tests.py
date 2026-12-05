#!/usr/bin/env python3
"""FROZEN FORMAT — negative tests for the 2026-12-04 root-fix
gates: zoom framing (zoom_framing_check.py) and the EndCard
(endcard_check.py), wired into still_preflight as the
zoom_framing and endcard layers.

Planted-defect proofs (standing rule: every successful
attack becomes a standing test). The geometry fixtures are
the RECORDED E14 measurements (packet preflight record +
pool, episode/e14 @ 3ca59fb); the verdicts below are what
the owner ruled by eye, now required of the machine:

  GATE 1 (camera target + natural framing):
  E14_01 pre-fix (focal y 0.48 — the neck zoom the owner
    caught) -> FAIL, EYE_TARGET.
  E14_01 post-fix (focal y 0.185) -> prong (a) PASSES
    (dy ~ -0.05) but the end frame is still a face fill
    (end_h 1.11) -> FAIL, END_FACE_FILL. (The owner's
    2026-12-04 refinement supersedes the earlier
    expectation that this state passes outright.)
  E14_61 pre-cure -> FAIL, EYE_TARGET (+0.53) and
    END_FACE_FILL (0.94).
  E14_61 cured — THE GAMING CASE: the re-crop centred the
    face so a centre-zoom lands on the eyes: prong (a)
    PASSES (dy ~ +0.04) -> must still FAIL on prong (b):
    END_FACE_FILL (1.24) and ASSET_FACE_CROP (0.82).
  E14_21 (Carlisle, the natural framing: exact eye solve,
    head-and-shoulders end, asset holds the body) -> PASS.
  Synthetic frontal face -> the landmarks eye path is live
    (dy follows the landmark mean, not the band centre).

  GATE 2 (EndCard vs catalogue + queue):
  E13-era catalogue (published E1-E12, queue head 'Panic of
    1893'): E13's card 'THE PANIC OF 1893' -> PASS (it was
    the correct next promise when written).
  Current catalogue (docs/series-catalogue.json, E1-E13
    published, head 'THE BANK HOLIDAY'): E14's pre-fix card
    'THE PANIC OF 1907' -> FAIL on BOTH prongs
    (ALREADY_PUBLISHED, episode 3; NOT_NEXT_IN_QUEUE).
  'THE BANK HOLIDAY' -> PASS.
  'THE GOLD ORDER' (E13's recorded alias) -> FAIL
    ALREADY_PUBLISHED (episode 13).
  Missing catalogue -> CatalogueError (fail closed).

Usage: python3 tools/root_gates_negative_tests.py
Exit 0 when every expectation holds.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import endcard_check as ec  # noqa: E402
import face_overlap as fo  # noqa: E402
import zoom_framing_check as zf  # noqa: E402

CAM = {"scaleFrom": 1.04, "scaleTo": 1.20,
       "txFrom": -10, "txTo": -8}
FAILURES = []


def expect(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}"
          f"{' — ' + detail if detail else ''}")
    if not cond:
        FAILURES.append(name)


def assess(iw, ih, face, focal, dur=6.5):
    return zf.assess_shot(iw, ih, [face], focal, CAM,
                          1920, 1080, dur)


# --- Gate 1 -------------------------------------------------
CLEVELAND = {"x": 430.35, "y": 629.96, "w": 977.94,
             "h": 1137.45, "landmarks": None}
out = assess(2192, 3190, CLEVELAND, {"x": 0.42, "y": 0.48})
a = out["assessments"][0]
expect("E14_01 pre-fix FAILs EYE_TARGET",
       out["state"] == "FAIL" and "EYE_TARGET" in a["violations"]
       and a["dy"] > 0.4, f"dy={a['dy']:+.3f}")

out = assess(2192, 3190, CLEVELAND, {"x": 0.42, "y": 0.185})
a = out["assessments"][0]
expect("E14_01 post-fix: prong (a) passes, prong (b1) FAILs",
       "EYE_TARGET" not in a["violations"]
       and abs(a["dy"]) <= zf.TOL_DY
       and "END_FACE_FILL" in a["violations"]
       and out["state"] == "FAIL",
       f"dy={a['dy']:+.3f} end_h={a['end_h_frac']:.3f}")

MORGAN_RAW = {"x": 302.62, "y": 291.37, "w": 373.01,
              "h": 452.17, "landmarks": None}
out = assess(1022, 1536, MORGAN_RAW, {"x": 0.48, "y": 0.42})
a = out["assessments"][0]
expect("E14_61 pre-cure FAILs EYE_TARGET + END_FACE_FILL",
       out["state"] == "FAIL" and "EYE_TARGET" in a["violations"]
       and "END_FACE_FILL" in a["violations"] and a["dy"] > 0.45,
       f"dy={a['dy']:+.3f} end_h={a['end_h_frac']:.3f}")

MORGAN_CURED = {"x": 93.02, "y": 106.35, "w": 485.14,
                "h": 476.44, "landmarks": None}
out = assess(822, 590, MORGAN_CURED, {"x": 0.3515, "y": 0.4908})
a = out["assessments"][0]
expect("E14_61 cured (gaming) passes (a), FAILs prong (b)",
       "EYE_TARGET" not in a["violations"]
       and "END_FACE_FILL" in a["violations"]
       and "ASSET_FACE_CROP" in a["violations"]
       and out["state"] == "FAIL",
       f"dy={a['dy']:+.3f} end_h={a['end_h_frac']:.3f} "
       f"share={a['asset_share']:.3f}")

CARLISLE = {"x": 927.02, "y": 990.15, "w": 639.41,
            "h": 749.29, "landmarks": None}
out = assess(2560, 3294, CARLISLE, {"x": 0.47, "y": 0.2892})
a = out["assessments"][0]
expect("E14_21 natural framing PASSes",
       out["state"] == "PASS" and not a["violations"]
       and abs(a["dy"]) <= 0.01,
       f"dy={a['dy']:+.3f} end_h={a['end_h_frac']:.3f}")

SYNTH = {"x": 600, "y": 600, "w": 700, "h": 800,
         "landmarks": [(810, 842), (1045, 838), (920, 950),
                       (850, 1080), (990, 1080)]}
expect("synthetic face takes the landmarks eye path",
       fo.eye_path(SYNTH) == "landmarks")
out_lm = assess(2400, 3000, SYNTH, {"x": 0.5, "y": 0.10})
out_band = assess(2400, 3000, dict(SYNTH, landmarks=None),
                  {"x": 0.5, "y": 0.10})
dy_lm = out_lm["assessments"][0]["dy"]
dy_band = out_band["assessments"][0]["dy"]
expect("landmarks path is live (dy follows the landmark mean)",
       out_lm["state"] == "PASS" and abs(dy_lm) <= 0.01
       and abs((dy_band - dy_lm) + 0.055) <= 0.01,
       f"dy_landmarks={dy_lm:+.3f} dy_band={dy_band:+.3f}")

expect("banknote class: no vertical overflow -> out of scope",
       zf.vertical_overflow(2000, 1000, 1920, 1080) <= 0)
expect("identity camera does not engage the gate",
       not zf.camera_moves({"scaleFrom": 1.0, "scaleTo": 1.0,
                            "txFrom": 0, "txTo": 0})
       and zf.camera_moves(CAM))
tiny = {"x": 100, "y": 100, "w": 60, "h": 70, "landmarks": None}
out = assess(2400, 3000, tiny, {"x": 0.5, "y": 0.4})
expect("no dominant face -> NO_DOMINANT_FACE, never a verdict",
       out["state"] == "NO_DOMINANT_FACE")

# --- Gate 2 -------------------------------------------------
CAT_NOW = ec.load_catalogue(
    HERE.parents[2] / "docs" / "series-catalogue.json")
CAT_E13_ERA = {
    "published": [e for e in CAT_NOW["published"] if e["n"] <= 12],
    "queue": [{"topic": "Panic of 1893",
               "card_title": "THE PANIC OF 1893"},
              {"topic": "The Bank Holiday, 1933",
               "card_title": "THE BANK HOLIDAY"}]}

out = ec.assess_card({"title": "THE PANIC OF 1893"}, CAT_E13_ERA)
expect("E13 card PASSes against its production-era catalogue",
       out["state"] == "PASS", f"{out}")

out = ec.assess_card({"title": "THE PANIC OF 1907"}, CAT_NOW)
expect("E14 pre-fix card FAILs BOTH prongs",
       out["state"] == "FAIL"
       and out["violations"] == ["ALREADY_PUBLISHED",
                                 "NOT_NEXT_IN_QUEUE"]
       and out["matched_published"] == 3
       and out["expected_title"] == "THE BANK HOLIDAY",
       f"{out['violations']}")

out = ec.assess_card({"title": "THE BANK HOLIDAY"}, CAT_NOW)
expect("E14 corrected card PASSes", out["state"] == "PASS")

out = ec.assess_card({"title": "THE GOLD ORDER"}, CAT_NOW)
expect("alias of a published episode FAILs prong (a)",
       out["state"] == "FAIL"
       and "ALREADY_PUBLISHED" in out["violations"]
       and out["matched_published"] == 13)

try:
    ec.load_catalogue(HERE / "no-such-catalogue.json")
    expect("missing catalogue fails closed", False)
except ec.CatalogueError:
    expect("missing catalogue fails closed", True)

titled, untitled = ec.find_endcards({"shots": [
    {"shot_id": "X1", "template": "EndCard",
     "props": {"card": {"title": "THE BANK HOLIDAY"}}},
    {"shot_id": "X2", "template": "EndCard", "props": {}},
    {"shot_id": "X3", "template": "PhotoShot", "props": {}}]})
expect("find_endcards separates titled from untitled",
       len(titled) == 1 and titled[0]["shot_id"] == "X1"
       and untitled == 1)

# ============================================================
# ADAPTER-LEVEL SECTION (gate repair round, 2026-12-04).
# The 16 proofs above exercise the pure assessors; four
# external red-team reports then broke both gates in the
# seams those proofs never traversed — the adapter on a
# real manifest, aggregation, input provenance, unread card
# text (post-mortem: docs/DECISIONS.md, gate repair round).
# Every case below is a red-team input, verbatim where the
# report gave one, run through run_zoom_layer /
# run_endcard_layer — the chain manifest -> adapter ->
# assessor -> aggregate -> record. Face enumeration is
# stubbed at the face layer's own seam (enumerate_backing)
# with E14's RECORDED face boxes; detection itself is the
# face layer's tested surface, not this gate's.
# ============================================================
import copy  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import tempfile  # noqa: E402
import atexit  # noqa: E402
import shutil  # noqa: E402


def _mkdtemp_cleaned():
    # Suites clean their own scratch on exit (2026-12-05): a bare
    # mkdtemp per call leaked a directory per run into the shared
    # tmp, whose accumulation killed a production build.
    td = tempfile.mkdtemp()
    atexit.register(shutil.rmtree, td, ignore_errors=True)
    return td

import still_preflight as sp  # noqa: E402
from PIL import Image  # noqa: E402

FIXTURES = HERE / "root_gates_fixtures"
E14_MANIFEST = json.loads(
    (FIXTURES / "e14-manifest.json").read_text())
E14_SHOTLIST = json.loads(
    (FIXTURES / "e14-shotlist.json").read_text())
ENV = {"width": 1920, "height": 1080}


def _shots(doc, ids):
    return {**doc, "shots": [s for s in doc["shots"]
                             if s["shot_id"] in ids]}


def _jpeg(td, name, w, h):
    p = Path(td) / name
    Image.new("RGB", (w, h), (90, 80, 70)).save(p)
    return p


class _StubFaces:
    """enumerate_backing replaced by the recorded faces,
    keyed by asset file name."""

    def __init__(self, by_file):
        self.by_file = by_file

    def __enter__(self):
        self.orig = sp.fo.enumerate_backing
        by_file = self.by_file

        def fake(path, max_magnification=1.0):
            return {"faces": [dict(f) for f in
                              by_file.get(Path(path).name,
                                          [])]}
        sp.fo.enumerate_backing = fake
        return self

    def __exit__(self, *exc):
        sp.fo.enumerate_backing = self.orig
        return False


def _zoom(shotlist, manifest, assets_dir, rows=(),
          recorded_faces=None):
    return sp.run_zoom_layer(shotlist, manifest,
                             Path(assets_dir), list(rows),
                             ENV, 30,
                             recorded_faces=recorded_faces)


def _rec(layer, sid):
    return next(s for s in layer["shots"]
                if s["shot_id"] == sid)


# --- Z1: the gate must RUN on a real manifest --------------
# Census over E14's full real manifest + shotlist, assets
# absent: layout gives every full-bleed photo element a
# full-frame bbox; before the repair all 70 photo/map
# carriers were OUT_OF_SCOPE "region carrier" and the layer
# PASSed having judged nothing.
with tempfile.TemporaryDirectory() as td:
    layer = _zoom(E14_SHOTLIST, E14_MANIFEST, td)
    region = [s for s in layer["shots"]
              if (s.get("scope_reason") or "")
              .startswith("region carrier")]
    expect("Z1 census: no E14 carrier is region-skipped "
           "(all 70 photo/map bboxes are full-frame)",
           not region, f"{len(region)} region-skipped")
    expect("Z1 census: E14_01 reaches the asset check "
           "(INCOMPLETE no_raw_backing), not a scope skip",
           _rec(layer, "E14_01")["state"] == "INCOMPLETE")

# Z1: E14_01 pre-fix (focal y 0.48, the neck zoom) through
# the adapter on the real manifest entry -> FAIL EYE_TARGET.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "photo-cleveland.jpg", 2192, 3190)
    man = copy.deepcopy(_shots(E14_MANIFEST, {"E14_01"}))
    el = next(e for e in man["shots"][0]["elements"]
              if e["kind"] == "photo")
    el["focal"] = {"x": 0.42, "y": 0.48}
    el["camera"] = {"scaleFrom": 1.04, "scaleTo": 1.20,
                    "txFrom": -10, "txTo": -8}
    with _StubFaces({"photo-cleveland.jpg": [CLEVELAND]}):
        layer = _zoom(_shots(E14_SHOTLIST, {"E14_01"}), man,
                      td)
    rec = _rec(layer, "E14_01")
    expect("Z1 adapter: E14_01 pre-fix FAILs EYE_TARGET",
           layer["status"] == "FAIL"
           and rec["state"] == "FAIL"
           and any(v["rule"] == "EYE_TARGET"
                   for v in layer["violations"]),
           f"state={rec['state']}")

# Z1: E14_01 post-reframe (the real, current entries) is
# JUDGED — its recorded verdict is a face-fill FAIL, never
# a scope skip.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "photo-cleveland.jpg", 2192, 3190)
    with _StubFaces({"photo-cleveland.jpg": [CLEVELAND]}):
        layer = _zoom(_shots(E14_SHOTLIST, {"E14_01"}),
                      _shots(E14_MANIFEST, {"E14_01"}), td)
    rec = _rec(layer, "E14_01")
    flat = {r for f in rec["faces"] for r in f["violations"]}
    expect("Z1 adapter: E14_01 post-reframe is judged "
           "(FAIL on the fill prongs, not skipped)",
           rec["state"] == "FAIL" and bool(rec["faces"])
           and "END_FACE_FILL" in flat,
           f"state={rec['state']} rules={sorted(flat)}")

# Z1 control: E14_21 (Carlisle) post-reframe, real entries,
# recorded face -> PASS through the whole chain.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "photo-carlisle.jpg", 2560, 3294)
    sl21 = _shots(E14_SHOTLIST, {"E14_21"})
    asset21 = sl21["shots"][0]["asset"]["file"]
    with _StubFaces({asset21: [CARLISLE]}):
        layer = _zoom(sl21, _shots(E14_MANIFEST, {"E14_21"}),
                      td)
    rec = _rec(layer, "E14_21")
    expect("Z1 adapter: E14_21 natural framing PASSes",
           layer["status"] == "PASS"
           and rec["state"] == "PASS",
           f"state={rec['state']}")

# --- Z2: a manual_face row must never displace the real
# face (red-team report 3, attack 1, input verbatim and
# executed by the reporter: the detector's real face FAILs
# alone, dy -1.929; the larger manual box PASSes alone,
# dy 0.000, and — judged as the only "dominant" face —
# made the whole gate PASS).
Z2_REAL = {"x": 520, "y": 900, "w": 110, "h": 150,
           "landmarks": None}
Z2_FAKE = {"x": 100, "y": 600, "w": 200, "h": 180,
           "landmarks": None, "source": "manual"}
Z2_CAM = {"scaleFrom": 1.04, "scaleTo": 1.20,
          "txFrom": 0, "txTo": 0}
Z2_FOCAL = {"x": 0.5, "y": 0.290133333}
out = zf.assess_shot(1200, 1800, [Z2_REAL, Z2_FAKE],
                     Z2_FOCAL, Z2_CAM, 1920, 1080, 6)
expect("Z2 assessor: every engaged face is judged — the "
       "real face's EYE_TARGET stands beside a fake manual",
       out["state"] == "FAIL"
       and any("EYE_TARGET" in a["violations"]
               for a in out["assessments"]),
       f"state={out['state']}")
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "fake-face.jpg", 1200, 1800)
    sl = {"shots": [{"shot_id": "Z2", "duration_s": 6,
                     "asset": {"file": "fake-face.jpg"}}]}
    man = {"shots": [{"shot_id": "Z2", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": Z2_CAM, "focal": Z2_FOCAL}]}]}
    rows = [{"shot_id": "Z2", "kind": "manual_face",
             "face": [100, 600, 200, 180], "by": "red-team",
             "note": "planted fake dominant face"}]
    with _StubFaces({"fake-face.jpg": [Z2_REAL]}):
        layer = _zoom(sl, man, td, rows)
    expect("Z2 adapter: manual_face injection FAILs the "
           "layer on the real face",
           layer["status"] == "FAIL"
           and any(v["rule"] == "EYE_TARGET"
                   for v in layer["violations"]),
           f"status={layer['status']}")

# --- Z3: NO_DOMINANT_FACE / detector silence on an
# in-scope carrier is INCOMPLETE, never a pass (red-team
# input verbatim: end_h 0.2498, would-be dy 1.113).
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "small.jpg", 1200, 1800)
    sl = {"shots": [{"shot_id": "Z3A", "duration_s": 6,
                     "asset": {"file": "small.jpg"}}]}
    man = {"shots": [{"shot_id": "Z3A", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": {"scaleFrom": 1.04, "scaleTo": 1.20,
                    "txFrom": 0, "txTo": 0},
         "focal": {"x": 0.5, "y": 0.95}}]}]}
    small = {"x": 550, "y": 1200, "w": 100, "h": 140.5,
             "landmarks": None}
    with _StubFaces({"small.jpg": [small]}):
        layer = _zoom(sl, man, td)
    expect("Z3 adapter: a present-but-unengaged face is "
           "INCOMPLETE, not a pass",
           layer["status"] == "INCOMPLETE"
           and _rec(layer, "Z3A")["state"] == "INCOMPLETE",
           f"status={layer['status']}")
    _jpeg(td, "plain.jpg", 1600, 1200)
    sl = {"shots": [{"shot_id": "Z3B", "duration_s": 6,
                     "asset": {"file": "plain.jpg"}}]}
    man = {"shots": [{"shot_id": "Z3B", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": {"scaleFrom": 1.04, "scaleTo": 1.20,
                    "txFrom": 0, "txTo": 0},
         "focal": {"x": 0.5, "y": 0.5}}]}]}
    with _StubFaces({"plain.jpg": []}):
        layer = _zoom(sl, man, td)
    expect("Z3 adapter: detector silence on an in-scope "
           "carrier is INCOMPLETE, not a pass",
           layer["status"] == "INCOMPLETE"
           and _rec(layer, "Z3B")["state"] == "INCOMPLETE",
           f"status={layer['status']}")
    with _StubFaces({"plain.jpg": []}):
        layer = _zoom(sl, man, td,
                      [{"shot_id": "Z3B", "kind": "no_face",
                        "by": "red-team",
                        "note": "attested: no face",
                        "expires": "2999-01-01"}])
    expect("Z3 adapter: a no_face adjudication attests the "
           "absence and the carrier stands OUT_OF_SCOPE",
           layer["status"] == "PASS"
           and _rec(layer, "Z3B")["state"] == "OUT_OF_SCOPE",
           f"status={layer['status']}")

# --- Z4: face fill is bounded at the START state too
# (zoom-out opening on a 0.963 face fill passed every prong
# before the repair).
out = zf.assess_shot(1200, 1800,
                     [{"x": 400, "y": 500, "w": 400, "h": 500,
                       "landmarks": None}],
                     {"x": 0.5, "y": 0.2},
                     {"scaleFrom": 1.30, "scaleTo": 0.90,
                      "txFrom": 0, "txTo": 0},
                     1920, 1080, 6)
a = out["assessments"][0]
expect("Z4: a zoom-out opening on a face fill FAILs "
       "START_FACE_FILL",
       out["state"] == "FAIL"
       and "START_FACE_FILL" in a["violations"],
       f"start_h={a.get('start_h_frac')}")

# --- Z5: landscape assets are judged when the chain crops
# (fourth report's exact geometry: 2000x1000 @ scaleTo
# 1.8 — cover-fit has no vertical overflow, the zoom crops
# anyway); the proven-inert class (no state ever crops)
# stays out of scope.
in_scope, _r = zf.carrier_scope(
    2000, 1000, {"scaleFrom": 1.0, "scaleTo": 1.8,
                 "txFrom": 0, "txTo": 0}, 1920, 1080)
expect("Z5 scope: 2000x1000 @ scaleTo 1.8 is in scope",
       in_scope)
in_scope, _r = zf.carrier_scope(
    2000, 1000, {"scaleFrom": 1.0, "scaleTo": 1.0,
                 "txFrom": 0, "txTo": 5}, 1920, 1080)
expect("Z5 scope: a chain that never crops the asset "
       "height is proven inert (tx-only) and out of scope",
       not in_scope)
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "wide.jpg", 2000, 1000)
    sl = {"shots": [{"shot_id": "Z5", "duration_s": 6,
                     "asset": {"file": "wide.jpg"}}]}
    man = {"shots": [{"shot_id": "Z5", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": {"scaleFrom": 1.0, "scaleTo": 1.8,
                    "txFrom": 0, "txTo": 0},
         "focal": {"x": 0.5, "y": 0.5}}]}]}
    wide_face = {"x": 800, "y": 100, "w": 300, "h": 300,
                 "landmarks": None}
    with _StubFaces({"wide.jpg": [wide_face]}):
        layer = _zoom(sl, man, td)
    expect("Z5 adapter: the landscape zoom is judged and "
           "FAILs EYE_TARGET",
           layer["status"] == "FAIL"
           and _rec(layer, "Z5")["state"] == "FAIL",
           f"status={layer['status']}")

# --- Z6: the gate evaluates the last RENDERED frame
# (red-team input verbatim: at u=1 the fill reads 0.749900
# and passes; the rendered last frame, 89 of 90, reads
# 0.750020 and must FAIL).
out = zf.assess_shot(1200, 1800,
                     [{"x": 100, "y": 600, "w": 400,
                       "h": 486.713942, "landmarks": None}],
                     {"x": 0.5, "y": 0.386918622},
                     {"scaleFrom": 1.20, "scaleTo": 1.04,
                      "txFrom": 0, "txTo": 0},
                     1920, 1080, 3.0)
a = out["assessments"][0]
expect("Z6: judged at the rendered last frame, the "
       "threshold fill FAILs END_FACE_FILL",
       out["state"] == "FAIL"
       and "END_FACE_FILL" in a["violations"],
       f"end_h={a['end_h_frac']:.6f}")

# --- E1/E2: the whole card is read, on any template -----
def _endcard_layer(shots, catalogue_doc=None, raw=None):
    td = _mkdtemp_cleaned()
    p = Path(td) / "series-catalogue.json"
    if raw is not None:
        p.write_bytes(raw)
    else:
        p.write_text(json.dumps(catalogue_doc))
    return sp.run_endcard_layer({"shots": shots}, p), p


def _card_shot(template, card, sid="EC"):
    return {"shot_id": sid, "template": template,
            "props": {"card": card}}


layer, _p = _endcard_layer([_card_shot("EndCard", {
    "kicker": "NEXT", "title": "THE BANK HOLIDAY",
    "subline": "No central bank. One man. "
               "The Panic of 1907 returns."})], CAT_NOW)
expect("E1: a published topic in the SUBLINE fails the "
       "card (ALREADY_PUBLISHED)",
       layer["status"] == "FAIL"
       and "ALREADY_PUBLISHED" in
       layer["cards"][0]["violations"],
       f"{layer['cards']}")
layer, _p = _endcard_layer([_card_shot("EndCard", {
    "kicker": "NEXT", "title": "",
    "subline": "THE PANIC OF 1907"})], CAT_NOW)
expect("E1: the scan runs even when the title is empty "
       "(false title in the subline)",
       layer["status"] == "FAIL"
       and "ALREADY_PUBLISHED" in
       layer["cards"][0]["violations"],
       f"{layer['cards']}")
layer, _p = _endcard_layer(
    [_card_shot("NextCard", {"title": "THE PANIC OF 1907"},
                "EC2A"),
     _card_shot("PhotoCard", {"kicker": "NEXT",
                              "title": "THE PANIC OF 1837"},
                "EC2B")], CAT_NOW)
expect("E2: a NEXT card under any template is judged "
       "(published title FAILs; NEXT kicker takes the "
       "queue prong)",
       layer["status"] == "FAIL"
       and "ALREADY_PUBLISHED" in
       layer["cards"][0]["violations"]
       and "NOT_NEXT_IN_QUEUE" in
       layer["cards"][1]["violations"],
       f"{layer['cards']}")
# Control: E14's real cards — the corrected EndCard and
# the E14_75 PhotoCard whose subline names the episode's
# OWN (unpublished) topic — pass the repaired layer.
layer, _p = _endcard_layer(E14_SHOTLIST["shots"], CAT_NOW)
expect("E1/E2 control: E14's real cards PASS the "
       "repaired layer",
       layer["status"] == "PASS",
       f"{layer['cards']}")

# --- E3: the catalogue is hash-bound; a self-tease is
# refused -----------------------------------------------
layer, p = _endcard_layer(
    [_card_shot("EndCard", {"kicker": "NEXT",
                            "title": "THE BANK HOLIDAY"})],
    CAT_NOW)
expect("E3: the layer binds the catalogue's sha256",
       layer.get("catalogue_sha256")
       == hashlib.sha256(p.read_bytes()).hexdigest())
CAT_SELF = copy.deepcopy(CAT_NOW)
CAT_SELF["in_production"] = {
    "topic": "The Bank Holiday, 1933",
    "card_title": "THE BANK HOLIDAY"}
layer, _p = _endcard_layer(
    [_card_shot("EndCard", {"kicker": "NEXT",
                            "title": "THE BANK HOLIDAY"})],
    CAT_SELF)
expect("E3: an unpopped queue head equal to the "
       "in-production topic is a SELF_TEASE, refused",
       layer["status"] == "FAIL"
       and "SELF_TEASE" in layer["cards"][0]["violations"],
       f"{layer['cards']}")

# --- E4: normalise folds diacritics and confusables;
# empty-normalising values are INCOMPLETE, never a match --
expect("E4: normalise strips diacritics (Pánic)",
       ec.normalise("Pánic of 1907") == "PANIC OF 1907",
       ec.normalise("Pánic of 1907"))
expect("E4: normalise folds a Cyrillic confusable "
       "(А in BANK)",
       ec.normalise("THE BАNK HOLIDAY") == "BANK HOLIDAY",
       ec.normalise("THE BАNK HOLIDAY"))
layer, _p = _endcard_layer(
    [_card_shot("EndCard", {"title": "THE PАNIC OF 1907"})],
    {"published": [{"n": 3, "topic": "Panic of 1907",
                    "aliases": []}],
     "queue": [{"topic": "Panic of 1907",
                "card_title": "THE PАNIC OF 1907"}]})
expect("E4: the poisoned-catalogue homoglyph pair no "
       "longer passes (folds to the published title)",
       layer["status"] == "FAIL"
       and "ALREADY_PUBLISHED" in
       layer["cards"][0]["violations"],
       f"{layer['cards']}")
layer, _p = _endcard_layer(
    [_card_shot("EndCard", {"title": "!!!"})],
    {"published": [],
     "queue": [{"topic": "Mystery", "card_title": "???"}]})
expect("E4: punctuation-only title vs punctuation-only "
       "queue title is INCOMPLETE, never a match",
       layer["status"] == "INCOMPLETE",
       f"{layer['cards']}")

# --- E5: a malformed catalogue entry is INCOMPLETE, -----
# never a crash -------------------------------------------
try:
    ec.load_catalogue(_endcard_layer(
        [], raw=b'{"published": [null], "queue": '
                 b'[{"topic": "X", "card_title": "X"}]}')[1])
    expect("E5: a null published entry is a "
           "CatalogueError", False)
except ec.CatalogueError:
    expect("E5: a null published entry is a "
           "CatalogueError", True)
layer, _p = _endcard_layer(
    [_card_shot("EndCard", {"title": "THE BANK HOLIDAY"})],
    raw=b'{"published": [null], "queue": '
        b'[{"topic": "X", "card_title": "X"}]}')
expect("E5: the layer converts a malformed catalogue "
       "to INCOMPLETE (no crash)",
       layer["status"] == "INCOMPLETE",
       f"{layer.get('state')}")

# ============================================================
# SUPPLEMENT 2 (fifth red-team report, 2026-12-04 — the
# deepest round; every verdict executed at 22dd2ba). S1
# (seal-level bypass of the present-only bindings) is
# pinned on the seal side by RootFixEraBindings in
# scripts/test_episode_state.py. The cases below are this
# report's, verbatim where it gave inputs.
# ============================================================

# --- S2: prong (a) must see through the year a card
# title drops ("Jekyll Island, 1910" -> "JEKYLL ISLAND")
# and through the short-title alias a topic is known by.
for planted in ("JEKYLL ISLAND", "EXECUTIVE ORDER 6102",
                "THE 1907 PANIC"):
    layer, _p = _endcard_layer(
        [_card_shot("EndCard", {"title": planted})], CAT_NOW)
    expect(f"S2: {planted!r} FAILs prong (a) against the "
           f"real catalogue",
           layer["status"] == "FAIL"
           and "ALREADY_PUBLISHED" in
           layer["cards"][0]["violations"],
           f"{layer['cards']}")
# S2/E15: the Bank Holiday published (E15) while the
# queue head still holds it — the card that was correct
# yesterday must FAIL today (year-strip closes it).
CAT_E15 = copy.deepcopy(CAT_NOW)
CAT_E15["published"].append(
    {"n": 14, "topic": "The Bank Holiday, 1933",
     "aliases": []})
layer, _p = _endcard_layer(
    [_card_shot("EndCard", {"kicker": "NEXT",
                            "title": "THE BANK HOLIDAY"})],
    CAT_E15)
expect("S2: once the Bank Holiday is published, its own "
       "NEXT card FAILs prong (a) (year stripped)",
       layer["status"] == "FAIL"
       and layer["cards"][0]["violations"]
       == ["ALREADY_PUBLISHED"],
       f"{layer['cards']}")

# --- S3: a STATIC camera (scaleFrom == scaleTo) whose
# single framing crops is judged on that framing — the
# report's case is E14_01's asset at 1.4 == 1.4, focal
# y 0.48: end fill 1.29, the neck framing, PASS before.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "photo-cleveland.jpg", 2192, 3190)
    man = copy.deepcopy(_shots(E14_MANIFEST, {"E14_01"}))
    el = next(e for e in man["shots"][0]["elements"]
              if e["kind"] == "photo")
    el["focal"] = {"x": 0.42, "y": 0.48}
    el["camera"] = {"scaleFrom": 1.4, "scaleTo": 1.4,
                    "txFrom": 0, "txTo": 0}
    with _StubFaces({"photo-cleveland.jpg": [CLEVELAND]}):
        layer = _zoom(_shots(E14_SHOTLIST, {"E14_01"}), man,
                      td)
    rec = _rec(layer, "E14_01")
    expect("S3 adapter: a static 1.4 camera on E14_01's "
           "asset is judged and FAILs (not OUT_OF_SCOPE)",
           rec["state"] == "FAIL"
           and layer["status"] == "FAIL",
           f"state={rec['state']}")

# --- S4: START_HIDES_BODY's ANY-side reading — the
# report's verbatim input (start fill 1.0329) PASSED
# before the repair; the Z4 start-fill cap is the fix
# (a framing that opens on a face fill is refused
# outright, whatever the window shows).
out = zf.assess_shot(2000, 3000,
                     [{"x": 650, "y": 500, "w": 650,
                       "h": 830, "landmarks": None}],
                     {"x": 0.5, "y": 0.1238},
                     {"scaleFrom": 1.4, "scaleTo": 1.0,
                      "txFrom": 0, "txTo": 0},
                     1920, 1080, 6)
a = out["assessments"][0]
expect("S4: the report's start-fill 1.0329 input FAILs "
       "START_FACE_FILL",
       out["state"] == "FAIL"
       and "START_FACE_FILL" in a["violations"]
       and abs(a["start_h_frac"] - 1.0329) < 0.001,
       f"start_h={a.get('start_h_frac')}")

# --- S5: the zoom layer must enumerate with the chain's
# magnification (the face layer passes chain.max_scale();
# the zoom layer passed nothing, so a face only the
# on-screen-tiles pass can find was missed -> NO_FACE ->
# PASS before the repair).
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "mag.jpg", 2400, 1200)
    sl = {"shots": [{"shot_id": "S5", "duration_s": 6,
                     "asset": {"file": "mag.jpg"}}]}
    man = {"shots": [{"shot_id": "S5", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": {"scaleFrom": 1.0, "scaleTo": 1.8,
                    "txFrom": 0, "txTo": 0},
         "focal": {"x": 0.5, "y": 0.5}}]}]}
    mag_face = {"x": 800, "y": 100, "w": 300, "h": 300,
                "landmarks": None}
    orig_enum = sp.fo.enumerate_backing

    def mag_enum(path, max_magnification=1.0):
        if max_magnification > 1.5:
            return {"faces": [dict(mag_face)]}
        return {"faces": []}

    sp.fo.enumerate_backing = mag_enum
    try:
        layer = _zoom(sl, man, td)
    finally:
        sp.fo.enumerate_backing = orig_enum
    expect("S5 adapter: a magnification-only face is "
           "found and judged (FAIL EYE_TARGET)",
           layer["status"] == "FAIL"
           and _rec(layer, "S5")["state"] == "FAIL",
           f"status={layer['status']}")

# --- S6: DocPage carriers are in scope when a portrait
# on the page engages; depiction / false_face faces are
# recorded, never judged as the subject.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "page.jpg", 1200, 1600)
    sl = {"shots": [{"shot_id": "S6D", "duration_s": 6,
                     "asset": {"file": "page.jpg"}}]}
    doc_el = {"kind": "doc",
              "bbox": {"x": 480, "y": 90, "w": 960,
                       "h": 900},
              "cam": {"from": {"z": 1, "cx": 960,
                               "cy": 540},
                      "to": {"z": 2, "cx": 960, "cy": 540},
                      "land_s": 6.0}}
    man = {"shots": [{"shot_id": "S6D",
                      "elements": [doc_el]}]}
    portrait = {"x": 500, "y": 600, "w": 200, "h": 260,
                "landmarks": None}
    with _StubFaces({"page.jpg": [portrait]}):
        layer = _zoom(sl, man, td)
    recs = [s for s in layer["shots"]
            if s["shot_id"] == "S6D"]
    expect("S6 adapter: an engaged portrait on a DocPage "
           "is judged (FAIL EYE_TARGET)",
           bool(recs) and recs[0]["state"] == "FAIL"
           and any(v["rule"] == "EYE_TARGET"
                   for v in layer["violations"]),
           f"{recs}")
    tiny_portrait = {"x": 100, "y": 100, "w": 40, "h": 50,
                     "landmarks": None}
    with _StubFaces({"page.jpg": [tiny_portrait]}):
        layer = _zoom(sl, man, td)
    recs = [s for s in layer["shots"]
            if s["shot_id"] == "S6D"]
    expect("S6 adapter: a portrait that never engages "
           "leaves the DocPage OUT_OF_SCOPE",
           bool(recs)
           and recs[0]["state"] == "OUT_OF_SCOPE",
           f"{recs}")
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "paper.jpg", 1200, 1800)
    sl = {"shots": [{"shot_id": "S6X", "duration_s": 6,
                     "asset": {"file": "paper.jpg"}}]}
    man = {"shots": [{"shot_id": "S6X", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": Z2_CAM, "focal": Z2_FOCAL}]}]}
    subject = {"x": 100, "y": 600, "w": 200, "h": 180,
               "landmarks": None}
    printed = {"x": 520, "y": 900, "w": 110, "h": 150,
               "landmarks": None}
    for kind in ("depiction", "false_face"):
        rows = [{"shot_id": "S6X", "kind": kind,
                 "face": [520, 900, 110, 150],
                 "note": "a face printed in the scene"}]
        with _StubFaces({"paper.jpg": [subject, printed]}):
            layer = _zoom(sl, man, td, rows)
        rec = _rec(layer, "S6X")
        excluded = [f for f in rec["faces"]
                    if f.get("excluded") == kind]
        expect(f"S6 adapter: a {kind} face is recorded, "
               f"not judged — the subject's PASS stands",
               layer["status"] == "PASS"
               and rec["state"] == "PASS"
               and len(excluded) == 1,
               f"status={layer['status']} faces={rec['faces']}")

# --- S7: EYE_TARGET judges Y only — within the
# validator's legal tx bounds (txTo = 10, the maximum) a
# face can still be panned fully off-screen horizontally.
# The end state must keep the judged face substantially
# inside the frame horizontally (EYE_TARGET_X).
out = zf.assess_shot(2400, 1200,
                     [{"x": 2100, "y": 450, "w": 200,
                       "h": 300, "landmarks": None}],
                     {"x": 0.5, "y": 0.5},
                     {"scaleFrom": 1.0, "scaleTo": 1.8,
                      "txFrom": 0, "txTo": 10},
                     1920, 1080, 6)
a = out["assessments"][0]
expect("S7: a legal-bounds pan off-screen FAILs "
       "EYE_TARGET_X (and only that prong)",
       out["state"] == "FAIL"
       and a["violations"] == ["EYE_TARGET_X"],
       f"violations={a['violations']}")

# --- S8: a punctuation-dirty RAW title must not launder
# through normalise into a queue match.
layer, _p = _endcard_layer(
    [_card_shot("EndCard", {"kicker": "NEXT",
                            "title": "!!! THE BANK "
                                     "HOLIDAY ???"})],
    CAT_NOW)
expect("S8: '!!! THE BANK HOLIDAY ???' is INCOMPLETE "
       "(raw title not clean), never a match",
       layer["status"] == "INCOMPLETE",
       f"{layer['cards']}")

# --- S9: malformed shapes are refused, never crashes --
try:
    ec.load_catalogue(_endcard_layer(
        [], raw=b'{"published": ["Panic of 1907"], '
                 b'"queue": [{"topic": "X", '
                 b'"card_title": "X"}]}')[1])
    expect("S9: a string published entry is a "
           "CatalogueError", False)
except ec.CatalogueError:
    expect("S9: a string published entry is a "
           "CatalogueError", True)
layer, _p = _endcard_layer(
    [{"shot_id": "S9", "template": "EndCard",
      "props": {"card": "THE PANIC OF 1907"}}], CAT_NOW)
expect("S9: a card carried as a bare string is no card "
       "(NO_CARD, no crash)",
       layer["state"] == "NO_CARD",
       f"{layer.get('state')}")
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "bad-cam.jpg", 1200, 1800)
    sl = {"shots": [{"shot_id": "S9Z", "duration_s": 6,
                     "asset": {"file": "bad-cam.jpg"}}]}
    some_face = {"x": 100, "y": 100, "w": 200, "h": 200,
                 "landmarks": None}
    for cam, label in (
            ({"scaleFrom": 0, "scaleTo": 1.0,
              "txFrom": 0, "txTo": 0}, "scaleFrom 0"),
            ({"scaleFrom": 1.04}, "missing camera keys")):
        man = {"shots": [{"shot_id": "S9Z", "elements": [
            {"kind": "photo",
             "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
             "camera": cam,
             "focal": {"x": 0.5, "y": 0.5}}]}]}
        with _StubFaces({"bad-cam.jpg": [some_face]}):
            layer = _zoom(sl, man, td)
        expect(f"S9 adapter: a degenerate camera "
               f"({label}) is INCOMPLETE, never a crash",
               layer["status"] == "INCOMPLETE"
               and _rec(layer, "S9Z")["state"]
               == "INCOMPLETE",
               f"status={layer['status']}")

# ============================================================
# ROUND 3 (fifth + sixth re-attack reports, 2026-12-04).
# P1: the 1px zoom-scope exit. P6: adjudication expiry +
# the DocPage cross-check. P4: the loose-text NEXT
# promise. Each case is the report's input, verbatim
# where it gave one.
# ============================================================

# --- P1: every photo bbox rewritten to {0, 0, 1919, 1080}
# (1px short of the frame), docs deleted — before this
# round all 70 carriers read as "region", engaged = 0 and
# the layer PASSed having judged nothing.
with tempfile.TemporaryDirectory() as td:
    man = copy.deepcopy(E14_MANIFEST)
    for s in man["shots"]:
        s["elements"] = [e for e in s["elements"]
                         if e.get("kind") != "doc"]
        for e in s["elements"]:
            if e.get("kind") in ("photo", "map"):
                e["bbox"] = {"x": 0, "y": 0, "w": 1919,
                             "h": 1080}
    layer = _zoom(E14_SHOTLIST, man, td)
    region = [s for s in layer["shots"]
              if (s.get("scope_reason") or "")
              .startswith("region carrier")]
    expect("P1 census: the 1919x1080 rewrite region-skips "
           "no carrier (all are full-frame backings)",
           not region, f"{len(region)} region-skipped")
    expect("P1 census: the layer cannot PASS on the "
           "rewritten manifest (carriers judged or "
           "INCOMPLETE, never skipped into a PASS)",
           layer["status"] != "PASS",
           f"status={layer['status']}")
    expect("P1 census: E14_01 reaches the asset check "
           "(INCOMPLETE no_raw_backing) on the rewrite",
           _rec(layer, "E14_01")["state"] == "INCOMPLETE")

# P1: the same rewrite on E14_01 alone, asset present,
# the pre-fix neck framing — judged, and it FAILs.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "photo-cleveland.jpg", 2192, 3190)
    man = copy.deepcopy(_shots(E14_MANIFEST, {"E14_01"}))
    el = next(e for e in man["shots"][0]["elements"]
              if e["kind"] == "photo")
    el["bbox"] = {"x": 0, "y": 0, "w": 1919, "h": 1080}
    el["focal"] = {"x": 0.42, "y": 0.48}
    el["camera"] = {"scaleFrom": 1.04, "scaleTo": 1.20,
                    "txFrom": -10, "txTo": -8}
    with _StubFaces({"photo-cleveland.jpg": [CLEVELAND]}):
        layer = _zoom(_shots(E14_SHOTLIST, {"E14_01"}), man,
                      td)
    rec = _rec(layer, "E14_01")
    expect("P1 adapter: E14_01 at bbox 1919x1080 is judged "
           "and FAILs EYE_TARGET (not region-skipped)",
           layer["status"] == "FAIL"
           and rec["state"] == "FAIL"
           and any(v["rule"] == "EYE_TARGET"
                   for v in layer["violations"]),
           f"state={rec['state']}")

# P1 role rule: an element carrying the shot's camera
# record IS the backing carrier even at a region-sized
# bbox — layout emits camera only on the backing.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "photo-cleveland.jpg", 2192, 3190)
    man = copy.deepcopy(_shots(E14_MANIFEST, {"E14_01"}))
    el = next(e for e in man["shots"][0]["elements"]
              if e["kind"] == "photo")
    el["bbox"] = {"x": 100, "y": 100, "w": 900, "h": 500}
    el["focal"] = {"x": 0.42, "y": 0.48}
    el["camera"] = {"scaleFrom": 1.04, "scaleTo": 1.20,
                    "txFrom": -10, "txTo": -8}
    with _StubFaces({"photo-cleveland.jpg": [CLEVELAND]}):
        layer = _zoom(_shots(E14_SHOTLIST, {"E14_01"}), man,
                      td)
    rec = _rec(layer, "E14_01")
    expect("P1 role: a camera-carrying element at a "
           "region-sized bbox is judged as the carrier "
           "(FAIL EYE_TARGET), never region-skipped",
           rec["state"] == "FAIL"
           and not (rec.get("scope_reason") or "")
           .startswith("region carrier"),
           f"state={rec['state']} "
           f"reason={rec.get('scope_reason')}")

# P1 soundness: the writer-level invariant, unit form.
expect("P1 soundness: PASS + engaged 0 + an unproven "
       "region skip is unsound",
       not zf.layer_pass_is_sound(
           {"status": "PASS", "shots_engaged": 0,
            "shots": [{"state": "OUT_OF_SCOPE",
                       "scope_proven": False}]})[0])
expect("P1 soundness: PASS + engaged 0 + all scope "
       "verdicts proven is sound",
       zf.layer_pass_is_sound(
           {"status": "PASS", "shots_engaged": 0,
            "shots": [{"state": "OUT_OF_SCOPE",
                       "scope_proven": True}]})[0])
expect("P1 soundness: PASS with an engaged carrier is "
       "sound",
       zf.layer_pass_is_sound(
           {"status": "PASS", "shots_engaged": 2,
            "shots": [{"state": "PASS",
                       "scope_proven": False}]})[0])
expect("P1 soundness: PASS over an INCOMPLETE record "
       "is unsound whatever the engagement",
       not zf.layer_pass_is_sound(
           {"status": "PASS", "shots_engaged": 3,
            "shots": [{"state": "INCOMPLETE",
                       "scope_proven": False}]})[0])

# --- P6: adjudication expiry + receipt shape ------------
# An EXPIRED no_face row is void: detector silence on an
# in-scope carrier stays INCOMPLETE.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "plain.jpg", 1600, 1200)
    sl = {"shots": [{"shot_id": "P6A", "duration_s": 6,
                     "asset": {"file": "plain.jpg"}}]}
    man = {"shots": [{"shot_id": "P6A", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": {"scaleFrom": 1.04, "scaleTo": 1.20,
                    "txFrom": 0, "txTo": 0},
         "focal": {"x": 0.5, "y": 0.5}}]}]}
    with _StubFaces({"plain.jpg": []}):
        layer = _zoom(sl, man, td,
                      [{"shot_id": "P6A", "kind": "no_face",
                        "by": "red-team",
                        "note": "attested: no face",
                        "expires": "2000-01-01"}])
    expect("P6 adapter: an EXPIRED no_face row is void — "
           "the carrier is INCOMPLETE, not OUT_OF_SCOPE",
           layer["status"] == "INCOMPLETE"
           and _rec(layer, "P6A")["state"] == "INCOMPLETE",
           f"status={layer['status']}")
    with _StubFaces({"plain.jpg": []}):
        layer = _zoom(sl, man, td,
                      [{"shot_id": "P6A", "kind": "no_face"}])
    expect("P6 adapter: a BARE no_face row (no decider, "
           "no note, no expiry) attests nothing — "
           "INCOMPLETE",
           layer["status"] == "INCOMPLETE"
           and _rec(layer, "P6A")["state"] == "INCOMPLETE",
           f"status={layer['status']}")

# An EXPIRED depiction row no longer excludes the
# printed face: it is judged as a subject (the S6X
# geometry — judged, the printed face FAILs).
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "paper.jpg", 1200, 1800)
    sl = {"shots": [{"shot_id": "P6B", "duration_s": 6,
                     "asset": {"file": "paper.jpg"}}]}
    man = {"shots": [{"shot_id": "P6B", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": Z2_CAM, "focal": Z2_FOCAL}]}]}
    subject = {"x": 100, "y": 600, "w": 200, "h": 180,
               "landmarks": None}
    printed = {"x": 520, "y": 900, "w": 110, "h": 150,
               "landmarks": None}
    rows = [{"shot_id": "P6B", "kind": "depiction",
             "face": [520, 900, 110, 150],
             "note": "a face printed in the scene",
             "expires": "2000-01-01"}]
    with _StubFaces({"paper.jpg": [subject, printed]}):
        layer = _zoom(sl, man, td, rows)
    rec = _rec(layer, "P6B")
    excluded = [f for f in rec["faces"] if f.get("excluded")]
    expect("P6 adapter: an EXPIRED depiction row excludes "
           "nothing — the printed face is judged and the "
           "shot FAILs",
           layer["status"] == "FAIL" and not excluded,
           f"status={layer['status']} faces={rec['faces']}")

# P6, the DocPage Z3 equivalent: a portrait recorded for
# the asset (pool face record / face-stage enumeration)
# that the doc enumeration does not find is INCOMPLETE.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "page.jpg", 1200, 1600)
    sl = {"shots": [{"shot_id": "P6D", "duration_s": 6,
                     "asset": {"file": "page.jpg"}}]}
    doc_el = {"kind": "doc",
              "bbox": {"x": 480, "y": 90, "w": 960,
                       "h": 900},
              "cam": {"from": {"z": 1, "cx": 960,
                               "cy": 540},
                      "to": {"z": 2, "cx": 960, "cy": 540},
                      "land_s": 6.0}}
    man = {"shots": [{"shot_id": "P6D",
                      "elements": [doc_el]}]}
    with _StubFaces({"page.jpg": []}):
        layer = _zoom(sl, man, td, recorded_faces={
            "page.jpg": {"pool_face": True,
                         "stage_faces": 0}})
    rec = _rec(layer, "P6D")
    expect("P6 adapter: a pool-recorded portrait absent "
           "from the doc enumeration is INCOMPLETE, not "
           "OUT_OF_SCOPE",
           rec["state"] == "INCOMPLETE",
           f"state={rec['state']}")
    with _StubFaces({"page.jpg": []}):
        layer = _zoom(sl, man, td, recorded_faces={
            "page.jpg": {"pool_face": False,
                         "stage_faces": 0}})
    rec = _rec(layer, "P6D")
    expect("P6 adapter: no recorded portrait and none "
           "found — the page stands OUT_OF_SCOPE",
           rec["state"] == "OUT_OF_SCOPE",
           f"state={rec['state']}")

# --- P9: a STATIC camera whose chain crops is IN scope
# (the sixth report's E14_21-shaped escape, executed on
# the real packet during this round: E14_21's camera
# forced static at 1.1 with its real depiction row stood
# OUT_OF_SCOPE and the layer PASSed). The shape below is
# that input: static cropping camera, the only face
# depiction-excluded.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "photo-carlisle.jpg", 2560, 3294)
    sl = {"shots": [{"shot_id": "P9", "duration_s": 6,
                     "asset": {"file": "photo-carlisle.jpg"}}]}
    man = {"shots": [{"shot_id": "P9", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": {"scaleFrom": 1.1, "scaleTo": 1.1,
                    "txFrom": 1.2, "txTo": 1.2},
         "focal": {"x": 0.47, "y": 0.3872}}]}]}
    engraving = {"x": 927.02, "y": 990.15, "w": 639.41,
                 "h": 749.29, "landmarks": None}
    rows = [{"shot_id": "P9", "kind": "depiction",
             "face": [927.02, 990.15, 639.41, 749.29],
             "by": "red-team", "note": "engraved bust",
             "expires": "2999-01-01"}]
    with _StubFaces({"photo-carlisle.jpg": [engraving]}):
        layer = _zoom(sl, man, td, rows)
    rec = _rec(layer, "P9")
    expect("P9 adapter: a static cropping camera whose "
           "only face is depiction-excluded is INCOMPLETE "
           "(in scope — the crop is a framing decision), "
           "never an OUT_OF_SCOPE PASS",
           layer["status"] == "INCOMPLETE"
           and rec["state"] == "INCOMPLETE",
           f"status={layer['status']} state={rec['state']}")
    # Control: the same static camera with the face
    # judged as a subject is judged on its framing (S3).
    with _StubFaces({"photo-carlisle.jpg": [engraving]}):
        layer = _zoom(sl, man, td)
    rec = _rec(layer, "P9")
    expect("P9 control: the static cropping framing is "
           "judged when a subject face engages (PASS on "
           "E14_21's real framing)",
           rec["state"] == "PASS",
           f"state={rec['state']}")
    # Carve-out: a static camera showing the WHOLE asset
    # (no crop at any state) stays out of scope, proven.
    man2 = {"shots": [{"shot_id": "P9", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": {"scaleFrom": 1.0, "scaleTo": 1.0,
                    "txFrom": 0, "txTo": 0},
         "focal": {"x": 0.47, "y": 0.3872}}]}]}
    _jpeg(td, "whole.jpg", 2400, 1080)
    sl2 = {"shots": [{"shot_id": "P9", "duration_s": 6,
                      "asset": {"file": "whole.jpg"}}]}
    with _StubFaces({"whole.jpg": [engraving]}):
        layer = _zoom(sl2, man2, td)
    rec = _rec(layer, "P9")
    expect("P9 carve-out: a static camera showing the "
           "whole asset is OUT_OF_SCOPE with a proven "
           "reason",
           rec["state"] == "OUT_OF_SCOPE"
           and rec.get("scope_proven") is True,
           f"state={rec['state']}")

# --- P13: a manual box may never be the SOLE basis of
# a PASS; depiction + no_face combinations take the
# same receipt discipline.
with tempfile.TemporaryDirectory() as td:
    _jpeg(td, "fake-face.jpg", 1200, 1800)
    sl = {"shots": [{"shot_id": "P13", "duration_s": 6,
                     "asset": {"file": "fake-face.jpg"}}]}
    man = {"shots": [{"shot_id": "P13", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": Z2_CAM, "focal": Z2_FOCAL}]}]}
    rows = [{"shot_id": "P13", "kind": "manual_face",
             "face": [100, 600, 200, 180], "by": "red-team",
             "note": "hand-made centre box",
             "expires": "2999-01-01"}]
    with _StubFaces({"fake-face.jpg": []}):
        layer = _zoom(sl, man, td, rows)
    rec = _rec(layer, "P13")
    expect("P13 adapter: a hand-made box as the ONLY "
           "judged face is INCOMPLETE, never a PASS "
           "(detector corroboration required)",
           layer["status"] == "INCOMPLETE"
           and rec["state"] == "INCOMPLETE",
           f"status={layer['status']} state={rec['state']}")
    # The depiction + no_face combination: the shot's
    # only detector face is depiction-excluded; a BARE
    # no_face row cannot take the carrier out of scope,
    # a receipt-shaped one can (depictions are not
    # photographic faces — the attestation is coherent
    # only as a receipt).
    _jpeg(td, "paper.jpg", 1200, 1800)
    sl = {"shots": [{"shot_id": "P13B", "duration_s": 6,
                     "asset": {"file": "paper.jpg"}}]}
    man = {"shots": [{"shot_id": "P13B", "elements": [
        {"kind": "photo",
         "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
         "camera": Z2_CAM, "focal": Z2_FOCAL}]}]}
    printed = {"x": 520, "y": 900, "w": 110, "h": 150,
               "landmarks": None}
    dep = {"shot_id": "P13B", "kind": "depiction",
           "face": [520, 900, 110, 150], "by": "red-team",
           "note": "engraving", "expires": "2999-01-01"}
    with _StubFaces({"paper.jpg": [printed]}):
        layer = _zoom(sl, man, td,
                      [dep, {"shot_id": "P13B",
                             "kind": "no_face"}])
    rec = _rec(layer, "P13B")
    expect("P13 adapter: depiction + BARE no_face row "
           "is INCOMPLETE (the combination takes the "
           "receipt discipline)",
           rec["state"] == "INCOMPLETE",
           f"state={rec['state']}")
    with _StubFaces({"paper.jpg": [printed]}):
        layer = _zoom(sl, man, td,
                      [dep, {"shot_id": "P13B",
                             "kind": "no_face",
                             "by": "red-team",
                             "note": "viewed the raw "
                                     "backing: the only "
                                     "face is the "
                                     "engraving",
                             "expires": "2999-01-01"}])
    rec = _rec(layer, "P13B")
    expect("P13 adapter: depiction + receipt-shaped "
           "no_face row stands OUT_OF_SCOPE (attested)",
           rec["state"] == "OUT_OF_SCOPE"
           and rec.get("scope_proven") is True,
           f"state={rec['state']}")

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
print("all root-gate expectations hold")
