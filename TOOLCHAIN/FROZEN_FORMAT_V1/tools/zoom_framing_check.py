"""Zoom framing gate (root fix, 2026-12-04): the camera's
zoom/pan TARGET and the framing it lands in, judged against
the recorded face — never against the design's own outputs.

ROOT CAUSE (owner catches, E14 Gate 4): two E14 shots zoomed
onto the neck/chin (E14_01 Cleveland, focal y 0.48; E14_61
Morgan) while every existing gate passed, because the face
layer checks that plates do not COVER a face — it never asks
where the camera's move ENDS relative to the eyes. The first
cure then gamed the replacement measurement: E14_61 was
re-cropped so the face sat centred and huge, a centre-zoom
"landed on the eyes" while the body disappeared and the end
frame was a face-only fill. The owner rejected the cure as
gaming the measurement and restated the real rule, which is
what this gate encodes:

  The shot keeps the photo's NATURAL framing (head + torso
  visible at the start), and the camera's zoom/pan target is
  the eye position wherever it sits in the frame; the end
  framing is head-and-shoulders with the eyes on the eye
  band — never a face-only centre fill.

PRONG (a) EYE TARGET: at the camera's end state (spring
settled, u = 1), the frame centre, mapped back into raw
asset pixels through the shot's own photo chain, must sit
at the recorded face's eye height within TOL_DY face
heights. The eye height is the YuNet landmark mean when
face_overlap.eye_path judges the landmarks reliable, else
the eye-band centre (0.355 of the box height — the band the
face layer already protects). Only Y is gated: X is a
composition choice (E14_61's cured framing is legitimately
left-of-centre); the owner's defect class is vertical.

PRONG (b) NATURAL FRAMING (anti-gaming): the pass may not
be achieved by cropping or centring the face.
  (b1) END FACE FILL: the dominant face's derived height at
       the end state must be <= END_FACE_MAX_FRAC of the
       frame height. Band derived from E14's framings: the
       natural head-and-shoulders ends cluster at 0.27–0.62
       of frame height; the disputed face-fills measure
       0.94 (E14_61 pre-cure), 1.11 (E14_01) and 1.24
       (E14_61 cured).
  (b2) START HIDES THE BODY: when the asset itself extends
       at least ASSET_MARGIN_FRAC face heights beyond the
       face box on the top or the bottom, the start frame's
       visible window must reach beyond the box on at least
       one of those sides — the start must show more than
       the face alone when the asset holds more.
  (b3) ASSET IS A FACE CROP: the recorded face box must
       occupy less than ASSET_FACE_MAX_SHARE of the asset's
       height. E14's natural assets measure 0.02–0.35; the
       E14_61 cure crop measures 0.82. An engaged zoom on a
       face-crop asset cannot satisfy the natural-framing
       rule whatever the camera does; the routes are a
       wider source crop or a non-zoom treatment.

SCOPE (declared, never silent): photo-chain carriers
(full-bleed photo / map elements) whose camera record is
non-identity (a scale or tx move is engaged) and whose
cover-fit overflows vertically (ih * cover_scale > frame
height) — where the fit does not overflow, the focal y is
a physical no-op (the banknote-portrait class: the whole
asset height is always visible, so no zoom target exists
to judge) and the shot is recorded OUT_OF_SCOPE with that
reason. Region carriers (a photo element carrying a bbox)
are judged by the face layer's region derivation and are
recorded OUT_OF_SCOPE here. Within scope, the DOMINANT
face (largest derived height at the end state) is engaged
iff its end height reaches ENGAGE_FRAC of the frame
height; a shot whose faces are all smaller is recorded
NO_DOMINANT_FACE. A required input that is missing — the
asset file, a runnable detector, a usable face box — is
INCOMPLETE (fail closed), never a pass.

The pure assessor (assess_shot) takes plain data so the
planted-defect proofs in root_gates_negative_tests.py run
without a detector; the still_preflight adapter supplies
the detector's faces.
"""

import face_overlap as fo

TOL_DY = 0.25
END_FACE_MAX_FRAC = 0.75
ASSET_FACE_MAX_SHARE = 0.60
ENGAGE_FRAC = 0.25
ASSET_MARGIN_FRAC = 0.10
_EPS = 1e-6

BAND_CENTRE = (fo.EYE_BAND_FRac[0] + fo.EYE_BAND_FRac[1]) / 2.0


def _eye_frac(face):
    """The face's eye height as a fraction of its box
    height: landmark mean when the face layer's own eye
    path trusts the landmarks, else the band centre."""
    if fo.eye_path(face) == "landmarks":
        lm = face.get("landmarks") or []
        eyes = [p for p in lm[:2]
                if isinstance(p, (list, tuple)) and len(p) >= 2]
        if len(eyes) == 2:
            ey = (float(eyes[0][1]) + float(eyes[1][1])) / 2.0
            return (ey - float(face["y"])) / float(face["h"])
    return BAND_CENTRE


def assess_face(iw, ih, face, focal, camera, width, height,
                duration_s):
    """Judge ONE recorded face under one shot's camera.
    Returns a dict: engaged, dy (prong a, face heights),
    end_h_frac (b1), start_shows (b2), asset_share (b3),
    violations (rule names). Pure geometry via the face
    layer's own photo chain — the same transform the
    renderer and the face layer derive from."""
    fx = float(face["x"]); fy = float(face["y"])
    fw = float(face["w"]); fh = float(face["h"])
    chain = fo.photo_chain(iw, ih, focal, camera, width, height)
    fps = 30
    end_frame = int(round(max(duration_s, 0.0) * fps))
    a0, _, bx0, by0 = chain.at(0, end_frame, duration_s, fps)
    a1, _, bx1, by1 = chain.at(end_frame, end_frame,
                               duration_s, fps)
    end_h_frac = fh * a1 / height
    engaged = end_h_frac >= ENGAGE_FRAC - _EPS
    out = {"engaged": engaged, "end_h_frac": end_h_frac,
           "asset_share": fh / ih if ih else None,
           "dy": None, "start_shows": [], "violations": []}
    if not engaged:
        return out
    # prong (a): frame centre at the end state, in raw px
    cy_raw = (height / 2.0 - by1) / a1
    dy = (cy_raw - fy) / fh - _eye_frac(face)
    out["dy"] = dy
    if abs(dy) > TOL_DY + _EPS:
        out["violations"].append("EYE_TARGET")
    # prong (b1): the end frame must not be a face fill
    if end_h_frac > END_FACE_MAX_FRAC + _EPS:
        out["violations"].append("END_FACE_FILL")
    # prong (b2): the start must show more than the face
    # alone when the asset holds more
    win_top = (0.0 - by0) / a0
    win_bot = (height - by0) / a0
    sides = []
    if fy >= ASSET_MARGIN_FRAC * fh:
        sides.append("top")
    if ih - (fy + fh) >= ASSET_MARGIN_FRAC * fh:
        sides.append("bottom")
    shows = []
    if win_top < fy - 1e-9:
        shows.append("top")
    if win_bot > fy + fh + 1e-9:
        shows.append("bottom")
    out["start_shows"] = shows
    if sides and not (set(sides) & set(shows)):
        out["violations"].append("START_HIDES_BODY")
    # prong (b3): the asset itself must not be a face crop
    if out["asset_share"] is not None and \
            out["asset_share"] >= ASSET_FACE_MAX_SHARE - _EPS:
        out["violations"].append("ASSET_FACE_CROP")
    return out


def assess_shot(iw, ih, faces, focal, camera, width, height,
                duration_s):
    """Judge a shot's faces: the dominant face (largest
    derived height at the end state) carries the verdict.
    Returns {state, dominant, assessments} where state is
    PASS / FAIL / NO_DOMINANT_FACE."""
    if not faces:
        return {"state": "NO_DOMINANT_FACE", "dominant": None,
                "assessments": []}
    chain = fo.photo_chain(iw, ih, focal, camera, width, height)
    fps = 30
    end_frame = int(round(max(duration_s, 0.0) * fps))
    a1 = chain.at(end_frame, end_frame, duration_s, fps)[0]
    dom = max(faces, key=lambda f: float(f["h"]) * a1)
    assessments = [assess_face(iw, ih, dom, focal, camera,
                               width, height, duration_s)]
    state = "PASS" if assessments[0]["engaged"] else \
        "NO_DOMINANT_FACE"
    if assessments[0]["violations"]:
        state = "FAIL"
    return {"state": state, "dominant": dom,
            "assessments": assessments}


def camera_moves(camera):
    """A camera record engages the gate iff it is present
    and non-identity (a scale or tx move)."""
    if not camera:
        return False
    return not (
        float(camera.get("scaleFrom", 1.0))
        == float(camera.get("scaleTo", 1.0))
        and float(camera.get("txFrom", 0.0))
        == float(camera.get("txTo", 0.0)))


def vertical_overflow(iw, ih, width, height):
    """Cover-fit vertical overflow in px: <= 0 means the
    whole asset height is always visible and the focal y
    cannot move the framing (the no-op class)."""
    cs = max(width / iw, height / ih)
    return ih * cs - height
