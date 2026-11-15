# Architecture completion synchronization

Step: Stage 4 reusable delivery sync and cross-repository architecture status; owner explicitly requested this synchronization.
Reuse: owner-accepted private `test-1987-samples-08`; `test-1987-opening-b1-02`; owner-reviewed `test-1987-samples-10`; Studio catalog and SceneStage ledger; Kit's existing `append_lesson.py`.

## Goal and plan

Update the advisor handoff to reflect all five implemented architecture candidates within their proven scopes and add L316 with an append-only journal transaction. Verify locked producer inputs and the active Kit tests, then fast-forward main and remove the task branch using an expected-SHA lease.

## Evidence and completed work

- Kit base `09d3d759a51d9ecabfbf4ba5ecda7d718686b800`; Studio main `77f6bfa815d2aa9e4cd51cc1ed149f59aabfb95f` verified from the repository. Studio's [catalog](https://github.com/mojeroshd/studio/blob/77f6bfa815d2aa9e4cd51cc1ed149f59aabfb95f/docs/CATALOG.md) identifies the five candidates and their limitations. The Studio [SceneStage ledger](https://github.com/mojeroshd/studio/blob/77f6bfa815d2aa9e4cd51cc1ed149f59aabfb95f/docs/ledger/task/deepen-scene-stage.md) records the 17-crop endpoint and punctuation checks.
- Sample 10 is an existing private prerelease from `5cbb4a765c77815000a5cd37c1d0814ecd0aa64e`. It was owner-reviewed before the horizontal offline correction; corrected coordinates were not rendered or visually reviewed. No new video, full episode or publication acceptance is implied. The owner directed no further render.
- Appended L316 using `scripts/append_lesson.py` in `97ab1cee24c08a79fa40f16bb445ac83024c0668`. Its commit proof passed with 315 prior entries, one new entry, all prior journal bytes intact and all five derived outputs/pins regenerated together. The lesson identifies precise-character and four-sided raster-ink alignment with seven-pixel padding, limited to matching searchable source and measurable ink.
- Recorded all 19 source-file hashes plus the contract files named by `_producer_hashes()` before changes, for final comparison. No producer file is intended to change.
- Updated `docs/ADVISOR_HANDOFF.md` in place, retaining its 30-line limit; ProjectAuthority remains opt-in and does not create or transfer consent, while existing action-specific guards remain in force.
- New sandbox: restored the previously supplied GitHub credential to an owner-only file, cloned both repositories, and pushed the task branch before work. No Issue #1 edit, provider request, media download, Chromium or render.

## Verification

Pending: documentation test, default active suite, final byte and whitespace checks, followed by a fast-forward merge if all pass. The test dependencies will be installed under `/data/journal-python`, outside either checkout, only after the code/document checkpoint is pushed.
