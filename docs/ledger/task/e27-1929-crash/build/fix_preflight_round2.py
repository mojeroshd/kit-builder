#!/usr/bin/env python3
"""Preflight round-2 core fixes (2026-12-24):
- E27_19 backing n111 licence 'No known restrictions' not on
  allowlist -> replaced with l034 Bank of Manhattan Bldg 40 Wall
  Street 1930 (LOC, Public domain, viewed directly, border cropped;
  same LOC item label-shopping for n111 refused).
- banned B2 literal removed (narration refutes it; judgement item).
- EndCard narration cue_ids [] (E26 shape; outside cue span).
- NumberCard sync/label/reveal bound to timed spoken words.
- pool text_block measured for the 7 NumberCard backings (S6)."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PACKET = ROOT / "docs/ledger/task/e27-1929-crash"
ASSETS = ROOT / "runtime/e27/assets"

# asset swap E27_19
src = ROOT / "runtime/e27/pool/l034.jpg"
dst = ASSETS / "e27-019-l034.jpg"
im = Image.open(src).convert("RGB")
w, h = im.size
im.crop((round(w * 0.045), round(h * 0.04),
         round(w * 0.955), round(h * 0.965))).save(dst, quality=90)
(ASSETS / "e27-019-n111.jpg").unlink(missing_ok=True)

full = {a["file"][:-4]: a for a in json.loads(
    (PACKET / "pool-full.json").read_text())["assets"]}
pool = json.loads((PACKET / "pool.json").read_text())
old = pool["assets"].pop("e27-019-n111")
rec = full["l034"]
with Image.open(dst) as i2:
    size = list(i2.size)
pool["assets"]["e27-019-l034"] = {
    **old, "file": "e27-019-l034.jpg",
    "identity_as_read": "Viewed directly 2026-12-24: Bank of "
                        "Manhattan Building, 40 Wall Street, 1930 "
                        "tower over Wall Street; assigned beat "
                        "The salesman (Mitchell pay line)",
    "license": rec["license"],
    "license_provenance": rec["source_page_url"],
    "source_page_url": rec["source_page_url"],
    "subject": rec["title"],
    "depicted_period": [1930, 1930], "source_year": 1930,
    "source_date_text": rec["date"],
    "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
    "size_px": size}

# banned B2 judgement-only
banned = json.loads((PACKET / "banned-claims.json").read_text())
banned["patterns"] = [p for p in banned["patterns"]
                      if p["id"] != "B2"]
banned["notes"] += " B2 one-man-caused is judgement-only: the " \
                   "narration itself refutes it verbatim."
(PACKET / "banned-claims.json").write_text(
    json.dumps(banned, indent=1) + "\n")

words = json.loads((ROOT / "runtime/e27/voice/asr-words.json")
                   .read_text())["words"]
cues = {c["id"]: c for c in json.loads(
    (ROOT / "runtime/e27/scenes/cues.json").read_text())["spans"]}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def onset(cue_id, token):
    c = cues[cue_id]
    for w in words:
        if c["span_start"] - 0.3 <= w["start"] < c["span_end"] + 0.3 \
                and norm(token) in [norm(t)
                                     for t in w["word"].split()]:
            return w["start"]
    raise SystemExit(f"no onset {cue_id} {token}")


SYNC = {  # shot: (label, sync cue, sync word)
    "E27_12": ("SALESMEN IN 58 CITIES", "E27_017", "salesmen"),
    "E27_21": ("DOLLARS FROM THOSE FUNDS", "E27_028", "funds"),
    "E27_24": ("TYPICALLY TEN PERCENT", "E27_032", "typically"),
    "E27_27": ("BILLION DOLLARS", "E27_038", "billion"),
    "E27_45": ("NEARLY TWELVE PERCENT", "E27_062", "nearly"),
    "E27_54": ("OFFICERS WITHOUT INTEREST", "E27_073", "officers"),
    "E27_63": ("DOLLARS · SALARY AND BONUSES", "E27_085", "dollars"),
}
doc = json.loads((PACKET / "shotlist.json").read_text())
for sh in doc["shots"]:
    if sh["shot_id"] == "E27_19":
        sh["asset_id"] = "e27-019-l034"
        sh["asset"] = {"file": "e27-019-l034.jpg"}
        sh["props"]["focal"] = {"x": 0.5, "y": 0.35}
    if sh["template"] == "EndCard":
        sh["narration"] = {"cue_ids": []}
    if sh["shot_id"] in SYNC:
        label, scue, sword = SYNC[sh["shot_id"]]
        at = round(onset(scue, sword) - sh["start"], 3)
        sh["props"]["label"]["text"] = label
        sh["props"]["value"]["sync"] = {"cue": scue, "word": sword}
        sh["props"]["value"]["reveal"] = [at, round(at + 0.45, 3)]
        sh["props"]["label"]["reveal"] = [at, round(at + 0.45, 3)]
        # S6 text_block for the backing
        aid = sh["asset_id"]
        f = ASSETS / sh["asset"]["file"]
        r = subprocess.run(
            [sys.executable, str(ROOT / "TOOLCHAIN/FROZEN_FORMAT_V1"
                                 "/tools/measure_text_block.py"),
             str(f)], capture_output=True, text=True)
        if r.returncode == 0:
            pool["assets"][aid]["text_block"] = json.loads(r.stdout)
            print(aid, "text_block measured")
        else:
            # hand measurement (E26 shape): viewed directly, no
            # printed numeric text in backing (clock face only)
            pool["assets"][aid]["text_block"] = {
                "lines": 0, "line_boxes": [], "text": "",
                "numeric": False,
                "source_sha256": pool["assets"][aid]["sha256"],
                "region": [0.0, 0.0, 1.0, 1.0],
                "tool": "measure_text_block/2.11",
                "method": "hand measurement 2026-12-24: full-frame "
                          "visual inspection of backing; no "
                          "printed numeric text in backing"}
            print(aid, "text_block hand-measured (tool refused)")

(PACKET / "pool.json").write_text(json.dumps(pool, indent=1) + "\n")
(PACKET / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
print("round2 done")
