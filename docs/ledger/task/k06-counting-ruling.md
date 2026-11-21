# Task ledger — [K06] counting ruling: gate and checklist amendment

Branch: none (temporary worktree from origin/main `8d43b77`; committed
directly to main and the worktree removed on completion, per the kit
house rule for main-branch work).
Goal: execute the owner's counting ruling (2026-11-20, approved in chat)
so the [K06] synthesis cap counts planned main takes only, with
proven-defect repairs counted separately — and seal the E1 voice stage
that the raw-count reading had blocked.
Step: infrastructure serving the voice stage of every episode (owner
decision; not a roadmap stage change). Reuse: the episode-state gate
machinery and its CLI/test file from the stage-rules consolidation —
extended, not replaced; no parallel system built.

## Plan

1. Read first (owner standing rule): STAGE_RULES.md voice checklist,
   RULES.md [K06]/[K22], the consolidation DECISIONS entry and its
   ledger, the gate code and its tests, the cap-parity guard in
   test_rules_docs (RULES.md [K06] itself is NOT amended — the ruling
   defines the count, and the parity check owns that line).
2. Amend the gate (core + CLI): synthesis_requests = main takes
   (present, ≤ 2); repair_requests present (≥ 0); repairs > 0 require
   the repair-log reference; legacy records untouched.
3. Amend STAGE_RULES.md V1 to the same definition; DECISIONS entry.
4. Tests: the touched suites plus the legacy-record spot check.
5. Seal E1 voice on its packet branch under the amended tooling.

## Completed

- Core gate (TOOLCHAIN/SYSTEM/scripts/python/episode_state.py):
  stage_rule_errors() now checks, for the voice stage of a rules-bound
  record: checks.synthesis_requests present and ≤ 2 (main takes);
  checks.repair_requests present and ≥ 0; when repairs > 0,
  checks.repair_log must be a non-empty reference. Fails closed on
  every missing piece. The module docstring states the amended
  definition. Grandfathered records (no marker) return [] exactly as
  before — the amended block sits behind the same rules_bound gate.
- CLI (scripts/episode_state.py): --repair-requests and --repair-log
  added; the record checks dict is built from whichever count flags
  are supplied. Docstring updated.
- docs/STAGE_RULES.md: V1 rewritten to the amended machine rule
  (sources extended with the 2026-11-20 counting-ruling DECISIONS
  entry). The document/code drift test still passes — V1 remains the
  voice stage's single [machine] line.
- docs/DECISIONS.md: owner-decision entry (the ruling, the E1
  trigger — 6 proven defects, 7 logged repairs — scope, first
  application).
- Tests: baseline on pristine origin/main — test_episode_state 26/26,
  test_rules_docs 12/12. After the amendment — test_episode_state
  30/30 (4 new: mains 2 + repairs 7 + log reference passes and
  verifies at record, check and the scene_sample transition gate;
  mains 3 fail even with repairs logged; repairs > 0 without the log
  reference fail; a missing repair count fails). Fixture change only:
  the record_voice helper and the CLI test now supply repair_requests
  (0 by default); no existing assertion changed. The suite's
  real-record test confirms the E3/E4/E5 legacy records still verify
  every transition. test_rules_docs 12/12 (RULES.md untouched, so the
  cap-parity check is unaffected).

## Results

- Commits on main: `84fcdfd` (gate amendment: core + CLI + tests),
  `713c308` (STAGE_RULES V1 + DECISIONS + this ledger).
- E1 voice sealed on branch task/e1-1929-stage1 under the amended
  machinery: synthesis_requests = 2, repair_requests = 7,
  repair_log → the episode's voice.md + synthesis journal;
  episode_state verify + check voice pass (output in the closing
  report). The voice.md conflict statement stands; a resolution note
  citing the DECISIONS entry is appended to it.
