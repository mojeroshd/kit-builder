#!/usr/bin/env python3
"""E16 asset processing: rename raw downloads to pool asset
ids, apply plate rotations (the Medbery plates scan
sideways), explicit crops (stereo-card singles, note
obverses, the Adams oval, the Brown figure), ink-bbox audit
for document/map assets (one-sided blank >18% -> crop to
ink + 1.2% pad), working copies capped at 2560 px on the
long edge. Originals preserved under assets-original/.
Raw downloads live in src-raw/ under their sourcing names.

Run: python3 -B process_assets.py
Writes assets/ + assets-report.json.
"""
import json
import os
import shutil

import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "src-raw")
OUT = os.path.join(BASE, "assets")
ORIG = os.path.join(BASE, "assets-original")
os.makedirs(OUT, exist_ok=True)
os.makedirs(ORIG, exist_ok=True)
MAXW = 2560

# raw filename base -> pool asset id
RENAME = {
    "gould-a": "photo-gould-a", "gould-b": "photo-gould-b",
    "gould-c": "photo-gould-c", "fisk-a": "photo-fisk-a",
    "fisk-b": "photo-fisk-b", "grant-a": "photo-grant-a",
    "grant-b": "photo-grant-b", "grant-c": "photo-grant-c",
    "grant-d": "photo-grant-d", "boutwell-a": "photo-boutwell-a",
    "boutwell-b": "photo-boutwell-b",
    "butterfield": "photo-butterfield", "porter": "photo-porter",
    "garfield": "photo-garfield", "henry-adams": "photo-henry-adams",
    "brown": "photo-brown",
    "gold-room-hero": "photo-gold-room-hero",
    "gold-exchange": "photo-gold-board",
    "gold-room-b": "photo-gold-room-b",
    "gold-indicator": "photo-gold-indicator",
    "gold-room-c": "photo-gold-room-c",
    "gold-room-e": "photo-gold-room-e",
    "gold-room-f": "photo-gold-room-f",
    "gold-bags": "photo-gold-bags",
    "julia-grant": "photo-julia-grant",
    "check-1869": "doc-check-1869",
    "coin-1869": "photo-coin-1869",
    "treasury-1869b": "photo-treasury-1869b",
    "brokers-reading": "photo-brokers-reading",
    "washington": "photo-washington",
    "treasury-building": "photo-treasury-building",
    "wall-street": "photo-wall-street", "steamer": "photo-steamer",
    "telegraph": "photo-telegraph",
    "courthouse": "photo-courthouse", "tammany": "photo-tammany",
    "wheat": "photo-wheat", "washington-pa": "photo-washington-pa",
    "nast-fall": "photo-nast-fall", "gold-vault": "photo-gold-vault",
    "treasury-vault": "photo-treasury-vault",
    "vault-door": "photo-vault-door", "gold-bars": "photo-gold-bars",
    "gold-hoard": "photo-gold-hoard",
    "gold-coins-b": "photo-gold-coins-b",
    "double-eagle": "photo-double-eagle",
    "double-eagle-1933": "photo-double-eagle-1933",
    "greenback": "photo-greenback",
    "greenback-50": "photo-greenback-50",
    "map-erie": "map-erie", "erie-cert": "doc-erie-cert",
    "doc-public-credit-act": "doc-public-credit-act",
    "doc-tribune-sep8": "doc-tribune-sep8",
    "doc-tribune-sep25": "doc-tribune-sep25",
    "doc-herald-sep25": "doc-herald-sep25",
    "doc-herald-sep25-news": "doc-herald-sep25-news",
    "doc-report-title": "doc-report-title",
}
# sourced but NOT pooled (recorded in the design amendments):
# brokers (byte-duplicate of gold-room-hero's source image),
# gold-room-d (an 1873 panic crowd - wrong panic),
# sub-treasury (a 1796 view - wrong period),
# gold-coins (445x300, buried/dirty hoard - quality).

CLASSES = {}
for pid in RENAME.values():
    if pid.startswith("doc-"):
        CLASSES[pid] = "document"
    elif pid.startswith("map-"):
        CLASSES[pid] = "map"
    elif pid in ("photo-double-eagle", "photo-double-eagle-1933",
                 "photo-double-eagle-1933-rev",
                 "photo-coin-1869", "photo-coin-1869-rev",
                 "photo-gold-coins-b"):
        CLASSES[pid] = "coins"
    else:
        CLASSES[pid] = "photograph"

# Medbery plates scan sideways. Verified on the processed
# sheets: THE LONG ROOM stands upright after a CCW turn;
# THE GOLD ROOM and THE GOLD INDICATOR need the CW turn
# (their crowds otherwise hang from the top).
ROTATE_CCW = {"photo-gold-room-e", "photo-gold-room-f"}
ROTATE_CW = {"photo-gold-room-b", "photo-gold-indicator"}

# explicit crops (frac of the post-rotation frame)
CROP = {
    # stereo cards: one view only, mount excluded
    "photo-washington": (0.56, 0.16, 0.925, 0.83),
    "photo-gold-room-c": (0.545, 0.13, 0.865, 0.70),
    "photo-steamer": (0.53, 0.12, 0.90, 0.88),
    "photo-courthouse": (0.535, 0.13, 0.86, 0.79),
    # banknotes: the obverse only (the file stacks both sides)
    "photo-greenback": (0.005, 0.005, 0.995, 0.51),
    "photo-greenback-50": (0.01, 0.01, 0.99, 0.505),
    # the Erie wall map: the MapShot envelope caps aspect
    # at 3.0 and the two-sheet map measures 3.19 — trim the
    # far-western margin only (Iowa's western edge; the Erie
    # main line, the title block and the New York inset all
    # survive whole).
    "map-erie": (0.066, 0.0, 1.0, 1.0),
    # the Adams carte: the oval portrait, script excluded
    "photo-henry-adams": (0.06, 0.01, 0.94, 0.90),
    # The Brown Family: James Brown's figure — two earlier
    # crops caught his wife; viewed at full size he is the
    # bald man with glasses reading the newspaper at
    # x 0.24-0.50, the grandchild in blue in front of him.
    "photo-brown": (0.16, 0.24, 0.52, 0.92),
    # the telegraph corps plate: the tape strip at the top
    "photo-telegraph": (0.0, 0.05, 1.0, 0.995),
    # Fowler's Gold Room plate: page margins off (the
    # plate's own border kept)
    "photo-gold-room-f": (0.095, 0.075, 0.945, 0.885),
    # Leslie's Sub-Treasury counting scene: the top
    # engraving of the page only, caption excluded
    "photo-gold-bags": (0.05, 0.088, 0.95, 0.462),
    # the 1869 double eagle: the obverse half of the
    # side-by-side photograph (the reverse is derived
    # separately below)
    "photo-coin-1869": (0.012, 0.02, 0.488, 0.98),
    # the 1933 double eagle: the obverse only (Liberty,
    # dated 1933); the reverse is derived separately
    "photo-double-eagle-1933": (0.008, 0.01, 0.49, 0.99),
    # the Butterfield check (Gate 5 cold-review fix,
    # 2026-12-09): the filled face of the Macon check is
    # legible under E16_049's narration of Gould's $10,000
    # check to Butterfield and contradicts it ($182.12,
    # Nassau Bank, June 14 1869). Crop to the check's own
    # engraved vignette only — no bank header, date, payee
    # or amount line survives. The verso is not used: it
    # carries a legible PAID stamp date and the mirrored
    # amount. Fractions of the raw frame (3000x1466 ->
    # box px 28,28,1090,744 -> 1062x716 out).
    "doc-check-1869": (0.0094, 0.0192, 0.3633, 0.5076),
    # rotated plates: page margins off
    "photo-gold-room-b": (0.05, 0.03, 0.95, 0.97),
    "photo-gold-room-e": (0.05, 0.03, 0.95, 0.97),
    "photo-gold-indicator": (0.05, 0.03, 0.95, 0.97),
}

# Second assets derived from a raw file that also feeds
# (or does not feed) the main pass: two engravings on one
# Harper's Weekly page, and the reverses of the two coin
# photographs. pool_id: (raw_id, crop frac, class)
DERIVE = {
    "photo-panic-floor": ("panic-floor",
                          (0.04, 0.548, 0.962, 0.932), "photograph"),
    "photo-stock-board": ("panic-floor",
                            (0.208, 0.082, 0.80, 0.362),
                            "photograph"),
    "photo-coin-1869-rev": ("coin-1869",
                            (0.508, 0.02, 0.988, 0.98), "coins"),
    "photo-double-eagle-1933-rev": ("double-eagle-1933",
                                    (0.505, 0.01, 0.99, 0.99),
                                    "coins"),
}

INK_CLASSES = ("document", "map")


def ink_bbox(im):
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
    report = {}
    for fn in sorted(os.listdir(SRC)):
        raw_id, ext = os.path.splitext(fn)
        if raw_id not in RENAME:
            continue
        aid = RENAME[raw_id]
        raw = Image.open(os.path.join(SRC, fn))
        # the preserved original is the file AS SOURCED (byte
        # copy, its own format) — an RGB PNG render of a JPEG
        # source inflates ~5-10x for no information (the E16
        # book scans are 92 MP; the PNG set cost 1.2 GB
        # against 297 MB as-sourced and hit the disk quota
        # mid-stage).
        shutil.copy2(os.path.join(SRC, fn),
                     os.path.join(ORIG, aid + ext))
        im = raw.convert("RGB")
        w, h = im.size
        entry = {"raw_size": [w, h], "raw_id": raw_id,
                 "content_class": CLASSES[aid]}
        if aid in ROTATE_CCW:
            im = im.rotate(90, expand=True)
            entry["rotated"] = "ccw90"
            w, h = im.size
        elif aid in ROTATE_CW:
            im = im.rotate(-90, expand=True)
            entry["rotated"] = "cw90"
            w, h = im.size
        box = None
        if aid in CROP:
            f = CROP[aid]
            box = (round(f[0] * w), round(f[1] * h),
                   round(f[2] * w), round(f[3] * h))
            entry["crop"] = "explicit"
        elif CLASSES[aid] in INK_CLASSES:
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
    for aid, (raw_id, f, cls) in DERIVE.items():
        fn = next(x for x in sorted(os.listdir(SRC))
                  if os.path.splitext(x)[0] == raw_id)
        raw = Image.open(os.path.join(SRC, fn))
        shutil.copy2(os.path.join(SRC, fn),
                     os.path.join(ORIG, aid
                                  + os.path.splitext(fn)[1].lower()))
        im = raw.convert("RGB")
        w, h = im.size
        entry = {"raw_size": [w, h], "raw_id": raw_id,
                 "content_class": cls, "derived": True}
        box = (round(f[0] * w), round(f[1] * h),
               round(f[2] * w), round(f[3] * h))
        im = im.crop(box)
        entry["crop"] = "derived"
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
    with open(os.path.join(BASE, "assets-report.json"), "w") as f:
        json.dump(report, f, indent=1)
    print("assets:", len(report))


if __name__ == "__main__":
    main()
