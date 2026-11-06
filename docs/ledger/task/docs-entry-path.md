# Documentation entry paths — task ledger

- Goal: two reader entry paths and category-based documentation structure, preserving protected contracts and historical files.
- Plan: category-first red checks; reconcile entry, pointer, history and active roles; update advisor decisions and status; green checks; append reusable lessons; acceptance and same-main legacy comparison; merge.
- Started from GitHub main `758bc1df90be13a6d4209acae88aa9a07abcf3e3`, expected head matched. Canonical checkout `/data/kit-docs-entry-path`; created and pushed `task/docs-entry-path` before changes. Read the rules and all 183 journal entries.
- Existing scanner applied four named history exceptions and a finite phrase list; classification contained several nominal entry points. The latter list is retained only as regression coverage, not a general semantic consistency proof.
- Consumer verification baseline: 5,864 bytes, SHA-256 `b4ca378210a586906acf8cd382dcd4a98c3c6e7dca2ce9cb2c41809bb7fba07d`. It must remain byte-identical; the frozen EP2 contract and release must not change.

## Structural check and reconciliation

- Before edits, test: `FAIL: test_tracked_markdown_has_no_obsolete_labels (__main__.RulesDocumentation.test_tracked_markdown_has_no_obsolete_labels)`; `Ran 5 tests in 1.438s`; `FAILED (failures=1)`. Failures included entry order, missing history notices and missing active scope lines. After edits: `Ran 5 tests in 1.279s` / `OK`.
- All 38 in-scope Markdown files are explicitly classified: 2 entries, 5 active role documents, 9 pointers, 20 history files, 1 generated index and 1 rules source. Fixtures reject unclassified files, empty scans, wrong entry order, wrong pointer targets/size, history without a notice and a non-history ledger; positive fixtures exercise valid category structures. The old phrases remain only as labelled regression checks.
- Consumer verification is byte-identical to the baseline (5,864 bytes, SHA-256 `b4ca378210a586906acf8cd382dcd4a98c3c6e7dca2ce9cb2c41809bb7fba07d`). No frozen EP2 contract or release was edited.
- The runtime index also pins `START.md` and `START_HERE_FA.md`. Both pins were already stale at main `758bc1d`: recorded sizes 2,130 and 433 versus HEAD sizes 28 and 49. A deterministic script recalculated only these two entries from the new files in the same change; `PIN_DIFF_PROOF: PASS; exactly two intended entries changed`. It did not repin the native recipe or other inputs.
- The owner supplied the doc2 visual review in this task. GitHub returned HTTP 404 for Studio `task/highlight-strength` at 2026-11-06 13:38 UTC; the task is owner-reported rather than presented as a verified remote branch at that time.

## Verification after lesson append

- GitHub as of 2026-11-06 13:45 UTC: Studio `task/highlight-strength` exists at `68bfa560f489d85d348418f506cbec4a940906ed`; the branch endpoint had returned 404 at 13:38 UTC. Three-level delivery remains owner-reported.
- `scripts/append_lesson.py`: `append-only proof: PASS; previous_entries=183 added=2; all derived outputs staged together`; new entries L184 and L185. Commit proof: `append-only proof: PASS; commit=3a8713b9b66a086d43638541995e8bee0502af6d previous_entries=183 added=2`.
- Acceptance on commit `3a8713b9b66a086d43638541995e8bee0502af6d`: `Owner-approved Phase 1 acceptance: ran=628 failures=0 errors=0 skipped=0 successful=true suites=22 suites_passed=22`; frozen handoff baseline `PASS`, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`; export reported one gap.
- Same-main full legacy comparison: `LEGACY_COMPARISON base_ids=91 branch_ids=91 new=0 removed=0 base_tests=1258 branch_tests=1258`. Both runs report 2 failures and 89 errors; unchanged pre-existing failures are not represented as passing.
- After these tests only this ledger and the as-of branch observation in the advisor handoff changed; the final documentation test will be rerun.
