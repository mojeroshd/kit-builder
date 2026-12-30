#!/usr/bin/env python3
"""E37 delivery spec from narration.md (96 numbered cues, split 48/48).
Respellings delivery-only; captions/alignment stay locked text."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e37-bernie-madoff"
text = (PKT / "narration.md").read_text()
p1 = text.split("## PART 1", 1)[1].split("## SEAM", 1)[0]
p2 = text.split("## PART 2", 1)[1]
def clean(s):
    lines = [l for l in s.splitlines() if not l.startswith("#") and not l.startswith("[")]
    return re.sub(r"\s+", " ", " ".join(lines)).strip()
parts = [clean(p1), clean(p2)]
# Attempt 2 respellings: ASR attempt 1 swallowed $90.75 phrase,
# "thousand"/"sixty" (cue 025) and "thirty" (cue 084), heard
# trap->track, own steel->won't steal, Sherron->Sharon, Dynegy->DY Energy.
RESPELL = [("Madoff", "MAY-doff"), ("Picard", "pick-ARD"), ("Markopolos", "mar-KOP-oh-loss"),
           ("DiPascali", "dee-puh-SKAH-lee"), ("Bonventre", "bon-VEN-tray"),
           ("Bongiorno", "bon-JOR-no"), ("Crupi", "KROO-pee"), ("Friehling", "FREE-ling"),
           ("Picower", "PICK-ow-er"), ("SIPC", "S I P C"), ("JPMorgan", "J P Morgan"), ("Nasdaq", "NAZ-dak"),
           ("sixty-four point eight billion", "64.8 billion"), ("twenty point three billion", "20.3 billion"), ("two point two billion", "2.2 billion"),
           ("fifteen point five billion", "15.5 billion"), ("seven point two billion", "7.2 billion"),
           ("one point seven billion", "1.7 billion"), ("four point three billion", "4.3 billion"),
           ("seventy-two point eight percent", "72.8 percent"), ("ninety-three point seven percent", "93.7 percent"),
           ("one hundred fifty years", "150 years"), ("one hundred twenty-seven countries", "127 countries"),
           (r"\bcould\b", "kud"), (r"\bwould\b", "wud")]
spec = {"parts": []}
for i, part in enumerate(parts, 1):
    d = part
    for a, b in RESPELL:
        d = re.sub(a, b, d) if a.startswith(r"\b") else d.replace(a, b)
    assert "[" not in d and "#" not in d, d[:200]
    spec["parts"].append({"part": i, "delivery": d, "words": len(part.split())})
    print(i, len(part.split()), "words", len(d), "chars")
    print("  head:", d[:140]); print("  tail:", d[-140:])
out = ROOT / "runtime/e37/voice/spec.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(spec, indent=1) + "\n"); print(out)
