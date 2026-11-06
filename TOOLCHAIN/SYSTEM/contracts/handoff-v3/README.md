# Handoff v3 contract — draft, not implemented

Status is defined only by `../VERSIONS.md`. This document and the schemas specify a future producer and verifier; they do not assert that either exists. Handoff v2 remains a frozen contract for previously published v2 releases. This contract covers new handoffs, not rendering or publication.

## Scope and asset boundary

Phase 1 delivers one nonempty `visual_intent` per approved sentence shot. **No plate catalogue or asset list is part of v3**, including in the sidecar or metadata. Studio sources, clears and verifies all visual assets, including owner-approved atmosphere plates; `ASSETS.json` belongs to Studio and is not a v3 member. Source citations in the claim ledger are evidence references, not an asset list. A handoff never grants factual, artwork, render or media-publication approval.

## Exact ZIP membership

Paths are relative to the ZIP root, case-sensitive. All entries below are **required** unless expressly marked conditional. No other entries are allowed. `manifest.json` counts as a file; it is not a key in its own `files` object.

- `manifest.json`, `README.md`, `GAPS.json`, `GAPS.md`, `episode.json`
- `script/locked-script.md`, `script/text-lock.json`, `script/sentence-spec.json`, `script/narration-script.txt`, `script/visual-intent-draft.md`
- `audio/narration.wav`
- `claims/ledger.json`, `claims/source-ledger.csv`
- `timing/timing.json`, `timing/owner-timing.json`, `timing/words.json`, `timing/spans.json`, `timing/shots.json`
- `evidence/timing-state.json`, `evidence/timing-confirmation.json`, `evidence/audio-intake-receipt.json`, `evidence/narration-export.json`, `evidence/text-audit.json`, `evidence/duration-plan.json`
- `directing_inputs.json`, `directing/validation.json`
- `schema/manifest.schema.json`, `schema/shots.schema.json`, `schema/timing.schema.json`, `schema/gaps.schema.json`, `schema/directing-inputs.schema.json`, `schema/directing-validation.schema.json`, `schema/episode.schema.json`, `schema/ledger.schema.json`, `schema/words.schema.json`, `schema/spans.schema.json`, `schema/owner-timing.schema.json`
- **Conditional:** `directing/owner-request.txt` only when a genuine project-specific owner directing request exists. It is evidence of the request, not authenticated consent or artwork clearance. If absent, omit both the member and its manifest entry.

The ZIP has 37 required entries including `manifest.json`; the conditional file makes 38. The producer and verifier must derive the actual count from membership and compare it to `manifest.expected.files`, not assume a fixed episode count. The manifest schema independently lists all allowed paths. The external `CHECKSUMS.sha256` contains exactly two ASCII lines: `<zip SHA-256>  <actual ZIP filename>` and `<manifest SHA-256>  manifest.json`, each ending in a newline; it is not inside the ZIP. Paths may not contain empty, `.` or `..` segments, backslashes, NULs or absolute paths.

## Manifest and integrity

`manifest.json` has schema `timeledger.studio-handoff.v3` and integer `schema_version: 3`. Its complete fields and nested types are defined by `schema/manifest.schema.json`: `schema`, `schema_version`, `status`, `input_fingerprint`, `producer`, `episode`, `inputs`, `files`, `gaps`, `gap_count`, `source_captures`, `authority`, `self_hash_policy`, `expected`, `bindings`, and `ledger_path`. Objects with `additionalProperties: false` are closed.

- `files` contains exactly every ZIP member other than `manifest.json`, each with its byte length and lowercase SHA-256 of actual bytes. ZIP membership, size, and digest must match, including all embedded schemas. The manifest is instead covered by the external checksum; no self-hash is claimed.
- `expected.files`, `expected.shots`, and `expected.gaps` are integer counts: `files` is 37–38, `shots` is at least 1, and `gaps` is nonnegative. They must equal the actual ZIP entry count, actual `timing/shots.json` shot count, and actual `GAPS.json` gap count, respectively. `gap_count` and manifest `gaps` must agree with that gap list. Consumers derive expectations from the selected release's manifest and independently recount; they must not hard-code EP2 counts.
- `bindings` contains SHA-256 values for the exact locked script, WAV master, accepted timing, normalized shots and directing sidecar (`script_sha256`, `master_sha256`, `timing_sha256`, `shots_sha256`, `directing_inputs_sha256`). Each must match the respective payload bytes and the corresponding manifest `files` entry. The shots hash covers every shot's `visual_intent`; the sidecar binds these same script, master, timing and shots bytes.
- `episode` must equal `episode.json` after removing the latter's `schema` key; its script, text-lock, master, timing and words hashes must match their members. `render_approval` and `publication_approval` must be false.
- `inputs` records source file hashes and sizes; it is provenance, not independent proof. `ledger_path` is the safe project-relative source-ledger path. `producer` identifies the producer and its source digest; `source_captures`, `authority`, and `self_hash_policy` explain limits rather than grant approval.
- Recompute `input_fingerprint` as SHA-256 over UTF-8 canonical JSON plus one trailing newline: object `{schema, inputs, schemas, readme, producer, ledger_path}`, where `schemas` maps each `schema/` member to SHA-256 of its actual bytes, and `readme` is the SHA-256 of the entire ZIP `README.md`, including its gap appendix. Canonical JSON uses Python-equivalent `ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False`. The fingerprint is not a substitute for checking every file hash.

## Directing sidecar and shots

`directing_inputs.json` has **schema `timeledger.directing-inputs.v2`**. This `v2` is the independently versioned directing-sidecar schema, not handoff v2: the older sidecar v1 requires plate vocabulary, whereas sidecar v2 records only intent. Handoff v3 requires sidecar v2; the frozen v2 handoff and its sidecar v1 remain unchanged.

The sidecar is a closed object with `schema`, `run_key`, `bindings`, and `shots`. `run_key` must be nonempty and match the manifest episode and `episode.json`. Bindings are `script_sha256`, `master_sha256`, `timing_sha256`, and `shots_sha256`, matching both actual payload bytes and manifest bindings. Each closed `shots` row has exactly `shot_id`, `narration`, and `visual_intent`, in the same order and with identical values as `timing/shots.json`. Shot IDs must be unique. `visual_intent` is a lowercase identifier matching `^[a-z][a-z0-9_]*$`, never `none`. No asset entities, plate names, labels, image lists or asset clearances are sidecar fields.

Every shot corresponds to one exact, ordered approved sentence; its narration, claim IDs and contiguous `[start_frame,end_frame)` windows match the sentence specification, spans, accepted timing and owner timing. The recipe-bearing draft must have a unique, ordered exact-sentence match for every shot and agree with its intent. Frames, seconds, FPS, WAV duration and clock must agree within one frame; each shot is at most 30 seconds. Words must be chronological and within the master duration; any word `shot_id` must name a real shot. All existing text-lock, owner-listening and claim-mapping evidence checks remain required. A human listening review is not proof of exact word boundaries.

At production, validate the project timing-state seal and `TIMING_ACCEPTED` status, native Text Lock and spoken fingerprint, reviewed sentence spec and ledger projection, intake receipt bindings, and the actual owner checkpoint record. The confirmed record must have schema `reviewed-estimate@1`, evidence basis `owner-listening-checkpoints@1`, status `CONFIRMED`, and no blocked shots; its script, lock, narration, master and timing bindings must match the accepted source bytes. The intake receipt must bind the delivered master, words and owner timing. The producer validates source-only references before packaging. The offline consumer verifies the corresponding embedded evidence and bindings it can actually observe; it must not claim to have verified a source capture or project-only file that is not bundled.

`directing/validation.json` is a reproducible report conforming to `schema/directing-validation.schema.json`: schema, `status: PASS`, `shot_count`, and the four sidecar bindings. The verifier recomputes it from the sidecar and payload and rejects a discrepancy. It is not approval of imagery.

## Gaps and evidence limits

`GAPS.json` conforms to `schema/gaps.schema.json` and is the authoritative list. Each gap has a nullable or nonempty single-line `claim_id`, a nonempty single-line `field`, and a nonempty single-line honest `reason`. An empty list is valid. The manifest repeats exactly the same list. Generate `GAPS.md` deterministically as UTF-8. Start with these exact lines followed by two newline characters:

```text
# Explicit handoff gaps

No values were inferred to fill these gaps. They do not block this export.
```

Then append one line per gap, in order, using the following pattern and a final newline:

```text
- `<claim>` / `<field>`: <reason>
```

`<claim>` is `episode` for null and otherwise the exact claim ID. In claim and field, escape each backslash as two backslashes and then escape each backtick with a backslash; write reason verbatim. With zero gaps the header is the entire file. The verifier regenerates and compares the exact bytes. `status` is `EXPORTED_WITH_GAPS` when the list is nonempty, otherwise `EXPORTED`. The package README consists of this contract README followed by `\n## Package-specific explicit gaps\n\n` and the exact `GAPS.md` bytes. No missing value is invented.

Gaps describe actual missing information; they must not be used to replace a required file, hash, visual intent, matching sentence, text lock, confirmed listening record, or consent. Source captures are reference metadata, not bundled or independently verified. Exact asset acquisition and clearance are Studio responsibilities, not a handoff gap or permission.

## Verifier rejection rules

Select by exact manifest schema and version; never apply v3 rules to a v2 archive or silently fall back on an unknown version. Reject duplicate ZIP members, unsafe paths, symlinks, encryption, any ZIP member larger than 600,000,000 uncompressed bytes, invalid/duplicate-key/nonfinite JSON, unsupported schema keywords, missing or unexpected files, schema mismatches, mismatched lengths or hashes, bad fingerprint, incorrect manifest expected counts, incorrect gap parity/status, and missing external checksum verification. Compare embedded schemas and the contract README to the installed v3 contract bytes, not attacker-supplied schemas alone.

Reject absent or changed required evidence, unapproved or stale Text Lock or listening bindings, mismatched script/master/timing/words/shot hashes, a malformed, compressed or non-PCM master, altered sentence/claim mapping, invalid or noncontiguous timing, bad word timestamps, absent, changed, reordered or `none` visual intents, inconsistent or forged sidecar/report, and any plate catalogue, visual-asset list or claimed artwork approval. Reject a sidecar that changes any accepted audio, timing, words or locked narration. Verify source references and declared limitations without treating structural validity as independent factual verification. All these cross-file checks are required in addition to the JSON Schemas; schemas alone do not establish them.
