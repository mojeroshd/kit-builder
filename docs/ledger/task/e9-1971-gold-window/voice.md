# Voice — 1971 Gold Window E9

## Audio plan (recorded BEFORE any synthesis, 2026-11-24)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `62f66f5eebc2be7ce5b265a7a9dd2dd32189f252aee03b4b7ea54748e5d71538`
  — the episode-state.json text_lock record's digest is this same
  value (the record binds the artifact by its hash); re-verified
  byte-for-byte at spec build, 2026-11-24. Locked text: 1,531 words
  (whitespace count of the spoken body; the duration plan's parser
  count is 1,532 — counting basis only), 108 sentences (the
  narration map's authoritative sentence list; its concatenation
  was verified equal to the locked body at spec build), 8
  paragraphs (P1–P8, one per locked section). Delivery copy is the
  locked spoken body verbatim, citation tags `[S#]` stripped (the
  tags are packet apparatus, not spoken text), paragraphs joined
  with `\n\n` as in E1/E7/E8.
- **Route [V3]:** Gemini TTS via the kit adapter
  (`gemini_interactions_tts`, model `gemini-3.8-flash-tts`), channel
  voice **Charon**; alignment/ASR by Groq Whisper
  (`whisper-large-v3`, `groq_whisper`) — the E1/E7/E8 route,
  unchanged.
- **Style [V2, L359]:** ONE flat style for the whole episode —
  "Investigative, conversational" — identical on all requests.
  No per-section direction, no inline tags: the locked text carries
  none and none are added (emphasis by wording alone, per the lock).
- **Requests [V1, K06 as amended 2026-11-22]:** exactly **5 planned
  main synthesis requests**, split at paragraph boundaries (real
  breath points), each exactly ONE API call (adapter guard
  `max_characters_per_request` = 6000; every piece is far under):
  - **Piece 1** — P1–P3 (The Exhibit + The Question + The Rules), 336 words, 1,958 chars, 26 sentences (E9_001–E9_026).
  - **Piece 2** — P4 (The Machine), 330 words, 1,921 chars, 25 sentences (E9_027–E9_051).
  - **Piece 3** — P5–P6 (The Warning + The Break), 404 words, 2,354 chars, 27 sentences (E9_052–E9_078).
  - **Piece 4** — P7 (The Ledger), 236 words, 1,283 chars, 14 sentences (E9_079–E9_092).
  - **Piece 5** — P8 (The Echo), 225 words, 1,338 chars, 16 sentences (E9_093–E9_108).
  No automatic retries. A refused (429) attempt produces no audio;
  it is logged as an attempt, not a synthesis.
- **Repairs [V1, V6]:** a piece carrying an **acoustically proven**
  defect is regenerated **whole** and counted separately in
  `checks.repair_requests`, each logged below with its defect proof
  and post-repair verification. Word/sentence splices are retired
  (owner ruling, 2026-11-22). ASR disagreement alone never
  authorizes a regeneration [K22]; doubtful loci are settled by
  independent clip passes first [L358].
- **Listening instructions (carried from the independent review;
  checks, not direction — delivery stays flat):** hear E9_048
  (P4, inside Piece 2 — the one sentence the review flagged as
  carrying two figures in one breath) and the Katz count passage
  (E9_041–E9_047, Piece 2) first. Number-dense loci sit inside
  Piece 3 (the May–August 1971 run: fifty million / a hundred and
  ninety-one million / three billion / two point two billion /
  seven hundred and fifty million) and Piece 5 (thirty-eight /
  seven point nine percent / forty-two twenty-two / forty-four) —
  deliberate listening attention there.
- **Keys:** four distinct projects on file (A = API-Gemini.txt,
  B = API-Gemini-3.txt, C = API-Gemini-4.txt, D = API-Gemini-5.txt;
  API-Gemini-2.txt is a byte-duplicate of A and API.txt's AQ-format
  key is rejected by Google — neither is used). Order: **A first**,
  rotating A → B → C → D on HTTP 429 (log the attempt, rotate,
  never retry the refused key — owner rotation rule). Note: key A
  carried E8's five requests earlier on 2026-11-24 and the E7
  package QC; the provider's rolling window may refuse — rotation
  handles it if so.
- **Hygiene lint [L358]:** run on the delivery copy before
  synthesis — **no forbidden characters** (soft hyphens, NBSP,
  zero-width, tabs, stray breaks: none) and no non-ASCII characters
  at all in this text. Locked text untouched; no fixes needed.
- **Verification [V5]:** per-piece Groq Whisper ASR on arrival
  (token diff against the locked piece text; the bar is zero
  genuine deviations after adjudication — number-form /
  tokenization / homophone equivalence adjudicated as in
  E1/E7/E8); assembly by plain concatenation (gap 0, as E1/E7/E8);
  full-master ASR adjudication against the locked text; join check
  at the four piece joins (pause/level/pace at each join scored
  against the episode's internal paragraph boundaries as the null
  distribution, per the L359 acceptance change); K26 [V7]
  impossible-timestamp exclusions recorded if any occur.
- **Counting rule (fail-closed):** `checks.synthesis_requests`
  counts the planned main takes only (5); whole-piece regenerations
  of proven-defective pieces count separately as
  `checks.repair_requests` with this file as the repair log.

Working files: `~/workspace/studio-work/runtime/e9/voice/`
(spec.json, tts-journal.jsonl, candidates/, parts/, ASR reports).
