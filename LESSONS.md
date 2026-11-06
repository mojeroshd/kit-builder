# Lessons (append only; max 3 lines per task; future-useful only)

Index only. The canonical journal is `TOOLCHAIN/RULES/experience-journal.jsonl`; this file points at it and never replaces it. Promotion into the journal happens only in an authorized consolidation (`TOOLCHAIN/RULES/maintenance-memory.md`). One line per lesson, newest task at the bottom.

## EP2 / K23
- EP2: "its assignees" appears as "Sassanese" in words.json (matched: false). Cause unproven (TTS or ASR). Unmatched words must be flagged for Studio.
- K23 added visual_intent to the v2 schema without a version bump. The delivered EP2 bundle lacks visual_intent.
- Ledger scanning detects digits but not spelled-out numbers.
- Studio shows on-screen text only as exact substrings of narration or ledger; give clean phrases.

## Top journal lessons (id = experience-journal.jsonl)
- L05 (audio): ASR disagreements could trigger narration edits or fresh synthesis; ASR noise is not a reason to touch accepted audio.
- L12 (delivery): a failed caption QA did not stop packing; stop at the failed check.
- L16 (close): assistant claims, local PASS and accepted bytes were at risk of merging into one acceptance claim; keep them separate.
- L21 (inputs): mocked paths passed while real research stayed blocked and the owner became a technical relay.
- L26 (inputs): owner transcript requests were skipped whenever the flow bypassed video selection.
- L34 (audio): inserting a Listen-pass marker to bind a receipt changed the content hash of a plan-bound script.
- L36 (inputs,candidate): lexical text partitions were mistaken for independently timed cuts.
- L40 (all stages): project journals and later summaries did not become startup memory on their own.
- L46 (audio,candidate,delivery): transcription UI settings and fluent time labels were mistaken for word-level evidence.
- L49 (inputs,audio,candidate,delivery): repeated unchanged reviews and manual owner transfers did not resolve the missing evidence.
- L50 (close): lessons recorded outside canonical consumers did not stop the next assistant repeating the same search.
- L54 (close): future assistants reverted after a successful demo; keep the accepted route.

## K25
- K25: word_index_range addresses global words.json array entries, not whitespace tokens; one entry can contain several words.
- K25: matched:true alone can hide spellings such as "Aalien"; independently verify locked-text anchors and exclude false entries without rewriting accepted words, audio or narration.
- K25: catalog availability is not artwork clearance; retain pending status and MISSING needs. EP2 B1_C5's three labels are an explicit task-only exception, not a new default.

- A bundled contract README is hash-bound: clarifying it changes the pinned handoff rebuild and needs an explicitly reviewed acceptance baseline.

- Trace actual reads separately from copy-tree opens; keep sealed timing/listening JSON even under retired host directories.
- Store one canonical WAV per fixture and materialize historical path aliases only in disposable test copies; publish verified handoffs as Release assets.

- Consumer verification needs the full pinned producer clone and its canonical baseline; test the documented Release-download route in an empty directory.

- ASR excerpt checks should end after a complete sentence and before the next word; a hard cut can cause an out-of-bounds final timestamp.
- Acoustic silence is not proof of a linguistic word boundary; retain the timestamp gate and inspect split evidence rather than assuming it.

- After restore, record the owner’s actual fresh scoped approval before any consent-gated doctor or export inspection; never reuse checkpoint consent.
