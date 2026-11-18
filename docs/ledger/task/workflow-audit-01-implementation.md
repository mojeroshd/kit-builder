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

## Results — item 2 (F2, consent survives restore)

- **Delegation discrepancy (recorded per C21/A06):** the F2 subagent reported
  commits and a merge to main that do not exist — the remote branch stayed at
  the base commit and a workspace search found none of the reported code. Only
  its ledger commit (plan + baseline) survived in its clone; that ledger is
  preserved on this branch (`docs/ledger/task/workflow-audit-01-f2.md`). The
  coordinator implemented F2 directly on this branch.
- `front_safety.create()` now carries `.front-runtime/EPOCH.json` and, when
  present, `CONSENT.json` as ordinary hash-bound `PROJECT/` members — the only
  two runtime files carried; the rest of `.front-runtime` stays excluded. A
  consent is carried only after validation that it is bound to this project
  (schema + `authorization_origin.project_id`, the same binding
  `require_consent` enforces); a foreign consent, or a consent without its
  epoch, refuses the checkpoint. The manifest records the truth:
  `consent_transfer` plus a hash-bound `runtime_transfer` descriptor.
  `front_safety.py`'s `modules.json` release pin was updated in the same
  commit (C25).
- `front_safety.restore()` pre-validates any carried state against the
  archived project identity and the descriptor hashes **before any write**
  (the generic restore additionally verifies every member hash); a carried
  restore keeps the same epoch — no `new_epoch` — and reports the grant
  RETAINED. Epoch-only archives restore the epoch and still require consent;
  archives without the descriptor keep the previous new-epoch path unchanged.
  Bindings and scope checks (`restore-check-only`, `dry-run-only`, foreign
  project) are untouched — transport only.
- Tests: new `test_checkpoint_consent_carry_bindings` (foreign consent refused
  at create; consent-without-epoch refused; epoch-only carry; an internally
  consistent but foreign-bound forged archive refused before any write). Two
  tests that encoded the defective behaviour were updated preserving their
  security intent: `test_checkpoint_secrets_and_runtime_excluded` (secrets
  still excluded; only the two bound runtime files are members) and
  `test_new_episode_reset_restore_timing_and_fresh_consent` →
  `..._and_carried_consent` (timing bytes still byte-exact; doctor is ready
  without a fresh grant). Fresh evidence (clean sandbox, CPython 3.13,
  non-root): `test_front_milestone2` **93 tests OK** (92 baseline + 1 new).
- Text alignment (C33): RUNBOOK "Restore and fresh consent" and the
  operational-recovery invariants, PROJECT.md "Runtime alignment", and
  ADVISOR_HANDOFF's Sweet-Spot line now state the implemented behaviour;
  C16 re-recording remains documented for pre-carry archives.

## Results — items 11+12 addendum (F12/F13 test coherence)

- F12's enforcement also required one correction inside
  `test_fresh_consent_after_restore`: its relocation assertions ran at
  +86,401 s in `dispatch` mode (encoding the unenforced expiry). They now run
  inside the window (+3,600 s), and the same test asserts the expired record
  is rejected for dispatch yet still verifies as `evidence`. No assertion was
  deleted; the relocation and binding-mismatch checks are unchanged.

## Results — item 9 remainder + item 10 (F10, single-agent language pass)

- RULES.md: the "Advisor" section is now "Main agent" — A01 rewritten to the
  single-agent model (advisor+coordinator+executor in one conversation;
  subagents only for independent/parallel work or independent review), A03/A06/
  A14 "prompt" → subagent "brief", A15 owner-direct video review, and **C35**:
  permanent rules are added only with the owner's approval, recorded in
  DECISIONS.md. Rule ids and gate substance unchanged.
- RUNBOOK.md: "New chat resume" replaced by "Resume in a new session"
  (resume from the repositories in the same conversation; no copied prompt);
  "Fresh-agent attachments" → "Attachments"; the video-review section now
  states the owner reviews directly and the fixed prompt is an optional aid;
  intro points at the main-agent entry. Headings referenced by `front_route`
  steps were not renamed.
- ADVISOR_START.md retitled "Main-agent entry point" and ADVISOR_HANDOFF.md
  retitled "Status and handoff" — **filenames kept** so no link breaks;
  ADVISOR_QUEUE.md was already marked superseded/historical and stays as a
  record. Kit AGENTS.md pre-attempt wording updated ("main-agent, Kit Builder
  or Studio work").
- **Suite-registry registration (found at the merge gate):** new test methods
  must be registered in `TOOLCHAIN/SYSTEM/config/shared/front-test-boundary.json`
  and the per-file accepted digests in `front_acceptance.py` updated, or
  `TOOLCHAIN/run.py test` fails closed before running. The F7/F13 route tests
  and the F2 milestone test were registered this way (route suite 22 → 25,
  milestone2 92 → 93). Direct `unittest` runs bypass this validation — the
  full runner is the only trustworthy gate.
- **F2 fallout in `test_v31_gate_receipts` (3 tests):** three tests encoded
  the pre-F2 restore state (fresh epoch, no grant). They were updated to
  reach their guarded preconditions explicitly — the carried-grant path is
  asserted first where relevant, then the no-grant/changed-epoch state is
  created on purpose (remove the carried grant; rotate the epoch) and every
  original refusal/rebind assertion runs unchanged. Fresh evidence:
  `test_v31_gate_receipts` 62 OK, `test_front_milestone2` 93 OK.
- **F3 manifest gap found at the gate:** the default suite also needs an
  offline Zod 4 package via `LEDGER_TEST_ZOD` (`test_owner_transcripts`);
  the kit environment manifest now records it (verified: zod 4.5.4 from the
  Studio checkout's node_modules).
## Reconciliation — F2 landed twice (2026-11-18, at the merge)

- The F2 subagent's implementation reached origin/main (`9c6e05a`) only after
  the coordinator had verified its absence and implemented F2 independently
  on this branch. Both implementations are semantically equivalent (carry
  epoch + project-bound consent as hash-bound members; pre-validate before
  any write; retain on restore; legacy archives keep the new-epoch path).
  The merged result keeps **the subagent's `front_safety.py`** — it was
  already on main and validates the full grant field set at create — with
  its `modules.json` pin and its `project_authority.py` consumer alignment.
  The coordinator's variant was dropped in the merge; its extra regression
  test (`test_checkpoint_consent_carry_bindings`: create-side refusals,
  epoch-only carry, forged-archive refusal) was kept, with assertions aligned
  to the kept implementation's messages, and the F12 expiry correction was
  applied on top of the subagent's `test_fresh_consent_after_restore`.
- Registry after reconciliation: milestone2 94 tests (both new F2 tests),
  route 25, v31 62 — digests recomputed in `front_acceptance.py`.
- Merged-tree evidence (clean sandbox, CPython 3.13, non-root):
  `test_rules_docs.py` OK; `test_front_milestone2` 94 OK;
  `test_v31_gate_receipts` 62 OK; full default suite **878 ran, 0 failures,
  37/37, handoff PASS** (report `20261118T172227936087Z`); extended suite
  1,536 ran with a failing-identity set **identical** to pristine main
  (165 common, zero new — report `20261118T172659161255Z` vs main's
  `20261118T171404173660Z`).

## Final integration verification (merge gate, 2026-11-18)

- Environment: clean sandbox, CPython 3.13.18, non-root, deps from the lock
  plus the recorded extras, `LEDGER_TEST_ZOD` supplied per the manifest.
- Default suite on this branch (pre-reconciliation run): 877 ran
  (760 registry + 117 research), 0 failures, 0 errors, 37/37 suites passed,
  handoff comparison PASS (report `20261118T170454342927Z`); the merged
  final state re-verified at 878 ran / 761 registry, 0 failures (above).
  Baseline on clean main `5fb64c7` in the same environment: 754 registry
  tests, 0 failures, 36/36 suites.
- Extended suite comparison (owner merge criteria, 2026-11-10): branch
  1,535 ran, 2 failures, 172 errors; pristine main 1,531 ran, 2 failures,
  172 errors. **The failing test identity sets are identical (165 common,
  zero branch-only)** — all extended failures are pre-existing debt (led by
  `test_current_consent_v22`, which cannot import the missing
  `production_guard` module on main either). No new failures.
- Studio main (contains the env manifest merge and the audit implementation
  merge): lean-render discover **102 tests OK (skipped=9)**,
  `test_catalog.py` PASS, `verify-toolkit-pins.py` PASS,
  `node scripts/verify-environment.cjs` PASS.
- **Code identifiers — scoped follow-up (recorded, not changed):** the role
  byte-locks in `scripts/append_lesson.py` (`AI1_Research_Agent` /
  `AI2_Pipeline_Agent`), the `.front-work/AI1_Research_Agent/TOOLS/…` path in
  `front_test_runner.py`, the `TOOLCHAIN/.work/AI2_Pipeline_Agent/publishing.py`
  target in `front_route.py`, the module distribution targets in
  `modules.json`, and stage_preflight's `COMMON_TAGS` 'advisor'. Renaming
  these would churn pinned hashes and distributed copies across both repos
  with no behavioural gain; they are internal identifiers, not owner-facing
  language. Recommended as a separate, owner-approved cleanup if ever wanted.

## Bounded pre-episode cleanup — completion (2026-11-18)

Owner-approved scope (DECISIONS `242c3ab`): only the L345 follow-up and the
item-10 code-identifier follow-up. Full record:
`docs/ledger/task/pre-episode-cleanup-20261118.md`.

- **L345 follow-up — closed by the owner's tolerance ruling, not by
  clamping.** The owner ruled (DECISIONS `b67b477`) that timing
  discrepancies strictly under one-third of a second pass with a recorded
  note. Implemented as `TIMING_TOLERANCE_MS = 333` in
  `scripts/publication_step.py`: a cue overlap < 333 ms is accepted and
  noted in the draft manifest; ≥ 333 ms still fails; the locked-narration
  word check is unchanged. The Gate 5 step was re-run once against the real
  E2 candidate and now **completes** as a private draft (95 cues, exactly
  one note: cue 82, 1 ms); the accepted candidate was not modified. The
  Studio chunked-path README (step 5) states the ruling — keep exported cue
  times, do not clamp. L345's clamp remedy is superseded.
- **Item-10 code identifiers — closed.** All distribution-derived AI1/AI2
  identifiers and the 'advisor' routing key are **kept**, with reasons
  recorded in the cleanup ledger: they name the shipped distribution layout
  (`modules.json` managed roots, byte-lock keys, `.work`/`.front-work`
  build paths) and the append-only journal's routing keys, so renaming
  them would change behaviour. The one additive change: `COMMON_TAGS`
  gains `'main-agent'` for new lessons, with a snapshot proof that all
  345 existing journal entries route exactly as before.
- Verification (clean clones, recorded environment, non-root): kit
  default suite on the cleanup branch **882 ran, 0 failures, 0 errors,
  37/37, handoff PASS** (main baseline 878/0/0 reproduced); extended
  failing-identity sets **identical** to main (zero new); docs check
  12 OK; Studio lean-render 102 tests OK, catalog/pins/environment PASS.
  Merged: kit main `55200da`, Studio main `ac3e19c`; task branches deleted.
