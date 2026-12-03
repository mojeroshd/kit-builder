#!/usr/bin/env python3
"""E13 asset processing: ink-bbox audit + region crops + capped working copies.

Reads assets-original/, writes assets/<asset_id>.jpg and a JSON log.
Rules (AGENTS.md owner catches): a document's one-sided blank margin
beyond ~18% of the page dimension fails until cropped to the printed
page; region crops are distinct pool assets (E11 precedent); working
copies capped at 2560 px wide.
"""
import json
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.dirname(HERE)
ORIG = os.path.join(SCENES, "assets-original")
OUT = os.path.join(SCENES, "assets")
os.makedirs(OUT, exist_ok=True)
LOG = {}


def ink_bbox(path, thresh=200):
    im = Image.open(path).convert("L")
    a = np.asarray(im)
    mask = a < thresh
    rows = np.where(mask.any(axis=1))[0]
    cols = np.where(mask.any(axis=0))[0]
    return im.size, (int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1)


def margins(size, box):
    w, h = size
    x0, y0, x1, y1 = box
    return {
        "left": round(x0 / w, 4), "right": round(1 - x1 / w, 4),
        "top": round(y0 / h, 4), "bottom": round(1 - y1 / h, 4),
    }


def save_asset(asset_id, im, quality=90):
    if im.width > 2560:
        im = im.resize((2560, round(im.height * 2560 / im.width)), Image.LANCZOS)
    im = im.convert("RGB")
    dst = os.path.join(OUT, asset_id + ".jpg")
    im.save(dst, quality=quality)
    return dst, im.size


def full_page(asset_id, fname):
    """Ink-audit a full-page document; crop to ink + pad if any one-sided
    blank margin exceeds 18%."""
    path = os.path.join(ORIG, fname)
    size, box = ink_bbox(path)
    m = margins(size, box)
    im = Image.open(path)
    cropped = False
    if max(m.values()) > 0.18:
        pad_x = round(size[0] * 0.012)
        pad_y = round(size[1] * 0.012)
        crop = (max(0, box[0] - pad_x), max(0, box[1] - pad_y),
                min(size[0], box[2] + pad_x), min(size[1], box[3] + pad_y))
        im = im.crop(crop)
        cropped = True
    dst, sz = save_asset(asset_id, im)
    LOG[asset_id] = {"src": fname, "orig_size": size, "ink_box": box,
                     "margins": m, "ink_cropped": cropped, "asset_size": sz}
    print(asset_id, "margins", m, "cropped" if cropped else "kept", "->", sz)


def region(asset_id, fname, fx0, fy0, fx1, fy1):
    path = os.path.join(ORIG, fname)
    im = Image.open(path)
    w, h = im.size
    im = im.crop((round(w * fx0), round(h * fy0), round(w * fx1), round(h * fy1)))
    dst, sz = save_asset(asset_id, im)
    LOG[asset_id] = {"src": fname, "orig_size": (w, h),
                     "crop_frac": [fx0, fy0, fx1, fy1], "asset_size": sz}
    print(asset_id, "region ->", sz)


def coin_halves(asset_obv, asset_rev, fname):
    """Split a two-coin NNC scan into obverse / reverse disc crops."""
    path = os.path.join(ORIG, fname)
    im = Image.open(path).convert("RGB")
    g = np.asarray(im.convert("L"))
    mask = g > 55
    cols = np.where(mask.any(axis=0))[0]
    mid = (cols[0] + cols[-1]) // 2
    # find the dark gap column nearest the middle
    colsum = mask.sum(axis=0)
    gap = int(np.argmin(colsum[mid - 200:mid + 200])) + mid - 200
    rows = np.where(mask.any(axis=1))[0]
    y0, y1 = int(rows[0]), int(rows[-1]) + 1
    for asset_id, (cx0, cx1) in ((asset_obv, (int(cols[0]), gap)),
                                 (asset_rev, (gap, int(cols[-1]) + 1))):
        pad = 24
        crop = im.crop((max(0, cx0 - pad), max(0, y0 - pad),
                        min(im.width, cx1 + pad), min(im.height, y1 + pad)))
        dst, sz = save_asset(asset_id, crop)
        LOG[asset_id] = {"src": fname, "orig_size": [im.width, im.height],
                         "crop_px": [int(cx0), int(y0), int(cx1), int(y1)],
                         "asset_size": list(sz)}
        print(asset_id, "coin ->", sz)


def cert_halves(asset_obv, asset_rev, fname):
    path = os.path.join(ORIG, fname)
    im = Image.open(path).convert("RGB")
    g = np.asarray(im.convert("L"))
    rowmean = g.mean(axis=1)
    mid = len(rowmean) // 2
    band = np.where(rowmean[mid - 300:mid + 300] > 248)[0]
    split = int(band[len(band) // 2]) + mid - 300 if len(band) else mid
    for asset_id, (ry0, ry1) in ((asset_obv, (0, split)), (asset_rev, (split, im.height))):
        sub = g[ry0:ry1]
        mask = sub < 245
        rows = np.where(mask.any(axis=1))[0]
        cols = np.where(mask.any(axis=0))[0]
        pad = 18
        crop = im.crop((max(0, int(cols[0]) - pad), max(0, ry0 + int(rows[0]) - pad),
                        min(im.width, int(cols[-1]) + 1 + pad),
                        min(im.height, ry0 + int(rows[-1]) + 1 + pad)))
        dst, sz = save_asset(asset_id, crop)
        LOG[asset_id] = {"src": fname, "orig_size": im.size,
                         "half": [ry0, ry1], "asset_size": sz}
        print(asset_id, "cert ->", sz)


def photo(asset_id, fname, crop_frac=None):
    path = os.path.join(ORIG, fname)
    im = Image.open(path).convert("RGB")
    if crop_frac:
        w, h = im.size
        im = im.crop((round(w * crop_frac[0]), round(h * crop_frac[1]),
                      round(w * crop_frac[2]), round(h * crop_frac[3])))
    dst, sz = save_asset(asset_id, im, quality=88)
    LOG[asset_id] = {"src": fname, "crop_frac": crop_frac, "asset_size": sz}
    print(asset_id, "photo ->", sz)


# ---- full-page documents (ink audit + crop) ----
full_page("doc-eo6102-p1", "doc-eo6102-p1.jpg")
full_page("doc-eo6102-p2", "doc-eo6102-p2.jpg")
full_page("doc-eo6102-p3", "doc-eo6102-p3.jpg")
full_page("doc-eba-p1", "doc-eba-p1.jpg")
full_page("doc-eba-p2", "doc-eba-p2.jpg")
full_page("doc-res-preamble", "doc-res-preamble.png")
full_page("doc-res-clause", "doc-res-clause.png")
full_page("doc-gra-vesting", "doc-gra-vesting.png")
full_page("doc-norman", "doc-norman.png")
full_page("doc-campbell-letter", "doc-campbell-letter.png")
full_page("doc-campbell-holding", "doc-campbell-holding.png")
full_page("doc-baraban", "doc-baraban.png")
full_page("doc-ruffino", "doc-ruffino.png")
full_page("doc-bulletin-review", "doc-bulletin-review.png")
full_page("doc-frbny-gold-moves", "doc-frbny-gold-moves.png")
full_page("doc-frbny-goldstock", "doc-frbny-goldstock.png")
full_page("doc-frbny-statement", "doc-frbny-statement.png")

# ---- round 2 full-page documents ----
full_page("doc-bulletin-760", "doc-bulletin-760.png")
full_page("doc-campbell-summary", "doc-campbell-summary.png")
full_page("doc-perry-syllabus2", "doc-perry-syllabus2.png")
full_page("doc-farber-opinion", "doc-farber-opinion.png")
full_page("doc-perry-p332", "doc-perry-p332.png")
full_page("doc-uebersee-license", "doc-uebersee-license.png")
full_page("doc-frbny-reserves", "doc-frbny-reserves.png")
full_page("doc-frbny-imports", "doc-frbny-imports.png")
full_page("doc-frbny-liabilities", "doc-frbny-liabilities.png")
full_page("doc-norman-p241", "doc-norman-p241.png")
full_page("doc-nortz", "doc-nortz.png")
full_page("doc-gra-fund", "doc-gra-fund.jpg")
full_page("doc-thomas", "doc-thomas.jpg")

# ---- region crops ----
region("doc-baraban-caption", "doc-baraban-caption.png", 0.054, 0.495, 0.483, 0.613)
region("doc-campbell-caption", "doc-campbell-caption-src.png", 0.110, 0.508, 0.513, 0.663)
region("doc-campbell-facts", "doc-campbell-facts.png", 0.525, 0.235, 0.955, 0.895)
region("doc-farber", "doc-farber.png", 0.070, 0.720, 0.515, 0.890)
region("doc-uebersee", "doc-uebersee.png", 0.505, 0.415, 0.975, 0.905)
region("doc-perry", "doc-perry.png", 0.050, 0.405, 0.950, 0.995)

# ---- coins & certificate ----
coin_halves("photo-double-eagle-1933", "photo-double-eagle-1933-rev",
            "photo-double-eagle-1933.jpg")
coin_halves("photo-double-eagle-1908", "photo-double-eagle-1908-rev",
            "photo-double-eagle-1908.jpg")
cert_halves("photo-gold-cert-20", "photo-gold-cert-20-rev",
            "photo-gold-cert-20.jpg")
coin_halves("photo-double-eagle-1907", "photo-double-eagle-1907-rev",
            "photo-double-eagle-1907.jpg")
coin_halves("photo-indian-eagle", "photo-indian-eagle-rev",
            "photo-indian-eagle-1907.jpg")
cert_halves("photo-gold-cert-10000", "photo-gold-cert-10000-rev",
            "photo-gold-cert-10000.jpg")

# ---- photos ----
photo("photo-fdr-fireside", "photo-fdr-fireside.jpg")
photo("photo-bank-run", "photo-bank-run.jpg")
photo("photo-fdr-morgenthau", "photo-fdr-morgenthau.jpg")
photo("photo-assay-storage", "photo-assay-storage.jpg")
photo("photo-assay-truck", "photo-assay-truck.jpg")
photo("photo-gold-escort", "photo-gold-escort.jpg")
photo("photo-fort-knox", "photo-fort-knox.tif", (0.052, 0.070, 0.958, 0.928))
photo("photo-supreme-court", "photo-supreme-court.jpg", (0.030, 0.015, 0.988, 0.988))
photo("photo-fort-knox-vault", "photo-fort-knox-vault.jpg")
photo("photo-gold-train", "photo-gold-train.jpg")
photo("photo-gold-unload", "photo-gold-unload.jpg")
photo("map-fed-sun", "map-fed-sun.png", (0.018, 0.108, 0.982, 0.995))

with open(os.path.join(HERE, "asset-process-log.json"), "w") as f:
    json.dump(LOG, f, indent=1)
print("assets written:", len(LOG))
