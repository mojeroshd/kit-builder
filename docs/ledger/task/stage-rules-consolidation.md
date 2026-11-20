# Task ledger — stage-rules consolidation and gate enforcement

Branch: `task/stage-rules-consolidation` (temporary worktree from origin/main
`01dfbb6`; merged to main and removed on completion).
Goal: execute the owner's approved root-cause fix (2026-11-20) so stage hard
rules no longer depend on an agent remembering to read them.
Step: infrastructure for every roadmap stage (owner-approved in chat; not a
roadmap stage change). Reuse: the existing episode-state gate machinery
(2026-11-19 stage-gate decision), its CLI and its test file — extended, not
replaced; no parallel system built.

## Plan

1. Inventory the standing rules (RULES.md, CHANNEL.md, DECISIONS.md, RUNBOOK.md,
   TOOLCHAIN/RULES, the gate code) before designing anything (read-first rule).
2. Write docs/STAGE_RULES.md: one checklist per stage, one line per rule, source
   cited; duplicates collapsed; contradictions reported, not resolved.
3. Extend the episode-state gate: voice synthesis-request count as a machine
   check ([K06]); attestation blocks for the rest; legacy records grandfathered.
4. Register the new doc in the docs-test classification map; DECISIONS entry;
   AGENTS.md pointer beside the read-first rule.
5. Tests: touched suites, then the default acceptance.

## Completed

- Inventory done. Per-stage counts: topic 4, comparison 3, text 5, voice 7
  (1 machine + 6 attested), scene design/samples 12, full render 6,
  publication 7 — 44 checklist rules.
- Duplicates collapsed (homes): synthesis cap ×4, flat voice ×3,
  render-after-sample ×4, competitor comparison ×4, title/thumbnail ×3,
  captions SRT ×3.
- Contradictions recorded in the DECISIONS entry (CHANNEL.md owner-approval
  sentence; thumbnail-policy.md self-contradiction; RUNBOOK route-at-a-glance
  owner stops) — none rewritten here.
- docs/STAGE_RULES.md created; classified ('rules') in
  TOOLCHAIN/tests/test_rules_docs.py.
- Core gate (TOOLCHAIN/SYSTEM/scripts/python/episode_state.py): RULES_MARKER
  stamped at record creation; stage_rule_errors() (voice count present and
  ≤ 2; attestation set exact, `na` needs a reason); record_stage fails closed
  on a bound record; verify_previous enforces the previous stage's rules;
  verify_stage() added. CLI: `check` subcommand; record gains
  --synthesis-requests and --attestations. Legacy records (no marker) verify
  exactly as before; supplying checks/attestations on a legacy record opts it
  in from that stage.
- Baseline before changes: test_episode_state.py 14/14 OK;
  test_rules_docs.py 11/12 — one pre-existing failure on main:
  active_cap_literal_errors flagged docs/RUNBOOK.md:549 ("at most 5 generate
  requests", Gemini QC paragraph). Fixed by rewording that line to name the
  code as the budget's home (meaning unchanged).
- After changes: test_episode_state.py 26/26 OK (12 new: cap fail-closed,
  attestation completeness, resealed-violation blocked at verify, legacy
  grandfathering, the real E3/E4/E5 records verifying every transition,
  document/code drift check, CLI record+check). test_rules_docs.py 12/12 OK.
- Environment note: this VM has no /data, so scripts/bootstrap_sandbox.py
  cannot run; the worktree's test-deps was symlinked to the main clone's
  bootstrapped test-deps (the recorded kit-fix-01 remedy), PYTHONUSERBASE
  pointed at it. stage_preflight remains diagnostic-only here, as before.

## Results

- Commits: c0879dd (gate enforcement), 3e210dd (checklist + DECISIONS +
  pointer + this ledger), 5dd29b0 (RUNBOOK reword).
- Full default acceptance (`TOOLCHAIN/run.py test`), same-environment
  comparison against a pristine origin/main worktree: baseline ran 769,
  failures 2, errors 62, suites 28/38; this branch ran 769, failures 1,
  errors 62, suites 29/38. The only suite-level difference is
  test_rules_docs (1 failure → 0, the fixed cap-literal line). The 62 errors
  are identical in both runs — pre-existing in this VM (no /data workspace;
  the front suites expect it) and untouched by this change. The touched-area
  suites are green standalone: test_episode_state 26/26,
  test_rules_docs 12/12, test_publication_step 35/35,
  test_stage_preflight 21/21.
