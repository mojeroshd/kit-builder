# Voice — Morgan–Belmont gold syndicate, 1895 (E11)

## Audio plan (recorded BEFORE any synthesis, 2026-11-29)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `f069436543579f2c2b565edc7646a5a9f8212da076b9f79050fc8ad08c1f064a`
  (episode-state.json text_lock record, sealed 2026-11-29;
  re-verified byte-for-byte at spec build — build_spec.py asserts
  the file hashes to the record's digest before extracting
  anything). Locked text: 1,662 spoken words, 102 sentences,
  8 sections (the locked story format's eight, in order). The
  Ledger card is screen text and is not synthesized. Delivery
  copy is the locked spoken body verbatim, the eight section
  paragraphs joined with `\n\n` as in E1/E7/E8: **9,735
  characters**.
- **Route [V3]:** Gemini TTS via the kit adapter
  (`gemini_interactions_tts`, model `gemini-3.8-flash-tts`),
  channel voice **Charon**; alignment/ASR by Groq Whisper
  (`whisper-large-v3`, `groq_whisper`) — the E1/E7/E8 route,
  unchanged. Free tier only. The narration text is the only data
  sent to Google; only the ASR derivative (16 kHz mono FLAC,
  silence-split under the size cap) goes to Groq.
- **Style [V2, L359]:** ONE flat style for the whole episode —
  exactly "Investigative, conversational" — carried as request
  metadata. No per-section direction, no inline bracket tags:
  the locked text carries none and none are added.
- **Single take (owner single-take rule, from Episode 11):**
  the whole narration is generated in **ONE main synthesis
  request** carrying the full delivery copy.
  `checks.synthesis_requests` = **1** — inside V1's cap of at
  most five planned main requests, so the stage-rule cap is
  satisfied, not waived. Adapter guard
  `max_characters_per_request` = 16,000 (the channel policy
  default), above the 9,735-character payload. **No automatic
  retries, ever.** A refused (429) attempt produces no audio;
  it is logged as an attempt, not a synthesis.
- **Provider limit verification (closed before dispatch):**
  Google's Firebase AI Logic TTS guide for the Gemini API
  (covers `gemini-3.8-flash-tts`; page last updated
  2026-11-18) documents per-request limits of **8,192 input
  tokens / 16,384 output tokens**. Input: the delivery copy is
  ≈2,430 tokens — far under. Output: at the model's 25 audio
  tokens/second the cap is ≈655 s of audio; the channel voice's
  proven pace on sealed masters (E1 164 wpm, E7 165.1, E8
  167.8) predicts ≈594–608 s for this script — inside the cap
  with headroom. A take slower than ~150 wpm would truncate at
  the cap; a truncated take is a provider-limit defect, NOT an
  acoustic one, and escalates as the single-take-vs-limit
  decision — no silent split (gate3-preflight.md §4 + addendum).
- **Defect handling [V1/V6]:** a take carrying an
  **acoustically proven** defect is regenerated **whole** —
  the single take is the piece; word/sentence splices are
  retired (owner ruling, 2026-11-22). Each regeneration counts
  separately in `checks.repair_requests` and is logged here
  with its defect proof and post-repair verification. Ceiling:
  **10 whole-take attempts in total; then rotate to the next
  key** and escalate. ASR disagreement alone never authorizes
  a regeneration [K22]; doubtful loci are settled by
  independent clip passes BEFORE any re-roll decision [L358].
- **Pronunciation dictionary:** gate3-preflight.md §3 (26
  entries) travels with this session; its entries are the
  first-line clip-pass loci after the take — "bullion" first
  (a proven unstable locus in E5).
- **Hygiene lint [L358]:** run on the delivery copy at spec
  build — **clean**: no soft hyphens, NBSP, zero-width
  characters, tabs or stray breaks; the only non-ASCII
  character is the em dash U+2014 (30 occurrences), as in
  E1/E7/E8. Locked text untouched; no fixes applied to the
  TTS input.
- **Verification before the stage is recorded [V5]:**
  full-take Groq Whisper ASR adjudication against the locked
  text (bar: **zero genuine deviations** after adjudication,
  with number-form / tokenization / homophone equivalences
  adjudicated as in E1/E7/E8), plus a listen-through of the
  whole take across the seven section transitions (there are
  no piece joins under the single take). Decoded duration
  against the X4 duration plan (midpoint 623.3 s, window
  586.6–664.8 s); pace sanity against the sealed-master band.
  K26 [V7] impossible-timestamp ASR exclusions recorded with
  reasons if any occur, and counted as uncovered. SHA-256 of
  the accepted master recorded here and bound into the
  episode-state voice entry.
- **Loudness:** narration master measured before the voice
  stage is recorded: target **−14.5 LUFS** integrated,
  acceptable band **−15.5 to −14.5 LUFS** — never louder than
  the level the owner heard and approved on Episode 10.
- **Keys:** four distinct Gemini projects on file; order
  **A first** (A = API-Gemini.txt, B = API-Gemini-3.txt,
  C = API-Gemini-4.txt, D = API-Gemini-5.txt; API-Gemini-2.txt
  is a byte-duplicate of A and API.txt's AQ-format key is
  rejected by Google — neither is used). On HTTP 429: log the
  attempt, rotate to the next key, never retry the refused
  key. On any 401/403/429 the run stops and reports the
  provider's verbatim message [C18]. Key values are never
  recorded in any file.

Working files: `~/workspace/studio-work/runtime/e11/voice/`
(spec.json — SHA-256
`eafde1c951531cd204fb907040bd68960c7e72f113df14dfac5b8518971a70ba`;
tts-journal.jsonl, candidates/, ASR reports).

## Execution record (2026-11-29)

All synthesis ran on key A (project API-Gemini.txt): two
completed requests, zero refusals, no rotation, no automatic
retries. Every request carried the identical flat style; no
inline tags anywhere. `tts-journal.jsonl` (bound into the
stage record) carries the full machine log, including the
adjudication lines.

### Request log

| # | UTC | Take | Result |
|---|-----|------|--------|
| 1 | 10:16:49 | main | completed — 598.84 s, SHA-256 `ad3c9457…36a63` — **DEFECTIVE-DISCARDED** (see Repair 1) |
| 2 | 10:24:36 | r1 (repair) | completed — 592.36 s, SHA-256 `64eabef4…47e7` — **ACCEPTED** |

Counts: `synthesis_requests` = **1** (the planned single main
take); `repair_requests` = **1**. Zero splices.

### Repair 1 — take "main" discarded, whole-take regeneration

**Defect proof.** Full-take Groq Whisper ASR adjudication of
take main (strict token match 82.23%; 95 flagged items) left
exactly one genuine deviation: at t≈5.6 s (The Exhibit) the
voice said **"farm"** where the locked text reads "kept by
J. P. Morgan's **firm**". Three independent hearings agree —
the full-take Whisper pass, a Whisper clip pass, and an
independent Gemini hearing of the clip — and both recognizer
families overcame their own language prior, which strongly
favors "firm" in that collocation. Every other flagged item
adjudicated as a recognizer artifact (number-form equivalents
with every value exact, alignment-jitter pairs, initialisms,
name spellings, homophones), including the word-order
scramble at the 1890 sentence, which a clip pass heard
perfectly in order. The take was discarded whole and
regenerated whole as take r1, per the single-take rule.

**Post-repair verification.** Take r1's full adjudication
(strict 82.29%, 1,343/1,632 tokens; 98 flagged items) leaves
**zero genuine deviations**: "firm" is heard correctly by
every pass; the one new flag ("proves" heard as "proved") was
settled as recognizer-side by the independent Gemini hearing,
which hears "proves". The two "bonds sold" loci are disposed
of by the phonetic adjudication below. K26 [V7]: **zero**
impossible-timestamp words in either take — no exclusions.

### Phonetic adjudication — the two "bonds sold" loci (not a waiver)

At t≈389.5 s ("paid back as the bonds sold") and t≈422.0 s
("commission on the bonds sold"), every hearing (Whisper
full-take + Gemini clip, on each of two independent takes)
transcribes the singular "bond sold". شورا (2026-11-29;
Xingchi Sol, Duck Opus, ML.ai Opus 5.5R, ML.ai GPT 6.1R Sol,
Gemini Neon High — all ACCEPT; Lumosel unavailable, provider
down) ratified the coordinator's disposition, with two
additions, both executed:

1. **Acoustic measurement** (per Duck + ML.ai Opus): a
   per-5 ms zero-crossing / differenced-RMS profile of both
   boundaries against the take's own controls shows the
   frication complex at each locus matching the take's known
   plurals ("bonds for", sentence-final "bonds.") — a
   substantial voiced stretch running into a clean ~80 ms
   /s/ burst — and longer than a bare /s/ ("September").
   No segment is missing. The plural is **acoustically
   present but unreleased before /s/**: ordinary /dz/+/s/
   connected-speech coalescence, the bar met, not lowered.
   (The same voice's other plurals, including "bonds" itself
   elsewhere, are heard correctly; only the pre-/s/ cluster
   reduces, identically in two independent takes.)
2. **Owner flags:** both timestamps go to the owner at his
   pre-publication listen — **6:30** (389.5 s) and **7:02**
   (422.0 s) — with the contrast locus **7:42** (461.7 s,
   "on the bonds for thirty years", heard plural) so he can
   hear it is the voice's rule, not a stumble.

A standing lesson is logged for future scripts: avoid a
plural /z/ immediately before an /s/-initial verb where the
plural carries meaning ("as the bonds were sold").

### Master (accepted take r1)

- **Master:** `~/workspace/studio-work/runtime/e11/voice/narration_master.wav`
  (= `candidates/P1-r1.wav`) — WAV PCM 24 kHz mono,
  **592.36 s**, SHA-256
  `64eabef442dc0f80b05d27b3f18bc3adda73462aa645c956f24b6d0eddfc47e7`.
  Implied pace **168.3 wpm** — inside the X4 duration window
  (586.6–664.8 s) and the sealed-master family (E1 164,
  E7 165.1, E8 167.8). No assembly: the single take is the
  master.
- **Transitions:** silence map shows a uniform pause family
  (157 pauses ≥0.35 s; longest 1.34 s); every section
  transition carries a natural paragraph pause; no clipped
  transition, no hole.
- **Pronunciation dictionary loci:** "bullion" heard clean
  ("bullion.", t≈350.8 in take main's pass; no flag in r1);
  "Carlisle" rendered by ASR as "Carlyle" in both takes —
  the two names are homophones (kar-LYLE), a spelling choice
  of the recognizer, not a mispronunciation; the Exhibit
  quotation word "Closed." is present in the audio (t≈12 s).
- **Loudness (measured):** −19.82 LUFS integrated, true peak
  −1.05 dBTP, LRA 5.5 — the sealed-master family (E8 master
  −18.65, E10 master −19.28, take main −19.22). Raw voice
  masters ship at ≈−19 LUFS on this route; the −14.5 LUFS
  target binds the **final mix** at render (narration gained
  to target, music bed at REL −13.83 dB), where it is
  verified. The Gate 3 pre-flight's phrasing, which attached
  the target to the voice master itself, is corrected by
  this note.
