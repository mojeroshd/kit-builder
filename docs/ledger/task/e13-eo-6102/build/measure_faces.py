#!/usr/bin/env python3
"""E11 pool face measurement — uses the frozen face gate's own
enumerator (face_overlap.enumerate_backing, YuNet multi-scale) so the
pool records and the gate can never disagree about where faces are.

Memory rule (learned the hard way, OOM on the 71 MP poster scan):
each image is first downscaled to <=2048 px on its long side into
runtime tmp; boxes are converted to image-relative coordinates,
which are scale-invariant. One image at a time, freed after each.
Run: PYTHONPATH=<kitdeps313> python3.13 measure_faces.py
Output: scenes/face-measurements.json {file: {faces: [{box_rel,
score, review}], review_band: n, passes: [...]}}
"""
import gc
import json
import sys
from pathlib import Path

from PIL import Image

TOOLS = Path.home() / ("workspace/studio-work/kit-wt-e13/TOOLCHAIN/"
                       "FROZEN_FORMAT_V1/tools")
sys.path.insert(0, str(TOOLS))
from face_overlap import enumerate_backing  # noqa: E402

SCENES = Path(__file__).resolve().parent.parent
ASSETS = SCENES / "assets"
TMP = Path.home() / "workspace/studio-work/runtime/tmp/face-measure"
TMP.mkdir(parents=True, exist_ok=True)

PHOTOS = [
    "photo-fdr-fireside.jpg",
    "photo-bank-run.jpg",
    "photo-fdr-morgenthau.jpg",
    "photo-assay-storage.jpg",
    "photo-assay-truck.jpg",
    "photo-gold-escort.jpg",
    "photo-gold-train.jpg",
    "photo-gold-unload.jpg",
    "photo-fort-knox.jpg",
    "photo-supreme-court.jpg",
    "photo-gold-cert-20.jpg",
    "photo-gold-cert-10000.jpg",
    "photo-double-eagle-1933.jpg",
    "photo-indian-eagle.jpg",
    "map-fed-sun.jpg",
]

out = {}
for name in PHOTOS:
    p = ASSETS / name
    im = Image.open(p)
    w, h = im.size
    scale = min(1.0, 2048 / max(w, h))
    if scale < 1.0:
        im = im.convert("RGB").resize(
            (round(w * scale), round(h * scale)), Image.LANCZOS)
        tmp = TMP / name
        im.save(tmp, quality=92)
        path = str(tmp)
        dw, dh = im.size
    else:
        path = str(p)
        dw, dh = w, h
    res = enumerate_backing(path)
    faces = []
    for f in res.get("faces", []):
        faces.append({
            "box_rel": [round(f["x"] / dw, 4), round(f["y"] / dh, 4),
                        round((f["x"] + f["w"]) / dw, 4),
                        round((f["y"] + f["h"]) / dh, 4)],
            "score": round(f.get("score", 0), 3),
            "review": bool(f.get("review", False)),
        })
    out[name] = {"faces": faces,
                 "review_band": len(res.get("review_band", [])),
                 "passes": res.get("passes")}
    print(name, "faces:", len(faces),
          [(f["box_rel"], f["score"]) for f in faces],
          "review_band:", out[name]["review_band"], flush=True)
    del im, res
    gc.collect()
(SCENES / "face-measurements.json").write_text(json.dumps(out, indent=1))
print("wrote face-measurements.json")
