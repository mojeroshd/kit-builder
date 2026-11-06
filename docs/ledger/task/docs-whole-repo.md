# Whole-repository documentation classification — task ledger

- Goal: classify all repository Markdown by explicit role or location, without changing frozen, byte-compared or package-member files.
- Plan: snapshot protected bytes and compare; reproduce the whole-repo scanner defect; add category-based checks and external folder notice; reconcile scope notices; verify both repositories' remote branches; append lessons; run acceptance and same-main legacy comparison; merge only with no new failure IDs.
- Base `927dd83344afb54c5dba2d65db3b0de5ceefbd2d`; checkout `/data/kit-docs-entry-path`. Read `docs/RULES.md` and the whole journal; pushed `task/docs-whole-repo` before edits.
- `TOOLCHAIN/SYSTEM/contracts/VERSIONS.md` is named by K11 and is not in the runtime pin catalog, module registry, role-byte-locks, source inventory or fixture ZIPs inspected; only its explicitly requested scope line is to change. Frozen `handoff-*` directories and all other tracked Toolchain Markdown and fixture files are covered by the protected-byte snapshot outside the checkout.
- A notice inside `TOOLCHAIN/` would be picked up by the distribution inventory scanner as an unregistered source. Place the folder-scope notice under `docs/` and bind it to the Toolchain location in the test; do not modify a package inventory to absorb it.

## Structural test and protection proof

- Red: `FAIL: test_tracked_markdown_has_no_obsolete_labels (__main__.RulesDocumentation.test_tracked_markdown_has_no_obsolete_labels)`; `Ran 5 tests in 1.391s`; `FAILED (failures=1)`. The new location notice was missing, the contract status scope was absent, and three active documents opened with whole-file supersession notes.
- Green after reconciliation: `Ran 5 tests in 1.362s` / `OK`. Fixtures cover unknown folders, empty scans, location history, contract and fixture classes, generated worktree, and active opening notices.
- `PROTECTED_DIFF_PROOF: PASS; 317 files unchanged; Consumer verification unchanged; no pin file changed`. Consumer protected body SHA-256 `b4ca378210a586906acf8cd382dcd4a98c3c6e7dca2ce9cb2c41809bb7fba07d`. All prior pin JSON files were byte-identical; the old hashes of the four modified existing documents had no tracked references.
- GitHub branch snapshot as of 2026-11-06T13:54:53+00:00: Kit Builder 13 non-main branches (including this task's then-current branch), Studio 10; full branch heads and last-commit timestamps are recorded in `docs/ADVISOR_HANDOFF.md`. Studio `task/highlight-strength` exists and `task/rules-pointer` was at `50a4135d844d6ed25c69fe90311677a8abc6b4c1`.

## Final verification

- Fresh remote-branch inventory as of 2026-11-06T14:01:43+00:00: Kit Builder 13 non-main branches (including this task at that time), Studio 10. Full names, heads and last commit dates are in `docs/ADVISOR_HANDOFF.md`. Studio highlight-strength head was `f2042477a952b495400ceeb987530d67c95193ce`; rules-pointer was `50a4135d844d6ed25c69fe90311677a8abc6b4c1`.
- Appended L186 and L187 with the required script: `append-only proof: PASS; previous_entries=185 added=2; all derived outputs staged together`; verification `append-only proof: PASS; commit=c82d97c60e08cdcaf151aa78102c166ae5a9aa5a previous_entries=185 added=2`.
- Pin diff: runtime journal SHA-256 and byte count, one journal module SHA-256, and the two role-journal SHA-256 values only. The append script independently recomputes all five derived outputs; no other pin entries changed.
- `PACKAGE_DIFF_PROOF: PASS; only four authorized append-script journal/metadata inputs changed; 317 protected files and Consumer verification unchanged`. Non-journal documentation changes are not listed in the reviewed package source inventory.
- Acceptance on `c82d97c60e08cdcaf151aa78102c166ae5a9aa5a`: `Owner-approved Phase 1 acceptance: ran=628 failures=0 errors=0 skipped=0 successful=true suites=22 suites_passed=22`; protected handoff baseline `PASS`, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`; export reports one gap.
- `LEGACY_COMPARISON base_ids=91 branch_ids=91 new=0 removed=0 base_tests=1258 branch_tests=1258`. Both legacy runs report 2 failures and 89 errors; these remain known debt.
- After those tests only this ledger and the as-of branch snapshot in the advisor handoff were changed. Rerun the documentation test on the final tree before merging.
