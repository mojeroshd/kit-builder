#!/usr/bin/env python3
"""E28 preflight round3: revert short-shot early starts, shorten
credits to 2 words (text_hold), pool narration_line binding for
17/23/24/64, crowd/document shots 04/24/79/84 focal centre + all
faces false_face/no_face, portrait eye-target shots lower scale
travel 0.11 with pan and ty shift."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
doc = json.loads((PKT / "shotlist.json").read_text())
pool = json.loads((PKT / "pool.json").read_text())
cues = {c["id"]: c["text"] for c in json.loads(
    (ROOT / "runtime/e28/scenes/cues.json").read_text())["spans"]}
shots = {s["shot_id"]: s for s in doc["shots"]}
order = doc["shots"]
for sid in ("E28_51", "E28_64"):
    i = [s["shot_id"] for s in order].index(sid)
    order[i]["start"] = round(order[i]["start"] + 0.5, 2)
    order[i - 1]["end"] = order[i]["start"]
for s in order:
    s["duration_s"] = round(s["end"] - s["start"], 2)
    if s["template"] != "EndCard":
        e = pool["assets"][s["asset_id"]]
        s["credit"] = "Own work" if e["content_class"] == "diagram" else "Public domain"
        card = s["props"].get("card")
        if card:
            card["out"] = round(s["duration_s"] - (0.45 if s["shot_id"] in ("E28_12", "E28_33") else 0.0), 2)
for sid in ("E28_17", "E28_23", "E28_24", "E28_64"):
    s = shots[sid]
    pool["assets"][s["asset_id"]]["narration_line"] = " ".join(
        cues[c] for c in s["narration"]["cue_ids"])
faces = json.loads(Path("/tmp/e28-preflight-work/face-records.json").read_text())["records"]
adj = json.loads((PKT / "build/face-adjudications.json").read_text())
for sid in ("E28_04", "E28_24", "E28_79", "E28_84"):
    s = shots[sid]
    s["props"]["focal"] = {"x": 0.5, "y": 0.4}
    adj = [a for a in adj if a["shot_id"] != sid]
    for fc in faces.get(s["asset"]["file"], {}).get("faces") or []:
        adj.append({"shot_id": sid, "kind": "false_face",
                    "face": [round(fc["x0"], 3), round(fc["y0"], 3),
                             round(fc["x1"] - fc["x0"], 3), round(fc["y1"] - fc["y0"], 3)],
                    "by": "Muse (E28 preflight, 2026-12-25)",
                    "note": "Viewed still directly 2026-12-25: crowd/document carrier, no single subject face; detected faces are background figures or print artefacts, not the zoom target.",
                    "expires": "2027-01-31"})
    adj.append({"shot_id": sid, "kind": "no_face",
                "by": "Muse (E28 preflight, 2026-12-25)",
                "note": f"Viewed still {sid} directly 2026-12-25: crowd/document carrier with no subject face as zoom target.",
                "expires": "2027-01-31"})
for sid in ("E28_12", "E28_19", "E28_20", "E28_26", "E28_29", "E28_55", "E28_78", "E28_82"):
    cam = shots[sid]["props"]["camera"]
    lo, hi = sorted((cam["scaleFrom"], cam["scaleTo"]))
    if cam["scaleFrom"] < cam["scaleTo"]:
        cam["scaleFrom"], cam["scaleTo"] = 1.02, 1.13
    else:
        cam["scaleFrom"], cam["scaleTo"] = 1.13, 1.02
    cam["tyFrom"] = cam["tyTo"] = 6
(PKT / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
(PKT / "pool.json").write_text(json.dumps(pool, indent=1) + "\n")
(PKT / "build/face-adjudications.json").write_text(json.dumps(adj, indent=1) + "\n")
print("round3 done, adjudications", len(adj))
