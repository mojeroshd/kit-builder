#!/usr/bin/env python3
"""v2.10 fix round (task/v210-fix3) — word-sync regressions.

A1 (harvest-8 F1): the terminal-carry remainder check keyed on
the ASR atom's END sitting within 0.05 s of the shot end, so the
common Whisper case — a padded atom end past the shot end —
silently passed a display that ends mid-word. The verdict must
key on the atom having STARTED inside the shot (its head was
consumed by this shot's pairing), never on the padded end.

D5 (lab F-SYNC-1): a spelled-out decade in the locked text
("nineteen seventies") could not pair with the digit atom
("1970s") — expand_atom returned the digit string itself.

D6 (lab F-SYNC-2): the canonical number expansion omits the
British conjunction, so a locked "seven hundred and two" could
never pair against the folded ASR atom "$702" — the spoken
"and" had no form to pair with.

D7 (lab F-SYNC-3): the full-consumption boundary exemption was
measured from the frame-quantized shot end instead of the cue
end; LAB_007's article began 0.09 s before the cue boundary and
missed the exemption by 0.003 s. pair_shot now measures from
shot["cue_end"] when the caller supplies it (audit() takes a
cue_ends map; still_preflight and the CLI pass the cue sheet).

v2.11 (Class F, items 23/25; adjudication §14): the boundary
exemption D7 tuned is DELETED and the cue end's authority over
the scan with it — the scan runs to the shot end
unconditionally, and boundary shapes like LAB_007's article
and the split cue's next-shot word are now FINDINGS for
triage, not silent exemptions (a sub-atom tail near the cut
rode the same exemption to a full pass: Hark F13). The four
D7 exemption expectations below are re-shaped accordingly
(CE-8F-2): the shapes, stamps and cue bindings are unchanged;
what changed is the verdict the brief now requires.

Run: python3 TOOLCHAIN/FROZEN_FORMAT_V1/tools/\
fix3_wordsync_negative_tests.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import word_sync_audit as wsa  # noqa: E402

FAILS = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def shot(text, ats, start=0.0, end=6.0, cue_end=None):
    toks = text.split()
    s = {"shot_id": "S1", "start": start, "end": end,
         "template": "KineticStatement",
         "props": {"statement": {"mode": "words", "text": text,
                                 "words": [{"text": t, "at": a}
                                           for t, a in
                                           zip(toks, ats)]}}}
    if cue_end is not None:
        s["cue_end"] = cue_end
    return s


def asr(*atoms):
    return [{"word": w, "start": s, "end": e} for w, s, e in atoms]


# --- A1: the carry verdict must not depend on the padded end --
# ML.ai's exact repro shape: shot 0-6s shows "The bank", the ASR
# atom is "bankers". Ends 6.2 / 6.06 (padded past the shot end)
# passed silently at v2.9; 5.9 fired. All three must fire now.
for end in (6.2, 6.06, 5.9):
    _, problems, _ = wsa.pair_shot(
        shot("The bank", [0.1, 1.0]),
        asr(("The", 0.1, 0.4), ("bankers", 1.0, end)))
    check(f"A1 carry fires with atom end {end}",
          any("not fully shown" in p for p in problems),
          str(problems))

# A1 guard: the full word shown pairs clean at any atom end.
for end in (6.2, 5.9):
    _, problems, _ = wsa.pair_shot(
        shot("The bankers", [0.1, 1.0]),
        asr(("The", 0.1, 0.4), ("bankers", 1.0, end)))
    check(f"A1 full word shown, atom end {end}", problems == [],
          str(problems))

# A1 guard: a legitimate split form still passes (fix2 pin):
# one atom's forms split across two display tokens in one shot.
_, problems, _ = wsa.pair_shot(
    shot("once mighty", [0.1, 0.5]),
    asr(("once-mighty", 0.1, 0.9)))
check("A1 legitimate split form still passes",
      problems == [], str(problems))

# --- D5: decades pair in both directions -----------------------
check("D5 expand_atom('1970s') is the spoken decade",
      wsa.expand_atom("1970s") == ["nineteen", "seventies"],
      str(wsa.expand_atom("1970s")))
check("D5 expand_atom('1850s')",
      wsa.expand_atom("1850s") == ["eighteen", "fifties"],
      str(wsa.expand_atom("1850s")))
_, problems, _ = wsa.pair_shot(
    shot("the nineteen seventies", [0.1, 0.5, 0.9]),
    asr(("the", 0.1, 0.3), ("1970s", 0.5, 1.3)))
check("D5 spelled decade pairs with the digit atom",
      problems == [], str(problems))
_, problems, _ = wsa.pair_shot(
    shot("the 1970s came", [0.1, 0.5, 1.4]),
    asr(("the", 0.1, 0.3), ("nineteen", 0.5, 0.9),
        ("seventies", 0.95, 1.35), ("came", 1.4, 1.7)))
check("D5 digit decade pairs with spelled ASR atoms",
      problems == [], str(problems))
# A decade atom must not swallow a following plain token.
_, problems, _ = wsa.pair_shot(
    shot("the nineteen seventies ended", [0.1, 0.5, 0.9, 1.4]),
    asr(("the", 0.1, 0.3), ("1970s", 0.5, 1.3),
        ("ended", 1.4, 1.8)))
check("D5 decade pairing consumes exactly two forms",
      problems == [], str(problems))

# --- D6: the conjunction pairs ---------------------------------
pairs, problems, _ = wsa.pair_shot(
    shot("owed seven hundred and two million",
         [0.1, 0.4, 0.7, 1.0, 1.3, 1.8]),
    asr(("owed", 0.1, 0.35), ("$702", 0.4, 1.6),
        ("million", 1.65, 2.0)))
check("D6 'seven hundred and two' pairs with $702",
      problems == [], str(problems))
check("D6 the conjunction token itself is paired",
      any(p["token"] == "and" and p["onset"] is not None
          and not p.get("failed") for p in pairs), str(pairs))
# The no-conjunction text still pairs (canonical form first).
_, problems, _ = wsa.pair_shot(
    shot("owed seven hundred two million",
         [0.1, 0.4, 0.7, 1.0, 1.5]),
    asr(("owed", 0.1, 0.35), ("$702", 0.4, 1.6),
        ("million", 1.65, 2.0)))
check("D6 conjunction-free text still pairs",
      problems == [], str(problems))
# An ASR stream that itself carries the 'and' atom still pairs
# (the pre-existing route — the ride must not shadow it).
_, problems, _ = wsa.pair_shot(
    shot("seven hundred and two", [0.1, 0.4, 0.7, 1.0]),
    asr(("seven", 0.1, 0.35), ("hundred", 0.4, 0.65),
        ("and", 0.7, 0.85), ("two", 0.9, 1.2)))
check("D6 explicit ASR 'and' atom still pairs",
      problems == [], str(problems))
# A stray 'and' NOT inside a number phrase must still fail:
# 'and' between two number words that are not one number (the
# next ASR form is not a number continuation).
_, problems, _ = wsa.pair_shot(
    shot("two and two", [0.1, 0.5, 0.9]),
    asr(("two", 0.1, 0.4), ("came", 0.5, 0.8),
        ("two", 0.9, 1.2)))
check("D6 non-number 'and' is not excused",
      problems != [], str(problems))
# The numeric display token gains the conjunction variant.
check("D6 expand_variants('$702') carries the 'and' form",
      ["seven", "hundred", "and", "two"]
      in wsa.expand_variants("$702"),
      str(wsa.expand_variants("$702")))

# --- D7/F: the exemption reference was the cue end (v2.10);
# v2.11 Class F deleted the exemption — the scan runs to the
# shot end and the shapes below are findings (CE-8F-2) --------
# LAB_007's shape: shot end (frame-quantized) 22.9333, cue end
# 22.92; the next sentence's article starts at 22.83 — 0.09 s
# before the cue boundary, 0.1033 s before the shot end.
lab_atoms = asr(("silver", 20.0, 20.5), ("fell", 20.6, 21.0),
                ("the", 22.83, 22.95))
lab_shot = shot("silver fell", [1.0, 1.6], start=19.0,
                end=22.9333)
_, problems, _ = wsa.pair_shot(lab_shot, lab_atoms)
check("D7 without a cue end the LAB_007 shape still flags "
      "(pre-fix behaviour preserved)",
      any("not shown on screen" in p for p in problems),
      str(problems))
lab_shot_cue = shot("silver fell", [1.0, 1.6], start=19.0,
                    end=22.9333, cue_end=22.92)
_, problems, _ = wsa.pair_shot(lab_shot_cue, lab_atoms)
check("F (CE-8F-2) with the cue end the LAB_007 shape is a "
      "finding — the exemption is deleted (v2.11, Class F)",
      any("not shown on screen" in p for p in problems),
      str(problems))
# The split-cue shape (E9 back-test catch): E9_49/E9_50 share
# cue E9_104, whose span ends at 552.161 — AFTER E9_49's own
# end (548.2667). The next shot's first word ("The", of the
# quote E9_50 shows) starts 0.007 s before E9_49's end. The
# reference is the EARLIER of cue end and shot end, so the
# shared cue must not extend this shot's responsibility:
# no leftover violation. (The uncapped cue-end reference
# flagged "the dollar is" as omitted speech on sealed E9
# data — a false positive the back-test caught.)
split_atoms = asr(("history", 543.37, 543.6),
                  ("puts", 543.7, 544.0),
                  ("the", 548.26, 548.4),
                  ("dollar", 548.4, 548.66))
split_shot = shot("history puts", [0.0, 0.33], start=543.37,
                  end=548.2667, cue_end=552.161)
_, problems, _ = wsa.pair_shot(split_shot, split_atoms)
check("F (CE-8F-2) split cue: the next shot's first word "
      "starting before the cut is a finding for triage, "
      "not a silent exemption (v2.11, Class F)",
      any("not shown on screen" in p for p in problems),
      str(problems))
mid_atoms = asr(("history", 543.37, 543.6),
                ("puts", 543.7, 544.0),
                ("silently", 546.0, 546.4))
_, problems, _ = wsa.pair_shot(split_shot, mid_atoms)
check("D7 split cue: a genuinely omitted mid-shot word "
      "still flags",
      any("not shown on screen" in p for p in problems),
      str(problems))
# audit() threads a cue_ends map (cue id -> span end) onto the
# shots it audits; the shot names its cues via narration.
shotlist = {"shots": [dict(lab_shot, narration={"cue_ids": [7]})]}
violations, _stats = wsa.audit(shotlist, lab_atoms, 0.05, 0.20,
                               cue_ends={7: 22.92})
check("F (CE-8F-2) audit(cue_ends=...) no longer exempts "
      "via the shot's last cue — the scan runs to the shot "
      "end (v2.11, Class F)",
      any("not shown on screen" in v for v in violations),
      str(violations))
violations, _stats = wsa.audit(shotlist, lab_atoms, 0.05, 0.20)
check("D7 audit() without cue ends keeps the strict reference",
      any("not shown on screen" in v for v in violations),
      str(violations))
# The singular narration.cue_id shape resolves the same way.
shotlist1 = {"shots": [dict(lab_shot, narration={"cue_id": 7})]}
violations, _stats = wsa.audit(shotlist1, lab_atoms, 0.05, 0.20,
                               cue_ends={7: 22.92})
check("F (CE-8F-2) singular cue_id no longer exempts either "
      "— cue authority over the scan is deleted",
      any("not shown on screen" in v for v in violations),
      str(violations))

print()
if FAILS:
    print(f"{len(FAILS)} FAILING: {FAILS}")
    sys.exit(1)
print("ALL PASS")
