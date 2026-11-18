# Workflow audit 01 — implementation of the owner-approved changes

Task branch: `task/workflow-audit-01-implementation` (kit-builder; Studio uses the same
branch name). Authorization: owner approved all ten recommended changes from
`docs/ledger/task/workflow-audit-01.md` plus the two minor fixes F12/F13, verbatim
«هر ۱۰ پیشنهاد رو تأیید می‌کنم، انجام بده» (2026-11-18), recorded in docs/DECISIONS.md
at main `5fb64c7`. F14 (retiring legacy dispatch) was NOT approved and is not touched.

Reuse: workflow audit 01 report (findings F1–F14, recommended steps 1–10);
scripts/bootstrap_sandbox.py; front_test_environment.probe_python_dependencies;
Studio lean-render preflight (episode_plan.py --shell).
Step: post-E2 workflow repair — implements the audit's recommended workflow.

## Plan (audit numbering; F3 first because it unblocks the test suites)

1. F3 / step 1 — environment manifest per repo + one verification command; bootstrap
   reproducible from a clean checkout.
2. F1 / step 4 — Studio inventory-first mechanical gate in prepare_episode + tests.
3. F2 / step 2 — consent survives restore (checkpoint carries epoch + consent under the
   existing bindings); rules text aligned with code.
4. Step 3 — Gate 1 topic candidates cite existing-inventory coverage (docs/template).
5. F4+F5 / step 5 — Studio full-set staging dry-run at sample time; bought plan checks
   unconditional for v31 plans.
6. F11 / step 7 — chunked full-render path documented/supported as the official path.
7. F6 / step 8 — one full-render approval rule (owner's 2026-11-18 model: full private
   render only with explicit permission; acceptance separate) in C17, S29,
   lean-render README, RUNBOOK Gate 4.
8. F8 / step 9 — Gate 5 publication step run once against the real E2 candidate,
   private draft only; outcome recorded here.
9. F7+F9 / step 10a — one status source; stale anchors fixed.
10. F10 / step 10b — single-agent language pass (docs/rules fully; code identifiers
    where safe, else scoped follow-up recorded).
11. F12 — consent 24 h expiry enforced in its verifier (or field removed).
12. F13 — front failure-log default moved outside any checkout.

Merge criteria (owner 2026-11-10): documentation check + default suite + task tests
pass; extended suite shows no NEW failures versus main. Kit merges before Studio (C41).

## Completed steps

- Orientation: RULES.md, AGENTS.md, audit report, pre-attempt checklist
  (L330–L333, friction 239–240) read. Kit main at `5fb64c7`; Studio E2 branch at
  `695bee3`, Studio main `9362e2f`.
- Environment baseline (F3 evidence): the default kit suite cannot start in the
  delivery sandbox as delivered (Python 3.12 only, root user, no /data). In the
  recorded environment (CPython 3.13.18 standalone, non-root user, deps installed
  from front-requirements.lock + the bootstrap extras incl. opencv, linked as
  test-deps) a clean main `5fb64c7` run passed in full: 754 ran, 0 failures,
  0 errors, 1 skipped, 36/36 suites, handoff comparison PASS. Two later mid-flight
  runs in a shared tree were contaminated by concurrent file copies and are NOT
  used as evidence; the merge gate uses a fresh clean pair (baseline vs result).

## Results

- **F12 (item 11) — done.** current_consent.verify() now rejects an expired
  record in 'dispatch' mode ('Expired current consent record; record a fresh
  current-chat consent'); 'evidence' mode still verifies historical records.
  The one contradicting test (test_expired_record_remains_historical_evidence_only)
  was updated to match its own name: relocation tolerance is asserted inside the
  validity window, expiry behaviour after it. Verified in the clean sandbox:
  fresh dispatch PASS, boundary second PASS, expired evidence PASS, expired
  dispatch rejected; test_front_route 23/23 OK at the time. Commit `5353452`.
- **F13 (item 12) — done.** front_cli.failure() default destination is now
  $XDG_STATE_HOME/kit-builder/FRONT_FAILURES.jsonl (fallback ~/.local/state),
  outside any checkout; the LEDGER_FRONT_FAILURE_LOG override is unchanged and
  stage_preflight's stray-file guard stays. New regression test
  test_failure_log_default_lives_outside_any_checkout. Commit `5353452`.
- **F3 kit half (item 1) — done.** scripts/environment-manifest.json records the
  interpreter (CPython 3.13, verified 3.13.18 standalone), the requirements lock
  + its SHA-256, the bootstrap extras, binaries, the non-root test requirement
  and the verified baseline; scripts/verify_environment.py checks all of it
  offline (positive run: all PASS; negative run on Python 3.12/root: FAIL with
  the exact gaps). Commit `6d8f633`. Studio half below.
- **F6 kit half (item 7) — done.** C17 no longer lists full renders as automatic
  and states the exception; S29 and RUNBOOK Gate 4 state the identical model:
  a full private render runs only with the owner's explicit permission, sample
  approval never authorizes it, full-video acceptance is a separate gate-4
  decision. Studio README half is in the Studio workstream. Commit `d75c976`.
- **F9 kit half (item 9) — done.** ADVISOR_HANDOFF code anchors no longer record
  head SHAs (they went stale silently); the linked main branches are
  authoritative. PROJECT.md and ADVISOR_HANDOFF E2 status updated to Gate 4
  complete + owner acceptance 2026-11-18, linking DECISIONS.md instead of
  restating it (C43). Commit `d75c976`. Studio CATALOG row below.
- **F7 (item 9) — done.** New TOOLCHAIN/SYSTEM/scripts/python/studio_status.py:
  STUDIO_STATUS.json is a sealed record bound to the project run_key (and, for
  visual_coverage, to the locked draft's recorded SHA-256), written by
  scripts/studio_status.py when a Studio step completes. front_route.evidence()
  now reads it for visual_coverage/storyboard/render/video_review/publication
  (fail closed on any doubt; legacy candidate-state path unchanged). Tests:
  test_front_route 25/25 OK in the clean sandbox, incl. tamper and wrong-run_key
  rejection and draft-binding; CLI smoke-tested on the ep2 fixture.
  Commit `be6f2a2`.
- **Step 3 (item 4) — done.** RUNBOOK Gate 1 topic-choice format now requires
  each candidate's brief to cite, alongside primary sources, what the existing
  asset inventory can illustrate. No new gate.
- **F8 (item 8) — done, fail-closed on a real defect.** publication_step.py was
  run once against the real E2 candidate (release
  test-e2-full-candidate-20261118-01; local package at
  runtime/e2/pieces/pkg/; authored metadata at runtime/e2/publication-authored.json,
  ledger extracted from the handoff itself). Chain results: handoff verification
  PASS (EXPORTED_WITH_GAPS, hash-bound); claim ledger equality PASS; SRT/checksum
  binding PASS; SRT word stream equals the locked narration exactly (1,333
  words); authored metadata validation PASS (run in-process after the fact).
  The step then failed closed at SRT timing validation: **cue 82 starts at
  00:07:06,666 while cue 81 ends at 00:07:06,667 — a 1 ms overlap at the
  chunk 5→6 seam (frame 12800), caused by independent rounding when the global
  SRT was assembled from per-chunk exports.** No draft was written. The accepted
  candidate package was not modified (episode work is out of scope); the fix
  belongs to the chunked-path SRT assembly (clamp each cue start to the previous
  cue end at seams) and is recorded here and in the completion report as a
  follow-up for the next episode's render round.
