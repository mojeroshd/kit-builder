# Advisor lessons — task ledger

- Goal: update advisor status, lessons, prompt practice and queue as documentation only; preserve protected code, contracts, releases, tags and Studio.
- Planned: read the four advisor documents; update the setup-phase credential rule and advisor documents; run documentation and required acceptance/legacy checks; merge to main and delete the task branch.
- Started from `b60f4d2`; created and pushed `task/advisor-lessons-1` before edits. Owner supplied the setup token; stored it once, outside the repository, in an owner-only persistent ignored location.
- Status uses the owner's supplied Studio snapshot; this documentation task does not independently inspect or modify Studio. Section 8: appended 16 new bullets and updated one existing credential lesson rather than duplicating it; 0 exact duplicates skipped.
- Documentation commit `2bdeee539e22d092640126a3caa5210447669676` updated the four advisor documents, the credential rule and this ledger. Documentation checks: PASS (6 files; headings, fences, status, queue preservation, prompt and credential rules).
- Acceptance at base `b60f4d2` and branch: each 623 tests, 0 failures, 0 errors, 0 skipped; 21/21 suites PASS; v2 baseline PASS.
- Legacy at base and branch: each 1253 tests, 2 failures, 89 errors, 0 skipped; 21/41 suites PASS. Legacy ID comparison: baseline=91, branch=91, new=0, removed=0. One import failure is counted by suite ID; legacy is not an all-passing suite.
- Documentation-only diff: PASS; no code, tests, contracts, schemas, releases, tags, existing friction entries or Studio repository changed. Studio status is owner-supplied and was not independently rechecked.
