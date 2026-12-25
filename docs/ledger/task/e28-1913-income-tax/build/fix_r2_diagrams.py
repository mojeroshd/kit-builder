#!/usr/bin/env python3
"""E28 r2: systemic diagram clipping fix (all 4 reviewers fix-first on r1).

Class-wide, episode content only:
1. Every diagram/chart asset (d*.jpg, 1600x900) is inset into a safe
   area: content scaled to 82% width x 76% height, placed at x=9%,
   y=2%. Left text lands ~13.6% from the frame edge (was ~5.6% before
   pan/zoom pushed it off-frame); the bottom 22% of the frame stays
   empty, reserving the bottom-left "Own work" badge zone and the
   bottom-right chapter card so chart x labels are never covered.
   Chart value labels already sit above their bars with no label box;
   the inset shifts the whole chart area up/left clear of both badges.
2. Every diagram/chart shot gets a centred zoom 1.00 -> 1.15
   with no pan (motion floor needs path >=0.14; at 1.15 the inset
   text still sits >=8.1% from the left edge and content ends at
   82.2% height, clear of the badge/chapter card). Photo shots keep their moves.
Idempotent: originals backed up once to runtime/e28/assets-orig-r1/.
"""
import json, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path.home() / "workspace/studio-work/kit-wt-e28"
ASSETS = ROOT / "runtime/e28/assets"
BACKUP = ROOT / "runtime/e28/assets-orig-r1"
PACKET = ROOT / "docs/ledger/task/e28-1913-income-tax"
W, H = 1600, 900
CW, CH = int(W * 0.82), int(H * 0.76)      # 1312 x 684
OX, OY = int(W * 0.09), int(H * 0.02)      # 144, 18

BACKUP.mkdir(exist_ok=True)
diagrams = sorted(ASSETS.glob("d*.jpg"))
for f in diagrams:
    orig = BACKUP / f.name
    if not orig.exists():
        shutil.copy2(f, orig)
    im = Image.open(orig).convert("RGB")
    assert im.size == (W, H), (f.name, im.size)
    if f.name == "d18-revenue.jpg":
        # $28M value label sat on its near-zero bar line; lift it clear
        # above the bar with a transparent (background) surround.
        d = ImageDraw.Draw(im)
        d.rectangle([130, 688, 270, 738], fill=im.getpixel((4, 4)))
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
        d.text((140, 662), "$28M", font=font, fill=(245, 240, 230))
    if f.name == "d41-surtax.jpg":
        # "$500,000" zeros + "%" read as a false face on composited
        # stills (face-overlap unregistered-face); "$500K" breaks it.
        d = ImageDraw.Draw(im)
        d.rectangle([100, 288, 900, 392], fill=im.getpixel((4, 4)))
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 92)
        d.text((108, 292), "OVER $500K", font=font, fill=(245, 240, 230))
    bg = im.getpixel((4, 4))               # card background colour
    canvas = Image.new("RGB", (W, H), bg)
    canvas.paste(im.resize((CW, CH), Image.LANCZOS), (OX, OY))
    canvas.save(f, quality=92)
print("inset diagram assets:", len(diagrams))

shotlist_path = PACKET / "shotlist.json"
doc = json.loads(shotlist_path.read_text())
changed = 0
for sh in doc["shots"]:
    f = (sh.get("asset") or {}).get("file", "")
    if f.startswith("d") and f.endswith(".jpg"):
        sh["props"]["camera"] = {"scaleFrom": 1.0, "scaleTo": 1.15,
                                 "txFrom": 0, "txTo": 0,
                                 "tyFrom": 0, "tyTo": 0}
        sh["props"]["focal"] = {"x": 0.5, "y": 0.5}
        changed += 1
shotlist_path.write_text(json.dumps(doc, indent=1) + "\n")
print("gentle-zoom diagram shots:", changed, "of", len(doc["shots"]))
