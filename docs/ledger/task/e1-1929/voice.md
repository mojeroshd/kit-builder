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

## Execution record (2026-11-20/21)

### Request log — every synthesis generation (journal: tts-journal.jsonl)

| # | UTC | Key | Request | Result |
|---|---|---|---|---|
| 1 | 2026-11-20 23:54:19 | D (key5) | P1 main (B1–B5) | OK — 271.52 s, SHA 0f881f29… |
| 2 | 2026-11-20 23:56:37 | D (key5) | P2 main (B6–B10) | OK — 310.80 s, SHA 681c2b23… |
| 3 | 2026-11-20 23:58:48 | D (key5) | F1 fragment "dollars at the end of September." | OK — verified 100% |
| 4 | 2026-11-20 23:58:55 | D (key5) | F2 fragment "dollars out of broker loans." | OK — verified 100% |
| 5 | 2026-11-20 23:59:07 | A (key1) | F3 fragment "dollars in that single month." | OK — verified 100% |
| 6 | 2026-11-20 23:59:17 | A (key1) | F4 fragment "dollars was a price — … number changed." | OK — verified 100% |
| 7 | 2026-11-20 23:59:30 | A (key1) | U1 sentence unit (B7S8, "prices") | OK audio — DEFECTIVE (said "crisis" again); discarded |
| 8 | 2026-11-20 23:59:38 | A (key1) | U2 sentence unit (B5S3, "brokers") | OK — verified 100% |
| 9 | 2026-11-21 00:00:08 | A (key1) | F5 fragment attempt | REFUSED — HTTP 429 (provider: retry in 7h59m50s); no audio produced; key not retried |
| 10 | 2026-11-21 00:00:18 | B (key3) | F5 fragment "the prices, owed by people who now had to pay in cash." | OK — verified 100% + single-burst frication proof of "prices" |

**Completed synthesis generations: 9** (2 mains + 7 repair units).
Refused attempts (no audio): 1. Key state after the run: D capped
(10/10 with E6 use), A capped (429, reopen ≈ 08:00 UTC), B 1 used
today, C unused today.

### What the two main takes contained (per-part ASR on arrival)

Both parts were complete and in order; every deviation was
number-form rendering, tokenization or alignment jitter EXCEPT six
genuine defects, all proven acoustically before any repair (L358 —
clip passes and energy profiles first, repairs after):

1. **"dollars" dropped after "billion" ×4** — P1 B2S8 ("twenty-two
   billion dollars at…"), P2 B6S2 ("pulled two billion dollars out
   of…"), P2 B6S4 ("two point four billion dollars in…"), P2 B10S3
   ("twenty-six billion dollars was a price"). Proof: "billion"
   token spans 0.32–0.38 s (the bare-word signature) with continuous
   flow into the next word and no /d/ closure dip; two further
   "dollars" loci in the same takes were PROVEN PRESENT by their
   0.92–0.98 s spans and left unrepaired. Same failure family as
   E6's B4 deterministic drop.
2. **"prices" spoken as "crisis"** — P2 B7S8 ("debts that survived
   the prices"). Proof: TWO frication bursts in the token (the
   /s…s/ of "crisis") in the P2 take and again in the U1 sentence
   unit — a context-driven misread, deterministic across two
   generations, like E6's drop.
3. **"brokers" heard as "broker"** — P1 B5S3. Two ASR passes agreed;
   no /z/ frication stretch found. Treated as a genuine defect and
   repaired (the U2 unit renders "brokers" at 100%).

### Repairs (sentence/fragment level only, V6; splice-record.json)

- The four "dollars" loci: tail fragments with **"dollars" as the
  fragment-initial word** (the E6-proven fix) spliced in after
  "billion" at energy-minimum word boundaries; sentence spans cut
  at pause midpoints.
- B7S8: U1 (whole sentence) repeated the misread and was
  discarded; F5 (tail fragment without the "survived the" trigger
  context) verified 100% with a single-burst "prices" profile and
  was spliced in after "survived".
- B5S3: U2 whole-sentence unit spliced at pause midpoints.
- Every insert was proven **bit-identical** inside the repaired
  parts; both repaired parts were re-verified in full.

### Master

- Assembly: plain concatenation of the two repaired parts, gap 0.
- **narration_master.wav — 581.97 s, SHA-256
  `0f4f87a661695f9d23af5455cfbebbd2746ef59bab524a7022a9e8e488843812`**
  (24 kHz mono), at `~/workspace/studio-work/runtime/e1/voice/`.
  Repaired parts: P1 271.63 s, P2 310.34 s.
- Listening MP3: `~/workspace/your_files/e1-1929-narration-audio.mp3`
  (96 kbps mono).
- **Full-master ASR adjudication: genuine deviations ZERO, adjusted
  coverage 100%** (strict 1,444/1,573 = 91.8%; all residuals
  classified — number forms with exact values, tokenization, jitter
  pairs, and the loci ruled by evidence in asr-adjudication.json,
  including the master pass's own "crisis" rendering, disproven by
  the master's single-burst frication profile). K26 [V7]: zero
  impossible-timestamp words; no exclusions.
- **Join check [V5, L359]** (join-seam-analysis.json, join-clip.wav):
  the single P1→P2 join scored against the 8 internal beat
  boundaries — pause 0.55 s (internal range 0.01–1.09, median 0.42);
  after-join speech rate 2.5 wps and level inside the episode's
  internal band; the step sizes (+4.15 dB level, +49.7% rate) are
  inflated by B5's quiet closing cadence inside the before-window
  and are matched or exceeded by boundaries inside single requests
  (B9: +4.96 dB, +36.6%). No seam signature attributable to the
  two-request split. Machine measures only; the owner's ear on the
  listening MP3 remains the human check, as with E6.

### GATE CONFLICT — stage NOT recorded

The plan's counting rule (above) and STAGE_RULES.md V1 bind the
stage record's `checks.synthesis_requests` to every completed
synthesis generation. The honest total is **9**, which exceeds the
[K06] cap of 2. Per the fail-closed design, the voice stage has
**NOT** been recorded in episode-state.json: sealing it would
require either declaring a false count or recording a violation as
if it had passed. The master, this record and all working files are
complete and delivered; what is missing is only the gate seal,
which needs a decision above this run (for example: a recorded
owner/DECISIONS ruling on whether proven-defect splice repairs
count toward the [K06] two-request cap, or a re-plan of the stage).
`episode_state.py status` still shows voice: missing, and
`verify … voice` still passes on the intact text_lock.

### Resolution (2026-11-20) — stage sealed under the owner's counting ruling

The decision the conflict above asked for was made. Owner ruling,
2026-11-20 (approved in chat; recorded in kit `docs/DECISIONS.md`,
"[K06] counting ruling", and in `docs/STAGE_RULES.md` V1 as
amended): the [K06] cap of two counts the planned MAIN narration
takes only; repairs of acoustically proven defects are allowed and
counted separately as repair requests, each logged with its defect
proof and its post-repair verification — the log this file carries
(the request log above, the defect proofs and repair verifications
in the sections above, and the journal `tts-journal.jsonl` in
`~/workspace/studio-work/runtime/e1/voice/`). STAGE_RULES V1 and
the episode-state gate were amended to match (kit main `84fcdfd`,
`713c308`).

The voice stage is therefore recorded under the amended counting:
`checks.synthesis_requests` = 2 (the two mains),
`checks.repair_requests` = 7, `checks.repair_log` referencing this
file and the journal. The conflict statement above stands exactly
as written — it was true under the reading then in force, and
history is not rewritten.

---

## Addendum — A2 join correction (samples fix run -02, 2026-11-20)

After the owner's review of samples -01 (glued words at repair joins),
every repair join was measured acoustically against the master's own
pause distribution. Five joins were unnaturally tight (R1a, R3a, R4a,
R6a at ≈ 0 ms clean gap; R5a at 50 ms for a sentence join), R2a was low
and R3b high. The joins were re-spaced with slices of the master's own
floor (never digital silence, never added noise) — inserts +100/+60/
+100/+100/+400/+100 ms and one −75 ms pause trim — per
`runtime/e1/voice/joinfix.py` and `correction-record.json` (which also
records the caught-and-discarded first attempt).

- **Sealed master (unchanged, preserved as `narration_master_sealed.wav`):**
  SHA-256 `0f4f87a661695f9d23af5455cfbebbd2746ef59bab524a7022a9e8e488843812`, 581.97 s.
- **Corrected master (the working master from this date):**
  SHA-256 `e35b5e5c30ad71173d568345eb264fa5cf484fd47a0792e482303ee2bcd7c810`, 582.7575 s.
- No new synthesis was performed: `synthesis_requests` remains 2,
  `repair_requests` remains 7. The correction edited only inter-word
  spacing in the assembled master.
- Verification: join-gap table (`join-qc-corrected.json`) — all
  sentence joins inside the calibrated 390–590 ms band; full-master ASR
  re-adjudication (`asr-adjudication-corrected.json`) — **zero genuine
  deviations**, strict coverage 92.12%. All cue timings were
  re-conformed from the corrected master and the -02 samples re-cut
  from it.
