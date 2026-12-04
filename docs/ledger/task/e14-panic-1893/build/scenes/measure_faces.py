#!/usr/bin/env python3
"""E14 pool face measurement — the frozen face gate's own enumerator
(face_overlap.enumerate_backing, YuNet multi-scale) so the pool records
and the gate can never disagree. Each image is downscaled to <=2048 px
on its long side first; boxes are image-relative (scale-invariant).
Run: PYTHONPATH=<kitdeps313> python3.13 measure_faces.py"""
import gc
import json
import os
import sys
from pathlib import Path

from PIL import Image

TOOLS = Path.home() / ("workspace/studio-work/kit-wt-e14/TOOLCHAIN/"
                       "FROZEN_FORMAT_V1/tools")
sys.path.insert(0, str(TOOLS))
from face_overlap import enumerate_backing  # noqa: E402

SCENES = Path(__file__).resolve().parent
ASSETS = SCENES / "assets"
TMP = Path.home() / "workspace/studio-work/runtime/tmp/face-measure-e14"
TMP.mkdir(parents=True, exist_ok=True)

names = sorted(fn for fn in os.listdir(ASSETS)
               if fn.startswith(("photo-", "map-")))
out = {}
for name in names:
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
        recs.append({
            "box_rel": [round(f["x"] / pw, 4), round(f["y"] / ph, 4),
                        round((f["x"] + f["w"]) / pw, 4),
                        round((f["y"] + f["h"]) / ph, 4)],
            "score": round(f.get("score", 0), 3),
            "review": bool(f.get("review", False))})
    out[name] = {"faces": recs, "n": len(recs),
                 "review_band": len(res.get("review_band", []))}
    print(name, len(recs))
    os.remove(probe)
json.dump(out, open(SCENES / "face-measurements.json", "w"), indent=1)
print("measured:", len(out))
