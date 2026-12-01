#!/usr/bin/env python3 -B
"""Cap oversized photo/map backing assets at 4096 px (E12, 2026-12-01).

Why: the frozen face layer (face_overlap) enumerates faces on the
RAW backing at native scale. E12's sourcing pulled full-resolution
originals — photo-bank-bldg at 10016x8011 (80 MP), the reserve
pyramid map at 65 MP, the double eagle at 49 MP — and a native
YuNet pass on an 80 MP frame allocates several GB, OOM-killing
still_preflight on this VM (three kills, RSS 73 MB -> 6.1 GB in
~30 s at the face layer's start). E11's backings were moderate
LOC scans and fit.

A 1920x1080 frame never samples more than ~3264 px across (the
deepest move is a 1.7 zoom), so a 4096 px ceiling keeps full
headroom while making the native detection pass fit in memory.
All geometry in the pool (face boxes, focals) is relative and is
unchanged by a uniform downscale. DOCUMENT assets are excluded
on principle — they are the episode's evidence pages and none is
large enough to matter (the three FedAct pages are 11 MP).

Originals are preserved under scenes/assets-original/ before any
file is rewritten. JPEG re-encode at quality 92.
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

SCENES = Path(__file__).resolve().parent.parent
ASSETS = SCENES / "assets"
BACKUP = SCENES / "assets-original"
CEILING = 4096

pool = json.loads(
    (Path.home() / "workspace/studio-work/kit-wt-e12/docs/ledger/"
     "task/e12-jekyll-island/pool.json").read_text())["assets"]

done = []
for aid, entry in pool.items():
    if entry["content_class"] == "document":
        continue
    path = ASSETS / entry["file"]
    with Image.open(path) as im:
        w, h = im.width, im.height
        if max(w, h) <= CEILING:
            continue
        BACKUP.mkdir(exist_ok=True)
        backup = BACKUP / entry["file"]
        if not backup.exists():
            shutil.copy2(path, backup)
        scale = CEILING / max(w, h)
        nw, nh = round(w * scale), round(h * scale)
        out = im.convert("RGB").resize((nw, nh), Image.LANCZOS)
        out.save(path, quality=92)
        done.append((aid, entry["file"], (w, h), (nw, nh)))

for row in done:
    print("capped", row)
print(f"{len(done)} assets capped at {CEILING}px; originals in "
      f"{BACKUP}")
