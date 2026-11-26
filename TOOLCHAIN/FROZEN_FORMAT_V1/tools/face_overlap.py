#!/usr/bin/env python3
"""face_overlap.py — the face-overlap gate (v2.10, item B).

No text plate / statement / card placed on a photo backing
may cover a human face. The placer measures "emptiness"; a
face — especially a grainy black-and-white one — can measure
empty, and until v2.10 no gate knew what a face was. The
catch that proved it: E9_32, a statement plate across the
lower half of Nixon's face, found by the Gemini API QC
stills pass after every gate had passed (owner ruling
2026-11-25: E9 ships as-is; the CLASS dies here).

Detector: YuNet (OpenCV Zoo, face_detection_yunet_2023mar,
Apache-2.0), vendored at ../assets/ — it runs locally and
offline, and it detects the grainy B&W faces the Haar
cascades miss entirely (probe record in the v2.10 fix-round
notes: Haar found nothing on E9_32; YuNet finds the face at
0.64). The check runs at stills/preflight time over the
actual placed frames (the probe key stills), in
still_preflight.py's face_overlap layer.

Rules:
  * A SUBJECT face is a detection at score >= 0.5 whose box
    is at least 5% of the frame width (smaller detections
    are crowd texture, out of scope for this gate).
  * A subject face is VIOLATED when the UNION of the shot's
    occluder boxes (plates, and plate-carrying text/credit
    elements, at the probe frame) covers >= 15% of its box.
    One plate edge clipping a loose detector box is not the
    defect class; a plate across a face is (E9_32: ~34%).
  * Depictions on objects — coin portraits, statues,
    engravings, the presidential seal — are NOT hard fails:
    a detection covered by a recorded adjudication row
    (episode-level JSON, hash-bound into the preflight
    record) is reported as adjudicated, never silently
    passed. Photographic human faces have no adjudication
    path: the row must declare kind "depiction".
  * Fail closed: when cv2 or the model is unavailable the
    check raises FaceCheckUnavailable — a gate that cannot
    run must never report a pass (the v2.9 proof-dictionary
    precedent).
"""
import json
import sys
from pathlib import Path

TOOL_ID = "face_overlap/2.10"
MODEL_NAME = "face_detection_yunet_2023mar.onnx"
MODEL_PATH = (Path(__file__).resolve().parent.parent
              / "assets" / MODEL_NAME)
SCORE_THRESHOLD = 0.5
SUBJECT_MIN_WIDTH_FRAC = 0.05
COVERAGE_LIMIT = 0.15
ADJUDICATION_IOU = 0.3


class FaceCheckUnavailable(Exception):
    """The detector cannot run here (no cv2, no model). The
    caller must fail closed, never treat this as a pass."""


_detector = None


def _get_detector(width, height):
    global _detector
    try:
        import cv2
    except ImportError as exc:
        raise FaceCheckUnavailable(
            "opencv (cv2) is not importable — the face check "
            "cannot run; install opencv-python-headless") from exc
    if not MODEL_PATH.is_file():
        raise FaceCheckUnavailable(
            f"the YuNet model is missing from the toolchain "
            f"assets ({MODEL_PATH}) — the face check cannot "
            f"run")
    if _detector is None:
        try:
            _detector = cv2.FaceDetectorYN.create(
                str(MODEL_PATH), "", (width, height),
                score_threshold=SCORE_THRESHOLD,
                nms_threshold=0.3, top_k=5000)
        except Exception as exc:  # cv2.error on a bad model
            raise FaceCheckUnavailable(
                f"the YuNet model failed to load: {exc}"
            ) from exc
    _detector.setInputSize((width, height))
    return _detector


def detect_faces(image_path):
    """All detections at score >= SCORE_THRESHOLD, as
    [{x, y, w, h, score}] in image pixels."""
    try:
        import cv2
    except ImportError as exc:
        raise FaceCheckUnavailable(
            "opencv (cv2) is not importable — the face check "
            "cannot run; install opencv-python-headless") from exc
    img = cv2.imread(str(image_path))
    if img is None:
        raise FaceCheckUnavailable(
            f"cannot read still {image_path} for face "
            f"detection")
    h, w = img.shape[:2]
    det = _get_detector(w, h)
    _, faces = det.detect(img)
    out = []
    if faces is not None:
        for row in faces:
            out.append({
                "x": float(row[0]), "y": float(row[1]),
                "w": float(row[2]), "h": float(row[3]),
                "score": float(row[14]),
            })
    return out


def union_coverage(face, occluders):
    """The fraction of the face box covered by the UNION of
    the occluder boxes ([x, y, w, h] each), exact by
    coordinate compression."""
    fx0, fy0 = face["x"], face["y"]
    fx1, fy1 = fx0 + face["w"], fy0 + face["h"]
    if fx1 <= fx0 or fy1 <= fy0:
        return 0.0
    clipped = []
    for (ox, oy, ow, oh) in occluders:
        cx0, cy0 = max(ox, fx0), max(oy, fy0)
        cx1, cy1 = min(ox + ow, fx1), min(oy + oh, fy1)
        if cx1 > cx0 and cy1 > cy0:
            clipped.append((cx0, cy0, cx1, cy1))
    if not clipped:
        return 0.0
    xs = sorted({fx0, fx1} | {c[0] for c in clipped}
                | {c[2] for c in clipped})
    ys = sorted({fy0, fy1} | {c[1] for c in clipped}
                | {c[3] for c in clipped})
    covered = 0.0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            mx = (xs[i] + xs[i + 1]) / 2
            my = (ys[j] + ys[j + 1]) / 2
            if any(c[0] <= mx <= c[2] and c[1] <= my <= c[3]
                   for c in clipped):
                covered += (xs[i + 1] - xs[i]) * (ys[j + 1]
                                                  - ys[j])
    return covered / ((fx1 - fx0) * (fy1 - fy0))


def _iou(a, b):
    ax0, ay0 = a["x"], a["y"]
    ax1, ay1 = ax0 + a["w"], ay0 + a["h"]
    bx0, by0 = b["x"], b["y"]
    bx1, by1 = bx0 + b["w"], by0 + b["h"]
    ix = max(0.0, min(ax1, bx1) - max(ax0, bx0))
    iy = max(0.0, min(ay1, by1) - max(ay0, by0))
    inter = ix * iy
    if inter <= 0:
        return 0.0
    union = a["w"] * a["h"] + b["w"] * b["h"] - inter
    return inter / union if union > 0 else 0.0


def adjudication_for(rows, shot_id, face):
    """The adjudication row covering this detection, or None.
    A row is {shot_id, kind: "depiction", face: [x, y, w, h],
    note} recorded in the episode's face-adjudications file;
    it matches on shot + box IoU >= ADJUDICATION_IOU. Rows of
    any other kind never adjudicate — photographic faces are
    a hard exclusion with no excuse path."""
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        if row.get("shot_id") != shot_id:
            continue
        if row.get("kind") != "depiction":
            continue
        box = row.get("face")
        if not (isinstance(box, (list, tuple))
                and len(box) == 4):
            continue
        want = {"x": float(box[0]), "y": float(box[1]),
                "w": float(box[2]), "h": float(box[3])}
        if _iou(face, want) >= ADJUDICATION_IOU:
            return row
    return None


def check_frame(image_path, frame_width, occluders,
                shot_id=None, adjudications=None):
    """Check one placed frame. Returns
    {faces: [...subject faces with coverage...],
     violations: [...], adjudicated: [...]}.
    Raises FaceCheckUnavailable when the detector cannot
    run — fail closed."""
    faces = detect_faces(image_path)
    results, violations, adjudicated = [], [], []
    for face in faces:
        if face["w"] < SUBJECT_MIN_WIDTH_FRAC * frame_width:
            continue  # crowd texture, out of scope
        cov = union_coverage(face, occluders)
        entry = {"face": face, "coverage": round(cov, 4)}
        results.append(entry)
        if cov >= COVERAGE_LIMIT:
            row = adjudication_for(adjudications, shot_id,
                                   face)
            if row is not None:
                # v2.11 (Class A1, item 3): the adjudicated
                # entry carries the receipt's decider and
                # expiry from the row, so the seal can verify
                # the receipt STANDS (named decider, scope,
                # unexpired) instead of trusting the copy.
                adjudicated.append({**entry,
                                    "note": row.get("note"),
                                    "by": row.get("by"),
                                    "expires": row.get("expires")})
            else:
                violations.append(entry)
    return {"faces": results, "violations": violations,
            "adjudicated": adjudicated}


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(
        description="Face-overlap check for one placed "
                    "frame (the still_preflight layer calls "
                    "check_frame directly; this CLI is the "
                    "standalone probe).")
    ap.add_argument("still")
    ap.add_argument("--occluders", required=True,
                    help="JSON file: [[x, y, w, h], ...] in "
                         "still pixels")
    ap.add_argument("--shot-id")
    ap.add_argument("--adjudications",
                    help="JSON file: adjudication rows")
    a = ap.parse_args(argv)
    occluders = json.loads(Path(a.occluders).read_text())
    rows = (json.loads(Path(a.adjudications).read_text())
            if a.adjudications else None)
    from PIL import Image
    with Image.open(a.still) as im:
        width = im.size[0]
    try:
        out = check_frame(a.still, width, occluders,
                          shot_id=a.shot_id, adjudications=rows)
    except FaceCheckUnavailable as exc:
        print(f"FACE CHECK UNAVAILABLE: {exc}")
        return 2
    print(json.dumps(out, indent=1))
    return 3 if out["violations"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
