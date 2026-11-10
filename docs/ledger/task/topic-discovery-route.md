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

The task branch was created from `5112313` and pushed before edits; publication merge `a26151b` is incorporated without rebasing. The owner approval and exact advisor C17 text are recorded. Implement and test the guarded discovery route next; the Studio-owned catalog needs coordination under C41 before merging a changed reusable tool. A fresh agent needs the owner-supplied `Token.txt` setup credential and the still-missing YouTube Data API key file; do not hash or print either. No uploads or publication. Never fabricate topic choice, source support, rights or HTTP statuses.
