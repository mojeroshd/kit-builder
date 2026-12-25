#!/usr/bin/env python3
"""E28 shotlist props fix: E28_23 gets cue E28_035 (was 1.4s, card
hold <1.6s); short shots reveal earlier so card hold >=1.6s."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
align = json.loads((PKT / "build/alignment-cues.json").read_text())
by_id = {c["cue_id"]: c for c in align["cues"]}
doc = json.loads((PKT / "shotlist.json").read_text())
shots = doc["shots"]
for sh in shots:
    if sh["shot_id"] == "E28_22":
        sh["narration"] = {"cue_id": "E28_034", "cue_ids": ["E28_034"]}
    if sh["shot_id"] == "E28_23":
        sh["narration"] = {"cue_id": "E28_035", "cue_ids": ["E28_035", "E28_036"]}
        sh["start"] = by_id["E28_035"]["start"]
for i, sh in enumerate(shots):
    if sh["template"] != "EndCard":
        sh["end"] = shots[i + 1]["start"] if i + 1 < len(shots) and shots[i + 1]["template"] != "EndCard" else sh["end"]
    sh["duration_s"] = round(sh["end"] - sh["start"], 2)
    card = sh["props"].get("card")
    if card:
        card["out"] = sh["duration_s"]
        if sh["duration_s"] < 2.6:
            card["reveal"] = [0.05, 0.35]
            print(sh["shot_id"], sh["duration_s"], "reveal", card["reveal"])
(PKT / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
print("E28_22/23", [(s["shot_id"], s["start"], s["end"]) for s in shots[21:24]])
