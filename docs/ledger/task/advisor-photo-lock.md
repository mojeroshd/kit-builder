# Advisor photo lock — task ledger

## Goal and plan

Record the locked lean photo template, ready sources to search first, and the owner's Gemini output format. Base `6cd9650a455909e07f560a25eed802fca5084151`; checkout realpath `/vercel/sandbox/data/kit-sandbox/kit-builder`; branch `task/advisor-photo-lock` created and pushed before edits. Run the documentation test, offline EP2 rebuild, acceptance and same-main legacy failure-ID comparison. Merge and delete the branch only after the required checks pass.

## Discovery and work

- Bootstrap succeeded with the owner-supplied token. A first Git-helper invocation selected the wrong workspace and failed before invoking Git; using the workspace printed by bootstrap succeeded. No credential was printed. This is already covered by L201; no duplicate lesson.
- Studio `origin/main` is `62a01ff1ba0d50487e623fee5dde39c2aaa70f4a`; GitHub returned HTTP 200 for private pre-releases `test-rehearsal-02-lean3` and `test-rehearsal-02-lean4`. Their notes record the adopted OpenMontage recipe, lean4 render and source URLs. The Gemini review and owner decision are owner-supplied, not independently retrieved.
- Main legacy baseline: 1268 tests, 2 failures, 89 errors, 0 skipped, 44 suites, 24 passed. Compare exact failure IDs after edits; existing failures are not a passing legacy suite.
- Updated A15 exactly as requested; added the photo lock, sources and owner-supplied review, replaced the completed first work item and added conditional polish to the backlog. Marked the earlier missing-lean2 status historical, rather than leaving it as the current round status. No Studio code, media, gates or releases were changed.

## Verification

- Step `6f1e45a7683db1972e7591f8f2ed8eddf02860a3` was committed and pushed after the documentation test and EP2 rebuild passed. A credential-free initial clone was refused; the supplied token via the approved bootstrap and scoped Git helper resolved access. No new lesson: existing L200–L201 cover setup and workspace selection.
- Studio release render commits `6a3624976806a635190bedf7303d788965c5873d` and `e0c21545b9e7b97a4cf21798acbf346ac0e516db` are ancestors of the stated Studio main. Exact A15 text and unchanged open-work items 2–6: PASS. No references pin the old rule or handoff file hashes.
- Documentation test: `Ran 6 tests` / `OK`. EP2 rebuild: `PASS`, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, historical comparison `PASS`, 34 identical entries, `EXPORTED_WITH_GAPS`, gap count 1.
- Acceptance on `6f1e45a`: `Owner-approved Phase 1 acceptance: ran=638 failures=0 errors=0 skipped=0 successful=true suites=24 suites_passed=24`; pinned EP2 rebuild `PASS`.
- `LEGACY_COMPARISON base_ids=91 branch_ids=91 new=0 removed=0 base_tests=1268 branch_tests=1268`. Both runs: 2 failures, 89 errors, 0 skipped; 44 suites, 24 passed. One suite import error is counted as a suite-level ID. Existing failures remain known debt.
- No independent Gemini review, new video render, provider use, public publication or source-licence verification was performed. The supplied review and licence classifications are recorded as supplied; the latter include explicitly unclear and unverified items.
