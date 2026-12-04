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

out = ec.assess_card("THE PANIC OF 1893", CAT_E13_ERA)
expect("E13 card PASSes against its production-era catalogue",
       out["state"] == "PASS", f"{out}")

out = ec.assess_card("THE PANIC OF 1907", CAT_NOW)
expect("E14 pre-fix card FAILs BOTH prongs",
       out["state"] == "FAIL"
       and out["violations"] == ["ALREADY_PUBLISHED",
                                 "NOT_NEXT_IN_QUEUE"]
       and out["matched_published"] == 3
       and out["expected_title"] == "THE BANK HOLIDAY",
       f"{out['violations']}")

out = ec.assess_card("THE BANK HOLIDAY", CAT_NOW)
expect("E14 corrected card PASSes", out["state"] == "PASS")

out = ec.assess_card("THE GOLD ORDER", CAT_NOW)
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

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
print("all root-gate expectations hold")
