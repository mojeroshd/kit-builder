#!/usr/bin/env python3
"""Photo motion floor moved before the render (2026-12-25).

Proves:
  * photo_motion.check reproduces check_render Section E's
    arithmetic and wording (path / scale-travel floor, missing
    camera fails closed, non-photo templates out of scope);
  * every 8-direction default drift (camera.mjs defaultDrift and
    its validate_shotlist mirror, which must agree) clears the
    floor, and the drift curve is 0 -> 1, monotonic, and keeps a
    non-zero velocity at the end (no frozen last seconds);
  * end to end on the preflight_negative_tests fixture: a
    PhotoFull with a sub-floor props.camera FAILs preflight at
    photo-motion BEFORE any render — exit 1, no record written —
    while the unplanted fixture passes and writes its record."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
sys.path.insert(0, str(HERE))
import photo_motion as pm  # noqa: E402
import validate_shotlist as vs  # noqa: E402
import face_overlap as fo  # noqa: E402

FAILURES = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


SPEC = json.loads((SRC / "deliverable-spec.json").read_text())
RC = SPEC["render_checks"]
PMIN, SMIN = RC["photo_min_camera_path"], RC["photo_min_scale_travel"]


def _docs(cam, template="PhotoFull"):
    sl = {"shots": [{"shot_id": "S1", "template": template}]}
    el = {"kind": "photo"}
    if cam is not None:
        el["camera"] = cam
    man = {"shots": [{"shot_id": "S1", "elements": [el]}]}
    return sl, man


def unit():
    check("spec floor is the Section E floor (0.14 / 0.10)",
          (PMIN, SMIN) == (0.14, 0.1), str((PMIN, SMIN)))
    ok = {"scaleFrom": 1.04, "scaleTo": 1.20, "txFrom": -1.2,
          "txTo": 1.2}
    e, n = pm.check(*_docs(ok), PMIN, SMIN)
    check("default-strength camera passes", not e and n == 1, str(e))
    frozen = {"scaleFrom": 1.05, "scaleTo": 1.12, "txFrom": -1.1,
              "txTo": 1.1}
    e, _ = pm.check(*_docs(frozen), PMIN, SMIN)
    check("legacy seed drift (0.07 + 0.022) fails the floor",
          len(e) == 1 and "below the floor" in e[0], str(e))
    pan = {"scaleFrom": 1.1, "scaleTo": 1.1, "txFrom": -9,
           "txTo": 9}
    e, _ = pm.check(*_docs(pan), PMIN, SMIN)
    check("pure pan (path 0.18, travel 0) fails on scale travel",
          len(e) == 1, str(e))
    e, _ = pm.check(*_docs(None), PMIN, SMIN)
    check("photo with no camera record fails closed",
          len(e) == 1 and "no camera path" in e[0], str(e))
    e, _ = pm.check(*_docs({"scaleFrom": 1.0}), PMIN, SMIN)
    check("unreadable camera record fails closed",
          len(e) == 1 and "unreadable" in e[0], str(e))
    e, n = pm.check(*_docs(None, "DocPage"), PMIN, SMIN)
    check("non-photo templates are out of scope", not e and n == 0)
    try:
        pm.check(*_docs(ok), None, SMIN)
        check("missing threshold refuses", False)
    except ValueError:
        check("missing threshold refuses", True)


def drift():
    ids = [chr(65 + i) * (1 + i % 3) + f"_{i:02d}" for i in range(64)]
    js = subprocess.run(
        ["node", "-e",
         "import(process.argv[1]).then(m=>{const ids=JSON.parse("
         "process.argv[2]);console.log(JSON.stringify({d:ids.map("
         "m.defaultDrift),p:[0,0.25,0.5,0.75,0.98,1].map(m.driftProgress)}"
         "))})",
         (SRC / "camera.mjs").as_uri(), json.dumps(ids)],
        capture_output=True, text=True)
    if js.returncode != 0:
        check("camera.mjs loads under node", False, js.stderr[-400:])
        return
    out = json.loads(js.stdout)
    mirror_ok = all(
        all(abs(a[k] - vs._default_drift(i)[k]) < 1e-9 for k in a)
        for i, a in zip(ids, out["d"]))
    check("validate_shotlist mirror == camera.mjs defaultDrift",
          mirror_ok)
    dirs = {(d["scaleTo"] > d["scaleFrom"],
             round(d["txTo"] - d["txFrom"], 3),
             round(d["tyTo"] - d["tyFrom"], 3)) for d in out["d"]}
    check("all 8 pan directions x push/pull are reachable",
          len(dirs) == 16, str(sorted(dirs)))
    fails = [(i, d) for i, d in zip(ids, out["d"])
             if pm.camera_path(d) < PMIN or pm.scale_travel(d) < SMIN]
    check("every default drift clears the motion floor", not fails,
          str(fails[:3]))
    over = [d for d in out["d"]
            if max(abs(d["txFrom"]), abs(d["tyFrom"]))
            > (min(d["scaleFrom"], d["scaleTo"]) - 1) / 2 * 100]
    check("every default pan stays inside the overscan", not over)
    p = out["p"]
    py = [fo.drift_progress(u) for u in (0, 0.25, 0.5, 0.75, 0.98, 1)]
    check("drift curve: 0 at start, exactly 1 at end",
          p[0] == 0 and abs(p[-1] - 1) < 1e-12)
    check("drift curve monotonic",
          all(b >= a for a, b in zip(p, p[1:])))
    check("face_overlap.drift_progress mirrors camera.mjs",
          all(abs(a - b) < 1e-12 for a, b in zip(p, py)))
    v_end = (fo.drift_progress(1.0) - fo.drift_progress(0.98)) / 0.02
    v_spring = (fo.spring_progress(1.0)
                - fo.spring_progress(0.98)) / 0.02
    check("drift keeps moving in the final 2% (velocity >= 0.5)",
          v_end >= 0.5 and v_spring < 0.1, f"{v_end} {v_spring}")


LAUNCH = r'''
import sys
sys.path.insert(0, sys.argv[1])
import still_preflight as sp
sys.argv = ["still_preflight.py"] + sys.argv[2:]
raise SystemExit(sp.main())
'''


def end_to_end():
    import preflight_negative_tests as pnt
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        assets, stills = pnt.make_episode(td)
        catalogue = td / "series-catalogue.json"
        catalogue.write_text(json.dumps(
            {"published": [],
             "queue": [{"topic": "The Ledger",
                        "card_title": "THE LEDGER"}]}))
        face_adj = td / "face-adjudications.json"
        face_adj.write_text(json.dumps(
            [{"shot_id": "T-PHOTO", "kind": "no_face",
              "by": "photo_motion_tests fixture",
              "note": "fixture backing is a solid colour "
                      "field with no face",
              "expires": "2099-12-31"}]))

        def run(name):
            out = td / name / "preflight-record.json"
            out.parent.mkdir()
            args = ["--shotlist", td / "shotlist.json",
                    "--pool", td / "pool.json",
                    "--cues", td / "cues.json",
                    "--assets-dir", assets,
                    "--stills-dir", stills,
                    "--asr-words", td / "asr-words.json",
                    "--alignment",
                    td / "narration-alignment.json",
                    "--narration", td / "narration.txt",
                    "--series-catalogue", catalogue,
                    "--face-adjudications", face_adj,
                    "--source", "replay", "--out", out]
            r = subprocess.run(
                [sys.executable, "-B", "-c", LAUNCH, str(HERE),
                 *[str(x) for x in args]],
                capture_output=True, text=True, env=dict(os.environ))
            return r, out

        r, out = run("clean")
        check("unplanted fixture: photo-motion PASS, record written",
              r.returncode == 0 and out.exists()
              and "preflight: photo-motion PASS" in r.stdout,
              r.stdout[-800:] + r.stderr[-400:])
        sl = json.loads((td / "shotlist.json").read_text())
        for s in sl["shots"]:
            if s["shot_id"] == "T-PHOTO":
                s["props"]["camera"] = {"scaleFrom": 1.05,
                                        "scaleTo": 1.08,
                                        "txFrom": 0, "txTo": 0}
        (td / "shotlist.json").write_text(json.dumps(sl))
        r, out = run("frozen")
        check("sub-floor camera: PREFLIGHT FAIL at photo-motion "
              "before any render, exit 1, no record",
              r.returncode == 1 and not out.exists()
              and "PREFLIGHT FAIL at photo-motion" in r.stdout
              and "T-PHOTO" in r.stdout,
              r.stdout[-1500:] + r.stderr[-400:])


def main():
    unit()
    drift()
    end_to_end()
    print()
    if FAILURES:
        print(f"photo_motion_tests: {len(FAILURES)} FAILURES")
        return 1
    print("photo_motion_tests: all checks pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
