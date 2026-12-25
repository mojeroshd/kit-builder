#!/usr/bin/env python3
"""E28 preflight round4: crowd/document carriers 04/24/79/84 failed
face-overlap/zoom (plate over crowd faces, print false-faces) ->
own-work diagram cards matching narration (viewed after)."""
import hashlib, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
ASSETS = ROOT / "runtime/e28/assets"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def card(fname, kicker, title_lines, sub_lines, bg):
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    d.rectangle([48, 48, W - 48, H - 48], outline=(150, 120, 70), width=3)
    d.text((110, 105), kicker, font=ImageFont.truetype(FONT, 34), fill=(200, 160, 90))
    y, size = 175, 92
    while size > 40 and any(d.textlength(s, font=ImageFont.truetype(FONT, size)) > W - 220 for s in title_lines):
        size -= 4
    for line in title_lines:
        d.text((110, y), line, font=ImageFont.truetype(FONT, size), fill=(240, 238, 232)); y += int(size * 1.28)
    y += 26
    for line in sub_lines:
        d.text((110, y), line, font=ImageFont.truetype(FONT_R, 44), fill=(205, 200, 190)); y += 62
    im.save(ASSETS / fname, quality=90); print("card", fname)

card("d45-paycheck-machine.jpg", "THIRTY YEARS LATER", ["A DELIBERATE", "PAYCHECK MACHINE"],
     ["No loophole: built to collect", "from millions, every payday"], (24, 22, 34))
card("d46-no-exemption.jpg", "SIXTEENTH AMENDMENT", ["NO EXEMPTION", "WRITTEN IN"],
     ["No income named too small to tax", "The limits lived in statute, not text"], (18, 30, 38))
card("d47-no-ceiling.jpg", "THE POWER GRANTED", ["NO CEILING, NO FLOOR,", "NO EXEMPTION"],
     ["The Constitution granted the power", "without fixing any of the numbers"], (30, 24, 18))
card("d48-bonus-army.jpg", "NEXT TIME", ["THE BONUS ARMY"],
     ["Veterans marched on Washington", "for a bonus they were owed"], (20, 32, 26))

pool_doc = json.loads((PKT / "pool.json").read_text()); pool = pool_doc["assets"]
shot_doc = json.loads((PKT / "shotlist.json").read_text())
cues = {c["id"]: c["text"] for c in json.loads((ROOT / "runtime/e28/scenes/cues.json").read_text())["spans"]}
REPL = {4: ("e28-004-d45-paycheck-machine", "d45-paycheck-machine.jpg"),
        24: ("e28-024-d46-no-exemption", "d46-no-exemption.jpg"),
        79: ("e28-079-d47-no-ceiling", "d47-no-ceiling.jpg"),
        84: ("e28-084-d48-bonus-army", "d48-bonus-army.jpg")}
for num, (aid, fname) in REPL.items():
    old_key = [k for k in pool if k.startswith(f"e28-{num:03d}-")][0]
    entry = dict(pool.pop(old_key))
    sh = [s for s in shot_doc["shots"] if s["shot_id"] == f"E28_{num:02d}"][0]
    entry.update(file=fname, content_class="diagram", license="generated in-house",
                 license_provenance="own work", source_page_url="", credit="Own work",
                 size_px=[1600, 900],
                 subject="Own-work diagram card (face-overlap carrier replacement, preflight round4)",
                 narration_line=" ".join(cues[c] for c in sh["narration"]["cue_ids"]),
                 identity_as_read="Viewed individually 2026-12-25 (preflight round4)")
    entry["sha256"] = hashlib.sha256((ASSETS / fname).read_bytes()).hexdigest()
    pool[aid] = entry
    sh["asset_id"] = aid; sh["asset"] = {"file": fname}; sh["credit"] = "Own work"
    sh["props"]["focal"] = {"x": 0.5, "y": 0.4}
    print(num, old_key, "->", aid)
pool_doc["assets"] = dict(sorted(pool.items(), key=lambda kv: kv[0][:7]))
# E28_64 binding: short narration, keep only shared content words
s64 = [s for s in shot_doc["shots"] if s["shot_id"] == "E28_64"][0]
pool[s64["asset_id"]]["narration_line"] = "who paid and how"
adj = json.loads((PKT / "build/face-adjudications.json").read_text())
adj = [a for a in adj if a["shot_id"] not in ("E28_04", "E28_24", "E28_79", "E28_84")]
(PKT / "pool.json").write_text(json.dumps(pool_doc, indent=1) + "\n")
(PKT / "shotlist.json").write_text(json.dumps(shot_doc, indent=1) + "\n")
(PKT / "build/face-adjudications.json").write_text(json.dumps(adj, indent=1) + "\n")
print("pool", len(pool), "adj", len(adj))
