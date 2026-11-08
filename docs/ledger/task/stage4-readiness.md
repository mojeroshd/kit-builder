# Stage 4 readiness dry run

Step: PROJECT.md Stage 4 preparation: owner-requested fixture-only readiness dry run.
Reuse: `docs/RUNBOOK.md`, Rehearsal 03 research/audio-plan/handoff ledgers, comment route `4ead6d3`, friction log, `docs/ledger/task/cleanup-inventory.md`; Studio catalog and owner-locked `test-rehearsal-03-audio2`.

## Goal and scope

Assess the whole Phase 1 route from a fresh canonical scratch project through a v3.1 handoff using fixture providers, record observed file reads/execution, identify technical blockers and batch real owner decisions. No quota-consuming provider calls, public release, rule/gate changes, or modifications of EP2 or accepted releases. Fixture data must never be represented as real research, consent or owner listening. The runbook specifically requires actual, scoped owner messages even for scratch projects; existing isolated offline test fixtures may simulate responses only as tests, not as genuine project approval. Any inaccessible production step remains not run instead of bypassing a gate.

## Baseline and verified status

Kit Builder main `ddcfc86`; pushed `task/stage4-readiness` before work. Studio origin/main `cb3e1de` records owner acceptance of audio2 at `7b3ffbe`. GitHub release `test-rehearsal-03-audio2`: private repository, prerelease true, draft false, target `f8a044893a8cc8d82dc0748f3ae8b772561cab6e`, 21 assets. Studio ledger records final −14.12 LUFS and −1.39 dBTP; accepted video stream was preserved rather than rerendered. This task did not render or listen to it. Earlier map3 acceptance remains historical; publication is not approved.

## Resume here

Status update and roadmap preparation are the first step. Documentation `Ran 7 tests` / `OK`; `git diff --check` PASS. After pushing, use a new canonical scratch project and the documented `front init`, `front setup --verify`, `front doctor` route. Instrument Python file reads and executed Python files without modifying project behavior; disclose coverage limits. Inspect fixture test routes separately, keep actual owner gates intact, collect decisions and blockers, and do not present unit fixtures as a full real run. Verify all final changes with documentation, acceptance and same-main legacy comparison; merge only if all task done criteria are satisfied. No provider calls.
