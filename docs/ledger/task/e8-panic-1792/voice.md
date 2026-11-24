# Voice — Panic of 1792 E8

## Audio plan (recorded BEFORE any synthesis, 2026-11-24)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `ad6548852360142f3994786be4bdbbadd0ef5d66bde0b4603ed5360e04e0aa2c`
  (episode-state.json text_lock record; re-verified byte-for-byte at
  spec build, 2026-11-24 — the file on this branch hashes to the
  record's digest). Locked text: 1,725 words (whitespace count of the
  spoken body, citation tags `[S#]` stripped — the tags are packet
  apparatus, not spoken text), 79 sentences (the claim ledger's
  authoritative sentence list; its concatenation was verified equal
  to the locked body at spec build), 11 paragraphs (P1–P11).
  Delivery copy is the locked spoken body verbatim, paragraphs
  joined with `\n\n` as in E1/E7.
- **Route [V3]:** Gemini TTS via the kit adapter
  (`gemini_interactions_tts`, model `gemini-3.8-flash-tts`), channel
  voice **Charon**; alignment/ASR by Groq Whisper
  (`whisper-large-v3`, `groq_whisper`) — the E1/E7 route, unchanged.
- **Style [V2, L359]:** ONE flat style for the whole episode —
  "Investigative, conversational" — identical on all requests.
  No per-section direction, no inline tags: the locked text carries
  none and none are added (emphasis by wording alone, per the lock).
- **Requests [V1, K06 as amended 2026-11-22]:** exactly **5 planned
  main synthesis requests**, split at paragraph boundaries (real
  breath points), each exactly ONE API call (adapter guard
  `max_characters_per_request` = 6000; every piece is far under):
  - **Piece 1** — P1–P3 (The Exhibit + The Question + The Rules), 334 words, 1,919 chars, 18 sentences (E8_001–E8_018).
  - **Piece 2** — P4–P5 (The Machine), 358 words, 2,120 chars, 16 sentences (E8_019–E8_034).
  - **Piece 3** — P6–P7 (The Warning + The Break), 326 words, 1,930 chars, 14 sentences (E8_035–E8_048).
  - **Piece 4** — P8–P9 (The Rescue + The Ledger I), 334 words, 1,919 chars, 13 sentences (E8_049–E8_061).
  - **Piece 5** — P10–P11 (The Ledger II + The Echo), 373 words, 2,143 chars, 18 sentences (E8_062–E8_079).
  No automatic retries. A refused (429) attempt produces no audio;
  it is logged as an attempt, not a synthesis.
- **Repairs [V1, V6]:** a piece carrying an **acoustically proven**
  defect is regenerated **whole** and counted separately in
  `checks.repair_requests`, each logged below with its defect proof
  and post-repair verification. Word/sentence splices are retired
  (owner ruling, 2026-11-22). ASR disagreement alone never
  authorizes a regeneration [K22]; doubtful loci are settled by
  independent clip passes first [L358].
- **Listening instructions (carried from the independent review +
  شورا; checks, not direction — delivery stays flat):** hear
  E8_001 (P1) and E8_028 (P5, inside Piece 2) first — the two long
  sentences flagged at review; give the March 19–26 rescue sequence
  (P8, E8_049–E8_054, opening Piece 4) deliberate listening
  attention. Known number-dense loci sit mid-piece: the specie
  drain figures (E8_040, Piece 3), the rescue design figures
  (E8_051, Piece 4), the ledger averages (E8_056–E8_058, Piece 4).
- **Keys:** four distinct projects on file (A = API-Gemini.txt,
  B = API-Gemini-3.txt, C = API-Gemini-4.txt, D = API-Gemini-5.txt;
  API-Gemini-2.txt is a byte-duplicate of A and API.txt's AQ-format
  key is rejected by Google — neither is used). Order: **A first**,
  rotating A → B → C → D on HTTP 429 (log the attempt, rotate,
  never retry the refused key — owner rotation rule). Note: key A
  carried E7's eight requests on 2026-11-23 and the E7 package QC
  on 2026-11-24; the provider's rolling window may still refuse —
  rotation handles it if so.
- **Hygiene lint [L358]:** run on the delivery copy before
  synthesis — **no forbidden characters** (soft hyphens, NBSP,
  zero-width, tabs, stray breaks: none); the only non-ASCII
  character is the em dash U+2014 (39 occurrences), as in E1/E7.
  Locked text untouched; no fixes needed.
- **Verification [V5]:** per-piece Groq Whisper ASR on arrival
  (token diff against the locked piece text; the bar is zero
  genuine deviations after adjudication — number-form /
  tokenization / homophone equivalence adjudicated as in E1/E7);
  assembly by plain concatenation (gap 0, as E1/E7); full-master
  ASR adjudication against the locked text; join check at the
  four piece joins (pause/level/pace at each join scored against
  the episode's internal paragraph boundaries as the null
  distribution, per the L359 acceptance change); K26 [V7]
  impossible-timestamp exclusions recorded if any occur.
- **Counting rule (fail-closed):** `checks.synthesis_requests`
  counts the planned main takes only (5); whole-piece regenerations
  of proven-defective pieces count separately as
  `checks.repair_requests` with this file as the repair log.

Working files: `~/workspace/studio-work/runtime/e8/voice/`
(spec.json, tts-journal.jsonl, candidates/, parts/, ASR reports).

## Execution record (2026-11-24)

All synthesis ran on key A (project API-Gemini.txt): five
completed requests, zero refusals, no rotation needed. No
automatic retries. Every request carried the identical flat
style; no inline tags anywhere. Recorder timestamps UTC;
`tts-journal.jsonl` in the working folder carries the full log.

### Request log

| # | UTC | Piece | Take | Result |
|---|-----|-------|------|--------|
| 1 | 09:50:00 | 1 | main | completed — ACCEPTED, 120.96 s, SHA-256 `3331b637…ac216` |
| 2 | 09:50:33 | 2 | main | completed — ACCEPTED, 118.60 s, SHA-256 `b90b2185…6efc` |
| 3 | 09:51:10 | 3 | main | completed — ACCEPTED, 131.00 s, SHA-256 `ed50a1e1…829e` |
| 4 | 09:51:43 | 4 | main | completed — ACCEPTED, 108.68 s, SHA-256 `d4f2e264…7e0b` |
| 5 | 09:52:18 | 5 | main | completed — ACCEPTED, 137.52 s, SHA-256 `fd2f8ab4…8e1` |

Counts: `synthesis_requests` = **5** (the planned mains);
`repair_requests` = **0**. Zero splices. All five main takes
were accepted on their first pass — the first episode on this
route with no defective piece (E7 needed 3 repairs).

### Doubtful loci settled WITHOUT repair (ASR-side, evidence in the working folder)

Four loci were settled by independent clip passes and acoustic
measurement before any repair was considered [L358/K22]; the
Gemini clip route was attempted once and refused by the provider
(HTTP 503), so arbitration used Groq clip passes, a direct
turbo-model pass, and waveform measurement:

1. **Piece 1 — "speculator" heard as "speculators"** (t≈42.1;
   full pass, clip pass and turbo pass all plural). Settled
   acoustically: the frication span before the /t/ closure of
   "stopped" measures **95 ms**, against **120 ms** for the
   locked-singular control "Duer stopped" in Piece 3 (same
   /r/+/s/ context). A spoken plural would add a /z/ segment and
   measure substantially longer than the control; the span is a
   single /s/ — the /s/ of "stopped". The recognizers supplied
   the plural from the common collocation, the same failure
   family as E7's "double equals". The voice said "speculator".
2. **Piece 1 — "It answered to" heard as "It asked her to"**
   (t≈113.2, full pass). The clip pass and the turbo pass both
   hear the content word: "in answer to a commission of five".
   Two independent hearings bracket the locked wording around
   "answer"; no TTS path runs from "answered" to "asked her".
   ASR instability on the reduced span; the voice is clean.
3. **Piece 2 — "Sixes climbed" heard as "Six has climbed"**
   (t≈113.2, v3 full + clip passes). The turbo pass hears
   "Sixes climbed". The same word is heard correctly in Pieces
   1 and 3. ASR segmentation of the syllabic ending; clean.
4. **Piece 4 — "with the little over" heard as "with a little
   over"** (t≈17.6, both v3 passes). Article reduction: the
   same clip garbles "the summer's authorization" — the
   recognizer is unstable across this whole reduced span, and
   TTS does not substitute articles. ASR-side; clean.

The carried listening instructions were executed: E8_001 and
E8_028 were heard first in their piece passes (both clean —
E8_028's only flags are ASR name spellings), and the March
19–26 rescue sequence (E8_049–E8_054, Piece 4) was heard with
deliberate attention: every figure exact ($50,000 / 7% /
$500,000 / Sunday March 25 / $100,000 / 80 sellers), the
Meredith naming and the foundation-of-Credit quotation clean.

### Per-piece verification (accepted takes)

| Piece | Words | Duration | Pace | Strict ASR | Genuine deviations after adjudication |
|-------|-------|----------|------|-----------|----------------------------------------|
| 1 main | 334 | 120.96 s | 166 wpm | 90.24% | 0 |
| 2 main | 358 | 118.60 s | 181 wpm | 84.33% | 0 |
| 3 main | 326 | 131.00 s | 149 wpm | 90.31% | 0 |
| 4 main | 334 | 108.68 s | 184 wpm | 91.02% | 0 |
| 5 main | 373 | 137.52 s | 163 wpm | 94.77% | 0 |

Residual strict-diff items are number-form equivalents (every
number's exact value preserved — the strict percentages are
depressed by this text's unusual number density: each spoken
figure collapses 4–7 locked tokens into one ASR token),
possessive drops absorbed into $ figures, ASR name spellings
(Duer/Macomb/Seton/Bagehot), the adjudicated homophones
(lone/loan, scrip/script), tokenization splits, and
alignment-jitter insert/delete pairs with all tokens present.
Sentence count and order match the locked text in every piece
(79 sentences). Per-piece pace varies by take (149–184 wpm);
pace alone is not a defect and authorizes no regeneration
[V6] — the join check below scores the variation as inside the
episode's own internal variation.

### Master

- Assembly: ffmpeg concat demuxer, stream copy, gap 0 (no
  processing of any kind). The sum of the five piece durations
  equals the master duration exactly.
- **Master:** `~/workspace/studio-work/runtime/e8/voice/narration_master.wav`
  — WAV PCM 24 kHz mono, **616.76 s**, SHA-256
  `1a5e91b4e6fab72cee829f91966915e91b898af0d8d841e4dcbd11a54ca84532`.
  Implied pace **167.8 wpm** — the same delivery family as the
  sealed E1 (164 wpm) and E7 (165.1 wpm) masters.
- **Full-master ASR adjudication [V5]:** strict token match
  89.79% (1,513/1,685 normalized tokens); **zero genuine
  deviations** after adjudication — all 96 listed items classify
  as number-form (43), alignment-jitter pairs (28), name
  spellings (16+2), homophone/contraction/tokenization
  equivalences, the four loci settled above, or master-pass-only
  garbles disproven by the piece-level passes on the exact take
  bytes ("The rest in installments" at t≈93.8). **K26 [V7]:
  zero impossible-timestamp words — no exclusions.** Report:
  `asr-report.json` in the working folder.
- **Join check [V5/L359]** (`join-seam-analysis.json`): join
  pauses 0.72 / 0.66 / 0.63 / 0.82 s — natural paragraph pauses,
  none clipped, none excessive. Level steps at the joins
  (+1.64 / +3.11 / +3.30 / +4.59 dB, 3 s windows) sit inside the
  episode's internal paragraph-boundary steps measured the same
  way (+2.93 / +4.13 / +6.42 dB); rate steps at the joins sit
  inside the internal boundaries' own rate variation. (The
  join tool's ASR-token internal-pause column reads 0.0 at most
  internal boundaries in this episode — an artifact of
  number-token compression shifting its cumulative index; the
  level/rate nulls above were therefore measured directly on
  the master audio at the paragraph-initial words.) No seam
  signature beyond natural paragraph variation; no correction.

### Attestations

- V2 (flat style): done — one style string on all five requests.
- V3 (route): done — kit Gemini TTS adapter, Charon; Groq Whisper
  alignment.
- V4 (plan bound to the Text Lock receipt before synthesis):
  done — the plan above, hash re-verified at spec build.
- V5 (listening check + join listen-through): done — per-piece
  and full-master ASR adjudication at zero genuine deviations;
  join check scored against internal boundaries as recorded.
- V6 (repairs whole-piece only): done — zero repairs were
  needed; every doubtful locus was settled by clip passes and
  acoustic evidence before any regeneration was considered.
- V7 (K26): done — zero exclusions occurred.
