#!/usr/bin/env python3
"""E16 pool face measurement — the frozen face gate's own
enumerator (face_overlap.enumerate_backing, YuNet) so the pool
records and the gate can never disagree. Each image is
downscaled to <=2048 px on its long side first; boxes are
image-relative (scale-invariant).
Run: PYTHONPATH=<kitdeps313> python3.13 measure_faces.py
Writes face-measurements.json {asset_id: [records]} and
focals.json {asset_id: {x, y}} — the focal is the principal
(largest) face's eye line: x at the box centre, y at 38% of
the box height from its top."""
import gc
import json
import os
import sys
from pathlib import Path

from PIL import Image

TOOLS = Path("/home/hatch/workspace/studio-work/kit-wt-e16/TOOLCHAIN/FROZEN_FORMAT_V1/tools")
sys.path.insert(0, str(TOOLS))
from face_overlap import enumerate_backing  # noqa: E402

SCENES = Path(__file__).resolve().parent
ASSETS = SCENES / "assets"
TMP = Path.home() / "workspace/studio-work/runtime/tmp/face-measure-e16"
TMP.mkdir(parents=True, exist_ok=True)

names = sorted(fn for fn in os.listdir(ASSETS)
               if fn.startswith(("photo-", "map-", "doc-")))
out = {}
focals = {}
for name in names:
    aid = os.path.splitext(name)[0]
    src = ASSETS / name
    im = Image.open(src)
    w, h = im.size
    scale = min(1.0, 2048 / max(w, h))
    probe = TMP / name
    if scale < 1.0:
        im.resize((round(w * scale), round(h * scale)),
                  Image.LANCZOS).save(probe)
    else:
        im.save(probe)
    del im
    gc.collect()
    res = enumerate_backing(str(probe))
    pw, ph = Image.open(probe).size
    recs = []
    for f in res.get("faces", []):
        # YuNet can overshoot the frame edge by a few px on
        # tight crops (E16: stock-exchange x1 1.0001, the
        # Adams carte y1 1.0619); the recorded box is the
        # measured face intersected with the frame.
        bx = [round(f["x"] / pw, 4), round(f["y"] / ph, 4),
              round((f["x"] + f["w"]) / pw, 4),
              round((f["y"] + f["h"]) / ph, 4)]
        bx = [min(1.0, max(0.0, bx[0])), min(1.0, max(0.0, bx[1])),
              min(1.0, max(0.0, bx[2])), min(1.0, max(0.0, bx[3]))]
        if bx[2] <= bx[0] or bx[3] <= bx[1]:
            continue
        recs.append({
            "box_rel": bx,
            "score": round(f.get("score", 0), 3),
            "review": bool(f.get("review", False))})
    out[aid] = recs
    if recs:
        best = max(recs, key=lambda r: (r["box_rel"][2] - r["box_rel"][0])
                   * (r["box_rel"][3] - r["box_rel"][1]))
        x0, y0, x1, y1 = best["box_rel"]
        focals[aid] = {"x": round((x0 + x1) / 2, 4),
                       "y": round(y0 + 0.38 * (y1 - y0), 4)}
    print(aid, len(recs), "faces")
(SCENES / "face-measurements.json").write_text(json.dumps(out, indent=1))
(SCENES / "focals.json").write_text(json.dumps(focals, indent=1))
print("wrote face-measurements.json + focals.json")
