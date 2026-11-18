# Workflow audit 01 — F2: consent must survive restore

## Goal
Implement audit finding F2 from [workflow-audit-01.md](workflow-audit-01.md), approved by the owner on 2026-11-18 (see [DECISIONS.md](../../DECISIONS.md), main `5fb64c7`): a front-stage checkpoint must carry the epoch and recorded consent state under the existing project/action bindings, so restoring into a fresh directory restores the same epoch and the recorded consent, and epoch-bound review packets remain valid. Transport only — no consent is created, widened, or accepted for a different project/action. F14 is not in scope.

## Plan
1. Record baseline test results before any change.
2. `front_safety.create()`: include the minimal `.front-runtime` state (`EPOCH.json`, plus `CONSENT.json` when present) in the archive after validating the consent binding (schema and project identity) against the project; refuse a consent-only runtime state; set manifest `consent_transfer` truthfully and add a hash-bound `runtime_transfer` descriptor.
3. `front_safety.restore()`: pre-validate any carried runtime state against the archived project identity and manifest hashes before any write; when epoch+consent are carried and valid, restore them without forcing `new_epoch`; epoch-only archives restore the epoch and still require consent recording; archives without carried state keep the existing `new_epoch` path.
4. Regression tests: carried consent survives fresh restore with unchanged epoch and a passing epoch-bound packet check; foreign-project consent is rejected; old-format checkpoint without carried consent restores via `new_epoch`. Update tests that encoded the old defective behaviour, preserving their security intent (explicit epoch change still requires fresh scoped consent). Update the `front_safety.py` pin in `TOOLCHAIN/SYSTEM/modules.json` in the same commit (C25).
5. Text alignment (C33): RUNBOOK "Restore and fresh consent", PROJECT.md backlog "Runtime alignment", ADVISOR_HANDOFF.md — replace the "automatic re-recording remains unimplemented" admissions with the implemented behaviour; link DECISIONS.md, do not restate owner decisions (C43).
6. Re-run baseline suites, compare, merge to main if no new failures.

## Baseline (before change, 2026-11-18)
- `TOOLCHAIN/tests/test_rules_docs.py`: 12 tests, OK.
- Default suite `TOOLCHAIN/run.py test` (as root): ran 727, failures 3, errors 116, skipped 1 — pre-existing environment debt (tests that verify owner state require a non-root isolated agent; research dependencies not fetched). Report: `TOOLCHAIN/.build/front-test-results/20261118T163057182824Z.json`.
- Direct suites as root: `test_front_milestone2` 92 ran, 10 errors (owner-state/research environment); `test_v31_gate_receipts` 62 ran, 29 errors (same owner-state root cause in setUp); `scripts/test_project_authority.py` 8 ran, OK (1 skipped); `scripts/test_stage_preflight.py` 18 ran, OK.
- Non-root verification copy (kitagent, /tmp copy): `test_v31_gate_receipts` 62 ran, OK; `test_front_milestone2` 92 ran, 2 errors caused only by fixtures missing from the partial copy (legacy EP2/Kreuger project fixtures), all F2-relevant tests pass.

## Steps and results
- Branch `task/workflow-audit-01-f2` created from main `5fb64c7` and pushed before work (C10/C11).
