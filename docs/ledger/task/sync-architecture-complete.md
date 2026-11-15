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

- `PYTHONUSERBASE=/data/journal-python python3 -B TOOLCHAIN/tests/test_rules_docs.py`: **12/12 PASS**; advisor handoff is 30 lines.
- `PYTHONUSERBASE=/data/journal-python python3 -B TOOLCHAIN/run.py test`: **873/873 PASS, 37/37 suites**, zero failures, errors or skips. The pinned document-only handoff comparison passed; its existing export disclosed one gap.
- The fresh sandbox lacked `/data/journal-python`; after pushing checkpoint `1906238`, installed the pinned lightweight front Python requirements and pytest there, outside the repository. No npm, provider, media, Chromium or render was used.
- `python3 -B scripts/append_lesson.py verify --commit 97ab1cee24c08a79fa40f16bb445ac83024c0668`: PASS, append-only with 315 previous and one added entry; the generated index and all pins were committed together.
- SHA-256 comparisons against baseline: all 19 producer source paths and 10 additional producer-hashed v2 contract files byte-identical. `git diff --check` PASS. No owner gate or acceptance changed.
- After these checks, fast-forward main only if its remote head remains at the stated baseline; then delete the task ref with an expected-SHA lease. No real render or visual review of the updated coordinates was attempted.
