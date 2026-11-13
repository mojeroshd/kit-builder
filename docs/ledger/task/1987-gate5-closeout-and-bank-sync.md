# 1987 Gate-5 closeout and Studio asset-bank sync

## Goal and plan

Step: PROJECT.md Real Episode 1 Gate-5 MVP closeout and Studio asset-bank roadmap sync. Record the owner's verbatim decision, update roadmap, advisor handoff and existing Gate-5 ledger, test and merge under C40. Reuse: Kit Gate-5 ledger and draft; Studio catalog, Gate-4 closeout and asset-bank ledger at the pinned Studio main. Risk: an unrendered handoff-timed fixture is not full-video acceptance, and a prior private release check is not a current rights or access check.

## Progress and evidence

- Started from Kit main `051c4e7a2b787b1a3e0be94140a468599203c42f`; created and pushed `task/1987-gate5-closeout-and-bank-sync` before editing. Studio main was `dbab49f08dcdd80aab3e12eb368cedfb3aeacb64`, with Gate-4 closeout `0398666d25fb68008b09bbce47d6382842bb2911` in its ancestry. Local bank tag target `620022183f832dfceea97ec5d70abe046f820b7a` is also an ancestor of Studio main, not the merge commit.
- Verified the accepted package's three file hashes against the base commit and current files; the owner message and all three hashes are bound in an owner-only private receipt outside Git. Scope is private MVP route-test closeout, not public publication or a full render.
- Studio's earlier bank ledger reports 22 private prerelease assets, verified checksums and access at that time. It records nine tracks and nine owner backgrounds (01, 03–10); 02 and 11 are excluded from the bank and future use, not necessarily erased from historical releases. The ninth track is owner-declared; the cited licence text is owner-supplied and excludes standalone distribution. No release API call, fresh privacy inspection, independent licence adjudication or publication was performed in this task.

## Friction search

Bootstrap initially failed because the prior sandbox absolute links pointed to `/vercel/sandbox/data/kit-sandbox`; the sandbox moved to `/data`. Searched the exact error and setup/path friction; existing L123, L155, L159, L200 and friction entries cover it. Moved old local links and activation aside and reran bootstrap successfully, without reinstalling or exposing credentials. An unnecessary attachment upload returned `file_transfer_failed` / `Vercel sandbox operation failed`; no exact friction match, and the existing private token made a retry unnecessary. A request to terminate an in-progress test returned `Vercel sandbox operation failed`; its child completed before edits resumed, and friction search found no match. No new reusable lesson.

## Validation

At tested task revision `e2e910bbda5d4efe515c85bb11b9d007fc61869f`, `python3 -B TOOLCHAIN/tests/test_rules_docs.py` ran 12 tests / OK; `git diff --check` passed. Default `python3 -B TOOLCHAIN/run.py test` selected 756 registry and 117 research tests: 873 ran, 0 failures, 0 errors, 0 skipped, 37/37 suites passed. Pinned handoff comparison PASS with 34 identical historical entries and one existing export gap. Fresh extended on same Kit main `051c4e7a2b787b1a3e0be94140a468599203c42f` and on the tested task revision each ran 1531, with 2 failures, 88 errors, 0 skipped, 40/60 suites passing. The suite-qualified comparison yielded 90 identities on each side, 0 new and 0 removed. Extended itself remains failing known debt, not a pass. No suite, threshold or rule was changed.

## Resume here

C40 acceptance and same-main identity comparison are complete as recorded above. After this ledger-only update, rerun the documentation test, push and verify Kit main has not advanced, then fast-forward, push and verify main before deleting the task branch. Preserve separate full-render, rights and public-publication gates. No provider calls or owner attachments are needed for this documentation sync; the setup token remains outside Git.
