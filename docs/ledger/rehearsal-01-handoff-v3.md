# Rehearsal 01 v3 handoff — task ledger

- Started on existing remote `rehearsal-01-handoff-v3` at `27d82df`; branch pushed before work. Repository confirmed private.
- Canonical checkout: `/vercel/sandbox/data/kit-builder-rehearsal-01-v3`; work and restore: `/vercel/sandbox/data/kit-v3-work/project`. Parent paths verified free of symlinks.
- Latest project checkpoint `CHECKPOINT_FRONT_RUN-20261105-teapot-dome-leases-e3_manual_cf753cd3a8fcf7b6.zip` verified against the GitHub release SHA-256 `c9555ae215f4b21b54375494686b488bdcfa8cd493e79fcfc4e63fbcfb4b4275`; its linked research archive also verified. Native restore returned PASS, 148 files, all hashes verified, state TIMING_ACCEPTED.
- Stop: an early doctor invocation, before recording the owner's fresh post-restore consent, returned `BLOCKED` with `Missing file: .front-runtime/CONSENT.json`. This was an agent sequencing mistake. Per the requested stop-on-gate-refusal rule, no inspect, consent, export, tag, release or merge was attempted. The prior checkpoint remains unchanged.
- Added the requested canonical-path and living-spec rules; see FRICTION_LOG entries 41–44.

## Resumed with clarified prerequisite rule

- The owner supplied the same actual Part 2b export approval again by reference; fresh general front consent was recorded with that verbatim message, intent reference `owner Part 2b prompt, 2026-11-06`, and zero provider quota. `front doctor` returned `READY_FOR_HANDOFF`; `fresh_consent` PASS.
- The earlier blocked doctor created `TimeLedger_CHANNEL/AUDIO_POLICY.json`: its CLI failure handler writes a runlog and manual failure checkpoint; `front_safety.create -> cap -> workflow_state.policy -> channel_file -> atomic_write` seeds the default policy. A separate failure probe reproduced this; a successful doctor probe did not create it. The original untracked file is not deleted, committed or packaged. See FRICTION_LOG #45.
- Updated the canonical-path stopping rule to permit the explicitly authorised prerequisite, then one retry, without weakening or pre-filling a gate.

## Part 2b inspect stop

- After general consent and the successful doctor, `front_handoff_v3_export.py inspect --project /vercel/sandbox/data/kit-v3-work/project` returned `{"status": "FAIL", "error": "Specify --ledger explicitly; no latest-ledger guessing"}`. The agent omitted the required `--ledger`; this is an assembler refusal after the authorised consent prerequisite, so the task stopped as instructed. No retry, scoped consent, v3 export, tag, release, or merge was attempted.
- Read-only follow-up verified the path recorded by `PROJECT.json` is `FRONT/handoff-ledger-87686747ec21b3b5450246df9a2fa246ea001c613b1e55929b35e8eebe901837/claims.csv`, with SHA-256 `87686747ec21b3b5450246df9a2fa246ea001c613b1e55929b35e8eebe901837` matching the project binding. This is identification, not an inspect or gate pass.

## Continued with explicit ledger

- The owner clarified that a missing CLI argument is an invocation error, not refusal of project state. The new permanent rule distinguishes self-caused invocation errors from project, consent and contract refusals. Exporter `--ledger` is shown as optional even though this real project needs it; see FRICTION_LOG #47.
- On continuation the sandbox remounted the same persisted workspace under canonical `/data` rather than `/vercel/sandbox/data`. The original project and checkout persist there; no project reset or restore was performed. See FRICTION_LOG #48.

## Real v3 export

- Explicit ledger: `FRONT/handoff-ledger-87686747ec21b3b5450246df9a2fa246ea001c613b1e55929b35e8eebe901837/claims.csv`; project binding and bytes match SHA-256 `87686747ec21b3b5450246df9a2fa246ea001c613b1e55929b35e8eebe901837`.
- Inspect returned four input hashes. Scoped `handoff-export-v3` consent recorded the owner's exact Part 2b message, intent reference `owner Part 2b prompt, 2026-11-06` and those unchanged bindings.
- First canonical export verified with `front_handoff_verify.py`: `{"directing_inputs": {"status": "PASS"}, "files": 7, "gap_count": 0, "schema": "timeledger.studio-handoff.v3", "shots": 9, "status": "EXPORTED", "zip_sha256": "897f50fe08899d09753f5e000871f6f42c89b9c1f7398938a4f6e4668ac74c43"}`. ZIP is 2508874 bytes; `CHECKSUMS.sha256` PASS. `GAPS.json` has `gaps: []`. These mechanical outputs do not establish independent factual accuracy, artwork clearance, render or public publication approval.

## Baseline pin and private prerelease

- Pin `904c31d3386a9183c8b1afeede16ca2cada89a1a` contains the v3 baseline row, 2508874 bytes, SHA-256 `897f50fe08899d09753f5e000871f6f42c89b9c1f7398938a4f6e4668ac74c43`. A second export at this pin was byte-identical and passed the dispatcher verifier.
- Created tag `rehearsal-01-handoff-v3` at the pin and private GitHub pre-release https://github.com/mojeroshd/kit-builder/releases/tag/rehearsal-01-handoff-v3 with exactly `HANDOFF_V3.zip` and `CHECKSUMS.sha256`. Repository privacy, prerelease status, GitHub asset digest, freshly downloaded checksum and verifier JSON all passed; downloaded verification matched pin verification.
- Stop before spec edit: the owner required the exact `f2d13c9` v2 Consumer verification structure with changes limited to tag, asset name, pin, baseline label, verifier and two asserts. The historical offline route runs `acceptance_rebuild.py`, which produces EP2 v2, not a v3 rehearsal; its printed success says 36 files/81 shots/1 gap/EXPORTED_WITH_GAPS, and it references a package README absent from v3. Those additional changes are needed for accurate instructions but not permitted by the stated change list. No spec commit, acceptance/legacy rerun, v2 baseline rerun or merge was made. See FRICTION_LOG #49.
- The first push after creating the identically named branch and tag was ambiguous (`src refspec ... matches more than one`); fixed by pushing the explicit branch refspec. See FRICTION_LOG #50.

## Latest-release specification

- Spec commit `e32969874d897fb87a24a9116a5e63fda84c9d3d` updates the Consumer verification section and the two requested permanent rules. The v2-only offline rebuild was removed; the section names all seven actual v3 members, uses the dispatcher and asserts the observed 7/9/0 EXPORTED and directing PASS.
- Executed the section's shell blocks in a fresh canonical directory: full producer clone at the pin, private release download, dispatcher and pinned BASELINES comparison all passed; output `PASS: baseline matches docs/BASELINES.md; 7 files, 9 shots, 0 gaps; EXPORTED`.
- Studio parser check skipped: read-only clone of Studio main failed with HTTP 403, `remote: Write access to repository not granted.` No Studio repository was changed. The independently passed Kit Builder consumer route does not demonstrate Studio parser compatibility. See FRICTION_LOG #51.

## Verification before merge

- Acceptance against base `27d82df` and the branch: each **623 tests, 0 failures, 0 errors, 0 skipped; 21/21 suites PASS**. Acceptance ID comparison: `baseline=0, branch=0, new=0, removed=0`.
- Legacy against the same base and branch: each **1253 tests, 2 failures, 89 errors, 0 skipped; 21/41 suites PASS**. Legacy ID comparison: `baseline=91, branch=91, new=0, removed=0`; one import failure is counted by suite ID. These are existing failures, not a passing legacy suite.
- Independent v2 baseline rebuild: `V2 baseline: PASS; SHA-256 05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4; size 19633404 bytes; historical comparison PASS`; the output checksum also passed.
- The first acceptance-report comparison incorrectly looked for the summary field `suites` in the full report and raised `KeyError: 'suites'`; after using the actual `reports` array the same comparison passed. See FRICTION_LOG #52.
