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
- Prior attempt's `verify` without `--commit` was a CLI invocation mistake; L123 permits correction. In this attempt, standalone verification with the actual commit passed. An initial documentation failure due to source-list ordering was fixed and the test rerun.

## Verification and limitations

- `python3 -B scripts/append_lesson.py verify --commit e3f8012c42f269c5ef59bf68cee955777cb1afd8`: PASS, 329 previous entries, 4 added; five coupled outputs.
- `PYTHONUSERBASE=/data/journal-python python3 -B TOOLCHAIN/tests/test_rules_docs.py`: 12 tests passed after source-order correction.
- `PYTHONUSERBASE=/data/journal-python python3 -B TOOLCHAIN/run.py test`: BLOCKED before test execution: `ValueError: Missing Python dependencies; front setup --fetch explicitly authorizes pip download`. The sandbox has no local typer, langdetect or pytest, no matching wheels and no `test-deps`. No dependency download was attempted under the offline instruction; 873/873 is not verified.
- SHA-256 baseline covered all 19 named producer files and ten handoff-v2 contract files; comparison passed. No Studio files, provider calls, media downloads or Chromium were used.
- C40 requires the default active suite to pass before merge. The branch must remain unmerged until a verified dependency tree is available and the suite passes. No owner gate was exercised.
