#!/usr/bin/env python3
"""Build per-shot contact sheets (start | mid | final side by side,
each 640x360) for the coordinator's composition review."""
from pathlib import Path
from PIL import Image

STILLS = Path.home() / "workspace/studio-work/runtime/e13/scenes/stills"
OUT = Path.home() / "workspace/studio-work/runtime/e13/scenes/contact-sheets"
OUT.mkdir(exist_ok=True)

shots = sorted({p.name.split("__")[0] for p in STILLS.glob("*.png")})
for sid in shots:
    imgs = []
    for label in ("start", "mid", "final"):
        p = STILLS / f"{sid}__{label}.png"
        if not p.exists():
            imgs = []
            break
        im = Image.open(p).convert("RGB")
        im.thumbnail((640, 360))
        imgs.append(im)
    if not imgs:
        print("incomplete:", sid)
        continue
    sheet = Image.new("RGB", (640 * 3, 360), (20, 20, 20))
    for i, im in enumerate(imgs):
        sheet.paste(im, (640 * i, 0))
    sheet.save(OUT / f"{sid}.jpg", quality=88)
print("sheets:", len(list(OUT.glob('*.jpg'))))
