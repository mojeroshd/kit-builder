#!/usr/bin/env python3
"""E31 delivery spec from narration.md. Respellings delivery-only."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e31-plaza-accord"
text = (PKT / "narration.md").read_text()
p1, p2 = text.split("#[SEAM")
def clean(s):
    s = re.sub(r"^#.*$", "", s, flags=re.M)
    return re.sub(r"\s+", " ", s).strip()
parts = [clean(p1), clean(p2.split("]", 1)[1])]
RESPELL = [("Takeshita","tah-keh-SHEE-tah"),("Nakasone","Nah-kah-soh-neh"),("Volcker","Vol-ker"),("communiqué","kom-yoo-nih-KAY"),("Nikkei","Nee-KAY"),("Bundesbank","BOON-des-bahnk"),("Louvre","LOOV-ruh")]
# r3 audio fix: reviewers heard could->to / would->will (reduced vowels).
# Phonetic respelling forces the full vowel; captions stay locked text.
RESPELL += [(r"\bcould\b", "kud"), (r"\bwould\b", "wud")]
spec = {"parts": []}
for i, part in enumerate(parts, 1):
    d = part
    for a, b in RESPELL: d = re.sub(a, b, d) if a.startswith(r"\b") else d.replace(a, b)
    spec["parts"].append({"part": i, "delivery": d, "words": len(part.split())})
    print(i, len(part.split()), "words", len(d), "chars")
out = ROOT / "runtime/e31/voice/spec.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(spec, indent=1) + "\n")
print(out)
