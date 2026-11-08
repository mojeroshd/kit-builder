# Cleanup usage backlog

Step: PROJECT.md Backlog: repository cleanup after the first real episode.
Reuse: `PROJECT.md` existing cleanup line; `docs/ledger/task/cleanup-inventory.md` inventory and EP2 read observations; L61 and L190.

## Goal and plan

Append a future usage-evidence plan to the existing cleanup backlog item. Record actual repository file reads or execution during the first real episode, without behavior changes or a gate; use that evidence to reclassify the inventory’s 82 UNSURE files; require owner approval for any deletion and retain all frozen EP2 rebuild dependencies. This is record only: no logging, reclassification, deletion, rule changes or episode work now. Run documentation and acceptance; compare legacy failure IDs against the same main before merge under C40.

## Evidence and baseline

The inventory at historical main `5a4e937` records 82 UNSURE files, 25 NEEDED-BY-EP2 and four route-scoped SAFE files; it does not authorize deletion. A file open or copy alone does not prove semantic use; absence from a single observed episode is not proof that a file is unnecessary. Fresh main `83a239e`: legacy ran 1303, failures 2, errors 89, skipped 0, 26/46 suites passed. Legacy is not passing.

## Resume here

The roadmap addition and this required ledger are the current step. Exact-content comparison confirms only the requested text was appended to the existing cleanup line. Documentation: `Ran 7 tests` / `OK`; `git diff --check` PASS. After pushing, run acceptance and compare suite-qualified legacy failure IDs with main before merge. No new reusable lesson identified.
