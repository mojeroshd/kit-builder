#!/usr/bin/env python3
"""Per-shot design search: for SHOT_ID args, try
zone x camera candidates at the recorded focal, judged by
still_preflight's OWN face-overlap + zoom layers (one-shot
manifests). Prints every candidate with 0 face violations
and its zoom outcome."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path.home() / "workspace/studio-work/kit-wt-e15" / \
    "TOOLCHAIN/FROZEN_FORMAT_V1/tools"
sys.path.insert(0, str(HERE))
import still_preflight as sp  # noqa: E402

PKT = Path.home() / "workspace/studio-work/kit-wt-e15" / \
    "docs/ledger/task/e15-bank-holiday"
RT = Path.home() / "workspace/studio-work/runtime/e15"
TMP = Path.home() / "workspace/studio-work/runtime/tmp"
FULL = {s["shot_id"]: s for s in
        json.loads((PKT / "shotlist.json").read_bytes())["shots"]}
FM = json.loads((RT / "scenes/face-measurements.json").read_bytes())
POOL = json.loads((PKT / "pool.json").read_bytes())["assets"]

CAMERAS = [None,
           {"scaleFrom": 1.0, "scaleTo": 1.16,
            "txFrom": 0, "txTo": 0},
           {"scaleFrom": 1.16, "scaleTo": 1.0,
            "txFrom": 0, "txTo": 0},
           {"scaleFrom": 1.0, "scaleTo": 1.16,
            "txFrom": -1.2, "txTo": 1.2},
           {"scaleFrom": 1.16, "scaleTo": 1.0,
            "txFrom": 1.2, "txTo": -1.2}]
ZONES = ["center", "lower", "left", "right"]


def recorded_faces(shot):
    aid = shot["asset_id"]
    faces = FM.get(aid) or []
    return {POOL[aid]["file"]: {
        "pool_face": bool(faces), "stage_faces": len(faces)}}


def judge(shot):
    doc = {"shots": [shot]}
    cand = TMP / "probe3-shotlist.json"
    cand.write_text(json.dumps(doc))
    manifest_p = TMP / "probe3-manifest.json"
    r = subprocess.run(["node", str(HERE / "build_manifest.mjs"),
                        str(cand), str(manifest_p)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    manifest = json.loads(manifest_p.read_bytes())
    env = {"width": 1920, "height": 1080}
    fc = sp.run_face_layer(doc, manifest, RT / "scenes/assets",
                           {}, [], env, 30)
    zc = sp.run_zoom_layer(doc, manifest, RT / "scenes/assets",
                           [], env, 30,
                           recorded_faces=recorded_faces(shot))
    return fc, zc


for sid in sys.argv[1:]:
    base = FULL[sid]
    st = (base.get("props") or {}).get("statement")
    if st is None:
        print(f"== {sid}: not a statement shot — skipped")
        continue
    print(f"== {sid} (recorded zone={st.get('zone')}, "
          f"focal={base['props'].get('focal')})")
    for zone in ZONES:
        for ci, cam in enumerate(CAMERAS):
            shot = json.loads(json.dumps(base))
            shot["props"]["statement"]["zone"] = zone
            if cam is None:
                shot["props"].pop("camera", None)
            else:
                shot["props"]["camera"] = cam
            out = judge(shot)
            if out is None:
                continue
            fc, zc = out
            nv = len(fc["violations"])
            if nv == 0:
                zv = [v["rule"] for v in zc["violations"]]
                print(f"   FACE-CLEAN zone={zone} cam={ci} "
                      f"zoom={zc['status']} {zv}")
    print()
