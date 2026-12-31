#!/usr/bin/env python3
"""E38 delivery spec from narration.md (96 numbered cues, split 48/48).
Respellings delivery-only; captions/alignment stay locked text."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e38-ftx"
text = (PKT / "narration.md").read_text()
p1 = text.split("## PART 1", 1)[1].split("## SEAM", 1)[0]
p2 = text.split("## PART 2", 1)[1]
def clean(s):
    lines = [l for l in s.splitlines() if not l.startswith("#") and not l.startswith("[")]
    return re.sub(r"\s+", " ", " ".join(lines)).strip()
parts = [clean(p1), clean(p2)]
# Delivery-only respellings for names TTS commonly mangles.
RESPELL = [("Bankman-Fried", "BANK-man-FREED"), ("Alameda", "al-uh-MEE-duh"),
           ("Ellison", "ELL-uh-son"), ("Changpeng Zhao", "CHAHNG-puhng JOW"),
           ("in a vault", "in uh VAULT"), ("liability", "LY-uh-BIL-uh-tee"),
           ("Binance", "BY-nance"), ("Sequoia", "suh-KWOY-uh"),
           ("Temasek", "TEM-uh-sek"), ("Anthropic", "an-THROP-ik"),
           ("Nishad", "nee-SHAHD"), ("Salame", "suh-LAH-may"),
           ("CoinDesk", "Coin Desk"), ("fiat", "FEE-at"),
           ("118%", "118 percent"), ("July 2026", "July twenty twenty-six"),
           ("FTX's own token", "the company's own token"),
           ("That stake converted", "That holding converted"),
           ("prices recovered", "prices bounced back")]
spec = {"parts": []}
for i, part in enumerate(parts, 1):
    d = part
    for a, b in RESPELL:
        d = re.sub(a, b, d) if a.startswith(r"\b") else d.replace(a, b)
    assert "[" not in d and "#" not in d, d[:200]
    spec["parts"].append({"part": i, "delivery": d, "words": len(part.split())})
    print(i, len(part.split()), "words", len(d), "chars")
    print("  head:", d[:140]); print("  tail:", d[-140:])
out = ROOT / "runtime/e38/voice/spec.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(spec, indent=1) + "\n"); print(out)
