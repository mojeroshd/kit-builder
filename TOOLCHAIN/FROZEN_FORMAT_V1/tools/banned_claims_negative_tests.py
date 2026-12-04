#!/usr/bin/env python3
"""ROOT-FIX BATCH 2, ITEM 2 — banned-claims scan: planted-
defect proofs (standing rule: every successful attack
becomes a standing test).

Episodes have carried prose banned lists for several
episodes (E14's gate1-verification.md section 5, B1-B9:
"over 500 banks failed", "the Dow fell 24%", "$65M
reserve", ...). Nothing scanned for them; a banned string
typed into narration or an on-screen field passed every
gate. The packet now carries banned-claims.json — the
structured form defined in validate_shotlist.check_banned_
claims — bound by hash through the text-lock evidence map,
and the validator scans the sealed narration, the cue
texts and every shot's props strings against it.

Proofs:
  PLANTED ASSERTION: a narration containing "Over 500
    banks failed in 1893." against E14's list -> FAIL (B1).
  PLANTED ON-SCREEN: a shot prop displaying "THE DOW FELL
    24%" -> FAIL (B5).
  E14's REAL NARRATION + REAL SHOTLIST (fixtures copied
    verbatim from the episode/e14 packet) -> PASS,
    including the Break passage that names the 500-banks
    myth to refute it ("will tell you that 500 banks
    failed. The record does not say that.") — the
    refutation marker guards it.
  THE SAME SENTENCE WITHOUT ITS MARKER: "500 banks
    failed." bare -> FAIL (the guard is the marker, not
    the topic).
  MISSAPEN FILE: a patterns entry with no match phrase
    -> the loader refuses (fail closed).

Usage: python3 tools/banned_claims_negative_tests.py
Exit 0 when every expectation holds.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import validate_shotlist as vs  # noqa: E402

FAILURES = []


def expect(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}"
          f"{' — ' + detail if detail else ''}")
    if not cond:
        FAILURES.append(name)


class V:
    def __init__(self):
        self.items = []
        self.incomplete = []

    def add(self, msg):
        self.items.append(msg)

    def add_incomplete(self, msg):
        self.incomplete.append(msg)


FIX = HERE / "banned_claims_fixtures"
patterns = vs.load_banned_claims(FIX / "e14-banned-claims.json")
expect("E14 banned list loads", len(patterns) >= 10,
       f"{len(patterns)} patterns")

# Planted assertion in narration.
v = V()
vs.check_banned_claims(
    v, [("narration",
         "The panic deepened. Over 500 banks failed in "
         "1893, and the country reeled.")], patterns)
expect("planted 'Over 500 banks failed' narration FAILs",
       len(v.items) >= 1
       and all("B1" in i for i in v.items),
       "; ".join(v.items))

# Planted assertion on screen.
v = V()
vs.check_banned_claims(
    v, [("E14_XX", "THE DOW FELL 24% THAT DAY")], patterns)
expect("planted on-screen 'THE DOW FELL 24%' FAILs",
       len(v.items) == 1 and "B5" in v.items[0],
       "; ".join(v.items))

# The refutation sentence with its marker stripped.
v = V()
vs.check_banned_claims(
    v, [("narration", "500 banks failed.")], patterns)
expect("bare '500 banks failed.' (no refutation marker) "
       "FAILs", len(v.items) == 1 and "B1" in v.items[0],
       "; ".join(v.items))

# E14's real narration + real shotlist: clean.
narration = (FIX / "e14-narration.md").read_text()
shotlist = json.loads((FIX / "e14-shotlist.json").read_text())
sources = [("narration", narration)]
for s in shotlist["shots"]:
    strings = []
    vs._prop_strings(s.get("props") or {}, strings)
    for t in strings:
        sources.append((s.get("shot_id") or "shot", t))
v = V()
vs.check_banned_claims(v, sources, patterns)
expect("E14's real narration + shotlist PASS the scan "
       "(the refutation passage is guarded by its marker)",
       not v.items, "; ".join(v.items[:3]))

# Misshapen file: fail closed.
bad = Path(FIX / "bad-banned.json")
bad.write_text(json.dumps({"patterns": [{"id": "BX"}]}))
try:
    vs.load_banned_claims(bad)
    expect("misshapen banned file is refused", False,
           "loader returned")
except ValueError:
    expect("misshapen banned file is refused", True)
bad.unlink()

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
print("all banned-claims expectations hold")
