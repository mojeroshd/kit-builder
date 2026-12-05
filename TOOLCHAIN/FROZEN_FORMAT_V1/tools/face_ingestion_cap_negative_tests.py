#!/usr/bin/env python3
"""face_ingestion_cap_negative_tests.py — the YuNet
ingestion cap (programme item (i), F19).

The defect: enumeration ran YuNet on the RAW backing at
native scale, so one 80 MP archival scan (10016x8011)
allocated several GB and OOM-killed still_preflight three
times on E12. E12's per-episode answer rewrote the assets
at 4096 px; the standing fix caps INGESTION inside
face_overlap instead — a copy downscaled to a 4000 px long
edge for detection only, the asset never modified, every
detection remapped back to raw coordinates.

The pinned claims, on a REAL oversized portrait scan
(fixtures_cap/morgenthau-portrait-5000.jpg — an E13
sourcing portrait at 3977x5000, downscaled once from
8156x10254 so the uncapped reference fits CI memory):

  * the cap FIRES on the oversized fixture and the
    detector never sees an input whose long edge exceeds
    4000 px (instrumented at the gate's own
    _detect_on_image seam);
  * with the cap disabled the same enumeration DOES feed
    the detector the 5000 px native (the instrumentation
    is not vacuous);
  * the capped path's faces agree with the uncapped
    path's: the dominant face at IoU >= 0.85, every box
    edge within 10% of the face width, the eye landmarks
    within 5% (measured on this specimen and its 6000 px
    form: worst edge 7.2% of width, worst eye 3.9%, IoU
    0.91 — the tolerances carry ~1.3x headroom over the
    measurement, and a broken remap errs by the cap
    factor itself, 20%+);
  * every strong face (score >= 0.7, above the marginal
    band) in either run has a counterpart at IoU >= 0.5
    in the other;
  * an under-cap image is untouched by the cap: capped
    and uncapped runs return identical face lists;
  * the asset file is byte-identical after every run.

When cv2 is unavailable this suite exits 1 with an
ENVIRONMENT GAP message: a suite that cannot run must
not report PASS.
"""
import hashlib
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:
    import face_overlap as fo
except Exception as exc:  # noqa: BLE001
    print(f"ENVIRONMENT GAP: face_overlap not importable: "
          f"{exc}")
    raise SystemExit(1)

FIX = HERE / "fixtures_cap" / "morgenthau-portrait-5000.jpg"

FAILURES = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def env_ready():
    try:
        fo.detect_faces(FIX)
        return True
    except fo.FaceCheckUnavailable:
        return False


def _iou(a, b):
    ix = max(0.0, min(a["x"] + a["w"], b["x"] + b["w"])
             - max(a["x"], b["x"]))
    iy = max(0.0, min(a["y"] + a["h"], b["y"] + b["h"])
             - max(a["y"], b["y"]))
    inter = ix * iy
    if inter <= 0:
        return 0.0
    union = a["w"] * a["h"] + b["w"] * b["h"] - inter
    return inter / union if union > 0 else 0.0


class _ShapeRecorder:
    """Wrap the gate's own detection seam and record the
    shape of every image the detector is fed."""

    def __init__(self):
        self.shapes = []
        self.orig = fo._detect_on_image

    def __enter__(self):
        orig = self.orig
        shapes = self.shapes

        def wrapped(img, score_threshold):
            shapes.append(tuple(img.shape[:2]))
            return orig(img, score_threshold)

        fo._detect_on_image = wrapped
        return self

    def __exit__(self, *exc):
        fo._detect_on_image = self.orig
        return False

    def max_long_edge(self):
        return max(max(h, w) for h, w in self.shapes)


def _dominant(faces):
    return max(faces, key=lambda f: f["score"]) if faces \
        else None


def main():
    if not env_ready():
        print("ENVIRONMENT GAP: cv2/YuNet unavailable — "
              "the face suites cannot run here; a suite "
              "that cannot run must not report PASS")
        return 1
    before = hashlib.sha256(FIX.read_bytes()).hexdigest()

    # --- the cap fires, and the detector stays under it
    with _ShapeRecorder() as rec:
        capped = fo.enumerate_backing(FIX)
    ing = capped["ingestion"]
    check("cap fires on the 5000 px fixture",
          ing["capped"] is True
          and ing["native_size"] == [3977, 5000]
          and max(ing["detection_size"]) == 4000,
          f"ingestion={ing}")
    check("cap factor is the long-edge ratio",
          abs(ing["factor"] - 4000 / 5000) < 0.01,
          f"factor={ing['factor']}")
    check("an ingestion-cap pass is recorded",
          any(p.get("pass") == "ingestion-cap"
              for p in capped["passes"]))
    check("the detector never sees an input over the cap",
          rec.max_long_edge() <= 4000,
          f"max input long edge {rec.max_long_edge()}")

    # --- the uncapped reference really is uncapped
    saved_cap = fo.INGESTION_CAP_LONG_EDGE_PX
    fo.INGESTION_CAP_LONG_EDGE_PX = 10 ** 9
    try:
        with _ShapeRecorder() as rec_native:
            native = fo.enumerate_backing(FIX)
    finally:
        fo.INGESTION_CAP_LONG_EDGE_PX = saved_cap
    check("uncapped run reports capped=False",
          native["ingestion"]["capped"] is False)
    check("uncapped run feeds the detector the 5000 px "
          "native (instrumentation is not vacuous)",
          rec_native.max_long_edge() == 5000,
          f"max input long edge {rec_native.max_long_edge()}")

    # --- capped-vs-native agreement
    cf, nf = capped["faces"], native["faces"]
    check("both paths find faces on the specimen",
          bool(cf) and bool(nf),
          f"capped {len(cf)}, native {len(nf)}")
    cd, nd = _dominant(cf), _dominant(nf)
    if cd and nd:
        check("dominant face IoU >= 0.85",
              _iou(cd, nd) >= 0.85,
              f"IoU {_iou(cd, nd):.3f}")
        worst_edge = max(
            abs(cd["x"] - nd["x"]), abs(cd["y"] - nd["y"]),
            abs((cd["x"] + cd["w"])
                - (nd["x"] + nd["w"])),
            abs((cd["y"] + cd["h"])
                - (nd["y"] + nd["h"])))
        check("dominant face edges within 10% of its width",
              worst_edge <= 0.10 * nd["w"],
              f"worst edge delta {worst_edge:.1f} px on "
              f"width {nd['w']:.1f}")
        worst_eye = max(
            abs(cd["landmarks"][i][j]
                - nd["landmarks"][i][j])
            for i in (0, 1) for j in (0, 1))
        check("dominant face eyes within 5% of its width",
              worst_eye <= 0.05 * nd["w"],
              f"worst eye delta {worst_eye:.1f} px")
    for tag, mine, other in (("capped", cf, nf),
                             ("native", nf, cf)):
        strong = [f for f in mine if f["score"] >= 0.7]
        missing = [f for f in strong
                   if max((_iou(f, o) for o in other),
                          default=0.0) < 0.5]
        check(f"every strong (>= 0.7) {tag} face has a "
              f"counterpart at IoU >= 0.5",
              not missing,
              f"{len(missing)} of {len(strong)} unmatched")

    # --- detect_faces is capped too, in raw coordinates
    single = fo.detect_faces(FIX)
    sd = _dominant(single)
    check("detect_faces finds the dominant face in raw "
          "coordinates",
          sd is not None and nd is not None
          and _iou(sd, nd) >= 0.5,
          f"IoU {_iou(sd, nd):.3f}" if sd and nd else
          "no dominant detection")

    # --- an under-cap image is untouched by the cap
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        small = Path(td) / "portrait-3200.jpg"
        with Image.open(FIX) as im:
            f = 3200 / max(im.size)
            im.resize((round(im.size[0] * f),
                       round(im.size[1] * f)),
                      Image.LANCZOS).save(small, quality=92)
        under = fo.enumerate_backing(small)
        fo.INGESTION_CAP_LONG_EDGE_PX = 10 ** 9
        try:
            under_ref = fo.enumerate_backing(small)
        finally:
            fo.INGESTION_CAP_LONG_EDGE_PX = saved_cap
    check("under-cap run reports capped=False",
          under["ingestion"]["capped"] is False)
    same = len(under["faces"]) == len(under_ref["faces"]) \
        and all(
            all(abs(a[k] - b[k]) < 1e-9
                for k in ("x", "y", "w", "h", "score"))
            for a, b in zip(
                sorted(under["faces"],
                       key=lambda d: -d["score"]),
                sorted(under_ref["faces"],
                       key=lambda d: -d["score"])))
    check("under-cap face lists are identical with and "
          "without the cap", same)

    # --- the asset is never modified
    after = hashlib.sha256(FIX.read_bytes()).hexdigest()
    check("the asset file is byte-identical after every "
          "run", before == after)

    if FAILURES:
        print(f"{len(FAILURES)} FAILURES")
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
