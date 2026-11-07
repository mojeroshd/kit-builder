# Advisor photo lock — task ledger

## Goal and plan

Record the locked lean photo template, ready sources to search first, and the owner's Gemini output format. Base `6cd9650a455909e07f560a25eed802fca5084151`; checkout realpath `/vercel/sandbox/data/kit-sandbox/kit-builder`; branch `task/advisor-photo-lock` created and pushed before edits. Run the documentation test, offline EP2 rebuild, acceptance and same-main legacy failure-ID comparison. Merge and delete the branch only after the required checks pass.

## Discovery and work

- Bootstrap succeeded with the owner-supplied token. A first Git-helper invocation selected the wrong workspace and failed before invoking Git; using the workspace printed by bootstrap succeeded. No credential was printed. This is already covered by L201; no duplicate lesson.
- Studio `origin/main` is `62a01ff1ba0d50487e623fee5dde39c2aaa70f4a`; GitHub returned HTTP 200 for private pre-releases `test-rehearsal-02-lean3` and `test-rehearsal-02-lean4`. Their notes record the adopted OpenMontage recipe, lean4 render and source URLs. The Gemini review and owner decision are owner-supplied, not independently retrieved.
- Main legacy baseline: 1268 tests, 2 failures, 89 errors, 0 skipped, 44 suites, 24 passed. Compare exact failure IDs after edits; existing failures are not a passing legacy suite.
- Updated A15 exactly as requested; added the photo lock, sources and owner-supplied review, replaced the completed first work item and added conditional polish to the backlog. Marked the earlier missing-lean2 status historical, rather than leaving it as the current round status. No Studio code, media, gates or releases were changed.
