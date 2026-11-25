#!/usr/bin/env python3
"""Negative tests for fix round 2 (library v2.9) — item 17
(harvest-7 audit-4 F5/F6, audit-3 #12's proofing half):

proof_narration used to FAIL OPEN: without pyspellchecker
it skipped the dictionary check and printed PROOF PASS;
capitalized unknowns were notes, not violations; the
legitimate doubled words "had had" / "that that" were
false-flagged; and the British map lacked the double-l
forms. The dictionary is now a vendored wordlist the repo
carries (proof_wordlist_en.txt.gz); a dictionary that
cannot be loaded is a violation, never a pass.

Run: python3 tools/fix2_proof_negative_tests.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import proof_narration as pn  # noqa: E402

FAILS = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


v, _ = pn.proof("The defenses held through the winter.", set())
expect("fix2 F5 clean narration passes with vendored dictionary",
       v == [], str(v))
v, _ = pn.proof("He travelled north and cancelled the meeting.",
                set())
expect("fix2 F5 double-l British forms flagged",
       any("travelled" in x for x in v)
       and any("cancelled" in x for x in v), str(v))
v, _ = pn.proof("He had had enough, and the clerk said that "
                "that was final.", set())
expect("fix2 F6 legitimate doubled words pass",
       not any("doubled" in x for x in v), str(v))
v, _ = pn.proof("The the bank held.", set())
expect("fix2 F6 real doubled word still flagged",
       any("doubled" in x for x in v), str(v))
v, _ = pn.proof("The Zxqvian bank held the gold.", set())
expect("fix2 F5 capitalized unknown is a violation, not a note",
       any("Zxqvian" in x for x in v), str(v))
v, _ = pn.proof("Duer held the gold.", {"duer"})
expect("fix2 F5 allowlisted proper noun passes",
       v == [], str(v))

# Missing dictionary: fail closed.
saved = pn._DICTIONARY
try:
    pn._DICTIONARY = False
    v, _ = pn.proof("The defenses held through the winter.",
                    set())
    expect("fix2 F5 unloadable dictionary fails closed",
           any("dictionary" in x for x in v), str(v))
finally:
    pn._DICTIONARY = saved

print(f"fix2_proof_negative_tests: "
      f"{'FAIL ' + str(len(FAILS)) if FAILS else 'PASS'}")
sys.exit(1 if FAILS else 0)
