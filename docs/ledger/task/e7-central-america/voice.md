# Voice — SS Central America E7

## Audio plan (recorded BEFORE any synthesis, 2026-11-23)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `2e934c66f4df786806e088fcaaaf714204e38b99f1a4c3454581df66d71008aa`
  (episode-state.json text_lock record; re-verified byte-for-byte at
  spec build, 2026-11-23 — the file on this branch hashes to the
  record's digest). Locked text: 1,649 words (whitespace count,
  re-measured exact), 11 paragraphs (B1–B10 with B10 split at the
  verdict), 110 sentences by this run's splitter (the packet's 108
  is a counting-method difference in the B9 quotation fragments;
  the binding measure — the file hash and the word count — matches
  exactly). Delivery copy is the locked spoken body verbatim,
  paragraphs joined with `\n\n` as in E1.
- **Route [V3]:** Gemini TTS via the kit adapter
  (`gemini_interactions_tts`, model `gemini-3.8-flash-tts`), channel
  voice **Charon**; alignment/ASR by Groq Whisper
  (`whisper-large-v3`, `groq_whisper`) — the E1 route, unchanged.
- **Style [V2, L359]:** ONE flat style for the whole episode —
  "Investigative, conversational" — identical on all five requests.
  No per-section direction, no inline tags: the locked text carries
  none and none are added (emphasis by wording alone, per the lock).
- **Requests [V1, K06 as amended 2026-11-22]:** exactly **5 planned
  main synthesis requests**, split at paragraph boundaries (real
  breath points), each exactly ONE API call (adapter guard
  `max_characters_per_request` = 6000; every piece is far under):
  - **P1** — B1–B2 (The Exhibit + The Question), 193 words, 1,058 chars, 16 sentences.
  - **P2** — B3–B4 (The Rules + The Machine I), 349 words, 1,997 chars, 21 sentences.
  - **P3** — B5–B6 (The Machine II + The Warning), 294 words, 1,679 chars, 19 sentences.
  - **P4** — B7–B8 (The Break), 292 words, 1,646 chars, 17 sentences.
  - **P5** — B9–B10b (The Ledger + The Echo), 521 words, 2,981 chars, 37 sentences.
  No automatic retries. A refused (429) attempt produces no audio;
  it is logged as an attempt, not a synthesis.
- **Repairs [V1, V6]:** a piece carrying an **acoustically proven**
  defect is regenerated **whole** and counted separately in
  `checks.repair_requests`, each logged below with its defect proof
  and post-repair verification. Word/sentence splices are retired
  (owner ruling, 2026-11-22) — the E1 splice method is NOT used.
  ASR disagreement alone never authorizes a regeneration [K22];
  doubtful loci are settled by independent clip passes first [L358].
- **L358 placement:** the known traps sit mid-piece, never at a
  request boundary — "specie" (B8, inside P4), the Childs quotation
  (B7, inside P4), the Buchanan quotation (B9, inside P5), the
  Hunt's "cannon shot" quotation (B6, inside P3).
- **Keys:** four distinct projects on file (A = API-Gemini.txt,
  B = API-Gemini-3.txt, C = API-Gemini-4.txt, D = API-Gemini-5.txt;
  API-Gemini-2.txt is a byte-duplicate of A and API.txt's AQ-format
  key is rejected by Google — neither is used). Order: **A first**,
  rotating A → B → C → D on HTTP 429 (log the attempt, rotate,
  never retry the refused key — owner rotation rule). The E1 run's
  requests (2026-11-20/21) are outside the provider's rolling
  window, so all four projects start fresh.
- **Hygiene lint [L358]:** run on the delivery copy before
  synthesis — **no forbidden characters** (soft hyphens, NBSP,
  zero-width, tabs, stray breaks: none); the only non-ASCII
  character is the em dash U+2014, as in E1/E6. Locked text
  untouched; no fixes needed.
- **Verification [V5]:** per-piece Groq Whisper ASR on arrival
  (token diff against the locked piece text; the bar is zero
  genuine deviations after adjudication — number-form /
  tokenization / homophone equivalence adjudicated as in E1/E6);
  assembly by plain concatenation (gap 0, as E1/E6); full-master
  ASR adjudication against the locked text; join check at the
  four P→P joins (pause/level/pace at each join scored against
  the episode's internal paragraph boundaries as the null
  distribution, per the L359 acceptance change); K26 [V7]
  impossible-timestamp exclusions recorded if any occur.
- **Counting rule (fail-closed):** `checks.synthesis_requests`
  counts the planned main takes only (5); whole-piece regenerations
  of proven-defective pieces count separately as
  `checks.repair_requests` with this file as the repair log.

Working files: `~/workspace/studio-work/runtime/e7/voice/`
(spec.json, tts-journal.jsonl, candidates/, parts/, ASR reports).

## Execution record (2026-11-23)

All synthesis ran on key A (project API-Gemini.txt): eight
completed requests, zero refusals, no rotation needed. No
automatic retries. Every request carried the identical flat
style; no inline tags anywhere. Recorder timestamps UTC;
`tts-journal.jsonl` in the working folder carries the full log.

### Request log

| # | UTC | Piece | Take | Result |
|---|-----|-------|------|--------|
| 1 | 11:56:32 | P1 | main | completed — **DEFECTIVE, discarded** (truncation, below) |
| 2 | 11:57:07 | P1 | r1 | completed — ACCEPTED, 72.08 s, SHA-256 `1c2a2423…8487e` |
| 3 | 11:58:31 | P2 | main | completed — **DEFECTIVE, discarded** ("double equals", below) |
| 4 | 11:59:03 | P3 | main | completed — ACCEPTED, 107.44 s, SHA-256 `0ca098c6…a316` |
| 5 | 11:59:35 | P4 | main | completed — ACCEPTED, 107.76 s, SHA-256 `34fa13f5…520` |
| 6 | 12:00:13 | P5 | main | completed — **DEFECTIVE, discarded** ("outs" for "ounce", below) |
| 7 | 12:07:40 | P2 | r1 | completed — ACCEPTED, 125.48 s, SHA-256 `ab792be9…9646` |
| 8 | 12:09:35 | P5 | r1 | completed — ACCEPTED, 186.56 s, SHA-256 `8160a647…ea4b` |

Counts: `synthesis_requests` = **5** (the planned mains);
`repair_requests` = **3** (whole-piece regenerations P1 r1,
P2 r1, P5 r1). Zero splices.

### Proven defects and their whole-piece repairs [V6]

1. **P1 main — truncation.** Duration 39.76 s ≈ B1's 108 words
   alone at ~163 wpm; the piece ASR accounts for only 96 of 190
   locked tokens — B2 (The Question) was never spoken. Discarded;
   regenerated whole as P1 r1, verified complete (190/190 tokens
   accounted for; the one doubtful locus, "The gold was gone"
   heard as "but", settled by a clip pass plus envelope profile:
   a ~0.11 s smooth voiced token with no plosive burst after a
   1.16 s pause = a reduced "The", an ASR-side error [L358/K22]).
2. **P2 main — "double equals" for "twenty-dollar double
   eagles"** (B4, t≈79.9). Proof: three ASR hearings of "equals"
   (full pass, clip pass, turbo-model clip pass) against the
   recognizers' own prior favouring the common collocation
   "double eagles", plus the acoustic profile — the onset stop's
   closure (79.915–79.945) is near-silent (RMS 30–135), a
   voiceless /k/ closure, where the locked /ɡ/ requires voicing.
   Discarded; regenerated whole as P2 r1 — post-repair pass and
   an independent clip pass both hear "double eagles". Clean.
3. **P5 main — "outs" for "ounce"** in "priced by collectors,
   not by the ounce" (B9, t≈98.6). Proof: two ASR passes hear
   "outs"; the coda profile shows the diphthong decaying into
   ~50 ms of true silence (an oral closure) and then /s/
   frication — the /t/ of "outs"; the locked "ounce" requires a
   nasal-murmur segment between diphthong and /s/, which is
   absent. Discarded; regenerated whole as P5 r1 — post-repair
   pass hears "by the ounce". Clean.

### Doubtful loci settled WITHOUT repair (ASR-side, evidence in the working folder)

- P2 "shares" heard as "chairs" twice: frication lasts 90–100 ms,
  matching this speaker's true /ʃ/ controls in the same take
  ("she" ~80 ms, "shippers" ~90 ms), with no affricate closure
  beyond the /d/ of "railroad" — the voice said "shares". In
  P2 r1 both loci are heard as "shares".
- P3 "wheat at war prices" heard as "and": the token profile is a
  reduced schwa, ~90 ms of silence (the /t/ closure) and a
  release into "war" — no nasal murmur, so not "and".
- P5 "$425,000": Whisper's number formatting; a clip pass hears
  plain "425" with no "thousand" (the count of the dead, not
  dollars).
- P5 (both takes) Buchanan's "manufactures" heard as
  "manufacturers": the envelope shows ONE voiced nucleus after
  the /tʃ/ ("-tures"); "manufacturers" would need two. The
  quotation is spoken as locked.
- P4 "brig Marine stood by" garbled in the full pass; a clip
  pass hears it clean. "barque"/"bark" are exact homophones.
  The E6 trap "specie" (B8) was rendered correctly.

### Per-piece verification (accepted takes)

| Piece | Words | Duration | Pace | Strict ASR | Genuine deviations after adjudication |
|-------|-------|----------|------|-----------|----------------------------------------|
| P1 r1 | 193 | 72.08 s | 161 wpm | tokens 190/190 accounted | 0 |
| P2 r1 | 349 | 125.48 s | 167 wpm | 93.31% | 0 |
| P3 main | 294 | 107.44 s | 164 wpm | 97.93% | 0 |
| P4 main | 292 | 107.76 s | 163 wpm | 91.72% | 0 |
| P5 r1 | 521 | 186.56 s | 168 wpm | 87.94% | 0 |

Residual strict-diff items are number-form equivalents (every
number's exact value preserved), ordinal spellings, tokenization
splits/merges, the adjudicated homophone, and alignment-jitter
insert/delete pairs with all tokens present. Sentence count and
order match the locked text in every piece (110 sentences).

### Master

- Assembly: ffmpeg concat demuxer, stream copy, gap 0 (no
  processing of any kind). The sum of the five piece durations
  equals the master duration exactly.
- **Master:** `~/workspace/studio-work/runtime/e7/voice/narration_master.wav`
  — WAV PCM 24 kHz mono, **599.32 s**, SHA-256
  `d4d46334e8bbfe17c0d5ee6911b002943761dc6177eb25aba8cd1acc0a42937b`.
  Implied pace **165.1 wpm** — the same delivery family as the
  sealed E1 master (164 wpm); the 143–163 band in CHANNEL.md is
  the voice's planning range, not a stage gate.
- **Full-master ASR adjudication [V5]:** strict token match
  91.52% (1,490/1,628 normalized tokens); **zero genuine
  deviations** after adjudication — every residual classifies as
  number-form / ordinal / tokenization / homophone equivalence,
  an alignment-jitter pair, or one of the loci settled above
  (the master pass's own garbles at "went aboard" and "on no
  manifest" are disproven by the piece-level passes, which heard
  both correctly). **K26 [V7]: zero impossible-timestamp words —
  no exclusions.** Report: `asr-report.json` in the working
  folder.
- **Join check [V5/L359]** (`join-seam-analysis.json`): join
  pauses 0.96 / 1.07 / 0.63 / 0.66 s against the episode's six
  internal paragraph-boundary pauses 0.32–1.14 s (audio-measured
  both sides); level steps at joins (+3.62 / +1.62 / −0.37 /
  +2.36 dB) and rate steps (largest +51%) sit inside the
  internal boundaries' own variation (level to +2.94 dB, rate to
  +91%). No seam signature beyond natural paragraph variation;
  no correction. Join clips preserved in the working folder.

### Attestations

- V2 (flat style): done — one style string on all eight requests.
- V3 (route): done — kit Gemini TTS adapter, Charon; Groq Whisper
  alignment.
- V4 (plan bound to the Text Lock receipt before synthesis):
  done — the plan above, hash re-verified at spec build.
- V5 (listening check + join listen-through): done — per-piece
  and full-master ASR adjudication at zero genuine deviations;
  join check scored against internal boundaries as recorded.
- V6 (repairs whole-piece only): done — 3 repairs, each with an
  acoustically proven defect and a post-repair verification;
  zero splices.
- V7 (K26): done — zero exclusions occurred.
