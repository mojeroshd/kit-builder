# E2 Gate 4 retro and commercial documentary anti-churn

Step: Post-Episode-2 Gate 4 retro and commercial documentary anti-churn lesson lock.

Reuse: Kit main `4eefe293cfafdfe7b47b813dd014bb81a096aada`; owner-specified Studio main `13da4171d9d31455a88a5374917f4c43896ff20f`; `scripts/append_lesson.py`, L123, L328, L329, `docs/FRICTION_LOG.md`, `AGENTS.md`, `docs/ADVISOR_HANDOFF.md`. Studio was not checked out or retested in this offline task.

## Goal and plan

Record the owner-supplied post-E2 retrospective as reusable, searchable lessons and friction; commit the five coupled journal outputs separately, verify their append-only proof, add mandatory pre-attempt routing, and test before any merge. Do not touch producer-hashed files, Studio, or providers.

## Work completed

- Canonical checkout: `/vercel/sandbox/data/kit-builder`. Baseline main matched the specified full SHA and `git diff 4eefe293..HEAD -- scripts docs TOOLCHAIN` was empty. Branch: `task/e2-retro-anti-churn-lessons`.
- Added L330 full-clause and wrapped-row highlighting; L331 pre-render perspective, diversity, native resolution and owner-responsibility source treatment; L332 documentary camera, grain, callout, yielding and sound techniques; L333 fixture identity, independent B review, pre-audio inspection and epoch-bound Gate 2 workflow. Owner reports these as tested; Studio-specific claims were not independently verified here. L328/L329 already have Kit-side evidence. These lessons do not expand the closed S50 render acceptance checks or establish rights clearance.
- `append_lesson.py append` atomically staged the actual five canonical outputs. Standalone append commit: `e3f8012c42f269c5ef59bf68cee955777cb1afd8`. The prompt's three RULES pin paths do not match the implementation: the actual pin paths are `TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json`, `TOOLCHAIN/SYSTEM/modules.json` and `TOOLCHAIN/tests/role-byte-locks.json`. No nonexistent alternate paths were created.
- Added friction entries 237–243 and the Step 0 mandatory pointer. Advisor handoff remains unchanged at 30 lines.
- Follow-up at `33379fc1f67d09a98d80b0950df09022eb480430`: installed the exact `front-requirements.lock` and `bootstrap_sandbox.py` `PY_EXTRAS` into `/data/test-deps-pinned`, verified all 22 specified package versions and locations, and bound repository `test-deps` to that directory. Package-index access was explicitly authorized for test dependencies only.
- Prior attempt's `verify` without `--commit` was a CLI invocation mistake; L123 permits correction. In this attempt, standalone verification with the actual commit passed. An initial documentation failure due to source-list ordering was fixed and the test rerun.

## Verification and limitations

- `python3 -B scripts/append_lesson.py verify --commit e3f8012c42f269c5ef59bf68cee955777cb1afd8`: PASS, 329 previous entries, 4 added; five coupled outputs.
- `PYTHONUSERBASE=/data/journal-python python3 -B TOOLCHAIN/tests/test_rules_docs.py`: 12 tests passed after source-order correction.
- Historical offline attempt: `TOOLCHAIN/run.py test` was blocked before execution by `ValueError: Missing Python dependencies; front setup --fetch explicitly authorizes pip download`; no download was made then. Follow-up after the explicitly authorized pinned dependency install: `PYTHONUSERBASE=/data/journal-python python3 -B TOOLCHAIN/run.py test` PASS: 873/873 tests, 37/37 suites, 0 failures/errors/skips; rebuilt handoff comparison PASS (export status `EXPORTED_WITH_GAPS`, 1 gap).
- SHA-256 baseline covered all 19 named producer files and ten handoff-v2 contract files; comparison passed. No Studio files, provider calls, media downloads or Chromium were used.
- The C40 documentation and default active suite prerequisites passed after dependency recovery. No owner gate was exercised. The one rebuilt handoff export gap remains an existing reported limitation, not a new gate approval.
