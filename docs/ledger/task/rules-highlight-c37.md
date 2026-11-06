# Highlight decision and C37 — reconstructed task ledger

Reconstructed on 2026-11-06 from the task commits, saved test results and the prior task report; this ledger was missing from the original merge. Historical record, not new approval.

- Goal: record the owner's level-C highlight decision and rule corrections, replace fast-staling handoff snapshots with a live GitHub pointer, align the two skill copies, and prove and remove the superseded lesson branch.
- Base: `595eac0e05e8cc81bb9d6e829948953eb85d9587`; task branch `task/rules-highlight-c37` was created and pushed before edits. Checkout realpath `/data/kit-builder`.
- Plan and completed steps: compare the stale branch's journal additions to main ignoring IDs; update C37 and add S48, record the owner decision and ordered work, preserve the scene-catalog detail, and update both skill bodies; check changed-document hashes and protected content; run documentation, acceptance and same-main legacy checks; merge and delete both task branches.
- `L186` on stale branch `a07667fdab949d128375b95925360b5d81469dde` matched main `L188` exactly except for ID; stale `L187` matched main `L189` on the same basis. Both stale entries existed on main before deletion.
- Documentation changes committed and pushed as `5c6ef299e54543851f8136d2205f20aa1e261e34`; merged to main as `c2460689922c0bc5e5d449e0ad4e990a341af2bf`. Both the stale lesson branch and the completed task branch were deleted after proof and merge.
- No prior content bytes of `HANDOFF_SPEC.md` or the frozen EP2 contract were changed; the protected-diff check passed. The four changed document hashes had no tracked hash references. The tested task tree and merged tree were identical: `db46793d4efdfc3bb19fc4473aa00b3caeae5a6a`.
- Documentation test after merge: `Ran 5 tests in 2.200s` / `OK`.
- Acceptance: `Owner-approved Phase 1 acceptance: ran=628 failures=0 errors=0 skipped=0 successful=true suites=22 suites_passed=22`. Handoff baseline `PASS`, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`; `export_status=EXPORTED_WITH_GAPS gap_count=1`.
- `LEGACY_COMPARISON base_ids=91 branch_ids=91 new=0 removed=0 base_tests=1258 branch_tests=1258`; both runs had 2 failures and 89 errors.
- No new lessons: the fresh-checkout Git identity issue already existed as `L153`. The first commit attempt lacked an author identity; retrying with the existing repository agent identity succeeded without global configuration.
- Original omission: no task ledger was committed because the prompt's authority list was interpreted as exhaustive. The advisor identified that wording as the cause; this ledger is the retrospective correction, not a claim that the missing ledger existed at merge time.
- Reconstruction check in the next task: Git history confirms the cited change and merge commits; the saved prior test reports confirm the reported acceptance and legacy totals. The prior tested and merged tree IDs match. These checks do not claim a fresh rerun of the historical task.
