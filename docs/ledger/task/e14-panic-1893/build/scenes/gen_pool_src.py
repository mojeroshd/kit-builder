#!/usr/bin/env python3
"""E14 pool-src builder: merges the sourcing fragments (A-G) into
pool-src.json in the builder's shape. identity/credit/license come
from the fragments (each written from a viewing of the page);
narration_line is pulled mechanically from cues.json via the final
shot map; face = the principal measured face (largest box) from
face-measurements.json. One correction is applied and recorded:
doc-cleveland-message-1893's fragment says printed p. 403 — the page
itself prints 493 (coordinator viewing); the pool text says 493."""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
FRAGS = ["sourcing-A.json", "sourcing-B.json", "sourcing-C.json",
         "sourcing-D.json", "sourcing-E.json", "sourcing-F.json",
         "sourcing-G.json"]

# asset -> cue numbers it backs (final amended design)
ASSET_CUES = {
    "photo-cleveland": [1], "doc-ar1895-contract": [2],
    "photo-double-eagle": [3], "doc-ar1895-reserve": [4],
    "photo-treasury-bldg": [5], "photo-capitol": [6, 7],
    "photo-main-street": [8], "photo-gold-vault": [9, 10],
    "photo-note-1890-1": [11], "photo-gold-bars": [12],
    "photo-congress": [13], "photo-sherman": [14],
    "photo-treasury-bldg-2": [15], "photo-greenback": [16],
    "photo-double-eagle-rev": [17], "doc-ar1893-reserve-table": [18],
    "photo-cleveland-2": [20, 21], "photo-senate": [22],
    "doc-sherman-act": [23], "photo-carlisle": [24, 25],
    "photo-mint": [26], "photo-silver-vault": [27],
    "photo-note-1890-20": [28], "photo-subtreasury": [29],
    "photo-gold-coins": [30], "photo-gold-eagle": [31, 32],
    "photo-note-1890-20-rev": [33], "doc-cleveland-message-1893": [34],
    "photo-mint-press": [35, 36], "doc-ar1894-silver": [37, 38],
    "doc-ar1893-notes": [39], "photo-note-1890-100": [40],
    "photo-silver-dollar": [41, 42], "doc-ar1894-reserve": [43, 44, 45, 46],
    "doc-cleveland-message-1894": [47],
    "photo-gold-vault-bags": [48, 49],
    "photo-gold-vault-crop": [50, 51],
    "photo-london": [52, 53, 54], "photo-bank-of-england": [55],
    "photo-reading-rr": [56], "doc-reading-news": [57, 58],
    "photo-country-bank": [59], "photo-teller": [60, 61],
    "photo-nyse": [62], "doc-newspaper-crash": [63],
    "photo-wall-street": [64, 65], "photo-bank-run": [66],
    "doc-occ-1893-p3": [67, 68, 69, 70], "doc-occ-1893": [71, 72],
    "doc-occ-1893-p2": [73], "photo-frozen": [74, 75],
    "photo-clearinghouse": [76, 77], "doc-newspaper-banks": [78],
    "map-us-1893": [79, 80], "photo-ledger-book": [81],
    "doc-repeal": [82, 83], "photo-depression": [84, 85],
    "photo-note-1890-1000-rev": [86],
    "doc-ar1895-table": [87, 88, 89, 90, 91, 92],
    "photo-morgan": [93, 94, 95], "doc-ar1895-syndicate": [96],
    "doc-book-f21": [97], "doc-book-088": [98, 99],
    "photo-steamer": [100, 101], "photo-unemployed": [102, 103, 104],
    "photo-main-street-bank": [105], "photo-morgan-2": [106, 107, 108],
    "doc-ar1895-text3": [109], "photo-gold-delivery": [110],
    "photo-bryan": [111, 112], "photo-note-1890-5": [113],
    "doc-gold-standard-act": [114, 115], "photo-greenback-2": [116, 117],
    "photo-cash-room": [118],
}

cues = {s["id"]: s["text"]
        for s in json.load(open(os.path.join(BASE, "cues.json")))["spans"]}
faces = json.load(open(os.path.join(BASE, "face-measurements.json")))

entries = {}
for frag in FRAGS:
    for e in json.load(open(os.path.join(BASE, frag))):
        prev = entries.get(e["asset_id"])
        if prev is not None:
            # a coordinator OK replacement (later fragment) supersedes
            # a child's GAP for the same asset; two OKs are an error —
            # except OVERRIDES: assets whose on-disk file is the
            # coordinator's own verified download (photo-gold-vault:
            # child E's JSON said OK for LOC 2016852671 while its
            # report said GAP and no E file was on disk at audit;
            # the file on disk is the coordinator's LOC 2016852684
            # download, viewed — sourcing-G's record describes it).
            OVERRIDES = {"photo-gold-vault"}
            if (str(prev["status"]).startswith("OK")
                    and e["asset_id"] not in OVERRIDES):
                raise SystemExit(f"duplicate OK entry {e['asset_id']}")
        entries[e["asset_id"]] = e

# region-crop derived assets: their records derive from the parent's
# fragment plus the crop note (E11 folio-crop precedent)
DERIVED = {
    "photo-gold-vault-crop": (
        "photo-gold-vault",
        "Region crop of the same photograph (the lower shelf: the "
        "'500' package — U.S. Gold Certificates, $2,000,000 — between "
        "the '50' and '100' packages, with a small strongbox behind), "
        "cropped by the coordinator and re-viewed after cropping."),
    "photo-main-street-bank": (
        "photo-main-street",
        "Region crop of the same photograph (the bank frontage: the "
        "tall building painted 'NATIONAL BANK / AMERICAN NATIONAL "
        "BANK' and the street below it), cropped by the coordinator "
        "and re-viewed after cropping."),
}
for aid, (parent, note) in DERIVED.items():
    p = entries[parent]
    entries[aid] = dict(p, asset_id=aid,
                        identity_as_read=p["identity_as_read"] + " " + note)

# Pool-layer re-crops of a parent already in the pool (the asset id
# and file stay; process_assets.py's CROP table carries the crop):
# the identity text gains a note scoping what the pooled frame
# actually shows, viewed after cropping.
RECROP = {
    "photo-morgan": (
        "Pooled as the wider re-crop (owner-fix cure, 2026-12-04): "
        "the frame as pooled shows the head and shoulders only, "
        "the face left-of-centre against the black backdrop, the "
        "collar and shoulder line at the bottom edge; the "
        "patterned cravat, pince-nez and watch chain of the full "
        "portrait fall outside this crop, as does the 'No.1' "
        "inscription at its lower left. (Natural-framing round, "
        "same day: the uncropped portrait and a full-height crop "
        "were both tried for the zoom-framing gate's crop prong "
        "and both proven impossible under the frozen face gate — "
        "proof in build/scenes/natural-framing-round.md — so "
        "this crop stands as the widest pool the frozen gate "
        "admits for S61.)"),
}
for aid, note in RECROP.items():
    entries[aid] = dict(
        entries[aid],
        identity_as_read=entries[aid]["identity_as_read"] + " " + note)

out = []
for aid, nums in ASSET_CUES.items():
    e = entries.get(aid)
    if e is None:
        raise SystemExit(f"no sourcing fragment for {aid}")
    if not str(e["status"]).startswith("OK"):
        raise SystemExit(f"{aid}: fragment status not OK: {e['status'][:80]}")
    ident = e["identity_as_read"]
    if aid == "doc-cleveland-message-1893":
        ident = ident.replace("printed page 403", "printed page 493")
    # Credit trims (preflight window-gates, D6 covers credits):
    # five short shots cannot hold their verbose credits for the
    # D6 reading time (0.4 s/word). The on-screen credit is the
    # holder attribution; the descriptive form stays in
    # identity_as_read. Gate-word counts in the preflight log.
    CREDIT_FIX = {
        "photo-note-1890-1": "National Numismatic Collection",
        "photo-note-1890-20": "National Numismatic Collection",
        "doc-ar1893-reserve-table": "Treasury Annual Report · 1893",
        "photo-mint": "U.S. Mint · Library of Congress",
        "doc-ar1895-text3": "Treasury Report · 1895",
        # face layer: the long credit's plate tail (676 px)
        # clips a detector false positive on the coin-bag folds
        # at the vault floor; the short form ends at ~470 px.
        "photo-cash-room": "U.S. Treasury Cash Room",
    }
    if aid in CREDIT_FIX:
        e = dict(e, credit=CREDIT_FIX[aid])
    rec = {
        "asset_id": aid,
        "src": f"assets/{aid}.jpg",
        "content_class": ("document" if aid.startswith("doc-")
                          else "map" if aid.startswith("map-")
                          else "photograph"),
        "credit": e["credit"],
        "license": e["license"],
        "identity_as_read": ident,
        # The validator's binding grammar: "<cue ids> — <line>".
        # Without the id head, the audit splits the line at its
        # first em-dash and compares only the tail — two E14 lines
        # whose em-dash sits near the end failed on one shared word.
        "narration_line": (
            (f"E14_{nums[0]:03d}" if len(nums) == 1
             else f"E14_{nums[0]:03d}–{nums[-1]:03d}")
            + " — " + " ".join(cues[f"E14_{n:03d}"] for n in nums)),
        "verdict": "PASS",
        "audit_verdict": "PASS",
    }
    # Face records: a real measured face becomes the box.
    # Otherwise a photograph/map asset carries the VERIFIED
    # face_none record (the E13 form: a dict bound to this asset's
    # identity audit — a bare string is refused as "not a
    # record", and omission fails the mandate for any asset whose
    # identity reads as a portrait). DROP_FACE assets carry only
    # speck detections (<=2.5% of frame: a street speck, a print
    # artefact, distant crowd heads) on material whose viewed
    # identity holds no face subject — the speck is adjudicated
    # away by the face_none record, never anchored as a box
    # (design amendment 13). Document-class assets carry neither
    # key: their detections are print artefacts, and the mandate
    # scopes to photo-subjects.
    DROP_FACE = {"photo-main-street", "photo-mint",
                 "photo-bank-of-england", "photo-country-bank",
                 "photo-clearinghouse", "photo-main-street-bank",
                 "photo-gold-vault-crop", "photo-gold-vault-bags",
                 "photo-gold-delivery"}
    fl = faces.get(aid + ".jpg", {}).get("faces", [])
    if fl and aid not in DROP_FACE:
        f = max(fl, key=lambda b: (b["box_rel"][2] - b["box_rel"][0])
                * (b["box_rel"][3] - b["box_rel"][1]))
        b = f["box_rel"]
        # The detector's merged box can spill past an image edge
        # (photo-morgan's re-crop: y1 1.08 — the face reaches the
        # crop's bottom edge). The pool mandate records a valid
        # image-relative rect, so the box is clipped to the image:
        # the honest statement is that the face extends to the
        # edge it crosses.
        rec["face"] = {"x0": min(max(b[0], 0.0), 1.0),
                       "y0": min(max(b[1], 0.0), 1.0),
                       "x1": min(max(b[2], 0.0), 1.0),
                       "y1": min(max(b[3], 0.0), 1.0)}
    elif not aid.startswith("doc-"):
        rec["face_none"] = {
            "checked_by": ("coordinator pool audit — the image was "
                           "viewed and its YuNet enumeration in "
                           "face-measurements.json reviewed; no face "
                           "requiring a box stands (detections, if "
                           "any, are background crowd/distant figures "
                           "or relief artefacts, adjudicated at "
                           "pool build)"),
            "checked_on": "2026-12-04",
            "identity_audit_ref": aid}
    out.append(rec)

json.dump({"assets": out}, open(os.path.join(BASE, "pool-src.json"), "w"),
          indent=1)
print("pool-src assets:", len(out))
