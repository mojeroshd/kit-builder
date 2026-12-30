#!/usr/bin/env python3
"""Contact sheets of every shot's mid still -> runtime/e35/sheets."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[5]
stills = ROOT / "runtime/e35/scenes/stills"
out = ROOT / "runtime/e35/sheets"
out.mkdir(parents=True, exist_ok=True)
shots = json.load(open(ROOT / "docs/ledger/task/e35-social-security/shotlist.json"))["shots"]
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
items = []
for s in shots:
    p = stills / f"{s['shot_id']}__mid.jpg"
    if p.exists():
        items.append((s["shot_id"], s["template"], p))
print("mid stills", len(items), "of", len(shots))
per = 12
for si in range((len(items) + per - 1) // per):
    batch = items[si * per:(si + 1) * per]
    cols = 3
    rows = (len(batch) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 520, rows * 330), "white")
    d = ImageDraw.Draw(sheet)
    for i, (sid, tpl, p) in enumerate(batch):
        im = Image.open(p).convert("RGB")
        im.thumbnail((500, 281))
        x = (i % cols) * 520 + 10
        y = (i // cols) * 330 + 35
        sheet.paste(im, (x, y))
        d.text((x, y - 28), f"{sid} {tpl}", fill="black", font=font)
    sheet.save(out / f"all47-sheet-{si}.jpg", quality=88)
    print(out / f"all47-sheet-{si}.jpg", len(batch))
