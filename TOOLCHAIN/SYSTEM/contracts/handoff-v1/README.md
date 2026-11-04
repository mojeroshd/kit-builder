# TimeLedger -> Studio handoff schema v1 (frozen at Milestone 1)

Contract identifier: `timeledger.studio-handoff.v1`. This is data, not render code.
No kit renderer, review receipt G021-G026, scanner, studio implementation, network,
ASR, provider credential or dependency installation is required to consume it.
Incompatible field/type/meaning changes require a NEW schema version. Do not mutate
v1 to make an old consumer accept a new representation. Schemas are JSON Schema
Draft 2020-12; cross-file invariants below are normative too.

## Export and verify

From the front-half development kit:

```bash
python -B run.py handoff export --project "$PROJECT" --out "$OUT" \
  --ledger Episode_Claim_Ledger_KREUGER_R3.csv
python -B run.py handoff verify "$ARCHIVE"
sha256sum -c CHECKSUMS.sha256
```

The CSV path is relative to PROJECT, not the current directory. If there is more
than one ledger, explicit selection is mandatory. No "latest" guess is made.
The exporter never writes the project, renews Text Lock, edits narration, changes
master samples, aligns words, stretches timing, renders, downloads, or grants
review/publication consent. Existing accepted evidence is rechecked. A missing
or changed lock/master/timing acceptance is an ERROR, not a ledger gap.

The command atomically publishes a directory containing the ZIP, CHECKSUMS.sha256,
the extracted manifest/README/gap report and schemas. Identical inputs produce
identical archive bytes and a repeat returns NOOP. Existing conflicting output
is never overwritten. Dot-prefixed `.partial-*` directories after a process kill
are uncommitted work, not deliverables; rerun creates and verifies a fresh result.
ZIP members use fixed dates, permissions, order and ZIP_STORED, with no wall-clock
timestamp. ZIP size is intentionally larger than a recompressed WAV archive.

## Member map and semantics

- `manifest.json`: contract version, input fingerprint, original input identities,
  per-payload SHA-256/byte size, episode identity and ALL explicit gaps.
- `script/locked-script.md`: original script bytes including beat/chunk structure.
  Do not replace it with the voice export or normalize its numbers/punctuation.
- `script/text-lock.json`: original lock, not a newly minted approval.
- `script/narration-script.txt`: original owner narration export. It is not
  necessarily byte-identical to the structurally formatted locked script.
- `claims/ledger.json`: complete selected ledger, including non-narrated,
  unresolved or contradicted rows. `evidence_status` must not be ignored.
- `claims/source-ledger.csv`: byte-exact selected CSV for provenance/no-loss audit.
- `audio/narration.wav`: byte-exact, accepted owner PCM WAV.
- `timing/timing.json`: original accepted KIT timing bytes; contains `spans`.
- `timing/owner-timing.json`: original owner timing bytes; contains `shots`.
- `timing/words.json`: original word timestamp bytes. ASR overlaps, unmatched
  words, precision limits and boundary-crossing words are not silently repaired.
- `timing/spans.json`: original Text Lock/owner-export shot narration list.
- `timing/shots.json`: portable normalized view copied from accepted timing,
  with verbatim IDs/narration, original boundaries and claim mappings.
- `episode.json`: run/project identity, clock, artifact hashes, precision and
  explicitly false render/publication approval fields. Unknown title/language
  are null and listed as gaps; run_key is not converted into an invented title.
- `evidence/*`: original state, confirmation, intake, narration export, text audit
  and duration plan. Paths inside these historical receipts refer to the ORIGINAL
  project, not to ZIP locations. `manifest.files` is the ZIP member authority.
- `schema/*`: v1 JSON schemas. Raw accepted upstream documents permit extra keys
  so they remain byte-exact; normative identity/clock checks still apply.
- `GAPS.json`, `GAPS.md`: machine- and human-readable mirrors of manifest gaps.
  The exported README appends the same complete package-specific gap list.

## Claims and explicit gaps

Each claim has `claim_id`, `text`, `source`, `limitations`, `quantities`, status,
scope/contradictions, source CSV row, all original fields, sentence metadata and
`shot_ids`. No factual status is upgraded by export.

`source` preserves independent ordered arrays of refs, URLs, capture filenames,
checksums and a verbatim locator. These are NOT asserted to be positionally
zipped one-to-one. Source metadata is copied, not resolved or fact-checked.
Source capture paths are reference metadata only: capture files are not bundled,
fetched, or independently verified. The studio must obtain/verify any actual
scan assets separately and must not label a typeset excerpt as a historical scan.

`quantities = null` means NO structured quantity data exists in the source ledger.
It does not mean zero quantities, no numeric claims, or permission to invent them.
The exporter deliberately does not extract years/amounts/dates from prose.
An explicitly supplied `quantities_json` CSV cell may contain an array of:

```json
{"kind":"amount","value":"125000000","unit":"USD","literal":"125 million dollars"}
```

Kinds: amount/date/year/count/percentage/other. `value` is a string to avoid
floating-point corruption; a date/year retains its explicit source precision.
`unit` may be null. The example is a schema example, NOT an added claim.
`[]` is accepted only when explicitly provided by the source; missing -> null.

Missing source refs/URLs, locator, limitations and quantities are manifest gaps.
Every gap has claim_id (null for episode-level metadata), field and reason.
No inferred replacement, fabricated source or silent default is written. Gaps
DO NOT BLOCK the approved Kreuger export. They do NOT certify completeness or
allow the studio to disregard factual limitations. Status is EXPORTED_WITH_GAPS.

A sentence is attached to a shot ONLY when its whitespace-normalized verbatim
text has exactly one match in the accepted shot narration. Ambiguous/missing
matches are gaps, never semantic guesses. Base ledger rows without sentence
metadata remain unmapped. Shot `claim_ids` is the reverse index of those exact
matches, not a claim that every sentence has newly passed a coverage gate.

## Time, audio and ownership

- Frame intervals are HALF OPEN: [start_frame, end_frame). Last frame index is
  total_frames - 1. Global frame zero is master sample/time zero. No transition
  leads or studio ownership rules are introduced by this handoff.
- Seconds are original JSON numbers; frames are original integers. The exporter
  checks source rounding and exact contiguous frame tiling, not a new clock.
- 24-shot Kreuger is 15744 frames at 30 fps (524.8 seconds). Original WAV is
  24000 Hz mono. The studio must retain those timings unless the owner explicitly
  starts a separate change process. Sample rate is not fps.
- Words retain ASR times. A word may cross a shot boundary and two ASR word
  intervals may overlap. A `matched` flag is not measured acoustic verification.
- `estimated=true`, `alignment_status=UNVERIFIED` and owner-confirmed precision
  limits remain true. Null historical run_key is not silently rewritten.
- Owner confirmations are hash-bound declarations, not cryptographic
  authentication and not render review or publication consent.

## Kreuger legacy exception

The approved legacy exception is limited to this exact tuple:

- run_key: RUN-20261031-ivar-kreuger-e1
- locked script SHA-256:
  c1b2073a3db57864a4d577bd205c9c53b66ab24fa11137b03ca1a83e2dbfa0b6
- Text Lock SHA-256:
  b31d8d1635a55cf23e75b7c7c7e9b035d70c5de85f2331f7474c49dde4a766b8
- master SHA-256:
  7f8c1db211624e907f903ab93336fb39ef29a8813de1506054d8ad702e47b37b

The flag records this tuple, not a general waiver. Number words stay unchanged
in the already locked Kreuger artifacts. New drafts require digits; the
front-half text maintenance milestone implements that gate. Export never
re-locks or silently changes legacy text to satisfy a new drafting rule.

## Independent studio validation

1. Obtain the external checksum through the owner; verify the ZIP SHA-256 BEFORE
   trusting embedded metadata. Self-consistent hashes are not authentication.
2. Reject duplicate, absolute/traversal or symlink ZIP members; do not execute
   content. Verify the exact manifest member set and every file size/hash.
3. Validate manifest/ledger/shots/episode/raw timing JSON against bundled v1
   schemas and reject an unsupported schema version.
4. Verify WAV hash/PCM duration, script/lock hashes, word file hash, equal owner
   and accepted shot IDs/narration/boundaries, fps, total frames and tiling.
5. Inspect ALL gaps and evidence limitations before producing claim-based specs.
6. Keep manifest identity attached to every downstream studio result. This
   package itself grants no rendering or publication permission.

The manifest cannot hash itself without a circular definition. Its SHA-256 and
the ZIP SHA-256 are in external CHECKSUMS.sha256. Every other ZIP member is
hashed in manifest.files; the ZIP checksum covers the manifest too.
