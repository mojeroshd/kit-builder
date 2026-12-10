#!/usr/bin/env python3
"""E17 asset processing: src-raw/<asset_id>.<ext> -> assets/<asset_id>.jpg.
Working copies capped at 2560 px on the long edge. Document/map
assets get the ink-bbox audit: a one-sided blank margin beyond
~18% fails until the asset is cropped to ink + 1.2% pad (the crop
is applied here and recorded). Originals preserved under
assets-original/."""
import json, os, shutil
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "src-raw")
OUT = os.path.join(BASE, "assets")
ORIG = os.path.join(BASE, "assets-original")
os.makedirs(OUT, exist_ok=True)
os.makedirs(ORIG, exist_ok=True)
MAXW = 2560


def ink_margins(im):
    w = 400
    h = max(1, int(400 * im.height / im.width))
    g = np.asarray(im.convert("L").resize((w, h)))
    ink = g < 245
    rows = np.where(ink.any(axis=1))[0]
    cols = np.where(ink.any(axis=0))[0]
    if len(rows) == 0 or len(cols) == 0:
        return None
    hh, ww = ink.shape
    return (cols[0] / ww, rows[0] / hh, 1 - cols[-1] / ww, 1 - rows[-1] / hh)


report = {}
for fn in sorted(os.listdir(SRC)):
    aid, ext = os.path.splitext(fn)
    raw = os.path.join(SRC, fn)
    orig = os.path.join(ORIG, aid + ext)
    if not os.path.exists(orig):
        shutil.copy2(raw, orig)
    im = Image.open(raw).convert("RGB")
    rec = {"src": fn, "size_in": list(im.size)}
    if aid.startswith(("doc-", "map-")):
        m = ink_margins(im)
        rec["ink_margins_in"] = [round(x, 3) for x in m] if m else None
        if m and max(m) > 0.18:
            W, H = im.size
            l, t, r, b = m
            pad = 0.012
            box = (max(0, (l - pad) * W), max(0, (t - pad) * H),
                   min(W, (1 - r + pad) * W), min(H, (1 - b + pad) * H))
            im = im.crop(tuple(int(v) for v in box))
            rec["cropped_to_ink"] = [round(box[0] / W, 4), round(box[1] / H, 4),
                                     round(box[2] / W, 4), round(box[3] / H, 4)]
            m2 = ink_margins(im)
            rec["ink_margins_out"] = [round(x, 3) for x in m2] if m2 else None
    if max(im.size) > MAXW:
        s = MAXW / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(os.path.join(OUT, aid + ".jpg"), quality=92)
    rec["size_out"] = list(im.size)
    report[aid] = rec
    print(aid, rec["size_in"], "->", rec["size_out"],
          rec.get("ink_margins_out", rec.get("ink_margins_in", "")))
json.dump(report, open(os.path.join(BASE, "assets-report.json"), "w"), indent=1)
print("processed:", len(report))
