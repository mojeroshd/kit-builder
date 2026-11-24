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

## Execution record (2026-11-24)

All synthesis ran on key A (project API-Gemini.txt): five main
requests completed with zero refusals, no rotation needed, plus
one whole-piece repair (below). No automatic retries. Every
request carried the identical flat style; no inline tags
anywhere. Recorder timestamps UTC; `tts-journal.jsonl` in the
working folder carries the full log.

### Request log

| # | UTC | Piece | Take | Result |
|---|-----|-------|------|--------|
| 1 | 19:41:39 | 1 | main | completed — ACCEPTED, 110.64 s, SHA-256 `e82cc175…cb4` |
| 2 | 19:42:16 | 2 | main | completed — ACCEPTED, 132.56 s, SHA-256 `51dabfc8…a15` |
| 3 | 19:42:54 | 3 | main | completed — REJECTED (proven misread, see repair log), 153.96 s, SHA-256 `eaf1c147…e79` |
| 4 | 19:43:17 | 4 | main | completed — ACCEPTED, 79.76 s, SHA-256 `6dd75b06…a43` |
| 5 | 19:43:41 | 5 | main | completed — ACCEPTED, 87.48 s, SHA-256 `f6d7f497…a78` |
| 6 | 19:45:58 | 3 | repair1 | completed — ACCEPTED, 155.48 s, SHA-256 `c53bd590…186` |

Counts: `synthesis_requests` = **5** (the planned mains);
`repair_requests` = **1** (Piece 3, whole-piece, logged below).
Zero splices. At seal, the adapter's machine-written journal is
bound into the stage record as `checks.tts_journal` (V1 evidence
binding, شورا decision 2026-11-24): a byte-identical copy of the
working journal sits in this packet as `tts-journal.jsonl`,
SHA-256 `9739ec2256843d2e32227a69d144a831eefb58413bebecece41efb2fce01e788`
— the counts above stand on its contents (five completed `main`
takes, parts 1–5, plus the one completed Piece 3 repair take),
not on this declaration.

### Repair log [V1/V6] — Piece 3, one whole-piece regeneration

**Defect (acoustically proven, not ASR disagreement alone):**
E9_067 — locked "…keep their gold value if the dollar **fell**."
The main take's full-piece Groq pass and an independent clip pass
(84 s + 10 s) both transcribe "**failed**". The Gemini clip
arbitration route was attempted once and refused by the provider
(HTTP 503, the E8 experience — no retry). Acoustic arbitration:
the token's vowel carries a strong upper formant rising
≈1559 → 1734 Hz across the vowel — the signature of this voice's
/eɪ/, matching its certain /eɪ/ in "they" (≈1535 → 1875 Hz in
Piece 4) and unlike its /ɛ/ in "held" (Piece 4: no upper peak
above ~660 Hz, steady). Recognizer agreement plus the formant
evidence converge: the take said "failed" — a genuine misread of
a meaning-bearing word.

**Repair:** Piece 3 regenerated **whole** (take `repair1`, key A,
19:45:58 UTC) and counted here as the single repair request.

**Post-repair verification:** full-piece ASR on the repair take —
the locus now reads "dollar fell."; strict match 89.11%; **zero
genuine deviations** after adjudication. One doubtful locus in
the repair take was settled WITHOUT further repair [L358/K22]:
E9_074's reduced "it" ("Nixon read it to the country") was
dropped by the full pass but is heard clearly by the clip pass
(123 s + 9 s: "read it to the country", it @ 127.30) — ASR-side;
the voice is clean.

### Doubtful loci settled WITHOUT repair (ASR-side)

Beyond E9_074 above, every remaining strict-diff item in every
piece belongs to the adjudicated classes of E1/E7/E8: number-form
equivalents (every figure's exact value preserved — the strict
percentages are depressed by this text's number density: each
spoken figure collapses 4–7 locked tokens into one ASR token),
ASR name spellings (Connally → "Connolly" in Pieces 1/3/4/5,
Bundesbank → "Budens Bank" in Piece 3), spelling normalizations
(defences/defenses, cancelled/canceled, tonnes/tons,
advisers/advisors), tokenization merges ("once mighty" →
"oncemighty"), possessive drops absorbed into $ figures, and
alignment-jitter insert/delete pairs with all tokens present —
including the master-pass-only order garbles around "$143
billion" and "$42.22", disproven by the piece-level passes on the
exact accepted bytes.

The carried listening instructions were executed: E9_048 and the
Katz count passage (E9_042–E9_047, Piece 2) were heard first in
their piece pass — every figure exact (four and a half billion /
thirty-nine percent; ten point two / thirty-seven point three /
just under three / thirty-four point three) — and the
number-dense loci in Pieces 3 and 5 were heard with deliberate
attention: fifty million, a hundred and ninety-one million,
three billion, two point two billion, seven hundred and fifty
million, a hundred and forty-three billion (Piece 3); thirty-five
to thirty-eight, seven point nine percent, fourteen months,
forty-two twenty-two twice, nearly forty-four (Piece 5) — all
exact.

### Per-piece verification (accepted takes)

| Piece | Words | Duration | Pace | Strict ASR | Genuine deviations after adjudication |
|-------|-------|----------|------|-----------|----------------------------------------|
| 1 main | 336 | 110.64 s | 182 wpm | 96.13% | 0 |
| 2 main | 330 | 132.56 s | 149 wpm | 84.55% | 0 |
| 3 repair1 | 404 | 155.48 s | 156 wpm | 89.11% | 0 |
| 4 main | 236 | 79.76 s | 178 wpm | 93.22% | 0 |
| 5 main | 225 | 87.48 s | 154 wpm | 88.89% | 0 |

Sentence count and order match the locked text in every piece
(108 sentences). Per-piece pace varies by take (149–182 wpm);
pace alone is not a defect and authorizes no regeneration [V6] —
the join check below scores the variation as inside the episode's
own internal variation.

### Master

- Assembly: ffmpeg concat demuxer, stream copy, gap 0 (no
  processing of any kind). The sum of the five accepted piece
  durations equals the master duration exactly.
- **Master:** `~/workspace/studio-work/runtime/e9/voice/narration_master.wav`
  — WAV PCM 24 kHz mono, **565.92 s**, SHA-256
  `8f7f251e7e66f28c19592300b5f2d30bb64a4a37809c2b1fa8d4e48f7b286d3c`.
  Implied pace **162.3 wpm** — inside the duration plan's
  155–170 wpm band and its 552.7–605.0 s window, and the same
  delivery family as the sealed E7 (163.0 wpm) and E8 (163.9 wpm)
  masters.
- **Full-master ASR adjudication [V5]:** strict token match
  89.81% (1,375/1,531 normalized tokens); **zero genuine
  deviations** after adjudication — all 93 listed items classify
  as number-form (values exact), alignment-jitter pairs,
  name spellings, spelling normalizations or tokenization
  merges, each independently clean in the piece-level passes.
  **K26 [V7]: zero impossible-timestamp words — no exclusions.**
  Report: `asr-report.json` in the working folder.
- **Join check [V5/L359]** (`join-seam-analysis.json` plus
  supplementary measurements on the master): join pauses
  0.43 / 0.72 / 0.81 / 0.78 s against internal paragraph-boundary
  pauses measured directly on the master (0.54 / 0.63 / 1.36 s) —
  natural paragraph pauses, none clipped (the concat is a gap-0
  stream copy of complete takes; nothing is cut), none excessive.
  Level steps at the joins (+4.09 / +1.39 / +1.33 / +2.78 dB, 3 s
  windows) sit inside the internal boundaries' own steps measured
  the same way (+3.97 / +2.20 / +3.49 dB). Rate steps at the joins
  measured on 25-word windows (−0.76 / −0.08 / +0.16 / −0.81 wps)
  sit inside the internal boundaries' steps (+0.12 / −0.62 /
  +0.02 wps); a 12-word window at the P2|P3 join reads +1.38 wps
  because Piece 3's opening phrase runs brisk for twelve words
  and then settles — a small-window artifact of within-take
  variation, not a seam. (The join tool's ASR-token internal-pause
  column reads 0.0 at the P5|P6 boundary — the same number-token
  compression artifact E8 recorded; the pause nulls above were
  therefore measured directly on the master audio.) No seam
  signature beyond natural paragraph variation; no correction.

### Attestations

- V2 (flat style): done — one style string on all six requests.
- V3 (route): done — kit Gemini TTS adapter, Charon; Groq Whisper
  alignment.
- V4 (plan bound to the Text Lock receipt before synthesis):
  done — the plan above, hash re-verified at spec build; the plan
  was committed to the packet before the first synthesis call.
- V5 (listening check + join listen-through): done — per-piece
  and full-master ASR adjudication at zero genuine deviations;
  join check scored against internal boundaries as recorded.
- V6 (repairs whole-piece only): done — exactly one repair, the
  whole of Piece 3, on the acoustically proven misread logged
  above; every other doubtful locus was settled by clip passes
  and acoustic evidence before any regeneration was considered.
- V7 (K26): done — zero exclusions occurred.
