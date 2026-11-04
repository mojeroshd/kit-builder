# TimeLedger Studio handoff v2: sentence shots

Contract: timeledger.studio-handoff.v2. In this version shots correspond to sentence spans from the approved draft specification, not necessarily the chunk headings in the unchanged locked script. `script/sentence-spec.json` is the exact approved spec used to derive the sentence boundaries; export verifies it reproduces the locked script byte-for-byte. `timing/spans.json`, `timing/shots.json`, owner timing, accepted timing and words must agree. Frame windows are contiguous and owner boundaries are not changed. The master WAV and locked script are unchanged. Text Lock remains bound to script and spoken text, not shot segmentation.

The ZIP manifest lists hashes, source identities, explicit gaps and schemas. Review is owner-declared, not authenticated; timestamps are perceptually reviewed, not measured word accuracy. Source captures are reference metadata and are not bundled. No render or publication approval is created. V1 is unchanged; a v1-only consumer may reject this v2 package.

## Additive directing inputs (K25; independent sidecar version 1)

The current v2 shot schema requires a `visual_intent` string on each shot; the
tracked pre-K25 EP2 archive uses the earlier schema without that field. New
exports additionally require `directing_inputs.json`,
`directing/PLATE_CATALOG.txt` and `directing/validation.json`, all hashed in the manifest.
Historical pre-K25 archives retain their original bytes and may have no sidecar; the verifier
recognizes their pinned old README. A new export cannot opt out of directing validation.

The agent authors project-root `DIRECTING_INPUTS.json` and copies the supplied catalog to
project-root `PLATE_CATALOG.txt`. These are directing inputs, not rendered boards or an
advisor-authored board dependency. To obtain exact inputs without exporting or modifying
an episode, run `python -B TOOLCHAIN/SYSTEM/scripts/python/front_handoff_v2.py context
--project PROJECT --ledger PROJECT_RELATIVE_LEDGER --out NEW_OUTSIDE_CONTEXT_DIRECTORY`
(as one shell command). Context contains locked script, shots with existing visual_intent,
words, ledger and episode identity; it is not a handoff or an approval. Author labels,
entity vocabulary and topic boundaries from those inputs; then use the normal `front handoff`.
No automatic keyword mapper is claimed. Missing/invalid authored inputs block publication.

Sidecar schema: `timeledger.directing-inputs.v1`. `bindings` pins the run key and SHA-256
of locked script, normalized shots, accepted words, ledger JSON and supplied plate catalog.
`shots` has one row in sentence/shot order, with `shot_id`, `board_id`, `labels`, `entities`,
`numbers`, and unchanged `visual_intent`. Board IDs are consecutive runs of related sentences;
3-5 sentences is the target and outside sizes warn rather than fail. Topic changes and
literal-to-artwork suitability are agent-authored editorial judgments, not machine proof.

Each label has `label_id`, `text` (2-5 whitespace-separated words), `source` and `anchor`,
and `word_index_range`. `source.kind` is `narration` or `ledger`; its `char_range` selects
an exact source substring, and ledger sources also require a shot-mapped `claim_id`.
`anchor.text`/`char_range` selects the exact locked narration phrase. A ledger label must
have a spoken-equivalent narration anchor; absent a real anchor it cannot be timed and
is rejected, not assigned invented timestamps. Character offsets are zero-based Python
Unicode code points; all ranges are start-inclusive, end-exclusive. `word_index_range`
indexes the GLOBAL `timing/words.json.words` array (not shot-local whitespace words).
One entry can hold multiple words. The validator independently recomputes lexical anchors
using the existing spoken comparison tokenizer; no covered entry may have
`matched: false` or a conflicting shot ID. Older word packages may omit these optional
annotations; in that case lexical ownership is independently derived, not invented. It never changes words, times or locked narration.

Each per-shot `entities` row links one label to an episode `entity_id`, literal object and
plate name. Episode `entities` is the canonical visual vocabulary (one plate per entity),
including plate depiction and clearance exactly as catalogued. `MISSING` requires a one-line
description and appears once in episode `plate_needs`. Registered/pending plates are NOT
owner-cleared; this file does not approve artwork or rendering. Reusing a schematic refinery,
company office, document or money plate is not evidence of an actual historical building,
actual source document, or a cash-only transaction. Studio must retain narration qualifications.

Per-shot `numbers` links each numerical label to `label_id`, shot-mapped `claim_id` and an
exact copied ledger `quantity` (`kind`, `value`, `unit`, `literal`). All digit/spelled-out
numeric mentions need compatible quantity-literal backing; unrelated quantities do not pass.
No quantity, claim, script or timing is inferred or repaired by this validator. A missing
quantity requires a different nonnumeric exact label or a separately authorized ledger review.
For a new export, each shot and its sidecar row must carry the same nonempty,
non-`none` `visual_intent` from a unique, ordered exact-sentence match in
`DRAFT_SCRIPT_v2.md`. Without a draft, the intermediate mapping defaults to
`none`, which the required sidecar rejects; the draft is therefore required
for a successful new export. The EP2 project has 81 non-`none` intents; the
tracked pre-K25 ZIP has neither shot intents nor a directing sidecar.

The normal limit is 1-2 labels per sentence. The owner's explicit EP2 B1_C5 instruction
is the sole exception: `the money`, `the decisions`, `the public` (three labels, reported
as a warning). This does not permit three labels on other shots/episodes. EP2 has 12
`matched: false` word entries, all excluded from label ranges. A true flag alone is not
proof of lexical equality; independently unanchorable candidates are also rejected.

`directing/validation.json` records counts, warnings and limits. Full bundle verification
re-runs this validation, verifies all file hashes and bindings, and compares the report.
For a read-only directing-only check: `python -B TOOLCHAIN/SYSTEM/scripts/python/directing_inputs.py BUNDLE.zip`.
Use full `front_handoff_v2.py verify BUNDLE.zip` to check the complete ZIP, not just the sidecar.
No local PASS creates source, artwork, audio-accuracy, render or publication approval.
