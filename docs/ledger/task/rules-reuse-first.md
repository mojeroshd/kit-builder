# Reuse-first rules — task ledger

## Goal and plan

Make reuse-before-build a standing, checkable duty, with the owner's exact C41 wording and advisor entry/prompt updates. Owner complaint, verbatim in translation: "One of the biggest problems of the advisor and the agents is constant rework. They repeat work that was already done without a small search to see what we have and what we don't."

Base `8b0b480eb70fb9ae7c5acbdabf4e4ebaf85b1c89`; checkout realpath `/vercel/sandbox/data/kit-sandbox/kit-builder`. Branch `task/rules-reuse-first` created and pushed before edits. Plan: update rules and advisor entry, run the documentation test, EP2 rebuild, acceptance and same-main legacy failure-ID comparison; merge and delete only after checks pass and the required Studio catalog is available on Studio main.

## Reuse and discovery

Reuse: Studio `task/catalog` at `60aa1359fa1c80dc79b330efa7d2feff7f465150`, `docs/CATALOG.md`; Kit Builder `docs/RULES.md` C20, A03, A16, S30; `docs/ADVISOR_START.md`; journal L213. Searched both repository trees for reuse, rework and catalog, and all 5 Kit Builder and 12 Studio release metadata records for catalog/reuse/rework; none of those releases matched. Studio catalog was present on the in-progress task branch, not Studio main, at first inspection. The catalog's examples and rows remain subject to their stated old-path and licence limitations.

C20 keeps maintenance, licence checks and the canonical-source requirement; A16 retains adoption and building only uncovered work; S30 retains search priority and preference for ready templates plus real assets. The old search reminders now refer to C41. No reusable visual or tool is changed, so no catalog row needs changing. No tracked reference to the old hashes of the two changed docs was found.

Main legacy baseline: `ran=1268 failures=2 errors=89 skipped=0 suites=44 suites_passed=24`; compare exact failure IDs after edits. This baseline is not a passing legacy suite.

## Verification

- Studio main advanced to `9c68107a06bcc0a675f65369ab7d816f4600b9f0` and contains `docs/CATALOG.md` with the same bytes as the reviewed task branch; the task commit is an ancestor of Studio main.
- Exact C41, ordered advisor entry and protected-rule diff assertions: PASS. Documentation step `9a34bbdb15e890f469bc0570b33fc6ec0206028d` committed and pushed after documentation test `Ran 6 tests` / `OK` and EP2 rebuild `PASS`.
- EP2: SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, historical comparison `PASS`, 34 identical entries, `EXPORTED_WITH_GAPS`, gap count 1.
- Acceptance on `9a34bbd`: `Owner-approved Phase 1 acceptance: ran=638 failures=0 errors=0 skipped=0 successful=true suites=24 suites_passed=24`; pinned EP2 rebuild `PASS`.
- `LEGACY_COMPARISON base_ids=91 branch_ids=91 new=0 removed=0 base_tests=1268 branch_tests=1268`. Both runs: 2 failures, 89 errors, 0 skipped; 44 suites, 24 passed. One suite import error is a suite-level ID. Existing failures remain known debt.
- No new lesson: the reusable discovery and catalog remedy is already recorded in L213. This task does not add an automated checker for the content of future prompts or reports; the Reuse line is inspectable, not mechanically enforced. No visual, render, provider call or public release was created.
