#!/usr/bin/env python3
"""E14 asset processing (E13 pattern): ink-bbox audit for document assets
(one-sided blank >18% -> crop to ink + 1.2% pad), explicit crop_frac table
for framed/cropped material, region-crop derived assets, working copies
capped at 2560 px wide. Originals preserved under assets-original/."""
import json, os
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "src-raw")
OUT = os.path.join(BASE, "assets")
ORIG = os.path.join(BASE, "assets-original")
os.makedirs(OUT, exist_ok=True)
os.makedirs(ORIG, exist_ok=True)
MAXW = 2560

# explicit crops (frac of the raw file): framed prints, caption strips,
# damaged edges, the Cash Room's film border + caption strip.
CROP = {
    "photo-cash-room":    (0.049, 0.040, 0.964, 0.906),
    "photo-country-bank": (0.030, 0.140, 0.930, 0.965),
    "doc-ar1895-text3":   (0.020, 0.010, 0.990, 0.955),
    "photo-bank-run":     (0.010, 0.005, 0.990, 0.958),
    "photo-frozen":       (0.000, 0.000, 1.000, 0.940),
    "photo-gold-vault":   (0.060, 0.035, 0.940, 0.965),
    "photo-gold-vault-bags": (0.066, 0.050, 0.965, 0.925),
    "doc-occ-1893-p3":    (0.020, 0.005, 0.990, 0.955),
    "photo-main-street":  (0.015, 0.015, 0.985, 0.955),
    # E14_61 owner-fix cure (2026-12-04): wider re-crop of the LOC
    # original, face left-of-centre — the sealed centre crop was
    # proven incurable in authoring space (owner-fix-round.md);
    # this crop (822x590 of the 1022x1536 raw) passes the frozen
    # face gate over the whole focal band with the zoom on the
    # eye line. Fractions reproduce px (200, 166, 1022, 756).
    # Natural-framing round (same day): two wider pools were
    # tried for the zoom-framing gate's (b3) and both proven
    # impossible under the frozen face gate — the uncropped
    # portrait (pincer: derived face 822-897 px wide, right eye
    # ending at x 813-819 against the plate wall at 824.6 with a
    # 63-71 px eye disk) and the full-height crop (the torso's
    # cravat pattern enumerates as protected phantom sub-faces
    # whose eyes/bands no legal camera clears; (b3) needs crop
    # height >= 918 px, excluding the phantom field needs
    # <= ~800 px). Full proof in
    # build/scenes/natural-framing-round.md. This crop stands.
    "photo-morgan":       (0.1957, 0.1081, 1.0000, 0.4922),
}
# region-crop derived assets: asset_id -> (parent asset_id, frac of the
# PARENT'S RAW file)
DERIVED = {
    "photo-gold-vault-crop": ("photo-gold-vault", (0.130, 0.500, 0.887, 0.951)),
    "photo-main-street-bank": ("photo-main-street", (0.280, 0.200, 0.700, 0.580)),
}
DOC_PREFIXES = ("doc-", "map-")


def ink_crop(im):
    g = np.asarray(im.convert("L"), dtype=np.int16)
    ink = g < 200
    rows = np.where(ink.any(axis=1))[0]
    cols = np.where(ink.any(axis=0))[0]
    if len(rows) == 0 or len(cols) == 0:
        return None, None
    h, w = g.shape
    box = (cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)
    margins = {"left": cols[0] / w, "right": 1 - (cols[-1] + 1) / w,
               "top": rows[0] / h, "bottom": 1 - (rows[-1] + 1) / h}
    return box, margins


def save(im, path):
    if im.width > MAXW:
        im = im.resize((MAXW, round(im.height * MAXW / im.width)),
                       Image.LANCZOS)
    im.convert("RGB").save(path, quality=92)


def main():
    ids = sorted(fn.rsplit(".", 1)[0] for fn in os.listdir(SRC)
                 if fn.lower().endswith((".jpg", ".png")))
    report = {}
    for aid in ids:
        src = next(os.path.join(SRC, fn) for fn in os.listdir(SRC)
                   if fn.rsplit(".", 1)[0] == aid)
        im = Image.open(src)
        orig = os.path.join(ORIG, aid + os.path.splitext(src)[1])
        if not os.path.exists(orig):
            im.convert("RGB").save(orig, quality=95)
        work = im
        note = ""
        if aid in CROP:
            fx0, fy0, fx1, fy1 = CROP[aid]
            work = im.crop((int(fx0 * im.width), int(fy0 * im.height),
                            int(fx1 * im.width), int(fy1 * im.height)))
            note = f"crop_frac {CROP[aid]}"
        elif aid.startswith(DOC_PREFIXES):
            box, margins = ink_crop(im)
            worst = max(margins.values()) if margins else 0
            if box and worst > 0.18:
                padx = int(0.012 * im.width)
                pady = int(0.012 * im.height)
                work = im.crop((max(0, box[0] - padx), max(0, box[1] - pady),
                                min(im.width, box[2] + padx),
                                min(im.height, box[3] + pady)))
                note = (f"ink-crop: worst one-sided blank {worst:.1%} "
                        f"margins L{margins['left']:.2f} R{margins['right']:.2f} "
                        f"T{margins['top']:.2f} B{margins['bottom']:.2f}")
            else:
                note = (f"ink-audit pass: worst one-sided blank {worst:.1%}"
                        if margins else "ink-audit: no ink found")
        save(work, os.path.join(OUT, aid + ".jpg"))
        report[aid] = {"size": list(work.size), "note": note}
        print(aid, work.size, note)
    for aid, (parent, frac) in DERIVED.items():
        src = next(os.path.join(SRC, fn) for fn in os.listdir(SRC)
                   if fn.rsplit(".", 1)[0] == parent)
        im = Image.open(src)
        fx0, fy0, fx1, fy1 = frac
        work = im.crop((int(fx0 * im.width), int(fy0 * im.height),
                        int(fx1 * im.width), int(fy1 * im.height)))
        save(work, os.path.join(OUT, aid + ".jpg"))
        report[aid] = {"size": list(work.size),
                       "note": f"region crop of {parent} at {frac}"}
        print(aid, work.size, report[aid]["note"])
    json.dump(report, open(os.path.join(BASE, "assets-report.json"), "w"),
              indent=1)
    print("assets:", len(report))


if __name__ == "__main__":
    main()
