#!/usr/bin/env python3
"""E15 face-fix search (adapted from E14's search_face_fix.py):
for one shot, per candidate zone build the one-shot manifest
once, then sweep focal-y x camera with still_preflight's
run_face_layer as the oracle; among face-PASS candidates,
judge the zoom layer and rank by (zoom clean, |focal move|).
Usage: face_search2.py SHOT_ID ZONE [ZONE ...]"""
import copy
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
FPS = 30
ENV = {"width": 1920, "height": 1080}
FULL = {s["shot_id"]: s for s in
        json.loads((PKT / "shotlist.json").read_bytes())["shots"]}
FM = json.loads((RT / "scenes/face-measurements.json").read_bytes())
POOL = json.loads((PKT / "pool.json").read_bytes())["assets"]

CAMS = {
    "DEFAULT": None,
    "DRIFT_L": {"scaleFrom": 1.04, "scaleTo": 1.20,
                "txFrom": -10.0, "txTo": -8.0},
    "DRIFT_R": {"scaleFrom": 1.04, "scaleTo": 1.20,
                "txFrom": 10.0, "txTo": 8.0},
    "DRIFT_L_FLAT": {"scaleFrom": 1.04, "scaleTo": 1.20,
                     "txFrom": -10.0, "txTo": -10.0},
    "DRIFT_R_FLAT": {"scaleFrom": 1.04, "scaleTo": 1.20,
                     "txFrom": 10.0, "txTo": 10.0},
    "SOFT_L": {"scaleFrom": 1.00, "scaleTo": 1.16,
               "txFrom": -10.0, "txTo": -8.0},
    "SOFT_R": {"scaleFrom": 1.00, "scaleTo": 1.16,
               "txFrom": 10.0, "txTo": 8.0},
    "ZOOMOUT_L": {"scaleFrom": 1.20, "scaleTo": 1.04,
                  "txFrom": -8.0, "txTo": -10.0},
    "ZOOMOUT_R": {"scaleFrom": 1.20, "scaleTo": 1.04,
                  "txFrom": 8.0, "txTo": 10.0},
}

sid = sys.argv[1]
zones = sys.argv[2:]
base = FULL[sid]
fx0 = base["props"]["focal"]["x"]
fy0 = base["props"]["focal"]["y"]
aid = base["asset_id"]
faces = FM.get(aid) or []
rf = {POOL[aid]["file"]: {"pool_face": bool(faces),
                          "stage_faces": len(faces)}}

found = []
for zone in zones:
    shot = json.loads(json.dumps(base))
    st = (shot.get("props") or {}).get("statement")
    if st is not None:
        st["zone"] = zone
    doc = {"shots": [shot]}
    cand = TMP / "probe5-shotlist.json"
    cand.write_text(json.dumps(doc))
    manifest_p = TMP / "probe5-manifest.json"
    r = subprocess.run(["node", str(HERE / "build_manifest.mjs"),
                        str(cand), str(manifest_p)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"zone={zone}: MANIFEST-FAIL")
        continue
    manifest = json.loads(manifest_p.read_bytes())
    fy = max(0.02, fy0 - 0.22)
    while fy <= min(0.98, fy0 + 0.22):
        for cam_name, cam in CAMS.items():
            s2 = copy.deepcopy(shot)
            s2["props"]["focal"] = {"x": fx0, "y": round(fy, 4)}
            if cam is None:
                s2["props"].pop("camera", None)
            else:
                s2["props"]["camera"] = cam
            m2 = copy.deepcopy(manifest)
            for el in m2["shots"][0]["elements"]:
                if el["kind"] in ("photo", "map"):
                    el["focal"] = dict(s2["props"]["focal"])
                    if cam is None:
                        el.pop("camera", None)
                    else:
                        el["camera"] = cam
            fc = sp.run_face_layer({"shots": [s2]}, m2,
                                   RT / "scenes/assets", {}, [],
                                   ENV, FPS)
            if fc["status"] == "PASS":
                found.append((zone, round(fy, 3), cam_name, s2, m2))
        fy += 0.02

print(f"{sid}: {len(found)} face-PASS candidate(s)")
best = []
for zone, fy, cam_name, s2, m2 in found:
    zc = sp.run_zoom_layer({"shots": [s2]}, m2,
                           RT / "scenes/assets", [], ENV, FPS,
                           recorded_faces=rf)
    move = abs(fy - fy0)
    best.append((zc["status"] != "PASS",
                 len(zc["violations"]), round(move, 3),
                 zone, fy, cam_name,
                 [v["rule"] for v in zc["violations"]]))
best.sort()
for row in best[:8]:
    print("   ", row)
