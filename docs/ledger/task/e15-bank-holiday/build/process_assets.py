#!/usr/bin/env python3
"""E15 asset processing: ink-bbox audit for document assets
(one-sided blank >18% -> crop to ink + 1.2% pad), explicit
crop table for framed material, working copies capped at
2560 px on the long edge. Originals preserved under
assets-original/. Raw downloads live in src-raw/.

Run: python3 -B process_assets.py
Writes assets/ + assets-report.json (per-asset ink margins
and the crop applied)."""
import json
import os

import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "src-raw")
OUT = os.path.join(BASE, "assets")
ORIG = os.path.join(BASE, "assets-original")
os.makedirs(OUT, exist_ok=True)
os.makedirs(ORIG, exist_ok=True)
MAXW = 2560

# explicit crops (frac of the raw file): filled in at authoring
# time for framed prints / caption strips / damaged edges.
CROP = {
    # 48 Stat. 1689 carries BOTH proclamations: No. 2038 (the
    # session call) in its upper half, No. 2039 (the bank
    # holiday) below it. Each asset is its own proclamation's
    # region of the page — the two shots never show the same
    # printed line.
    "doc-proc-2038": (0.03, 0.155, 0.97, 0.572),
    "doc-proc-2039": (0.03, 0.578, 0.97, 0.985),
}

INK_CLASSES = ("document", "map")


def ink_bbox(im):
    """Bounding box of non-background pixels. Background is the
    corner colour; ink = pixels far from it."""
    g = np.asarray(im.convert("L"), dtype=np.int16)
    bg = int(np.median(np.concatenate(
        [g[:8, :8].ravel(), g[:8, -8:].ravel(),
         g[-8:, :8].ravel(), g[-8:, -8:].ravel()])))
    mask = np.abs(g - bg) > 24
    rows = np.where(mask.any(axis=1))[0]
    cols = np.where(mask.any(axis=0))[0]
    if len(rows) == 0 or len(cols) == 0:
        return None
    return (int(cols[0]), int(rows[0]),
            int(cols[-1]) + 1, int(rows[-1]) + 1)


def main():
    classes = {}
    meta_path = os.path.join(BASE, "asset-meta.json")
    if os.path.exists(meta_path):
        for e in json.load(open(meta_path)):
            classes[e["asset_id"]] = e.get("content_class")
    report = {}
    for fn in sorted(os.listdir(SRC)):
        aid, ext = os.path.splitext(fn)
        raw = Image.open(os.path.join(SRC, fn))
        raw.convert("RGB").save(
            os.path.join(ORIG, aid + ".png"))
        im = raw.convert("RGB")
        w, h = im.size
        entry = {"raw_size": [w, h],
                 "content_class": classes.get(aid)}
        box = None
        if aid in CROP:
            f = CROP[aid]
            box = (round(f[0] * w), round(f[1] * h),
                   round(f[2] * w), round(f[3] * h))
            entry["crop"] = "explicit"
        elif classes.get(aid) in INK_CLASSES:
            bb = ink_bbox(im)
            if bb is not None:
                mx0, my0 = bb[0] / w, bb[1] / h
                mx1, my1 = 1 - bb[2] / w, 1 - bb[3] / h
                entry["ink_margins"] = [round(mx0, 4),
                                        round(my0, 4),
                                        round(mx1, 4),
                                        round(my1, 4)]
                worst = max(mx0, my0, mx1, my1)
                entry["ink_worst_one_sided"] = round(worst, 4)
                if worst > 0.18:
                    padx = round(0.012 * w)
                    pady = round(0.012 * h)
                    box = (max(0, bb[0] - padx),
                           max(0, bb[1] - pady),
                           min(w, bb[2] + padx),
                           min(h, bb[3] + pady))
                    entry["crop"] = "ink"
        if box is not None:
            im = im.crop(box)
            entry["cropped_size"] = list(im.size)
        if max(im.size) > MAXW:
            r = MAXW / max(im.size)
            im = im.resize((round(im.size[0] * r),
                            round(im.size[1] * r)),
                           Image.LANCZOS)
        im.save(os.path.join(OUT, aid + ".jpg"), quality=92)
        entry["out_size"] = list(im.size)
        report[aid] = entry
        print(aid, entry)
    with open(os.path.join(BASE, "assets-report.json"),
              "w") as f:
        json.dump(report, f, indent=1)


if __name__ == "__main__":
    main()
