# 2008 Gate 5 private publication package

## Goal and plan

Record the owner’s route-test closeout and visual lessons; independently verify the producer handoff and Studio subtitle/checksum assets; prepare and test a private draft for owner review. No public upload, image generation, paid calls, or assumption of Gate 5 acceptance.

Step: PROJECT.md Stage 4 / Current step.
Reuse: Studio catalog rows Lean document, SRT caption delivery and Kit publication package validator; `scripts/publication_step.py`, `scripts/test_publication_step.py`, `TOOLCHAIN/RULES/thumbnail-policy.md`, `docs/CHANNEL.md`, `TOOLCHAIN/RULES/story_craft.md`, and `docs/ledger/task/publication-distinct-angles-inputs/author.json`. Producer handoff `2008-question-e1-handoff-v31` and Studio release `test-2008-full-gate4-1080p-01`. The requested `TOOLCHAIN/RULES/reference/shared/skills/story_craft/` directory is absent; the tracked `TOOLCHAIN/RULES/story_craft.md` was read instead; no external replacement claimed.

## Evidence and progress

- Main started at `fc23bd6df62182804b2ba361e541494521770a19`; Studio tag resolves to `40d8e8243a7f17980a76e2e8eb007b0c025d541c`. Canonical workspace is `/vercel/sandbox/data/kit-sandbox`.
- Pushed task branch before changes. Owner’s exact closeout is recorded in [DECISIONS](../../DECISIONS.md#2026-11-13--2008-gate-4-route-test-closeout-and-private-gate-5-package); it does not approve commercial quality or public publication.
- Independent release downloads: handoff SHA-256 `47b63221824fc01af3b05fcde83c9952fe0edad6409f0dbded80109e3367e29d`, captions `e089407249b0f8779fcf8a8570f29a61bbdeacced1eab5a87fc3dd2c1a91cb2b`, checksum file `856e31560dcdf5a7d403032ccc2ff1f4e6ba2a347d6ac64d609859e38c146ef7`; all matched supplied hashes. ZIP integrity passed. Downloaded release notes also matched `SHA256SUMS`. The checksum list records the owner-specified video hash, but the video itself was not downloaded or independently hashed.

- Reused the verified Studio caption asset directly; `publication_step.py` independently verified the handoff and produced `PRIVATE_DRAFT` with 85 subtitle cues. The handoff is `EXPORTED_WITH_GAPS`: four owner-approved handoff-only word-time projections remain estimates, not exact acoustic measurements.
- Editorial self-review: three distinct primary supported claims C11, C2, T; titles and thumbnail concepts are complementary and avoid invented Paulson bankruptcy or a specific collateral call. The ABACUS SEC account includes allegations; the $15 million deal fee is not a premium estimate. The second title was corrected before delivery because ABACUS closed in 2007, not 2008. Sources, credits and eight chapters use the release notes and actual shot clock; owner artwork is not listed as a public credit. Existing image/music rights and any image modifications need review before public use.
- `python3 -B scripts/test_publication_step.py`: Ran 31 tests; OK. The specifically requested `python3 -B -m unittest discover -s tests -p 'test_*docs*.py' -v` returned `Ran 0 tests in 0.000s` / `NO TESTS RAN` (exit 5): it is not a pass. The actual repository docs test `python3 -B TOOLCHAIN/tests/test_rules_docs.py` returned `Ran 12 tests` / `OK`. The default acceptance `python3 -B TOOLCHAIN/run.py test` returned `selected_registry_tests: 756`, `selected_research_tests: 117`, `ran: 873`, `failures: 0`, `errors: 0`, `skipped: 0`, `successful: true`, `suites: 37`, `suites_passed: 37`; pinned handoff comparison PASS. The selection ran while package documentation and metadata were being prepared; code was not changed.
- Lesson L300 was appended with the canonical script in `b2e20f1baa151805024c98aad8a3daa506e17a66`; append-only proof passed.

## Friction search

An unauthenticated clone failed: `fatal: could not read Username for 'https://github.com': No such device or address`; `run.py friction` returned prior rows 105, 118, 150 and 178. The owner-authorized command-scoped GitHub token and canonical bootstrap succeeded. An initial search of the requested `reference/shared/skills/story_craft/` path failed because it is absent; the tracked `TOOLCHAIN/RULES/story_craft.md` was located and read, without claiming the missing guide was inspected.

The requested `tests` discovery yielded no tests (exit 5); friction search found no prior match. The actual `TOOLCHAIN/tests/test_rules_docs.py` documentation suite passed instead; the empty selection is not a pass. Missing-guide friction search found rows 63 and 189. See [friction 206–207](../../FRICTION_LOG.md).

## Owner route-test closeout — 2026-11-13

The owner accepted only private MVP route-test completion, not actual public publication. The hash-bound receipt is stored outside the repository; the verbatim decision and chat evidence are in [DECISIONS](../../DECISIONS.md#2026-11-13--2008-gate-5-route-test-closeout). The three accepted package files are those at `602201d93c54d8e42c69db72b4409baf2a710089`; their exact hashes are recorded in the private receipt. The owner directed C40 closeout and the subsequent ranked fix pass.

## Resume here

The owner accepted the scoped route-test package; C40 checks at task code `8c787cef9927fe1c951fc8446da3614abda83618` against same-main `fc23bd6df62182804b2ba361e541494521770a19`: docs `Ran 12 tests` / `OK`; publication `Ran 31 tests in 0.237s` / `OK`; default `ran: 873, failures: 0, errors: 0, skipped: 0, successful: true, suites_passed: 37`, handoff and historical comparison `PASS`. Extended baseline and task both: `ran: 1531, failures: 2, errors: 88, skipped: 0, suites_passed: 40 of 60`; suite-qualified failure/error headers plus the suite import failure yielded 90 identities each, 0 new and 0 removed. This is a conditional comparison, not a green extended suite.

A status inspection initially used an incorrectly typed working directory and returned `sandbox infrastructure error`; friction search found rows 48, 133 and 183. Repeated using the canonical working directory; no provider request or data change occurred.

Next: verify main has not moved, merge this branch and push; delete the merged task branch. Then create and push `task/2008-post-gate5-fixes` from main. No public publication is authorized.
