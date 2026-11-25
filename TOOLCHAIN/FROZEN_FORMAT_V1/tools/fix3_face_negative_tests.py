#!/usr/bin/env python3
"""fix3_face_negative_tests.py — v2.10 item B fixtures.

The face-overlap gate (tools/face_overlap.py): no plate may
cover a photographic human face; depictions on objects take
a recorded adjudication; the detector failing to run is a
fail-closed environment gap, never a pass.

Fixtures are REAL frames: E9's sealed key stills (public-
domain federal works) with the occluder geometry extracted
from E9's sealed manifest (fixtures_fix3/e9_face_geometry
.json). E9_32 is the frame the Gemini QC pass caught — a
statement plate across the lower half of Nixon's face; it
MUST fail. E9_01 (Nixon at the podium, plates clear) MUST
pass. E9_41 (statement over the presidential-seal
ENGRAVING) must fail unadjudicated and pass with depiction
adjudication rows — the detector fires on the engraving,
and the adjudication path is what separates that from a
photographic face.

When cv2 is unavailable this suite exits 1 with an
ENVIRONMENT GAP message: a suite that cannot run must not
report PASS.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:
    import face_overlap as fo
except Exception as exc:  # noqa: BLE001
    print(f"ENVIRONMENT GAP: face_overlap not importable: "
          f"{exc}")
    raise SystemExit(1)

FIX = HERE / "fixtures_fix3"
GEO = json.loads((FIX / "e9_face_geometry.json").read_text())

FAILURES = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def env_ready():
    try:
        fo.detect_faces(FIX / "E9_01__final.jpg")
        return True
    except fo.FaceCheckUnavailable:
        return False


def main():
    if not env_ready():
        print("ENVIRONMENT GAP: cv2/YuNet unavailable — the "
              "face suite cannot run here and must not "
              "report PASS. Install opencv-python-headless "
              "and re-run.")
        return 1

    # --- unit: union coverage geometry ---
    face = {"x": 0.0, "y": 0.0, "w": 100.0, "h": 100.0}
    check("unit coverage none",
          fo.union_coverage(face, []) == 0.0)
    check("unit coverage half",
          abs(fo.union_coverage(face, [[0, 0, 100, 50]])
              - 0.5) < 1e-9)
    check("unit coverage union not double-counted",
          abs(fo.union_coverage(
              face, [[0, 0, 100, 60], [0, 40, 100, 60]])
              - 1.0) < 1e-9)
    check("unit coverage clipped to the face",
          abs(fo.union_coverage(face, [[50, 50, 400, 400]])
              - 0.25) < 1e-9)

    # --- unit: adjudication matching discipline ---
    rows = [{"shot_id": "S1", "kind": "depiction",
             "face": [0, 0, 100, 100], "note": "coin"}]
    check("unit adjudication matches its shot + box",
          fo.adjudication_for(rows, "S1", face) is not None)
    check("unit adjudication wrong shot does not match",
          fo.adjudication_for(rows, "S2", face) is None)
    photo_rows = [{"shot_id": "S1", "kind": "photo",
                   "face": [0, 0, 100, 100]}]
    check("unit adjudication kind=photo never adjudicates",
          fo.adjudication_for(photo_rows, "S1", face) is None)
    far = {"x": 500.0, "y": 500.0, "w": 100.0, "h": 100.0}
    check("unit adjudication distant box does not match",
          fo.adjudication_for(rows, "S1", far) is None)

    # --- the E9_32 frame MUST fail ---
    out = fo.check_frame(FIX / "E9_32__final.jpg", 960,
                         GEO["E9_32"]["occluders"],
                         shot_id="E9_32")
    check("E9_32 face detected", len(out["faces"]) == 1,
          f"faces={out['faces']}")
    check("E9_32 coverage over the limit",
          bool(out["faces"])
          and out["faces"][0]["coverage"] >= fo.COVERAGE_LIMIT,
          f"coverage={out['faces']}")
    check("E9_32 is a violation", len(out["violations"]) == 1)
    # ... and no adjudication row may excuse a photographic
    # face unless it declares a depiction (it would be a lie
    # here, and the record would show it).
    cov_face = out["faces"][0]["face"]
    lie = [{"shot_id": "E9_32", "kind": "photo",
            "face": [cov_face["x"], cov_face["y"],
                     cov_face["w"], cov_face["h"]]}]
    out2 = fo.check_frame(FIX / "E9_32__final.jpg", 960,
                          GEO["E9_32"]["occluders"],
                          shot_id="E9_32", adjudications=lie)
    check("E9_32 kind=photo row does not excuse it",
          len(out2["violations"]) == 1)

    # --- E9_01 MUST pass (face present, plates clear) ---
    out = fo.check_frame(FIX / "E9_01__final.jpg", 960,
                         GEO["E9_01"]["occluders"],
                         shot_id="E9_01")
    check("E9_01 face detected", len(out["faces"]) >= 1,
          f"faces={out['faces']}")
    check("E9_01 no violation", out["violations"] == [],
          f"faces={out['faces']}")

    # --- E9_41: the seal engraving — adjudication path ---
    out = fo.check_frame(FIX / "E9_41__final.jpg", 960,
                         GEO["E9_41"]["occluders"],
                         shot_id="E9_41")
    check("E9_41 detector fires on the engraving",
          len(out["violations"]) >= 1,
          f"faces={out['faces']}")
    adj = [{"shot_id": "E9_41", "kind": "depiction",
            "face": [f["face"]["x"], f["face"]["y"],
                     f["face"]["w"], f["face"]["h"]],
            "note": "presidential seal engraving (eagle), "
                    "not a photographic face"}
           for f in out["faces"]]
    out = fo.check_frame(FIX / "E9_41__final.jpg", 960,
                         GEO["E9_41"]["occluders"],
                         shot_id="E9_41", adjudications=adj)
    check("E9_41 adjudicated depiction passes",
          out["violations"] == []
          and len(out["adjudicated"]) >= 1,
          f"out={out}")

    # --- fail closed when the detector cannot run ---
    saved = fo.MODEL_PATH
    try:
        fo.MODEL_PATH = FIX / "no-such-model.onnx"
        fo._detector = None
        try:
            fo.detect_faces(FIX / "E9_01__final.jpg")
            raised = False
        except fo.FaceCheckUnavailable:
            raised = True
    finally:
        fo.MODEL_PATH = saved
        fo._detector = None
    check("missing model fails closed (unavailable, not a "
          "pass)", raised)

    print()
    if FAILURES:
        print(f"{len(FAILURES)} FAILING: {FAILURES}")
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
