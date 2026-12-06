#!/usr/bin/env python3
"""Wide per-shot search: focal x/y grid x cameras x zones,
face layer as oracle, zoom layer judged on face-PASS
candidates. Usage: face_search3.py SHOT_ID ZONE [ZONE...]"""
import copy
import json
import subprocess
import sys
from pathlib import Path

HERE = Path.home() / "workspace/studio-work/kit-wt-e15" / \
    "TOOLCHAIN/FROZEN_FORMAT_V1/tools"
sys.path.insert(0, str(HERE))
import still_preflight as sp  # noqa: E402
import face_overlap as _fo  # noqa: E402
import functools as _ft

# The detector enumeration is deterministic per
# (path, magnification); cache it across oracle calls so
# the sweep pays the geometry, not the detector, per
# candidate. The gate's own code path is unchanged.
_fo.enumerate_backing = _ft.lru_cache(maxsize=None)(
    _fo.enumerate_backing)

PKT = Path.home() / "workspace/studio-work/kit-wt-e15" / \
    "docs/ledger/task/e15-bank-holiday"
RT = Path.home() / "workspace/studio-work/runtime/e15"
TMP = Path.home() / "workspace/studio-work/runtime/tmp"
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
    "PLAIN_IN": {"scaleFrom": 1.04, "scaleTo": 1.20,
                 "txFrom": 0.0, "txTo": 0.0},
    "PLAIN_OUT": {"scaleFrom": 1.20, "scaleTo": 1.04,
                  "txFrom": 0.0, "txTo": 0.0},
}

sid = sys.argv[1]
zones = sys.argv[2:]
base = FULL[sid]
fx0, fy0 = base["props"]["focal"]["x"], base["props"]["focal"]["y"]
aid = base["asset_id"]
faces = FM.get(aid) or []
rf = {POOL[aid]["file"]: {"pool_face": bool(faces),
                          "stage_faces": len(faces)}}
fxs = sorted({round(min(0.98, max(0.02, fx0 + d)), 3)
              for d in (-0.16, -0.08, 0.0, 0.08, 0.16)})
fys = [round(0.02 + 0.04 * i, 3) for i in range(13)]
found = []
for zone in zones:
    shot = json.loads(json.dumps(base))
    st = (shot.get("props") or {}).get("statement")
    if st is not None:
        st["zone"] = zone
    doc = {"shots": [shot]}
    cand = TMP / "probe6-shotlist.json"
    cand.write_text(json.dumps(doc))
    manifest_p = TMP / "probe6-manifest.json"
    r = subprocess.run(["node", str(HERE / "build_manifest.mjs"),
                        str(cand), str(manifest_p)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"zone={zone}: MANIFEST-FAIL")
        continue
    manifest = json.loads(manifest_p.read_bytes())
    for fx in fxs:
        for fy in fys:
            for cam_name, cam in CAMS.items():
                s2 = copy.deepcopy(shot)
                s2["props"]["focal"] = {"x": fx, "y": fy}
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
                                       RT / "scenes/assets", {},
                                       [], ENV, 30)
                if fc["status"] == "PASS":
                    found.append((zone, fx, fy, cam_name, s2, m2))
print(f"{sid}: {len(found)} face-PASS candidate(s)")
best = []
for zone, fx, fy, cam_name, s2, m2 in found:
    zc = sp.run_zoom_layer({"shots": [s2]}, m2,
                           RT / "scenes/assets", [], ENV, 30,
                           recorded_faces=rf)
    move = abs(fx - fx0) + abs(fy - fy0)
    best.append((zc["status"] != "PASS", len(zc["violations"]),
                 round(move, 3), zone, fx, fy, cam_name,
                 [v["rule"] for v in zc["violations"]]))
best.sort()
for row in best[:10]:
    print("   ", row)
