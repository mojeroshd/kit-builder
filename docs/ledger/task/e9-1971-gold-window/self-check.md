# Episode 9 — Checkpoint B duration-plan audit (independent)

Auditor: independent reviewer (did not author the narration or
the plan). Date: 2026-11-24. This file is the independent
Checkpoint B audit of `01_SCRIPT.duration-plan.json` required
by `TOOLCHAIN/RULES/story_craft.md` (v17) and
`ADAPTIVE_DURATION.md`: local structural readiness is not
semantic approval, so the plan's bindings, budget and
justifications were re-derived and read, not merely checked
for presence. The story-craft review sheet is `review.md`.
Nothing in this audit seals a stage; the text lock itself is
the coordinator's step.

Materials: `01_SCRIPT.md`, `01_SCRIPT.duration-plan.json`,
`narration.md`, `narration-map.csv`, `claim-ledger.csv`, and
the repo records for the pacing basis (E7 and E8
`full-render-record.json` in `docs/ledger/task/`).

## 1. Binding — the plan binds this script, and this plan

- `duration_plan_sha256`, recomputed by the auditor from the
  file's bytes: **d8d6952cdc10a12544c39e4de3194a9e96927c2c130724a4cffb81ea68c8ab82**
  — the value this audit binds.
- `script_content_sha256`: the plan records `be3d6161…`;
  the auditor's own SHA-256 of `01_SCRIPT.md` is
  `be3d61613caeadb1d658577d04ddc7de3ebb5698f8831f010c529ca4e0d240c2`
  — identical.
- `spoken_sha256`: verified through the repo's own tooling.
  The auditor ran the production validator
  (`TOOLCHAIN/SYSTEM/scripts/python/adaptive_duration.py plan`)
  on the bound script; it recomputes the parser fingerprint
  and the content hash and returned
  **ADAPTIVE_PLAN_STRUCTURALLY_READY** with
  `plan_sha256` = d8d6952c… (above), spoken words **1,532**.
- Spoken identity independently confirmed: the narration
  map's 108 sentences, concatenated, are byte-identical
  (after whitespace normalisation) to the spoken body of
  `narration.md` and to the `01_SCRIPT.md` transcripts —
  zero drift across the three records of the text.

## 2. Budget completeness — every beat justified, holds and ending counted

All eight beats carry a `question`, a `new_understanding`
and a `loss_if_removed` — the validator refuses empty fields,
and the auditor read them: each is specific to this story,
not boilerplate (B4's loss names the causal answer itself;
B7's loss names the episode's unkept promise; B5's loss names
the beat that distinguishes this telling from all three
competitor treatments). Beat order in the plan matches the
script's beat order (validator-enforced).

Word counts: the plan's per-beat `spoken_words`
(95 / 72 / 169 / 330 / 160 / 245 / 236 / 225 = 1,532) match
the production parser's counts of the actual script —
confirmed by the validator, which recomputes them from the
script and refuses a mismatch. (The auditor's whitespace
count of the map sentences gives 159 for B5 against the
parser's 160 — the parser counts "U.S." in the Triffin
quotation as two words; the parser is the governing counter
and the plan agrees with it.)

Holds: exactly two non-overlap holds are budgeted — B4,
**4 s**, to read the completed two-lines chart and the
closing count; B7, **3 s**, to read the filled Ledger card —
each with a stated comprehension purpose; all other beats
carry 0 with the reason recorded (continuous narration;
sentence pauses live inside the pacing band and are not
double-counted). Ending: **ending_seconds 5**, with
`ending_purpose` stating the non-narrated end card is
budgeted once here and the spoken close sits inside B8 —
B8's own `hold_purpose` confirms it is not double-counted.
Total non-speech budget: 12 s. The validator's computed
windows: narration **[547.7, 600.0] s**, final (with ending)
**[552.7, 605.0] s**.

## 3. Class and rate basis — recomputed, real

**Position "reference".** The validator computes the class
from the budget, not from the plan's say-so: midpoint of the
final window = (552.7 + 605.0) / 2 = **578.9 s**, inside the
540–600 s reference — the plan's declared `position` matches
the computed class, and its `runtime_reason` claim of a
"budget midpoint of about 579 s" is exact. The
`scope_split_decision` was read and holds: one promise, one
causal chain; the aftermath is a coda inside the same
promise, and the 1933 seizure is explicitly kept on the bench
as a different promise rather than split off. The
`editorial_checks` (compression loss, redundancy removed,
visual vs spoken) are recorded and consistent with the
packet: the two deliberate repetitions the plan declares
(the $34.3B figure as measurement in B4 and as the payers'
holding in B7; "claims outgrew the gold" as mechanism and as
prophecy) are the two that occur in the text.

**Rate basis — both figures recomputed from repo records.**
The plan's pacing basis cites the channel's two most recent
delivered masters, same flat voice and pipeline:

- E7 (SS Central America): this repo's E7
  `full-render-record.json` records
  `narration_master_duration_s` = **599.32** ✓. At the
  plan's stated 1,628 parser words: 1628 / 599.32 × 60 =
  **163.0 wpm** ✓.
- E8 (Panic of 1792): this repo's E8
  `full-render-record.json` records
  `narration_master_duration_s` = **616.76** ✓ (also its
  `duration_s` 616.766667). At the plan's stated 1,685
  parser words: 1685 / 616.76 × 60 = **163.9 wpm** ✓.

The plan's band, 155–170 wpm, brackets both measurements and
sits inside the central advisory band (110–170 in
LIMITS.json) — the validator required no deviation reason.
Robustness: the word counts are the production parser's
spoken-word counts; on the most conservative alternative
count for E8 (the packet's 1,660 whitespace words) the rate
is 161.5 wpm, still inside the band, so the budget does not
depend on the counting convention. `time_stretch` and
`padding` are both false (validator-enforced), and the plan's
`limitations` state honestly what this is: a pre-audio
estimate extrapolated from E7/E8, with the actual decoded
master governing later under the v17 deviation rule; the
holds and ending are budgeted, not yet implemented in a
timeline.

## 4. Verdict: **PASS**

The plan binds the exact script by content hash and spoken
fingerprint (repo validator: ADAPTIVE_PLAN_STRUCTURALLY_READY,
plan_sha256 d8d6952c…); every beat carries its new
understanding and loss-if-removed; the two holds and the
ending are counted once each; the "reference" class is the
computed class, justified by content rather than by the
clock; and the rate basis is real — both master durations
verified against the episodes' own records in this repo, both
rates recomputing to the plan's stated figures.

**Bound: duration_plan_sha256
d8d6952cdc10a12544c39e4de3194a9e96927c2c130724a4cffb81ea68c8ab82.**

*End of Checkpoint B audit.*
