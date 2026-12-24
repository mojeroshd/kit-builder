#!/usr/bin/env python3
"""Sweep-the-class shotlist prop fixes found by still rendering
2026-12-24 (39/255 stills LimitError):
1. props.*.out > shot duration (17 instances) -> clamp dur-0.04.
2. NumberCard2 value text broken (", " / spelled-out) on 16/18:
   real spoken value + unit + label where claim-ledger carries the
   value; otherwise convert to KineticStatement (first 6 spoken
   words, the existing statement pattern).
3. EndCard props flattened -> props.card {kicker,title,subline,
   reveal,out} (E26 shape; template requires props.card)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PACKET = ROOT / "docs/ledger/task/e27-1929-crash"
doc = json.loads((PACKET / "shotlist.json").read_text())
cues = {c["id"]: c["text"] for c in
        json.loads((ROOT / "runtime/e27/scenes/cues.json")
                   .read_text())["spans"]}

VALUES = {  # shot_id: (value, label) — claim-ledger verified
    "E27_12": ("350", "SALESMEN IN 58 CITIES · 1929"),
    "E27_21": ("$3,481,732", "MANAGEMENT FUNDS · 1927–29"),
    "E27_24": ("10%", "DOWN · BORROW THE REST"),
    "E27_27": ("$8.5B", "BROKERS' BORROWINGS · 1929"),
    "E27_45": ("12%", "BLACK TUESDAY FALL · 29 OCT 1929"),
    "E27_54": ("100", "OFFICERS · INTEREST-FREE LOANS"),
    "E27_63": ("$1,206,195", "1929 INCOME · SALARY + BONUSES"),
}
changed = []
for sh in doc["shots"]:
    dur = sh["duration_s"]
    if sh["template"] == "NumberCard2":
        if sh["shot_id"] in VALUES:
            v, lab = VALUES[sh["shot_id"]]
            sh["props"]["value"]["text"] = v
            sh["props"]["label"]["text"] = lab
        else:
            text = cues[sh["narration"]["cue_id"]]
            words = text.replace("—", " ").split()[:6]
            sh["template"] = "KineticStatement"
            sh["props"] = {k: v for k, v in sh["props"].items()
                           if k in ("focal", "camera")}
            sh["props"]["statement"] = {
                "text": " ".join(words).upper().rstrip(",."),
                "zone": "lower", "reveal": [0.05, 0.9],
                "out": round(dur - 0.04, 3), "headline": True}
        changed.append(sh["shot_id"])
    if sh["template"] == "EndCard" and "card" not in sh["props"]:
        p = sh["props"]
        sh["props"] = {"card": {"kicker": p["kicker"],
                                "title": p["title"],
                                "subline": p["subline"],
                                "reveal": [0.35, 0.75],
                                "out": dur}}
        changed.append(sh["shot_id"])
    for k, v in sh["props"].items():
        if isinstance(v, dict) and v.get("out", 0) > dur + 1e-9:
            v["out"] = round(dur - 0.04, 3)
            if sh["shot_id"] not in changed:
                changed.append(sh["shot_id"])

(PACKET / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
print("changed shots:", changed)
# Round 2 (same sweep): E27_64 KineticStatement hold 1.84s < 2.4s
# required (D6) at 2.78s shot duration -> PhotoCard, card title =
# beat, subline "NOT SOLD BEFORE THE CRASH". Only instance class-wide.
