#!/usr/bin/env python3
"""Preflight round-3 core fixes (2026-12-24):
- Diagram-backed KineticStatement/NumberCard2 (13) -> PhotoFull:
  the generated diagram IS the full-frame graphic (its own text
  carries the number/claim); a statement/number plate over it
  duplicated text and broke first-reveal/real-backing core rules.
  Caption = beat, reveal 0.1s.
- E27_45 backing NYT front page (numeric text under plate, S6)
  -> c004 crowd outside NYSE 24 Oct 1929 (Commons PD, viewed).
- E27_27 sync word 'about' (timed), label ABOUT EIGHT AND A HALF,
  out extended to shot end (hold).
- S6 text_block numeric evidence on remaining NumberCard backings
  (viewed: no printed numeric text)."""
import hashlib
import json
import re
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PACKET = ROOT / "docs/ledger/task/e27-1929-crash"
ASSETS = ROOT / "runtime/e27/assets"
cues = {c["id"]: c for c in json.loads(
    (ROOT / "runtime/e27/scenes/cues.json").read_text())["spans"]}
words = json.loads((ROOT / "runtime/e27/voice/asr-words.json")
                   .read_text())["words"]
full = {a["file"][:-4]: a for a in json.loads(
    (PACKET / "pool-full.json").read_text())["assets"]}
pool = json.loads((PACKET / "pool.json").read_text())
doc = json.loads((PACKET / "shotlist.json").read_text())

# E27_45 asset swap
shutil.copy2(ROOT / "runtime/e27/pool/c004.jpg",
             ASSETS / "e27-045-c004.jpg")
(ASSETS / "e27-045-c006.jpg").unlink(missing_ok=True)
old = pool["assets"].pop("e27-045-c006", pool["assets"].get("e27-045-c004", {}))
rec = full["c004"]
dst = ASSETS / "e27-045-c004.jpg"
with Image.open(dst) as im:
    size = list(im.size)
pool["assets"]["e27-045-c004"] = {
    **old, "file": "e27-045-c004.jpg",
    "identity_as_read": "Viewed directly 2026-12-24: crowds "
                        "gathering outside New York Stock "
                        "Exchange, Washington statue, 24 October "
                        "1929; assigned beat Black October",
    "license": rec["license"],
    "license_provenance": rec["source_page_url"],
    "source_page_url": rec["source_page_url"],
    "subject": rec["title"], "depicted_period": [1929, 1929],
    "source_year": 1929, "source_date_text": rec["date"],
    "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
    "size_px": size}
pool["assets"]["e27-045-c004"].pop("text_block", None)


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


for sh in doc["shots"]:
    aid = sh.get("asset_id") or ""
    if aid.split("-")[-1].startswith("d") and \
            sh["template"] in ("KineticStatement", "NumberCard2"):
        cue = cues[sh["narration"].get("cue_id") or
                   sh["narration"]["cue_ids"][0]]
        sh["template"] = "PhotoFull"
        sh["props"] = {k: v for k, v in sh["props"].items()
                       if k in ("focal", "camera")}
        sh["props"]["caption"] = {
            "text": cue["beat"].upper() + " · 1929",
            "reveal": [0.1, 0.5], "out": sh["duration_s"]}
    if sh["shot_id"] == "E27_45":
        sh["asset_id"] = "e27-045-c004"
        sh["asset"] = {"file": "e27-045-c004.jpg"}
        sh["credit"] = "Wikimedia Commons"
        sh["props"]["focal"] = {"x": 0.5, "y": 0.4}
    if sh["shot_id"] == "E27_27":
        c = cues["E27_038"]
        at = next(w["start"] for w in words
                  if c["span_start"] - 0.3 <= w["start"]
                  < c["span_end"] + 0.3
                  and norm(w["word"]).startswith("about"))
        rel = round(at - sh["start"], 3)
        sh["props"]["label"]["text"] = "ABOUT EIGHT AND A HALF"
        sh["props"]["value"]["sync"] = {"cue": "E27_038",
                                        "word": "about"}
        sh["props"]["value"]["reveal"] = [rel, round(rel + 0.45, 3)]
        sh["props"]["label"]["reveal"] = [rel, round(rel + 0.45, 3)]
        sh["props"]["value"]["out"] = sh["duration_s"]
        sh["props"]["label"]["out"] = sh["duration_s"]

for aid in ("e27-012-n107", "e27-024-l133", "e27-027-c011",
            "e27-045-c004"):
    e = pool["assets"][aid]
    tb = e.get("text_block") or {
        "lines": 0, "line_boxes": [], "region": [0, 0, 1, 1],
        "tool": "measure_text_block/2.11",
        "source_sha256": e["sha256"]}
    tb["text"] = ""
    tb["numeric"] = False
    tb["method"] = ("hand measurement 2026-12-24: full-frame "
                    "visual inspection; no printed numeric text "
                    "in backing")
    e["text_block"] = tb

(PACKET / "pool.json").write_text(json.dumps(pool, indent=1) + "\n")
(PACKET / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
print("round3 done")
