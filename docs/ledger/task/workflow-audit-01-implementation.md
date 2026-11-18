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
- Baseline: kit deps installed from front-requirements.lock + test extras into an
  external target dir (pip, recorded under F3); default suite baseline run started.

## Results

(to be filled per item with fresh test output and merge commits)
