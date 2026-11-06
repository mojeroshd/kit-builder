# Advisor status

Status and ordered open list only. Active rules: `docs/RULES.md`. Lessons: `TOOLCHAIN/RULES/experience-journal.jsonl`.

## 6. RIGHT NOW

### 5. Exact current state (2026-11-06)

- Goal: a simple, repeatable kit. Complete one thin end-to-end rehearsal first, then improve one thing per round. Individual episodes are not the priority.
- Rehearsal 01: **COMPLETE end to end** on 2026-11-06. The owner still needs to watch and listen to the test release; completion is not public-publication approval.
- Kit Builder main at the 2026-11-06 snapshot, before this documentation update, `b60f4d2`: minimal seven-member v3 handoff contract, verifier and dispatcher `front_handoff_verify.py`, and exporter with scope-explicit `handoff-export-v3` consent. Private pre-release `rehearsal-01-handoff-v3` uses pin `904c31d`, `HANDOFF_V3.zip` (2,508,874 bytes), 9 shots, 0 gaps, `EXPORTED`; v2 is frozen. The authoritative size and SHA-256 are in `docs/BASELINES.md` at the pin.
- Studio main `027adc2` (status supplied by the owner; not independently rechecked in this documentation-only task): v3 intake, version-aware staging, per-handoff plan `plans/rehearsal-01/SHOTS.json` through one resolver, text-only shots in every visual-type switch, and a strict v3 evidence rule. Private pre-release `test-rehearsal-01`: 52.07 s, 1,562 frames, 2,256,913 bytes, SHA-256 `c0e77427...0e07` (abbreviated); full frame gate PASS at unchanged thresholds; 143 tests OK. Consult the release for the complete hash.

### 6. Do this now, in order

1. The owner watches and listens to `test-rehearsal-01` and lists what bothers them.
2. Friction round, one item per task: exporter CLI shows `--ledger` as optional although it is required for the rehearsal project; failed front doctor writes `TimeLedger_CHANNEL/AUDIO_POLICY.json`; Studio `npm ci` reports 12 high vulnerabilities; `HANDOFF_SPEC.md` title still says v2; narration-caption reading time is not gated (B2_C2 is 3 frames under the formula).
3. Rehearsal 02: take a new short topic through the same path.
