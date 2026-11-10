# Pre-topic discovery route

- Step: PROJECT.md Stage 4, topic attractiveness.
- Reuse: owner decisions in `docs/DECISIONS.md`; Studio catalog publication validator; offline topic-discovery diagnosis at `5dfb3f3`; bundled `youtube-outlier-research`; `scripts/publication_step.py`.
- Goal: merge the already-reviewed publication branch when all C40 checks pass; add the advisor's exact C17 language; implement and test a plan-hash-bound metadata-only discovery route; run once only when the key and guarded route are available, then report evidence without choosing a topic.
- Plan: same-main extended comparison and task/default checks; merge publication branch; red/green endpoint, hash, and cap tests; documentation and default/extended checks; one bounded run with actual HTTP statuses and licensed-visual/source screening. No publication, upload, automatic retry, comments, captions, transcripts or paid calls.
- Documentation check: `python3 -B TOOLCHAIN/tests/test_rules_docs.py` ran 12 tests, OK.
- Owner's exact pre-topic approval is recorded in `docs/DECISIONS.md` with its source; it does not select a topic or waive quota, binding, or other gates.
- Setup: original main at `5112313`; Studio main at `595a551`; publication branch at `ec1eabb`. Publication merge `a26151b` passed default 854/854 and its 31 task tests and doc tests; fresh same-main extended comparison found 91 matching identities, 0 new, 0 removed. The completed branch was deleted under C40. `Token.txt` setup credential supplied. The purported YouTube Data API key attachment was not present and no key environment variable was present. No provider calls made.
- Friction: initial clone failed with `fatal: could not read Username for 'https://github.com': No such device or address`; `run.py friction` returned rows 105, 118, 150; the command-scoped owner-token helper and bootstrap resolved it. Missing YouTube Data API key file: no prior friction match; asked owner for the file. Do not record credential values or hashes.

## Resume here

The task branch was created from `5112313` and pushed before edits; publication merge `a26151b` is incorporated without rebasing. The owner approval and exact advisor C17 text are recorded. The discovery route is implemented on the task branch with nine isolated fixture tests; run default and fresh same-main extended acceptance, audit the guard, update the Studio-owned catalog under C41 before merge, and only then run discovery if the missing key is supplied. A fresh agent needs the owner-supplied `Token.txt` setup credential and the still-missing YouTube Data API key file; do not hash or print either. No uploads or publication. Never fabricate topic choice, source support, rights or HTTP statuses.


## Offline route work — 2026-11-10

- Reused `front_research.plan` and the native full-research mode, quota ledger, HTTP-status records, no-retry dispatch, and existing v3.1 caps. The new discovery plan binds project, epoch, native plan, config and tool hash. The dispatcher enforces the four metadata endpoints and rechecks plan, config, consent and caps before requests. Discovery never creates a topic receipt. Its synthetic fixtures are not live proof.
- Red: four new fixture tests failed because the separate discovery route was missing. The initial fixture layout lacked `config.ledger.example.yaml` in the worktree; exact friction search none, L234 says assemble the bundled tool with `build_research`, which resolved it. A fresh-process CLI fixture then exposed `No module named 'yt_outlier'`; friction search none; assemble/import ordering fixed and retested.
- Green: `python3 -B TOOLCHAIN/tests/test_discovery_route.py` ran 9, OK; existing v3.1 suite ran 56, OK; docs ran 12, OK before the final fixture addition. No provider calls. Full default acceptance and fresh same-main extended comparison remain pending; do not claim merge readiness. Nine new registered default tests increase the selected counts without dropping existing tests.
- Risks: the key file remains missing; an actual account's remaining quota and billing configuration are not independently verified. Google documents the default quota, not this account's remaining capacity: https://developers.google.com/youtube/data/determine_quota_cost. Studio catalog coordination is required for a changed reusable tool; Kit Builder must not edit Studio. No uploads or publication.
