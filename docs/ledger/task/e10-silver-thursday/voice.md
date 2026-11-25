# Voice — Silver Thursday E10

## Audio plan (recorded BEFORE any synthesis, 2026-11-25)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `55323f1f7cd0672c467ef28f25201a527f3b2ce1c7e2c3567ca6d5644d143cf8`
  — the episode-state.json text_lock record's digest is this same
  value; re-verified byte-for-byte at spec build, 2026-11-25.
  Locked text: 1,591 words (spoken body, whitespace count),
  87 sentences (the narration map's authoritative sentence list;
  its concatenation was verified equal to the locked body at spec
  build, modulo exactly three closing quote marks the map's rows
  omit at the ends of the three verbatim quotations — verified
  char-by-char; the locked body governs), 8 paragraphs (P1–P8,
  one per locked section). Delivery copy is the locked spoken body
  verbatim, citation tags `[S#]` stripped (packet apparatus, not
  spoken text), paragraphs joined with `\n\n` as in E1/E7/E8/E9.
- **Route [V3]:** Gemini TTS via the kit adapter
  (`gemini_interactions_tts`, model `gemini-3.8-flash-tts`), channel
  voice **Charon**; alignment/ASR by Groq Whisper
  (`whisper-large-v3`, `groq_whisper`) — the E1/E7/E8/E9 route,
  unchanged.
- **Style [V2, L359]:** ONE flat style for the whole episode —
  "Investigative, conversational" — identical on all requests.
  No per-section direction, no inline tags: the locked text carries
  none and none are added.
- **Requests [V1, K06 as amended 2026-11-22]:** exactly **5 planned
  main synthesis requests**, split at paragraph boundaries (real
  breath points), each exactly ONE API call (adapter guard
  `max_characters_per_request` = 6000; every piece is far under):
  - **Piece 1** — P1–P3 (The Exhibit + The Question + The Rules), 328 words, 1,809 chars, 20 sentences (E10_001–E10_020).
  - **Piece 2** — P4 (The Machine), 309 words, 1,880 chars, 16 sentences (E10_021–E10_036).
  - **Piece 3** — P5–P6 (The Warning + The Break), 472 words, 2,890 chars, 25 sentences (E10_037–E10_061).
  - **Piece 4** — P7 (The Ledger), 334 words, 1,984 chars, 15 sentences (E10_062–E10_076).
  - **Piece 5** — P8 (The Echo), 148 words, 872 chars, 11 sentences (E10_077–E10_087).
  No automatic retries. A refused (429) attempt produces no audio;
  it is logged as an attempt, not a synthesis.
- **Repairs [V1, V6]:** a piece carrying an **acoustically proven**
  defect is regenerated **whole** and counted separately in
  `checks.repair_requests`, each logged below with its defect proof
  and post-repair verification. Word/sentence splices are retired
  (owner ruling, 2026-11-22). ASR disagreement alone never
  authorizes a regeneration [K22]; doubtful loci are settled by
  independent clip passes first [L358].
- **Bache watch (both text reviewers + the lab cold review):**
  the brokerage name "Bache" occurs **12 times** — once in Piece 2
  (P4) and eleven times in Piece 3 (P5 ×4 incl. two possessives;
  P6 ×7 incl. four "Bache Group"). The lab's cold review heard it
  as "Bosh" once (unverified). Requirement: ONE consistent
  pronunciation from first instance to last. Verification: every
  instance's ASR token in the per-piece and master passes, plus
  targeted clip passes on the Piece 2 instance and a sample of
  Piece 3 instances; any wrong or inconsistent instance is an
  acoustically proven defect of its piece → whole-piece repair.
- **Figure check by hand (QC tool rounds at 6 significant
  digits — a verified hole):** the load-bearing figures are
  compared digit-for-digit between the locked text and the
  transcript by the recorder, not by the tool: 195 million ounces;
  19,350 contracts; 96.8 million (ounces and dollars per $1 move);
  $10.80 close; $1.1 billion loan; $702 million Engelhard claim;
  $432 million owed to Engelhard; 28.5 million ounces; $134 million
  Minpeco judgment; $44.6 million Merrill call; $429 million
  unrealized losses at Bache. (All are spoken in word form in the
  locked text.)
- **Keys:** four distinct projects on file (A = API-Gemini.txt,
  B = API-Gemini-3.txt, C = API-Gemini-4.txt, D = API-Gemini-5.txt;
  API-Gemini-2.txt is a byte-duplicate of A and API.txt's AQ-format
  key is rejected by Google — neither is used). Order: **A first**,
  rotating A → B → C → D on HTTP 429 (log the attempt, rotate,
  never retry the refused key — owner rotation rule).
- **Hygiene lint [L358]:** run on the delivery copy before
  synthesis — **no forbidden characters** (soft hyphens, NBSP,
  zero-width, tabs: none); non-ASCII inventory: 6 × U+2014 (em
  dash), as in prior episodes. Locked text untouched; no fixes
  needed or applied.
- **Verification [V5]:** per-piece Groq Whisper ASR on arrival
  (token diff against the locked piece text; the bar is zero
  genuine deviations after adjudication — number-form /
  tokenization / homophone equivalence adjudicated as in
  E1/E7/E8/E9); assembly by plain concatenation (gap 0);
  full-master ASR adjudication against the locked text;
  **word_sync_audit** over the full narration vs the master;
  **gemini_qc** routine passes (scripts/gemini_qc.py, working
  models gemini-3.5-flash / 3.5-flash-lite; the 3.8 consolidated
  pass is deferred by standing decision — the known false-positive
  shape, a fully word-form decimal heard correctly, is annotated
  as a known shape, never regenerated for); join check at the
  four piece joins (pause/level/pace at each join scored against
  the episode's internal paragraph boundaries as the null
  distribution, per the L359 acceptance change); K26 [V7]
  impossible-timestamp exclusions recorded if any occur.
- **Counting rule (fail-closed):** `checks.synthesis_requests`
  counts the planned main takes only (5); whole-piece regenerations
  of proven-defective pieces count separately as
  `checks.repair_requests` with this file as the repair log.

Working files: `~/workspace/studio-work/runtime/e10/voice/`
(spec.json, tts-journal.jsonl, candidates/, parts/, ASR reports).

## Execution record

(appended after synthesis; see below)
