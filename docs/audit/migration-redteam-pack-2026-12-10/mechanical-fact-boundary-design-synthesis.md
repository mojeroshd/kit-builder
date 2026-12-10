> Historical record: migration red-team evidence pack, 2026-12-10; active rules are in docs/RULES.md.

# Mechanical Fact Boundary design — coordinator synthesis, 2026-12-09

Source: ~/workspace/user/files/Mechanical-Fact-Boundary-Classification-Conversion-Design.md
(pinned at main @ d858c1c; read in full.)

## What the design establishes

- All 44 attestation rules classified. Pure HUMAN: only T1, T3, T4, M2.
  The rest are MECHANICAL or MIXED with a mechanical prerequisite.
- Conversion order (damage × cheapness): X5 exact-quote substring (25),
  then X3 number→ledger, T5 catalogue, V3 narration-hash→TTS, P2 channel
  token (all 20). Check designs given for all five.

## Sharpest finding (C2/C3) — deletions before conversions

X1 still sits in ATTESTATION_RULES although A4 machine-enforces it
(landed in fix round 2). The same pattern is claimed for D4, D5, V4, V6,
F1, F4, P7 — already machine-enforced, yet the gate may still demand the
declaration line beside the check. That is exactly the "never keep both"
violation. FIRST implementation step in the between-episodes round:
read episode_state.py's stage_rule_errors assembly and verify, rule by
rule, which attestation lines are still demanded beside an existing
machine check; delete those from ATTESTATION_RULES with standing tests
through the real stage-record path. Deletion before any new check is
built.

## Implementation notes (verify before building — designer's UNVERIFIEDs)

- Quote plan: in our packets it is structured (quotes-plan.json, e.g.
  E16: 2 QuoteCards bound to C17/C18) — X5's prerequisite is met; the
  designer's schema worry does not apply, verify on the E16 packet.
- Claim ledger: claim-ledger.csv + narration-claims.md + spoken-figures.json
  already bind narration figures at text_lock (A4 proof, 0 violations on
  E16). X3's conversion must first measure what spoken-figures/A4 already
  cover; build only the missing half (narration-text scan vs ledger).
- X7/V7 are one rule at two stages — one shared check, not two.
- F5 is unclassifiable until the episode's production-start commit is a
  recorded stage field; add that field definition to the round's scope.

## Sequencing

Lands in the between-episodes round after E16 closes, together with:
yield-ledger writer, authority transfer, structured-kind stamp fix +
adversarial corpus. Order inside the round: (1) attestation deletions
beside existing machine checks; (2) X5 conversion; (3) X3 remainder;
(4) T5/V3/P2 field comparisons; (5) F5 start-commit field.
