#!/usr/bin/env python3
"""E35 delivery spec from narration.md. Respellings delivery-only;
captions/alignment stay locked text. E35 packet format: intro before
## PART 1 is not spoken; [CUE:]/[SEAM:] lines are production cues."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e35-social-security"
text = (PKT / "narration.md").read_text()
p1 = text.split("## PART 1", 1)[1].split("## SEAM", 1)[0]
p2 = text.split("## PART 2", 1)[1]
def clean(s):
    lines = [l for l in s.splitlines()
             if not l.startswith("#") and not l.startswith("[")]
    return re.sub(r"\s+", " ", " ".join(lines)).strip()
parts = [clean(p1), clean(p2)]
# Hook digits spoken in full; names pinned. Delivery only.
RESPELL = [("In 1940,", "In nineteen forty,"),
           ("$24.75", "twenty-four dollars and seventy-five cents"),
           ("Ida", "EYE-duh"), ("Fuller", "FULL-er"),
           ("Ludlow", "LUD-loh"), ("actuary", "AK-choo-air-ee")]
# E34 r3 lesson: reduced vowels heard could->to / would->will;
# phonetic respelling forces the full vowel.
RESPELL += [(r"\bcould\b", "kud"), (r"\bwould\b", "wud")]
spec = {"parts": []}
for i, part in enumerate(parts, 1):
    d = part
    for a, b in RESPELL:
        d = re.sub(a, b, d) if a.startswith(r"\b") else d.replace(a, b)
    assert "[" not in d and "#" not in d and "$" not in d, d[:200]
    spec["parts"].append({"part": i, "delivery": d,
                          "words": len(part.split())})
    print(i, len(part.split()), "words", len(d), "chars")
    print("  head:", d[:160])
    print("  tail:", d[-160:])
out = ROOT / "runtime/e35/voice/spec.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(spec, indent=1) + "\n")
print(out)
