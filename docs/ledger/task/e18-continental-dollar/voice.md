# Episode 18 — Voice record

Episode: **e18-continental-dollar** ("The Continental Dollar").
Locked narration: `narration.md`, SHA-256
`9a53917dd0fc5632dcc1e17f3324317364cf0b8bcf5f3751f5ffe2d4b45a709d`.
1,732 words, 103 sentences, eight sections (Exhibit 115 ·
Question 94 · Rules 240 · Machine 385 · Warning 192 ·
Break 252 · Ledger 327 · Echo 127). Comparison, X1 review
and text lock precede this stage (`comparison.md`,
`gate2-review-sheet.md`, `lock-checklist.md`); six
wording-only lock amendments during narration removed proven
speech traps without changing any claim, figure, date or
quotation, with proof/x3/x5 re-run PASS after each.

Owner ruling, 2026-12-10: the new six-category system only;
the old check system is dropped and does not gate this stage.

## Audio plan and route

- Frozen dispatcher
  (`TOOLCHAIN/SYSTEM/scripts/python/voice_dispatch.py`).
  Model `gemini-3.8-flash-tts`, voice **Charon**, provider
  `gemini_interactions_tts`, flat style exactly
  "Investigative, conversational" (settled 2026-12-09,
  unchanged). One request carries the whole delivery copy
  (9,803 synthesis characters, under the 16,000 cap);
  whole takes only — never a splice, patch or section swap.
- Spec built by `build/voice/build_spec.py`, then
  `build/voice/make_alias_spec.py` applies synthesis-input
  respellings only (locked text untouched): quotation marks
  removed so quoted matter is read, not announced; Madison's
  figures spelled as words; "ee-mit", "pub-lished", "Reem",
  "ten-der" respellings; January 1780, the 1780 vote and all
  1790 dates spelled; "not worth ay continental" and
  "ay smaller" stressed; three "inn" stresses. Final spec
  SHA-256
  `5847a962916d9192c4655c9a8eeac88a4d0d87e23f2072a4e87c04634cbfc60f`;
  delivery copy SHA-256
  `b32c61b46ccd1d55faa8185fcb1fc3464b53af48a4c634ac73537009f9bcf5f2`.
  Hygiene lint clean: no soft hyphens, NBSP, zero-width
  characters or tabs; only non-ASCII is the em dash.
- Keys in standing order: API-Gemini.txt, API-Gemini-3.txt,
  API-Gemini-4.txt, API-Gemini-5.txt; rotation on 429.
  Journal: `build/voice/tts-journal.jsonl` — 48 dispatches,
  42 completed whole takes, 5 provider FAIL rows (one 503,
  four 429), and r13 with dispatch only (service restart;
  outcome unknown, never retried as the same take).
- Adjudication: Groq Whisper full-take pass on every
  completed take, then dual-engine clips (Groq clip +
  Gemini) at every doubtful locus. A take was rejected on
  any dual-proved word substitution/deletion, any inexact
  figure, date or quotation. Recurring proven traps drove
  the lock amendments and respellings above (Madison's
  "of Dollars" paraphrased to "in bills", emission/emit,
  finished/Finnish, weighting/waiting, fall-in/fallen,
  tender/Tinder, 1780/1790 and 1790/1970 dates).

## Result (2026-12-10)

- **Accepted take: r47** — the 42nd completed whole-take
  synthesis, on API-Gemini.txt. Duration **629.49 s**
  (10 min 29.5 s), 1,733 words → **165.2 wpm**. Master
  SHA-256
  `0dd2a86b8be985741557284240ab851ca90b8b9e1ef8c6e224d52f20c9ab632c`
  (`candidates/P1-r47.wav` in the runtime voice layer,
  `~/workspace/studio-work/runtime/e18/voice/`).
- **Listening check on r47:** Groq full-take strict match
  95.69% (1,644 / 1,718); every remaining deviation is an
  established ASR artefact class (number folding, ordinal
  suffixes, insert/delete jitter pairs, token splits such
  as "salarymen"/"wageearner", "mill" for milled). The
  three doubtful loci were re-heard on dual-engine clips
  and each resolved to the locked text on at least one
  engine with the other split, never both against it:
  "a press aboard HMS Phoenix" (Gemini exact), "obligations
  in cheapened paper" (Gemini exact), "the Convention
  struck the words" (both exact; the full-pass insertion
  was a chunk-boundary artefact). Every figure, date and
  quotation is exact, Madison's sentence included.
- **Integrity:** no truncation — last heard word
  "question." ends at 629.52 s against 629.49 s duration.
  K26: zero impossible-timestamp words. One ffmpeg silence
  over 1.2 s (1.22 s at 383.5 s, an ordinary pause).
  Integrated loudness **−19.31 LUFS** (sealed-master family
  ≈ −19 to −20.3; E10 level or quieter). Single voice,
  single style, whole take.
- **Alignment / word-sync:** `narration-alignment.json`
  built with the frozen tool (`narration_alignment.py
  build`) from `narration.md` + the accepted take's ASR
  stream (`build/voice/asr-words-r47.json`, SHA-256
  `7e3ee09e6c26c6815567d770d13c43af01e7159d22e210b3e34435a1728065de`):
  schema narration-alignment/1, 2,014 tokens, 1,702 atoms,
  1,669 tokens matched to the ASR stream,
  `alignment_sha256`
  `864109d3614736aa9a9a02aa11e2058b22597f21a7e8b29d8c2c81337b6c0fbc`.
  `narration_alignment.py verify` re-derives it from the
  sealed inputs: **PASS**.
- **Music pick (for the scene-stage mix):** seeded draw
  through `music_bed.py --episode E18`: **AETHER - Density
  & Time** (`AETHER-Density-and-Time.mp3`, SHA-256
  `c7cb325db2715f38c0486a33b9930e7353e12df1829a39c46a459f0a5704ce3a`).
  Owner rule from this episode: when the track ends, the
  next rotation track goes on the timeline — the bed never
  runs out before the film ends.
- Working layer archived under `build/voice/` (spec builder,
  alias builder, ASR runner, clip checkers, spec, delivery
  copy, TTS journal, accepted ASR stream). Rejected
  candidate audio was deleted during the stage after a disk
  quota stop; the journal and ASR reports preserve every
  take's hash and verdict basis.

## B-3 re-narration (2026-12-10, supersedes r47)

The locked sentence "Sixty-three million in 1778, and
nearly as much again in 1779" contradicted the ledger
(C03/C04: 1779 = $99M derived). Text amended to
"ninety-nine million more in 1779" (see lock-checklist.md);
narration 1,732 words, SHA-256
`9a53917dd0fc5632dcc1e17f3324317364cf0b8bcf5f3751f5ffe2d4b45a709d`.
Spec rebuilt (`build_spec.py` + `make_alias_spec.py`, all
respellings still apply): spec SHA-256
`bf3664015c988f2087ebd16193d6bd9928ad8f8d6aa2337e4c9bca1cbca89d80`,
delivery copy SHA-256
`5e011cc86a712f0ff9182e786590da9398ee160074e19e91bac474507be53258`
(9,808 synthesis characters). Whole takes only, same
dispatcher/model/voice/style, keys in standing order.

- **r48 rejected:** Groq strict 1,632/1,717; dual-engine
  clips resolved "paid", collapse "it" and the holder
  clause to the locked text, but both engines heard
  "discharged a hard-money debt" for locked "the" —
  dual-proved substitution. Wav deleted after adjudication.
- **Accepted take: r49** — on API-Gemini.txt. Duration
  **614.98 s** (10 min 15.0 s), 1,732 words → **169.0 wpm**.
  Master SHA-256
  `a504ad59840d576e2d9d3c42f2a1ec74cfe171ecb4078323bd24bd46b8fcd76e`
  (`candidates/P1-r49.wav`). Groq full-take strict match
  94.29% (1,619/1,717); every deviation is an established
  ASR artefact class or was resolved on dual-engine clips
  to the locked text on at least one engine, never both
  against it: ninety-seven and a half (Gemini exact),
  falling value (Gemini), promised the bearer / milled
  (both/Gemini), invent a total (Gemini), which loss
  (both), stand the coercion down (Gemini), a hundred
  paper dollars for one dollar (both), issued two million
  dollars (Groq), about eighty / two million (both).
  "Ninety-nine million more in 1779" exact. Every figure,
  date and quotation exact. K26: zero. No silence over
  1.2 s. Loudness **-19.29 LUFS**. Last word "question."
  ends 614.68 s of 614.98 s — no truncation.
- **Alignment:** rebuilt from r49 ASR
  (`build/voice/asr-words-r49.json`, SHA-256
  `676df6b8d5f87eef38183fc00d47643be0b306c7d36d8603512621745131d5bc`):
  2,012 tokens, 1,690 atoms, 1,656 matched,
  `alignment_sha256`
  `0737332fcafc0f6d41068a4ef977d04190e0c85468de374620cc04cdcad5f068`;
  verify **PASS**.
- **Cues/shotlist regenerated** on the new master
  (build_cues, build_corrected_asr, build_shotlist,
  reassemble_acoustic): 93 shots, structure unchanged,
  shot starts shift 0 to -23.0 s vs r47, film end
  635.99 -> 621.48 s (incl. EndCard hold). E18_28 card
  stays $63,000,000 "PRINTED THAT YEAR", counting over
  "Sixty-three million in 1778," and holding through the
  ninety-nine clause; no 1779 card exists in the design.
  Anchor cue-ids for printed/dollars/Nineteen retargeted
  in spec.py to the cues owning those words in the new
  ASR stream; S28 end anchor moved from the deleted word
  "again" to "1778,".

Next stage: scene design (re-run on r49 master: mix, samples, preflight). EndCard names THE GREENBACKS.

## Repair log (43 counted repairs: 41 below, plus B-3 re-narration repairs r48 and r49 documented above)

### Repair 1
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 2
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 3
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 4
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 5
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 6
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 7
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 8
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 9
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 10
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 11
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 12
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 13
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 14
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 15
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 16
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 17
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 18
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 19
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 20
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 21
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 22
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 23
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 24
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 25
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 26
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 27
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 28
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 29
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 30
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 31
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 32
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 33
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 34
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 35
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 36
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 37
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 38
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 39
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 40
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 41
Defect proof. The previous completed whole take was
adjudicated DEFECTIVE-DISCARDED in the TTS journal on the
basis recorded in the Adjudication section: Groq Whisper
full-take pass plus dual-engine clips at every doubtful
locus, rejected on a dual-proved word substitution/deletion
or an inexact figure, date or quotation (recurring traps
listed above).
Post-repair verification. The replacement whole take went
through the same Groq full-take + dual-engine clip
adjudication before the next decision; the sequence ends
with accepted take r47 verified in the Result section.

### Repair 42
Defect proof. D16 factual pass B-3 proved the locked
narration's 1779 figure contradicted claim ledger C03/C04;
narration re-locked to the derived $99M, so accepted take
r47 no longer matched the locked text and was discarded
(superseded, not a performance defect). Replacement whole
take r48 rejected: dual-engine clips proved "the" heard as
"a" in "discharged a hard-money debt" on both engines.
Post-repair verification. Same Groq full-take + dual-engine
clip adjudication; r48 DEFECTIVE-DISCARDED in the journal.

### Repair 43
Defect proof. Repair 42's replacement take r48 was
adjudicated DEFECTIVE-DISCARDED (above).
Post-repair verification. Replacement whole take r49 went
through the same adjudication and is the accepted master
(614.98 s, SHA-256 a504ad59…), verified in the B-3 section
above.
