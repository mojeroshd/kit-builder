# Handoff words and evidence — task ledger

## Goal and plan

Deliver accepted word timing and per-shot source quotations in new handoffs, retain historical v3 verification and preserve frozen v2/EP2. Part 1 is contract, exporter, verifier and tests only; no release. Base `adfe580a53e1e379a4d764d9064c4e1814610834`, which descends from the expected `10745160b3ea07b5d4f84699b08287843baaceba`; checkout realpath `/data/handoff-words-work/kit-sandbox/kit-builder`. Branch `task/handoff-words-evidence` was created and pushed before edits. Record the real failure first, then design, test and run a consent-safe real-project dry-run before merging.

## Reuse and discovery

Reuse: Studio `docs/CATALOG.md` document-highlight row and `test-rehearsal-01-lean-doc`, `-doc2`, `-doc3`; `v3_word_assembly.py`, `front_handoff_v3_export.py`, `front_handoff_v3.py`, `HANDOFF_SPEC.md`, v3 contract, rehearsal 01 and 02 handoffs and project checkpoint ledgers and alignment records. Searched both repositories and their release metadata for `in_audio_words`, `source_locator`, `words.json`, `quotes.json`, handoff v3, word timing and quotations. Studio main is `2eac77551e7a22880c265b8fd449f4252b2a8be7`; its private doc2 and doc3 release notes support the failure recorded in friction 104.

The previous sandbox had moved: bootstrap failed with `No such file or directory: '/vercel/sandbox/data/kit-sandbox'` because the prior dependency links and activation refer to the former absolute path. Preserved the previous workspace and bootstrapped a separate canonical workspace with the existing owner token. Initial transport call also returned a transient sandbox infrastructure error; retry succeeded. Existing L159 and L200 cover relocation and setup; do not duplicate them.

## Stop: restored-project consent

The selected rehearsal-02 checkpoint `CHECKPOINT_FRONT_RUN-20261106-rehearsal-02-us-finance-e3_manual_e0629bf167adc494.zip` SHA-256 `07b5eb006884b60ddd252eeef37495e23acef4a92ac3a64c0d14c4592fc99f36` has `consent_transfer: false` and contains no consent files. Its original project ledger records that a restored epoch needs new general consent and a fresh exact-binding v3 export approval. `front_handoff_v3_export.py` explicitly requires both and refuses missing or mismatched scope, project, epoch and input bindings. The current request authorizes an offline dry-run but does not approve the exact newly proposed inputs after restore. The user expressly required stopping if a consent gate needs new approval. No consent was copied, fabricated or bypassed, and no project was restored or exported.

Added the requested Studio decision and Part 2 item on this unmerged branch. Friction 104 records the observed failure first. No contract, schema, producer, verifier or consumer specification was changed; no claim of red/green or dry-run success. No render or release was created. A precise approval request must follow inspection of the eventual new-format input bindings; it cannot be pre-filled now.

## Safe checks on partial documentation step

- Documentation/friction step `5bee5e0c3e4e42fe3ffaeca86cc87d1e70c85ca8` was committed and pushed. Documentation test: `Ran 6 tests` / `OK`. EP2 offline rebuild: `PASS`; SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`; historical comparison `PASS`; `EXPORTED_WITH_GAPS`, gap count 1.
- Existing acceptance on that step: `Owner-approved Phase 1 acceptance: ran=638 failures=0 errors=0 skipped=0 successful=true suites=24 suites_passed=24`. This does not test the requested new format, which is not implemented.
- Same-main comparison: `LEGACY_COMPARISON base_ids=91 branch_ids=91 new=0 removed=0 base_tests=1268 branch_tests=1268`; both runs `failures=2 errors=89 skipped=0 suites=44 suites_passed=24`. One suite-level import error is counted as a failure ID.
- Requested red/green new-verifier tests and rehearsal-02 dry-run: NOT_RUN; the new format is unimplemented and a restored-project export needs new scoped consent. No merge or branch deletion: the definition of done is not met. Existing lessons L159, L200 and L217 cover the setup and grouped-token findings; no duplicate lesson added.
