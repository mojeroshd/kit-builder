> Historical record: ML.ai fix-program verification pack, 2026-12-10; active rules are in docs/RULES.md.

# Face/zoom authority calibration — executed 2026-12-10 (owner order, workstream 11, Fixer I)

Question: may `face_overlap` and `zoom_framing_check` be promoted from
advisory to blocking from E18/E19? Lean-contract rules: a new check
shadows two episodes before blocking; a check that fails a shipped,
owner-approved episode is miscalibrated and stays advisory.

## Shadow episodes served

Both layers have been executed-and-reported, never blocking, since the
lean release contract of 2026-12-06 (`ADVISORY_LAYERS` in
`TOOLCHAIN/FROZEN_FORMAT_V1/tools/lean_contract.py`; registry entries
`layer.face_overlap` / `layer.zoom_framing`, role `advisory`,
`blocks_today: False`). Episodes served in that state: E15 (first packet
to reach the layers; face 57 findings, zoom 17 violations — DECISIONS
2026-12-06), E16, E17. That is three episodes, past the two-episode
shadow minimum. Shadow time is therefore NOT the blocker; calibration is.

## Calibration on the shipped, owner-approved packets (executed)

The sealed preflight records are the executed runs of these exact checks
over the shipped packets. The check code has not changed since those
runs: last change to `zoom_framing_check.py` is 8405b70d (2026-12-06),
to `face_overlap.py` ad282c61 (2026-12-05) — both before the E16/E17
records below, so the recorded verdicts are the current code's verdicts
at main 5c6eaf89. Re-validated 2026-12-10 with the current
`lean_contract.advisory_marking`: both layers FAIL with a valid advisory
marking on both episodes.

E16 (`e16-black-friday/build/preflight-record.json`, created
2026-12-09T13:04:54Z; owner watched the corrected film and ordered it
published as-is, 2026-12-09):

- face_overlap: FAIL — 67 findings over 24 shots
  (landmark-eye 24, area 35, unregistered-face 4, other 4).
- zoom_framing: FAIL — 47 violations over 22 shots, 23 engaged
  (EYE_TARGET 17, FACE_OUT_OF_FRAME 12, START_FACE_FILL 8,
  END_FACE_FILL 7, EYE_TARGET_UNREACHABLE 3).

E17 (`e17-panic-1837/build/preflight-record.json`, created
2026-12-10T02:09:22Z; owner watched in full, approved, ordered scheduled
as-is, 2026-12-10):

- face_overlap: FAIL — 108 findings over 22 shots
  (landmark-eye 52, area 50, unregistered-face 1, other 5;
  E17_53 alone carries 42).
- zoom_framing: FAIL — 28 violations over 13 shots, 13 engaged
  (FACE_OUT_OF_FRAME 10, EYE_TARGET 7, EYE_TARGET_UNREACHABLE 4,
  EYE_OUT_OF_FRAME 4, START_FACE_FILL 2, END_FACE_FILL 1).

## Reading

The owner-found defect classes are real and inside these findings
(E16 portrait zooms aimed at photo centre, not eyes; E17 number plates
over portrait mouths/chins, worst Biddle ~9:00). But the layers also
fail, wholesale, the very cuts the owner approved: E17 was built with
eye-aimed camera paths and still draws 28 zoom violations; one
KineticStatement shot (E17_53) draws 42 face findings. Promoting either
layer to blocking today would have refused both owner-approved films.
By the contract's own definition both layers are miscalibrated as
whole-layer gates. The yield ledger (`docs/ledger/yield-ledger.md`)
records 0 reconciled runs, so there is also no confirmed-catch evidence
to weigh against the false-fail flood.

## Verdict

Advisory stands for both layers. No promotion from E18/E19. Recorded in
DECISIONS 2026-12-10 with the promotion evidence required:

1. Per-rule precision audit: adjudicate every finding class against the
   owner-approved E16/E17 frames (true defect vs acceptable framing),
   recalibrate or scope the rules that flood (EYE_TARGET_UNREACHABLE is
   a design verdict, not a defect; crowd/statement carriers need their
   own scoping, as gate fix round 9 began).
2. The recalibrated layer then shadows two further episodes with zero
   false fails on the owner-approved cut.
3. Confirmed catches recorded in the yield ledger (human-confirmed,
   per its rules) during that shadow.
Only then promotion, per layer or per rule — whichever the evidence
supports.
