# Cleanup inventory

## Resume here

Inventory only. No deletion is authorized outside an isolated scratch copy. Discovery found four historically untraced test files with no in-scope named references; they are provisional candidates, not SAFE until the isolated removal and unchanged-count proof pass. Other legacy guidance is pinned; registered tests and historical evidence cannot be presumed unused. Complete per-file inventory and scratch proof, compare against main `5a4e9377baedc60c9814dfa2a033088aaec0e3f0`, and resolve the PROJECT.md versus ledger-only scope question before merge. Stop for owner approval before any real deletion.

## Setup

- Sandbox restored an older checkout at `2778f94`; fetched and fast-forwarded clean main to `5a4e937`. Previous comment-collection merge is present. Bootstrap initially failed because restored ignored dependency symlinks and activation referred to the former sandbox mount. Preserved those three old items outside the checkout, restored the bootstrap-managed links and activation for the current canonical workspace, and bootstrap passed. No token contents were displayed.


## Discovery in progress

- Stage 6 did not establish any deletion candidates. Its `docs/audit/cleanup-regressions.txt` example is now explicitly required by `TOOLCHAIN/tests/test_rules_docs.py` (classification and missing-file check), as well as historical evidence; absence of an old literal reference is stale. `docs/TEST_RUN.txt` is also classified and is referenced by historical test documentation.
- `docs/CLEANUP.md` lists 222 previously removed paths; at main `5a4e937` none of those exact paths is tracked. It separately documents 56 retained relocations, all still tracked, including 33 under the EP2 fixture. A `copytree` open alone does not prove semantic use. Do not classify earlier already-removed paths as removable today or equate a history label with disuse.
- Reachable history contains 27 commits marking legacy guidance. Each current corresponding file is present and referenced by the runtime pins and `modules.json`; several also occur in role-byte locks. Twenty earlier quarantined/mixed suites remain; current boundary records are being checked, not treated as removable merely because historically quarantined.
- The four tests named as originally untraced in `docs/STUDIO_TEST_DEPENDENCIES.md:53` are currently tracked and not selected by either current acceptance or legacy registry. Literal full paths, module names, basenames and SHA-256s were scanned across tracked text including source, tests, all three pin lists, contracts and runbook; only the historical documentation names these test files. Generic direct invocation or external discovery and the value of their regression coverage remain limitations. Scratch removal and the requested tests are still pending; none has been removed from a shared branch.
- Scope conflict raised to the owner: C42 requires a new backlog item in `PROJECT.md`, while the request says to merge a ledger-only change. Continue safe, non-destructive discovery while awaiting the choice; do not silently change the roadmap or merge.
