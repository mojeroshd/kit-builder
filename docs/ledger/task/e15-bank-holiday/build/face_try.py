#!/usr/bin/env python3
"""Explicit candidate judge: args are
SID:ZONE:CAMIDX:FX:FY (CAMIDX -1 = recorded/default camera;
FX/FY -1 = recorded focal). Prints face + zoom outcomes."""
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

for arg in sys.argv[1:]:
    sid, zone, ci, fx, fy = arg.split(":")
    shot = json.loads(json.dumps(FULL[sid]))
    st = (shot.get("props") or {}).get("statement")
    if st is not None and zone != "-":
        st["zone"] = zone
    ci = int(ci)
    if ci >= 0:
        if CAMERAS[ci] is None:
            shot["props"].pop("camera", None)
        else:
            shot["props"]["camera"] = CAMERAS[ci]
    fx, fy = float(fx), float(fy)
    if fx >= 0 and fy >= 0:
        shot["props"]["focal"] = {"x": fx, "y": fy}
    doc = {"shots": [shot]}
    cand = TMP / "probe4-shotlist.json"
    cand.write_text(json.dumps(doc))
    manifest_p = TMP / "probe4-manifest.json"
    r = subprocess.run(["node", str(HERE / "build_manifest.mjs"),
                        str(cand), str(manifest_p)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"{arg}: MANIFEST-FAIL "
              f"{(r.stdout or r.stderr).strip()[:80]}")
        continue
    manifest = json.loads(manifest_p.read_bytes())
    env = {"width": 1920, "height": 1080}
    fc = sp.run_face_layer(doc, manifest, RT / "scenes/assets",
                           {}, [], env, 30)
    aid = shot["asset_id"]
    faces = FM.get(aid) or []
    rf = {POOL[aid]["file"]: {"pool_face": bool(faces),
                              "stage_faces": len(faces)}}
    zc = sp.run_zoom_layer(doc, manifest, RT / "scenes/assets",
                           [], env, 30, recorded_faces=rf)
    fv = [(v["rule"], v["frame"]) for v in fc["violations"]]
    zv = [(v["rule"], round(v.get("dy") or 0, 2),
           round(v.get("end_h_frac") or 0, 2))
          for v in zc["violations"]]
    print(f"{arg}: face {len(fv)} {fv[:3]} | zoom "
          f"{zc['status']} {zv[:3]}")
