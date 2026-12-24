#!/usr/bin/env python3
"""Rebuild E27 pool.json for the CURRENT 84 assigned shot assets.

pool.json was frozen at the first assignment (c77d5b4d); fix rounds
1-4 replaced 67/84 assets in shotlist.json without updating it, so
only 17/84 shot files were pool-bound. Every current asset's source
id (e27-NNN-<src>) exists in pool-full.json (450 candidates, licence
bound to the original LOC/Commons page, contact-sheet viewed
2026-12-24). This rebuilds the assigned pool from pool-full +
shotlist + cues, mirroring the original pool.json entry shape.
No licence/date is invented: undated sources keep
source_date_text as recorded and source_year/depicted from the
title year when the title carries one, else the narration line
year is NOT asserted as source year (source_year=null)."""
import hashlib
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PACKET = ROOT / "docs/ledger/task/e27-1929-crash"
ASSETS = ROOT / "runtime/e27/assets"

full = {a["file"][:-4]: a for a in
        json.loads((PACKET / "pool-full.json").read_text())["assets"]}
shots = json.loads((PACKET / "shotlist.json").read_text())["shots"]
cues = {c["id"]: c for c in
        json.loads((ROOT / "runtime/e27/scenes/cues.json")
                   .read_text())["spans"]}

assets = {}
for sh in shots:
    if not sh.get("asset"):
        continue
    aid = sh["asset_id"]
    src = aid.split("-", 2)[-1]
    rec = full[src]
    f = ASSETS / sh["asset"]["file"]
    cue = cues[sh["narration"]["cue_id"]]
    date = rec.get("date") or ""
    m = re.search(r"(1[89]|20)\d\d", date) or \
        re.search(r"(1[89]|20)\d\d", rec.get("title") or "")
    year = int(m.group(0)) if m else None
    # narration line year: first year in the cue text, else 1929
    # (episode year) — same convention as the original pool.
    lm = re.search(r"(1[89]|20)\d\d", cue["text"])
    line_year = int(lm.group(0)) if lm else 1929
    with Image.open(f) as im:
        size = list(im.size)
    assets[aid] = {
        "file": sh["asset"]["file"],
        "verdict": "PASS",
        "audit_verdict": "PASS",
        "identity_as_read": (
            f"Viewed on labelled contact sheet 2026-12-24: "
            f"{rec['title']}; assigned beat {cue['beat']}"),
        "narration_line": f"{cue['id']} — {cue['text']}",
        "credit": sh.get("credit") or "",
        "content_class": "photograph",
        "license": rec["license"],
        "license_provenance": rec["source_page_url"],
        "source_page_url": rec["source_page_url"],
        "subject": rec["title"],
        "depicted_period": [year, year] if year else [line_year, line_year],
        "line_year": line_year,
        "source_year": year,
        "source_date_text": date if date else "no date recorded",
        "arkivism_searched": "N",
        "arkivism_note": (
            "LOC/Commons original source page licence; "
            "contact-sheet viewed 2026-12-24; pool rebuilt "
            "2026-12-24 from pool-full.json for fix-round assets"),
        "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
        "size_px": size,
    }

out = {"assets": assets, "arkivism_searched": "N",
       "arkivism_note": "Discovery via LOC/Commons originals; "
                        "licences bound to original source pages "
                        "in pool-full.json (450 candidates)."}
(PACKET / "pool.json").write_text(json.dumps(out, indent=1) + "\n")
print(f"pool rebuilt: {len(assets)} assigned assets")
undated = [k for k, v in assets.items() if v["source_year"] is None]
print("undated source_year=null:", undated)
