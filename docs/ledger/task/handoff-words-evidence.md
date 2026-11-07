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


## Continuation: fixture-only work and consent stop

The owner withdrew the restored-checkpoint dry-run; no real project was restored or exported. Existing pushed branch was fast-forwarded at `fde578c3c571148180004cb54bd8bee11b04e618`, based on `adfe580a53e1e379a4d764d9064c4e1814610834`; checkout realpath is `/data/handoff-words-work/kit-sandbox/kit-builder`. Reuse: frozen v2 `words.schema.json` and `ledger.schema.json` unchanged; `v3_word_assembly.py`, isolated v3 exporter and verifier, existing fixture patterns, and Studio catalog's Lean document row and its note that ASR token timing is unverified. New implementation is draft, not the default handoff route.

Fixture-only verifier red before implementation: 5 tests, 4 failures and 1 error, all due to unsupported v3.1. Green after implementation: 7 tests PASS, including missing words, mismatched quotation, post-audio word, unknown member, null quotation/gap and mocked assembler projection. Historical v3 verifier regression also passed: total 21 tests. These do not constitute a gated exporter run: the fixture ZIP is built by a test helper and the assembler projection test mocks the assembler. The four failure scenarios assert their specific refusal reasons after hashes are recomputed.

C29 requires actual scope-explicit owner approval in the form the gate expects even for a scratch project; C16 requires exact inputs and hashes. The existing full-project fixture helper writes synthetic owner/consent attestations; these cannot be substituted for a real grant. The request authorizes fixture tests but does not approve the exact new v3.1 input hashes. Therefore a complete gated fixture export was not attempted with a fabricated grant or bypass, and no release, merge or branch deletion occurred. Further safe work needs the real scratch-project grant and exact v3.1 bindings; the new tests must also be registered appropriately, default new-handoff routing still needs attention, and C41's Studio catalog requirement needs resolving for the new reusable tool across separate repositories. No end-to-end or production-readiness claim is made.

Document test: 6 PASS. Nine EP2 fingerprint source files and frozen v2 schema match `origin/main` byte-for-byte. Offline EP2 rebuild PASS: `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`; historical comparison PASS. Existing acceptance: 638 tests, 0 failures/errors/skips, 24 suites PASS; it does not include the newly added suite. Same-main legacy comparison will be recorded after its in-progress run. An initial main-baseline invocation used a missing dependency symlink; rerunning with the existing sandbox dependency link restored the expected 1268-test baseline. Existing L155/L187 and L159/L200 cover dependency relocation; no duplicate lesson.

Final same-main legacy IDs: main 91, branch 91, new 0, removed 0; both ran 1268 tests with 2 failures, 89 errors and 0 skipped. This preserves existing known debt and does not exercise the unregistered new suite. Draft implementation must remain on the task branch until the gated fixture export, default routing, C41 catalog duty and all final gates are resolved.
