# Craft reading route

## Goal

Route each Kit Builder step to its existing craft guides without restating them, and link the same table from the advisor entry point.

## Plan

- Check each target and the Studio Visual direction row.
- Add the routing table and advisor link; leave Studio unchanged.
- Run docs tests and the applicable merge checks against the same main baseline.

## Completed

- Confirmed the linked files, the standing-goal heading, and the Visual direction row exist.
- Confirmed Studio AGENTS.md already says to read that row before design or render work.
- Reused the existing guides and catalog; no guide contents were copied.
- `test_rules_docs.py`: 12 tests, OK. Targeted path, heading and Studio row checks: PASS.
- Default acceptance: 873 tests, 0 failures, 0 errors, 37/37 suites; offline handoff comparison PASS.
- Same-main baseline `c38017f25a956193e608ea739c1bd7b249d01e87` and task extended: each ran 1513 tests, 2 failures and 88 errors; 90 failure identities each, no new or removed identities. Selected counts matched.
- Experience-journal search found L213 and L263, but neither records step-specific routing for writing guides.

## Resume here

- Branch: `task/craft-reading-route`. Routing commit `e5ebb117febd9671eeca49c93c0bd2cb52908534`; lesson commit `933d988e9b1343f801ea1462b7b66162c558cd4e`; the commit containing this resume update is the current branch tip.
- Fresh checks on saved tip `a989d37be47f3486c7258ca628ec7c883dfa0499`: default acceptance 873 run, 0 failures, 0 errors, 0 skipped, 37/37 suites and offline handoff comparison PASS; docs test 12 passed. Same-main `c38017f25a956193e608ea739c1bd7b249d01e87` and task extended each ran 1513 tests, 2 failures, 88 errors, 0 skipped; 90 suite-qualified failure identities each, 0 new and 0 removed, with selected counts matching. The 90 remain known debt.
- This ledger update changes the tip. Rerun final-tip default acceptance and extended comparison against fresh same main; verify remote heads, then merge only if the 2026-11-10 criteria pass. After merge, wait for the Studio availability report; do not begin other work. Do not redo the already-pushed routing or lesson.
- Resume uses the standing routine authorization in DECISIONS 2026-11-11; no episode restore, provider call, gate approval or publication is implied.
- Open owner decisions: Studio availability for QUESTION_R4 remains pending; Text Lock, its fresh provider consent and publication remain unapproved. Do not send rejected QUESTION_R1 to Studio.
- No episode project was restored or modified during this docs task, so no new project checkpoint was created. The previously verified private project checkpoint is `CHECKPOINT_FRONT_RUN-20261110-first-real-episode-2008-e1_draft_c599ed1e84f4d4f8.zip`, SHA-256 `9cad10e668bfcceb42f4c4415c3369145a2de1f18c37a606f780b68012378459`; its bound `RESEARCH_DB_1d739eaa719bc1b12d4a.zip` has SHA-256 `08d70f55cfee2f75f525c4db11cb21eb5314454f5fde85ea5f51083db7136a53`. Both were reported verified in the preceding episode handoff and belong to private release `project-RUN-20261110-first-real-episode-2008-e1`.
- In a fresh sandbox reattach the owner-provided `Token.txt` for the existing authorized bootstrap; no other file needs reattachment for this docs task. The episode handoff has the private checkpoint and bound archive; restore per RUNBOOK only if the project is missing or fails verification.