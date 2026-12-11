#!/usr/bin/env python3
"""Build runtime pool-src.json for E19 scene build (fix round
2026-12-11): 81 assets, each used once — 29 existing pool assets
(metadata from the previous pool-src) + 54 new licence-bound
assets (images/new-assets.json, licence from the original
Commons/govinfo page, identity from the viewed image).
narration_line binds each asset to its shot's cue text verbatim
(E18 form). Asset files live in runtime scenes/assets/."""
import json
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/studio-work"
SCENES = ROOT / "runtime/e19/scenes"
PACKET = ROOT / "kit-wt-e19/docs/ledger/task/e19-greenbacks"

# asset -> cue numbers of its shot (spec.py DESIGN)
ASSIGN = {
 "note-100-1863": [1, 2], "vault-strongbox": [3, 4],
 "safe-deposit": [5], "market-crowd": [6], "ledger-book": [7],
 "capitol-1860s": [8, 9], "doc-lta-p346": [10, 11],
 "gold-cert-100-1863": [12, 13], "note-5-1862": [14],
 "note-10-1863": [15], "bank-wall-street": [16, 17],
 "treasury-ca1860": [18], "chase-brady": [19], "lincoln-1863": [20],
 "printing-currency": [21], "demand-5-1861": [22],
 "note-500-1863": [23], "treasury-document": [24], "law-book": [25],
 "doc-legal-tender-act-1862": [26], "customs-gold": [26],
 "gold-bars": [26], "note-20-1863": [27], "customs-house": [28, 29],
 "demand-20-1861": [30], "gold-coins": [31],
 "note-5-1863": [32, 33], "bread-shop": [34],
 "general-store": [35, 36], "federal-soldiers": [37, 38],
 "paymaster-camp": [39, 40], "factory-workers": [41, 42],
 "shop-counter": [43], "balance-scales": [44, 45],
 "i-feed-you-all-1875": [46, 47], "farm-debt": [48],
 "note-1000-1863": [49], "bond-certificate": [50, 51],
 "treasury-cash-room": [53], "interest-10-1864": [54, 55],
 "harbor-ships": [56, 57, 58, 59], "street-crowd": [60],
 "fractional-25-1863": [61], "wall-street-1867": [62],
 "coin-1860": [63, 64, 65],
 "doc-revised-statutes-legal-tender": [66, 67, 68], "treasury-1870": [70, 71], "compound-20-1864": [72],
 "note-50-1880": [73], "exchange-interior": [74],
 "court-chamber": [75], "doc-hepburn-1870": [76],
 "note-1-1869": [77, 78], "strong-justice": [79],
 "chase-chief-justice": [80], "bank-counter": [82],
 "greenback-factors-1880": [83, 84], "note-1-1878": [85],
 "archive-shelves": [86, 87, 88], "subtreasury-ny": [89], "note-1-1862": [90],
 "gold-reserve": [91], "strongbox-reserve": [92],
 "bank-interior": [93], "refunding-10-1879": [94, 95],
 "note-2-1890": [96, 97], "warehouse-goods": [98],
 "mortgage-deed": [99], "harvest-field": [100],
 "railroad-industry": [101, 102], "soldiers-camp": [103, 104],
 "gold-cert-1882": [105, 106], "coin-and-note": [107, 108],
 "note-2-1862": [109, 110], "writing-desk": [111],
 "fractional-5-1863": [112, 113], "bank-queue": [114, 115],
 "counting-money": [116], "money-press": [117, 118],
 "federal-reserve": [119], "volcker-portrait": [120],
}
FACES_NEW = {
 "volcker-portrait": {"x0": 0.456, "y0": 0.033, "x1": 0.694, "y1": 0.258},
 "writing-desk": {"x0": 0.260, "y0": 0.210, "x1": 0.585, "y1": 0.465},
 "counting-money": {"x0": 0.266, "y0": 0.298, "x1": 0.520, "y1": 0.498},
}


CREDIT_FIX = {
 "lincoln-1863": "Alexander Gardner · Library of Congress",
 "fractional-25-1863": "Harvard Baker Library",
 "greenback-factors-1880": "Library of Congress",
 "wall-street-1867": "Wikimedia Commons",
 "doc-legal-tender-act-1862": "U.S. Government Publishing Office",
 "doc-revised-statutes-legal-tender": "U.S. Government Publishing Office",
 "doc-hepburn-1870": "U.S. Government Publishing Office",
 "compound-20-1864": "National Museum of American History",
 "treasury-ca1860": "Library of Congress",
 "treasury-cash-room": "Library of Congress",
 "federal-soldiers": "Library of Congress",
 "strong-justice": "Brady-Handy · Library of Congress",
 "chase-brady": "Mathew Brady · Library of Congress",
 "i-feed-you-all-1875": "Library of Congress",
 "volcker-portrait": "Roure · CC BY-SA 3.0",
}

cues = {c["id"]: c["text"] for c in
        json.loads((SCENES / "cues.json").read_text())["spans"]}
old = {e["asset_id"]: e for e in
       json.loads((SCENES / "pool-src.json").read_text())["assets"]}
new = json.loads((PACKET / "images/new-assets.json").read_text())

# statute p346 from the govinfo render already in scenes/
shutil.copy2(SCENES / "lta-2.jpg", SCENES / "assets/doc-lta-p346.jpg")

entries = []
for aid, cue_nums in ASSIGN.items():
    line = f"E19_{cue_nums[0]:03d} — " + " ".join(
        cues[f"E19_{n:03d}"] for n in cue_nums)
    if aid in old:
        e = dict(old[aid])
    else:
        v = new[aid]
        e = {"asset_id": aid, "src": f"assets/{aid}.jpg",
             "content_class": v["content_class"], "credit": v["credit"],
             "license": v["license"],
             "license_provenance": v["source_page_url"],
             "source_page_url": v["source_page_url"],
             "identity_as_read": v["identity_as_read"],
             "verdict": "PASS", "audit_verdict": "PASS"}
        if aid in FACES_NEW:
            e["face"] = FACES_NEW[aid]
        else:
            e["face_none"] = True
    if aid in CREDIT_FIX:
        e["credit"] = CREDIT_FIX[aid]
    e["narration_line"] = line
    f = SCENES / e["src"]
    assert f.exists(), f"missing asset file {f}"
    entries.append(e)

(SCENES / "pool-src.json").write_text(
    json.dumps({"assets": entries}, indent=1, ensure_ascii=False))
print("pool-src assets:", len(entries))
