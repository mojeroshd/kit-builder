#!/usr/bin/env python3
"""Negative tests for fix round 2 (library v2.9) — the
word-sync items of the harvest-7 consolidated scope:

  item 5 (audit-3 #7 / audit-5 D-3): a split-form carry left
  pending at the end of a shot is a violation — display
  "bank" against spoken "bankers" (and "could" against
  "couldn't") as the shot's LAST word used to pass, because
  the carry was never flushed after the token loop.
  item 22 (audit-3 #13): timing corrections validate every
  "old" value against the RAW atoms and reject duplicate
  indices — a chained second correction (1.0 -> 1.5 -> 1.9)
  used to validate against the already-mutated atom.
  item 18 (audit-5 D-2/D-5): audit() records how many
  statements of each mode it SAW; a mode whose branch ran
  for fewer shots than the data holds is a checker failure,
  never a silent success.

Run: python3 tools/fix2_wordsync_negative_tests.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import word_sync_audit as wsa  # noqa: E402

FAILS = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def shot(text, ats, start=0.0, end=6.0):
    toks = text.split()
    return {"shot_id": "S1", "start": start, "end": end,
            "template": "KineticStatement",
            "props": {"statement": {
                "text": text,
                "words": [{"text": t, "at": a}
                          for t, a in zip(toks, ats)]}}}


def asr(*atoms):
    return [{"word": w, "start": s, "end": e} for w, s, e in atoms]


# --- item 5: terminal split-form carry -----------------------
_, problems, _ = wsa.pair_shot(
    shot("The bank", [0.1, 1.0]),
    asr(("The", 0.1, 0.4), ("bankers", 1.0, 1.6)))
expect("fix2 #7 terminal prefix: 'bank' vs spoken 'bankers' fails",
       len(problems) > 0, str(problems))

_, problems, _ = wsa.pair_shot(
    shot("He could", [0.1, 1.0]),
    asr(("He", 0.1, 0.3), ("couldn't", 1.0, 1.5)))
expect("fix2 #7 terminal prefix: 'could' vs spoken \"couldn't\" fails",
       len(problems) > 0, str(problems))

_, problems, _ = wsa.pair_shot(
    shot("The bank held", [0.1, 1.0, 2.0]),
    asr(("The", 0.1, 0.4), ("bankers", 1.0, 1.6),
        ("held", 2.0, 2.4)))
expect("fix2 #7 mid-shot prefix still fails (control)",
       len(problems) > 0, str(problems))

_, problems, _ = wsa.pair_shot(
    shot("once mighty", [0.1, 0.5]),
    asr(("once-mighty", 0.1, 0.9)))
expect("fix2 #7 legitimate split form across tokens passes",
       problems == [], str(problems))

_, problems, _ = wsa.pair_shot(
    shot("The bank", [0.1, 1.0]),
    asr(("The", 0.1, 0.4), ("bank", 1.0, 1.4)))
expect("fix2 #7 exact terminal word passes (control)",
       problems == [], str(problems))

# --- item 22: timing corrections are two-pass ----------------
ATOMS = [{"word": "a", "start": 1.0, "end": 1.4},
         {"word": "b", "start": 2.0, "end": 2.4}]


def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


expect("fix2 #13 chained correction (old vs mutated atom) rejected",
       raises(lambda: wsa.apply_timing_corrections(ATOMS, [
           {"index": 0, "word": "a", "old_start": 1.0,
            "new_start": 1.5},
           {"index": 0, "word": "a", "old_start": 1.5,
            "new_start": 1.9}])))
expect("fix2 #13 duplicate correction index rejected",
       raises(lambda: wsa.apply_timing_corrections(ATOMS, [
           {"index": 0, "word": "a", "old_start": 1.0,
            "new_start": 1.5},
           {"index": 0, "word": "a", "old_start": 1.0,
            "new_start": 1.6}])))
out = wsa.apply_timing_corrections(ATOMS, [
    {"index": 0, "word": "a", "old_start": 1.0, "new_start": 0.5}])
expect("fix2 #13 honest single correction still applies",
       out[0]["word"] == "a" and out[0]["start"] == 0.5,
       str(out))

# --- item 18: audit() seen-counts -----------------------------
GSHOT = {"shot_id": "G1", "start": 0.0, "end": 6.0,
         "template": "KineticStatement",
         "props": {"statement": {
             "text": "The vault was full",
             "groups": [{"text": "The vault", "at": 0.1},
                        {"text": "was full", "at": 1.0}]}}}
violations, stats = wsa.audit(
    {"shots": [GSHOT]},
    asr(("The", 0.1, 0.3), ("vault", 0.35, 0.7),
        ("was", 1.0, 1.2), ("full", 1.25, 1.6)),
    0.05, 0.20)
expect("fix2 item18 groups statement audited clean (control)",
       violations == [] and stats["groups_checked"] == 2,
       f"{violations} {stats}")
expect("fix2 item18 audit records seen counts per mode",
       stats.get("groups_mode_seen") == 1
       and stats.get("words_mode_seen") == 0, str(stats))

print(f"fix2_wordsync_negative_tests: "
      f"{'FAIL ' + str(len(FAILS)) if FAILS else 'PASS'}")
sys.exit(1 if FAILS else 0)
