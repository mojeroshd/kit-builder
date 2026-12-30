#!/usr/bin/env python3
"""E36 delivery spec from narration.md (96 numbered cues, split 48/48).
Respellings delivery-only; captions/alignment stay locked text."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e36-enron"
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
RESPELL = [("401(k)", "four-oh-one-kay"), ("LJM1", "el-jay-em one"),
           ("LJM2", "el-jay-em two"), ("Chewco", "choo-KOH"),
           ("Fastow", "FAST-oh"), ("Dynegy", "DINE-uh-jee"),
           ("Sarbanes-Oxley", "sar-BAYNZ OX-lee"), ("Hewitt", "HYOO-it"),
           ("Sherron", "shuh-RON"), ("Andersen", "AND-er-sen"),
           ("The trap was built", "The TRAP was built"),
           ("You own steel", "You own STEEL"),
           ("ninety dollars and seventy-five cents", "90 dollars and 75 cents"),
           ("twenty thousand people", "20,000 people"),
           ("more than sixty billion dollars", "more than 60 billion dollars"),
           ("at least thirty million dollars", "at least 30 million dollars"),
           ("eighty-nine percent", "89 percent"),
           ("about one hundred billion dollars in revenue", "about $100 billion in revenue"),
           ("roughly twenty thousand people", "roughly 20 thousand people"),
           ("more than 60 billion dollars", "more than $60 billion"),
           ("at least 30 million dollars", "at least $30 million"),
           ("not all forced buyers", "not all FORCED BUY-ers"),
           ("three percent of the equity", "3 percent of the equity"),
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
out = ROOT / "runtime/e36/voice/spec.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(spec, indent=1) + "\n"); print(out)
