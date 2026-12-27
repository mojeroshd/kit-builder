#!/usr/bin/env python3
"""E30 delivery spec from narration.md. Respellings delivery-only."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e30-ponzi"
text = (PKT / "narration.md").read_text()
p1, p2 = text.split("#[SEAM")
def clean(s):
    s = re.sub(r"^#.*$", "", s, flags=re.M)
    return re.sub(r"\s+", " ", s).strip()
parts = [clean(p1), clean(p2.split("]", 1)[1])]
RESPELL = [("In 1920,", "In nineteen twenty,"), ("50% returns in 45 days", "fifty percent returns in forty-five days"),
           ("$20 million", "twenty million dollars"), ("Ponzi", "Pont-see"), ("coupons", "koo-ponz"), ("Coupons", "Koo-ponz"), ("coupon", "koo-pon"), ("Zarossi", "Zah-ross-ee"), ("Grozier", "Groh-zee-ay"),
           ("McMasters", "Mc-Masters"), ("Lugo", "Loo-go"), ("arbitrage", "ar-bi-trahzh"),
           ("Hanover", "Han-o-ver"), ("Barron", "Bar-on"), ("withdrawals", "with-draw-als"), ("Pride", "Pryde"), ("insolvent", "in-sol-vent")]
# r3 audio fix: reviewers heard could->to / would->will (reduced vowels).
# Phonetic respelling forces the full vowel; captions stay locked text.
RESPELL += [(r"\bcould\b", "kud"), (r"\bwould\b", "wud")]
spec = {"parts": []}
for i, part in enumerate(parts, 1):
    d = part
    for a, b in RESPELL: d = re.sub(a, b, d) if a.startswith(r"\b") else d.replace(a, b)
    spec["parts"].append({"part": i, "delivery": d, "words": len(part.split())})
    print(i, len(part.split()), "words", len(d), "chars")
out = ROOT / "runtime/e30/voice/spec.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(spec, indent=1) + "\n")
print(out)
