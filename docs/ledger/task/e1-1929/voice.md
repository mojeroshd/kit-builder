# Voice — 1929-crash E1

## Audio plan (recorded BEFORE any synthesis, 2026-11-20)

- **Bound to the Text Lock:** narration.md SHA-256
  `e749fd71e068fd03bce6c34648529d3f8e91977918840b402c41f0ce872af37d`
  (episode-state.json text_lock record; re-verified byte-for-byte at
  spec build, 2026-11-20). Locked text: 1,594 words, 102 sentences,
  10 beats. Delivery copy is byte-identical to the locked spoken body;
  per-beat word counts re-checked against duration-plan.json (exact).
- **Route [V3]:** Gemini TTS via the kit adapter
  (`gemini_interactions_tts`, model `gemini-3.8-flash-tts`), channel
  voice **Charon**; alignment/ASR by Groq Whisper
  (`whisper-large-v3`, `groq_whisper`).
- **Style [V2, L359]:** ONE flat style for the whole episode —
  "Investigative, conversational" — identical on both requests. No
  per-section direction. **Zero pause tags:** the locked text carries
  none and none are added (emphasis by wording alone, per the lock).
- **Requests [V1, K06]:** exactly **2 main synthesis requests**:
  - **P1** — beats B1–B5, 753 words, 4,300 chars, 49 sentences.
  - **P2** — beats B6–B10, 841 words, 4,834 chars, 53 sentences.
  Split at the beat boundary after B5, nearest the middle
  (753 / 841 of 1,594 words). The kit adapter's caller-side guard
  `max_characters_per_request` is set to 6000 in the request config;
  each part is exactly ONE API call (the adapter sends the whole part
  in a single interactions request and refuses oversize input rather
  than chunking). No automatic retries.
- **Keys:** four distinct projects on file (A = API-Gemini.txt,
  B = API-Gemini-3.txt, C = API-Gemini-4.txt, D = API-Gemini-5.txt;
  API-Gemini-2.txt is a byte-duplicate of A and API.txt's AQ-format
  key is rejected by Google — neither is used). Order: **D first**
  (it ended the E6 run with ~4 of its 10 daily requests unused; A/B/C
  were capped during E6 and reopen on the provider's rolling window).
  On HTTP 429: log the attempt, rotate to the next key, never retry
  the refused key (owner rotation rule). A refused (429) attempt
  produces no audio; it is logged as an attempt, not a synthesis.
- **Hygiene lint [L358]:** run on the delivery copy before synthesis —
  result: **no forbidden characters** (soft hyphens, NBSP, zero-width,
  tabs, stray breaks: none); only non-ASCII character is the em dash
  U+2014, as in E6. No fixes needed; locked text untouched.
- **Pre-planned cut points [L358 point 4, V6]:** all 102 sentence
  boundaries are mapped in the working spec (per-part char offsets),
  so any repair is the smallest sentence unit, spliced at a planned
  boundary — never a whole-part re-roll for one phrase.
- **Verification [V5]:** per-part Groq Whisper ASR on arrival;
  assembly by plain concatenation (gap 0, as E6); full-master ASR
  adjudication against the locked text — the bar is **zero genuine
  deviations** (number-form / tokenization / homophone equivalence
  adjudicated as in E6; doubtful loci settled by independent clip
  passes BEFORE any repair decision, L358). Join check at the single
  P1→P2 join per L359: level/pace step at the join scored against
  the 8 internal beat boundaries as the null distribution (adopted
  seam-QC measures), plus the join clip preserved.
- **Counting rule (fail-closed):** the stage record's
  `checks.synthesis_requests` counts **every completed synthesis
  generation** (the 2 mains + any sentence-level splice). If a repair
  pushes the honest total past 2, the stage will **not** be sealed —
  the conflict is reported instead of recording a violation.

Working files: `~/workspace/studio-work/runtime/e1/voice/`
(spec.json, tts-journal.jsonl, candidates/, parts/, ASR reports).
