# Cleanup usage backlog

Step: PROJECT.md Backlog: repository cleanup after the first real episode.
Reuse: `PROJECT.md` existing cleanup line; `docs/ledger/task/cleanup-inventory.md` inventory and EP2 read observations; L61 and L190.

## Goal and plan

Append a future usage-evidence plan to the existing cleanup backlog item. Record actual repository file reads or execution during the first real episode, without behavior changes or a gate; use that evidence to reclassify the inventory’s 82 UNSURE files; require owner approval for any deletion and retain all frozen EP2 rebuild dependencies. This is record only: no logging, reclassification, deletion, rule changes or episode work now. Run documentation and acceptance; compare legacy failure IDs against the same main before merge under C40.

## Evidence and baseline

The inventory at historical main `5a4e937` records 82 UNSURE files, 25 NEEDED-BY-EP2 and four route-scoped SAFE files; it does not authorize deletion. A file open or copy alone does not prove semantic use; absence from a single observed episode is not proof that a file is unnecessary. Main advanced from `83a239e` to `75417ae` while verification ran, adding a separately merged lesson and its generated index and pins. The branch integrated the new main without changing those files. Fresh baseline at `75417ae`: legacy ran 1303, failures 2, errors 89, skipped 0, 26/46 suites passed. Legacy is not passing.

## Resume here

Implementation commit `f17c510c7d43f585a4dd54186c9d6bb06454ccab` is pushed. Exact-content comparison confirms only the requested text was appended to the existing cleanup line. The earlier documentation test passed 7/7. After integrating current main, rerun documentation, push, rerun acceptance and compare suite-qualified legacy failure IDs against the new main before merging. No new reusable lesson identified.
