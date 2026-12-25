#!/usr/bin/env python3
"""E28 fix2 delivery spec from narration.md. Respellings (delivery only,
script text unchanged): Hull->Huhl, fell->fel, full->ful,
written->rit-ten, married->mare-eed, gate->gayt (lowered/small gate),
Brushaber->Brush-ay-ber, Ruml->Ruhm-uhl, Taft->Tafft."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
text = (PKT / "narration.md").read_text()
p1, p2 = text.split("#[SEAM")
def clean(s):
    s = re.sub(r"^#.*$", "", s, flags=re.M)
    s = re.sub(r"\s+", " ", s).strip()
    return s
parts = [clean(p1), clean(p2.split("]", 1)[1])]
RESPELL = [
    ("Cordell Hull", "Cordell Huhl"), ("Hull said", "Huhl said"),
    ("exemption fell", "exemption fel"), ("a full year", "a ful year"),
    ("was not written", "was not rit-ten"),
    ("married exemption", "mare-eed exemption"),
    ("married couple", "mare-eed couple"),
    ("lowered the gate", "lowered the gayt"),
    ("small gate", "small gayt"),
    ("Brushaber", "Brush-ay-ber"), ("Beardsley Ruml", "Beardsley Ruhm-uhl"),
    ("Howard Taft", "Howard Tafft"),
]
spec = {"parts": []}
for i, part in enumerate(parts, 1):
    d = part
    for a, b in RESPELL:
        d = d.replace(a, b)
    spec["parts"].append({"part": i, "delivery": d, "words": len(part.split())})
    print(i, len(part.split()), "words", len(d), "chars")
    for a, b in RESPELL:
        if b in d:
            print("  respell", a, "->", b)
out = ROOT / "runtime/e28/voice/spec-fix2.json"
out.write_text(json.dumps(spec, indent=1) + "\n")
print(out)
