# Routine production: five approval gates — part 1

Step: PROJECT.md Stage 5, routine production: fewer owner stops only with a safe design (L202).
Reuse: owner decision; `docs/RULES.md` C16, C17, K06, C15/C30; `docs/RUNBOOK.md`; `docs/ledger/task/owner-stops.md`; `front_safety.py`, `front_cli.py`, `front_audio.py`; external audit finding 1; historical `origin/task/content-approvals` and L202/L203/L205. No episode branch changes.

Goal: a safe exact-input-bound five-gate model, then a separately pushed root-surface consolidation; preserve frozen EP2 behavior, free-tier limits and independently witnessed inputs.

## Baseline and plan

- Fresh canonical checkout `/data/kit-stage5-workspace/kit-sandbox/kit-builder`; main `647ca4087d752d2225ebc0fdce42432dca304bba`. Bootstrap succeeded in a fresh workspace after a restored older workspace referred to a missing mount. Branch `task/routine-five-gates-part1` created from and pushed at main before modification. The 1929 research branch is untouched.
- First map the current scopes and authoritative hashes; recover useful ideas from the prior unmerged branch only after verifying their completeness and EP2 isolation; require changed approved input to be rejected before execution. Perform root cleanup as the separate second part and preserve all history.
- Current Phase 1 flow has four separately scoped Text Lock, audio-plan, listening and export approvals. The requested overall target has five owner gates: topic/research selection, Text Lock, listening, final-video acceptance and public publication. They are not directly equivalent counts: topic and final/public decisions lie outside the four Phase 1 scopes.

## Stop — rule-authority conflict

`C16` requires actual-message evidence and fresh consent after restore; `C17` separately protects data-processing approvals; the present `K06` requires an approved audio plan. `C35` reserves permanent rule additions for the advisor. This prompt requests changing C16/C17/K06 but does not supply the advisor-authored exact replacement text. The requested standing-approval/no-stored-chat design cannot be implemented as current authority without resolving these constraints. No rule, gate, code, runtime state or plan has been altered.

The previous unmerged attempt has known incomplete hash witnesses and a post-lock visual-intent change that passed an audio-plan helper; see `origin/task/content-approvals` ledger and L205. Historical platform review blocked removing the restore-consent boundary and per-run request caps; retain those boundaries and do not treat the current request as permission to bypass them. The new request explicitly retains free-tier caps, but no compatible complete design has yet been tested. Documentation baseline: 12 tests, OK. No acceptance/extended comparison or EP2 rebuild was run for this documentation-only stop checkpoint; no merge.

## Resume here

The advisor has now supplied exact C16, C17 and K06 replacement text in the current task; the earlier missing-wording blocker is resolved. The separate recorded platform-review stop on removing post-restore consent remains unresolved: the prior ledger and L205 summarize the rejection but do not preserve its verbatim text. Obtain the exact review feedback and a reviewed compatible design before removing or bypassing that boundary; do not retry a blocked call in different wording. Keep actual messages private, retain code caps and do not fabricate approvals. Once resolved, implement and test part 1 with stale-input mutation tests including visual intent and EP2 comparison; merge under C40 only when complete, then do part 2. Do not touch `task/first-episode-1929-research`.

## Continuation baseline — 2026-11-09

- Restored from the remote at `a4b5cc44158f26055aa085ca4b855e2b2dcb50b1` into `/vercel/sandbox/data/kit-sandbox/kit-builder`; bootstrap succeeded, token owner-only and outside checkouts. The worktree was clean and the named branch matched the remote. No episode branch was checked out or changed.
- The advisor supplied verbatim rule replacements, superseding the missing-rule-text stop. The requested automatic post-restore execution without another consent encounters the separately recorded platform-review block in `origin/task/content-approvals` and L205. The previous record does not quote that particular review verbatim. Exact friction search for the ledger's recorded sentence returned `no prior friction match`; L202–L205 and L225 were checked. No blocked call was retried, no consent fabricated, and no rule, gate, production code or owner message was changed.
- Current baseline, not the requested implementation: documentation `Ran 12 tests ... OK`; default acceptance `ran=755 failures=0 errors=0 skipped=0 suites=33 suites_passed=33`; offline EP2 `PASS`, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes, 34 historical entries identical and 1 existing gap. Extended same-main comparison was not run.
- Counts are not comparable as a single total: four separate Phase 1 approvals remain today; the requested five gates span topic through publication. No after count or merge exists. Root tracked files unchanged: `.gitignore`, `AGENTS.md`, `APPROVALS.md`, `CHANNEL_CONCEPT_EN.txt`, `CURRENT_STATE.md`, `DISTRIBUTION.json`, `HANDOFF_SPEC.md`, `KB_PLAYBOOK.md`, `LESSONS.md`, `PROJECT.md`, `README.md`, `START.md`, `START_HERE.md`, `START_HERE_FA.md`, `STATUS.md`. Part 2 has not started.
