# Handoff v3 contract — task ledger

Branch: `handoff-v3-contract`, created and pushed from `606c148`. Owner scope: v2 frozen for published v2 releases; new handoffs use v3, no plate catalogue; do not change v2 rules or fixtures, releases, tags, Teapot Dome locked assets or Studio. Do not export the Teapot Dome handoff in this task.

## Red check

A proposed minimal synthetic v3 payload with per-shot visual intent and no catalogue, routed to the existing v2 verifier, was rejected before any new v3 logic existed. Unittest summary: `Ran 1 test in 0.003s`, `FAILED (errors=1)`; exact failure: `ValueError: Unsupported handoff schema`. The exact red scaffold and output are retained in `docs/evidence/handoff-v3-red/`, outside the formal test suites; the candidate is minimal and is not proof of a complete v3 contract. A full valid-v3 fixture and green regression are still required.

## Frozen v2 README conflict

The owner simultaneously requested an explicit marker in `TOOLCHAIN/SYSTEM/contracts/handoff-v2/README.md` and no change to v2 rules or its baseline. `front_handoff_v2.py` embeds that README into the v2 ZIP and its verifier requires the embedded bytes to match the current README (apart from a pinned pre-K25 exception). In a disposable contract copy, prepending `v2 only` led the unchanged verifier to reject an otherwise passing pinned baseline: `V2 README or gap appendix changed`. The actual v2 file was not changed. The owner resolved this conflict: frozen directories are never edited; version status lives only in `TOOLCHAIN/SYSTEM/contracts/VERSIONS.md`, outside versioned directories.

## State

The owner resolved FRICTION_LOG #39 by keeping frozen directories byte-unchanged and placing version status solely in `TOOLCHAIN/SYSTEM/contracts/VERSIONS.md`. The v3 contract is specified by `TOOLCHAIN/SYSTEM/contracts/handoff-v3/README.md` and its JSON Schemas. The minimal v3 contract has a read-only verifier and dispatcher; there is no v3 exporter. The aligned formal synthetic test is green, and the older red evidence remains historical. No Teapot Dome export, release, tag or merge was performed.

## Verification at previous stop (prior task)

- Acceptance: 594 tests, 0 failures, 0 errors, 0 skipped; 19/19 suites PASS.
- Legacy: 1224 tests, 2 failures, 89 errors, 0 skipped; 0 new failure/error IDs versus main.
- V2 baseline: PASS; SHA-256 and size match the pinned document-only baseline.
- Withdrawn fallback phrase search across tracked repository: 0 matches. V2 specification body, v2 README and the two v2 rule files are byte-identical to `606c148`.
- Main was not merged. The v3 implementation, production-valid fixture, green regression and v3 contract README remain unfinished.

## Part 2 — assembler inspection, before new contract files

`front_handoff_v2.py` sets the v2 contract directory explicitly and embeds named files:

```python
CONTRACT = Path(__file__).resolve().parents[2] / 'contracts' / 'handoff-v2'
```

```python
        'schema/manifest.schema.json': (CONTRACT/'manifest.schema.json').read_bytes(),
        'schema/ledger.schema.json': (CONTRACT/'ledger.schema.json').read_bytes(),
        'schema/shots.schema.json': (CONTRACT/'shots.schema.json').read_bytes(),
        'schema/episode.schema.json': (CONTRACT/'episode.schema.json').read_bytes(),
        'README.md': (CONTRACT/'README.md').read_bytes(),
```

```python
    for name in ('words', 'spans', 'accepted-timing', 'owner-timing'):
        payload['schema/' + name + '.schema.json'] = (CONTRACT/(name + '.schema.json')).read_bytes()
```

No contracts-directory glob occurs in `_assemble`. The only glob in that function is `rs.root.glob('Episode_Claim_Ledger*.csv')`, which enumerates the project root, not contracts. The separate output-directory export uses `shutil.copytree(CONTRACT, staging/'schema')`, copying only the v2 directory, not its parent; a sibling VERSIONS.md is not embedded. Inspection confirms the requested scope, not a claim that no other glob exists anywhere in the module.

## Part 2 — red candidate against draft schemas

Validation used `jsonschema==4.23.0`, Draft 2020-12, without changing the archived candidate. All 11 schemas passed meta-validation. The following are **all** schema-reported mismatches; cross-file checks and missing-member evidence are not certified by schema validation.

### `manifest.json` — 42 mismatches

- `$` (required): 'authority' is a required property
- `$` (required): 'bindings' is a required property
- `$` (required): 'episode' is a required property
- `$` (required): 'gap_count' is a required property
- `$` (required): 'input_fingerprint' is a required property
- `$` (required): 'inputs' is a required property
- `$` (required): 'ledger_path' is a required property
- `$` (required): 'producer' is a required property
- `$` (required): 'self_hash_policy' is a required property
- `$` (required): 'source_captures' is a required property
- `$` (required): 'status' is a required property
- `$.expected.files` (minimum): 7 is less than the minimum of 37
- `$.files` (required): 'GAPS.md' is a required property
- `$.files` (required): 'README.md' is a required property
- `$.files` (required): 'claims/ledger.json' is a required property
- `$.files` (required): 'claims/source-ledger.csv' is a required property
- `$.files` (required): 'directing/validation.json' is a required property
- `$.files` (required): 'episode.json' is a required property
- `$.files` (required): 'evidence/audio-intake-receipt.json' is a required property
- `$.files` (required): 'evidence/duration-plan.json' is a required property
- `$.files` (required): 'evidence/narration-export.json' is a required property
- `$.files` (required): 'evidence/text-audit.json' is a required property
- `$.files` (required): 'evidence/timing-confirmation.json' is a required property
- `$.files` (required): 'evidence/timing-state.json' is a required property
- `$.files` (required): 'schema/directing-inputs.schema.json' is a required property
- `$.files` (required): 'schema/directing-validation.schema.json' is a required property
- `$.files` (required): 'schema/episode.schema.json' is a required property
- `$.files` (required): 'schema/gaps.schema.json' is a required property
- `$.files` (required): 'schema/ledger.schema.json' is a required property
- `$.files` (required): 'schema/manifest.schema.json' is a required property
- `$.files` (required): 'schema/owner-timing.schema.json' is a required property
- `$.files` (required): 'schema/shots.schema.json' is a required property
- `$.files` (required): 'schema/spans.schema.json' is a required property
- `$.files` (required): 'schema/timing.schema.json' is a required property
- `$.files` (required): 'schema/words.schema.json' is a required property
- `$.files` (required): 'script/narration-script.txt' is a required property
- `$.files` (required): 'script/sentence-spec.json' is a required property
- `$.files` (required): 'script/text-lock.json' is a required property
- `$.files` (required): 'script/visual-intent-draft.md' is a required property
- `$.files` (required): 'timing/owner-timing.json' is a required property
- `$.files` (required): 'timing/spans.json' is a required property
- `$.files` (required): 'timing/words.json' is a required property

### `timing/shots.json` — 5 mismatches

- `$` (required): 'clock' is a required property
- `$` (required): 'frame_interval' is a required property
- `$.shots[0]` (required): 'claim_ids' is a required property
- `$.shots[0]` (required): 'end_seconds' is a required property
- `$.shots[0]` (required): 'start_seconds' is a required property

### `timing/timing.json` — 12 mismatches

- `$` (required): 'alignment_status' is a required property
- `$` (required): 'audio' is a required property
- `$` (required): 'estimated' is a required property
- `$` (required): 'owner_package_timing_sha256' is a required property
- `$` (required): 'run_key' is a required property
- `$` (required): 'schema_version' is a required property
- `$` (required): 'stitch_gap_ms' is a required property
- `$` (required): 'timing_basis' is a required property
- `$` (required): 'timing_policy' is a required property
- `$.spans[0]` (required): 'end_seconds' is a required property
- `$.spans[0]` (required): 'narration' is a required property
- `$.spans[0]` (required): 'start_seconds' is a required property

### `GAPS.json` — PASS


### `directing_inputs.json` — 1 mismatches

- `$` (required): 'run_key' is a required property

## Part 2 — final checks

- Acceptance: 594 tests, 0 failures, 0 errors, 0 skipped; 19/19 suites PASS.
- Legacy: 1224 tests, 2 failures, 89 errors, 0 skipped; 0 new failure/error IDs versus main.
- V2 baseline: PASS; SHA-256 and size match the pinned document-only baseline.
- Acceptance was repeated after the SHA-256 schema clarification, with the same result. The legacy comparison against main `3f79bbe` found 91 known failure/error IDs on each side, with 0 new and 0 removed.
- All 11 v3 schemas pass Draft 2020-12 meta-validation; exact-length SHA-256 checks reject an appended newline. The unchanged red candidate has 42 manifest, 5 shots, 12 timing and 1 directing-inputs schema mismatches; GAPS validates. The complete mismatch list is above.
- The frozen v2 directory and the three protected v2 source files are byte-identical to `606c148`; the red candidate is unchanged from `40dfc12`. No v3 validator or dispatcher was added, and no Teapot Dome export, release, tag or merge was performed.

## Minimal v3 contract — scope change

The owner requested the smallest Studio text-only rehearsal. Kept exactly manifest, locked script, narration WAV, timing, shots, intent-only directing sidecar and GAPS. Removed 30 previously required members: README.md, GAPS.md, episode.json; script/text-lock.json, script/sentence-spec.json, script/narration-script.txt, script/visual-intent-draft.md; claims/ledger.json, claims/source-ledger.csv; timing/owner-timing.json, timing/words.json, timing/spans.json; evidence/audio-intake-receipt.json, evidence/duration-plan.json, evidence/narration-export.json, evidence/text-audit.json, evidence/timing-confirmation.json, evidence/timing-state.json; directing/validation.json; and all 11 schema/*.schema.json package members. Also removed conditional directing/owner-request.txt. These are producer evidence or contract/runtime documentation, not required for the Studio text-only render; producer gates remain mandatory before export. Removed six installed schema files for members no longer in the package: directing-validation, episode, ledger, owner-timing, spans and words. The five remaining schemas describe the five JSON members.

## Minimal v3 red before implementation

The aligned synthetic acceptance test ran against the frozen v2 reader before the dispatcher existed and failed as expected: `ValueError: Unsupported handoff schema` (`FAILED (errors=1)`). This is the red check, not a successful v3 verification. The formal suite includes the positive case and negative cases before implementation.

## Minimal v3 verifier

The dispatcher selects only the exact schema/version pair and delegates v2 to the unchanged verifier. The v3 path validates installed schemas, exact membership, hashes, bindings, sidecar intent, counts and timing; no exporter was added. The 12-test formal v3 suite passed (`Ran 12 tests ... OK`), including the previously red positive and the requested negative cases.

## Minimal v3 final checks

- Acceptance: 606 tests, 0 failures, 0 errors, 0 skipped; 20/20 suites PASS.
- Legacy: 1236 tests, 2 failures, 89 errors, 0 skipped; 0 new failure/error IDs versus b12854a.
- V2 baseline: PASS; SHA-256 and size match the pinned document-only baseline.
- Legacy ID comparison: baseline=91, branch=91, new=0, removed=0
- Formal v3 green summary: `Ran 12 tests in 0.057s` / `OK`; the tests also ran as part of acceptance. The pre-wiring red evidence is retained in `docs/evidence/handoff-v3-minimal-red/output.txt`.
- The frozen v2 directory and three v2 rule sources match `606c148` byte-for-byte. The existing historical pre-K25 fixture also verified through the dispatcher using the unchanged v2 verifier.
- No project handoff was exported; no release, tag, main, frozen contract or fixture was changed. No v3 exporter exists.

## Part 2a — manifest-coverage red

A real omitted `GAPS.json` manifest entry is already rejected by the required-properties schema. The independent verifier coverage test isolates that protection by substituting a no-op for manifest schema validation only; before the new check it is red: `AssertionError: ValueError not raised`. The ordinary negative test passed both before and after; this is defense in depth, not evidence that the unmodified verifier accepted the malformed archive.

The verifier now explicitly requires `set(manifest.files) == MEMBERS - {manifest.json}` independently of schema validation. The full v3 suite passes (`14 tests`, `OK`).

## Part 2a — blocked scoped export consent

The existing `front_handoff_v2._assemble(..., include_directing=False)` checks the sealed `TIMING_ACCEPTED` state, native `script_locks.text_lock`, confirmed owner listening and exact visual-intent mapping without reading a catalogue. The existing `front_safety.require_consent` checks the project/epoch and excludes doctor-only grants, but does not check whether the actual recorded owner message authorizes handoff export. A synthetic, mocked-project test with a real temporary consent record whose message was `Approve audio only. Do not export a handoff.` returned successfully from `require_consent(..., "operation")`; no export was invoked. `current_consent.allowed` has no handoff-export scope. Treating either as the requested export-specific gate would broaden the grant. The requested reuse-only gate therefore cannot be satisfied as specified; see FRICTION_LOG #40. No exporter, project export or merge was performed.

## Part 2a — verification at blocked stop

- Acceptance: 608 tests, 0 failures, 0 errors, 0 skipped; 20/20 suites PASS.
- Legacy: 1238 tests, 2 failures, 89 errors, 0 skipped; 0 new failure/error IDs versus 3c0d092.
- V2 baseline: PASS; SHA-256 and size match the pinned document-only baseline.
- Legacy ID comparison: baseline=91, branch=91, new=0, removed=0
- Formal v3 coverage suite: `Ran 14 tests in 0.076s` / `OK`. Existing v2 directory and protected rule sources remain byte-identical to `606c148`. No exporter or merge was performed.

## Part 2a resumed — scoped consent red

Before a scope-specific check existed, the synthetic audio-only record passed the existing general gate, and the new required-rejection test failed: `AssertionError: ValueError not raised` (`FAILED (failures=1)`). This red test used the existing general gate as the pre-implementation fallback; no real owner approval was created.

The new v3-specific consent check requires the unchanged general consent gate, a structured `handoff-export-v3` scope, project/run identity, four exact input hashes, actual message and reference, and the hash of the current general grant. Scope is not inferred from the message. Five unit tests pass, including audio-only, wrong scope and wrong input; this is a cooperative local record, not cryptographic authentication. The owner expressly authorized this additional scope check.

## Part 2a resumed — synthetic exporter

The v3 producer reuses `_assemble(..., include_directing=False)` (including the sealed accepted timing, native `script_locks.text_lock`, and confirmed listening checks), `front_safety.require_consent`, and the additional `require_export_consent`. It creates no catalogue input and produces exactly the seven v3 members. Consent binds the source accepted timing bytes and the normalized v3 shots bytes; the package's timing binding instead names its reduced v3 timing bytes. The two hashes intentionally cover different representations.

To request export approval, first show the owner the result of `python3 -B TOOLCHAIN/SYSTEM/scripts/python/front_handoff_v3_export.py inspect --project PROJECT --ledger LEDGER`. Record the owner's actual approval and reference, and supply the exact displayed JSON without editing it:

```sh
python3 -B TOOLCHAIN/SYSTEM/scripts/python/front_handoff_v3_export.py consent --project PROJECT --ledger LEDGER --bindings 'DISPLAYED_BINDINGS_JSON' --message 'ACTUAL_OWNER_APPROVAL' --intent-ref 'ACTUAL_APPROVAL_REFERENCE'
```

A general front grant must already exist. This records only export consent; it does not authorize render or publication. The scope record is local and is not cryptographic authentication. An existing scoped record is never silently overwritten.

## Additional consent red evidence

Against the preexisting general gate alone, synthetic wrong-scope and wrong-input records both failed the rejection tests: `AssertionError: ValueError not raised`; summary `FAILED (failures=2)`. The reproducible scaffold and output are in `docs/evidence/handoff-v3-consent-scope-red/`. This illustrates the old gate only; the scoped gate is exercised by the green formal suite.

## Part 2a resumed — branch checks

- Scoped consent and synthetic exporter: `Ran 15 tests in 6.152s` / `OK`.
- Acceptance: 623 tests, 0 failures, 0 errors, 0 skipped; 21/21 suites PASS.
- Legacy: 1253 tests, 2 failures, 89 errors, 0 skipped; 0 new failure/error IDs versus 048748f.
- Legacy ID comparison: baseline=91, branch=91, new=0, removed=0. One suite import failure is counted by suite ID.
- V2 baseline: PASS; SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, size 19633404 bytes; historical comparison PASS.
- The v2 contract directory, `front_handoff_v2.py`, `handoff_contract.py`, `directing_inputs.py`, and frozen `HANDOFF_SPEC.md` body are byte-identical to `606c148`.
- Only a synthetic v3 project was exported. No Studio files, release, tag or real project was changed.
