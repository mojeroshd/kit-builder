"""Photo motion floor, judged BEFORE the render (2026-12-25).

check_render.py Section E (iteration -05) proves that every
sampled PhotoFull / PhotoCard shot's photo element carries a
camera path of at least render_checks.photo_min_camera_path
with at least render_checks.photo_min_scale_travel of scale
travel. That is pure manifest arithmetic, yet it ran only after
a ~50 min render (the E25 two-identical-failed-renders / E27
stall class). This module is the same arithmetic, shared by
still_preflight's photo_motion layer so a frozen camera fails
before any frame is rendered. Section E stays in check_render
unchanged as the post-render safety net.

Pure stdlib. Tests: photo_motion_tests.py.
"""

PHOTO_TEMPLATES = ("PhotoFull", "PhotoCard")


def camera_path(cam):
    """Section E's path: |dscale| + |dtx|/100 + |dty|/100."""
    return (abs(cam["scaleTo"] - cam["scaleFrom"])
            + abs(cam["txTo"] - cam["txFrom"]) / 100.0
            + abs(cam.get("tyTo", 0) - cam.get("tyFrom", 0)) / 100.0)


def scale_travel(cam):
    return abs(cam["scaleTo"] - cam["scaleFrom"])


def check(shotlist_doc, manifest_doc, path_min, scale_min):
    """Judge every PhotoFull / PhotoCard shot of the manifest.

    Returns (errors, checked): errors is a list of messages in
    Section E's wording, checked the number of shots judged.
    A photo element without a camera record, or a camera
    record without numbers, is an error (fail closed)."""
    if path_min is None or scale_min is None:
        raise ValueError("photo motion floor thresholds missing "
                         "from the deliverable spec")
    tpl = {s["shot_id"]: s.get("template")
           for s in (shotlist_doc or {}).get("shots", [])}
    errors, checked = [], 0
    for mshot in (manifest_doc or {}).get("shots", []):
        sid = mshot.get("shot_id")
        if tpl.get(sid) not in PHOTO_TEMPLATES:
            continue
        checked += 1
        photo = next((e for e in mshot.get("elements", [])
                      if e.get("kind") == "photo"), None)
        cam = (photo or {}).get("camera")
        if not cam:
            errors.append(f"photo motion gate {sid}: photo element "
                          f"carries no camera path")
            continue
        try:
            path = camera_path(cam)
            travel = scale_travel(cam)
        except (KeyError, TypeError) as exc:
            errors.append(f"photo motion gate {sid}: unreadable "
                          f"camera record ({exc!r})")
            continue
        if path < path_min or travel < scale_min:
            errors.append(
                f"photo motion gate {sid}: camera path {path:.3f} / "
                f"scale travel {travel:.3f} below the floor "
                f"({path_min} / {scale_min}) — the shot reads as "
                f"frozen")
    return errors, checked
