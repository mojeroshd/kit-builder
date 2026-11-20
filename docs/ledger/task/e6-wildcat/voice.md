# Voice — 1837-wildcat E6 (Stage 2, 2026-11-20)

Recorded under the owner's full-autonomy directive (kit docs/DECISIONS.md,
2026-11-19/20). Gate: `episode_state.py verify … voice` → "Stage gate OK:
voice may run; previous stage text_lock is recorded and intact." The spoken
text is the TEXT-LOCKED narration, unchanged — not one word altered
(narration.md SHA-256
78cd394e59cc520958c099c8be89c28a44f6e8067124739265450f7ffbf34c70,
1,497 words).

## Direction layer (lever 8)

`voice-direction.md` in this packet: per-section `speech_metadata.style`
directions following the tension arc (B1 cold open urgent/forensic → B2
measured → B3 fair, then foreboding → B4 boom quickening → B5 grave → B6
cynical/methodical → B7 tense cat-and-mouse → B8 grave/evidentiary → B9
somber accounting → B10 reflective/resolved), plus inline vocal tags in
the delivery copy: 7× `<short pause>` (B1, B3, B4, B5, B7, B8, B10). Tags
are directions, never spoken; stripping them reproduces the locked text
byte-for-byte (asserted at build time).

Vetted TTS-stability techniques applied (external review, 2026-11-20):
(a) every section style ends with the same constant baseline clause —
"Throughout, keep a measured pace and crisp, clear enunciation, with
every word fully articulated." — while the arc wording differs per
section; (b) every judged-unstable phrase (watch list in
voice-direction.md) sits in the middle of its section request, never at
a boundary; (c) character-hygiene lint before generation — soft hyphens,
non-breaking spaces, zero-width characters, tabs, stray line breaks:
NONE found (the locked text is clean ASCII plus em dashes U+2014), so no
TTS-input fixes were needed and the locked narration was not touched;
(d) sentence-level cut points for all 10 sections pre-planned in the
run's direction.json — not needed in the event, because every section
was accepted on its first take.

## Generation

Route `gemini_interactions_tts` (kit `audioflow.providers.gemini_tts`),
model `gemini-3.8-flash-tts`, voice Charon, one request per section
carrying that section's style, stitched with gap 0 exactly as the
pipeline stitches. Key rotation across the three project keys on file
(quotas bind to the project, ~10 requests/day, rolling reopen): B1–B9
generated on the third key (API-Gemini-3.txt); its 10th request (B10)
hit HTTP 429 ("limit: 10 requests per day on Free Tier", retry in
13h52m at 2026-11-20 18:02 UTC → full reopen ≈2026-11-21 07:55 UTC) and
the key was hard-stopped per rule; B10 was generated on the second key
(API-Gemini-2.txt). The first key (API-Gemini.txt) was not used. No
probes were burned. Audio lives in
`~/workspace/studio-work/runtime/e6/voice/` (sections/,
narration_master.wav, narration.mp3; listening MP3 also at
`~/workspace/your_files/e6-wildcat-narration-audio.mp3`).

| Section | Seconds | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| B1 | 44.20 | 2,129,308 | `8ea9d29b121d259e3f95f9958866798bb25b3c9435cf49ab7b1d21971cd5593e` |
| B2 | 63.24 | 3,043,228 | `e349702c33437a78c503d848d804eede70d7edfd179ffb8878bd013ee29f7bae` |
| B3 | 56.80 | 2,734,108 | `1b11ba32f6403ed28652c550cfb5e0753ff2c98d14e9cb6fcf8cf8dbe0cf2e5d` |
| B4 | 48.04 | 2,313,628 | `7c27a4e53d1b078b3e0ddbeeee579a550a602e241d6266949f1acff5a639cf46` |
| B5 | 65.16 | 3,135,388 | `4c0a2cdf8ebcec3e81287fd76819e790551c8eb4ef2f503a881e8074224a9eeb` |
| B6 | 58.12 | 2,797,468 | `07d42e0cbf8753168c8ec25e109f1b6786464c5d3074aa9f1e5cc80f246ba7f7` |
| B7 | 53.96 | 2,597,788 | `bcd9cec4889ac4c0bcd54e02f36fcd20b516230a5b1f1c1291965253d324bff2` |
| B8 | 74.40 | 3,578,908 | `b2e8de622707b0d1a33a1f094c03782dcd10d55f3702e2d1d892cfbd0321a44c` |
| B9 | 57.96 | 2,789,788 | `9b9e31b39dc66166ae2fbea8bc4cb849010c3b0b96e9fc7c02fe2b69af090770` |
| B10 | 111.60 | 5,364,508 | `4e246e912688626e260cb13474096c23f114135d38a3e5bbefeb9302dc532dc1` |

Master: `narration_master.wav` — 633.48 s (10:33.5), 24 kHz mono PCM,
30,407,084 bytes, SHA-256
`896374ed036d7b8d4e18f5b0aee5bedea33a5fbeb9d26223dc393730a4e9ccbe`.

## ASR verification (E5 two-pass standard: Groq whisper-large-v3 words vs locked text)

Every section was verified individually (full-section diff through the
kit `norm()` tokenization, 1,484 locked norm-tokens vs 1,497 words by
the narration token rule); every doubtful locus was then adjudicated
with an independent clip pass. ALL TEN sections accepted on take 1 —
zero re-rolls. Per-section deviations were equivalence noise only
(number forms, compound tokenization); B7 matched 100.00% strict. The
watch list resolved clean in the full-section passes: "tenpenny nails"
(heard "ten penny nails"), "Alpheus Felch" (no deviation at any of its
four occurrences), "specie certificates" / "specie" (never "species"),
"Exchange Bank of Shiawassee", the B8 number clusters ($39,000 /
$84,000 / $44,000 / $22,000 / $38,000 / $70,000 against $5,000), the B9
idiom "a million to a million two", and the B10 epitaph quote "is tried
and exploded."

Independent clip passes (4): B8 "notes out; the true figure" jitter pair
— clip hears the sentence exactly; B9 "chartered" — clip hears "three
older chartered banks" exactly (the full pass's "charter" was an ASR
truncation); master B8 "coin" — clip hears "when the coin stayed still"
(singular, as locked); master B6 "specie" — clip hears "There were
specie certificates" with no stray insert (the master pass's inserted
"yes" was an ASR hallucination, absent from both the clip and the B6
section pass).

Full-master ASR adjudication: strict 1,409/1,484 = 94.95%. Classified —
number-form 60 tokens, tokenization 4, alignment-jitter pairs 9,
ASR artifacts resolved by clip pass 2 ("coin", "chartered") — accounted
1,484/1,484. **Genuine deviations remaining: ZERO. Adjudicated adjusted
coverage: 100%.** (Detail: runtime `asr-report.json`,
`asr-classification.json`, `asr-adjudication.json`.)

## Run-record note

The episode ledger for this packet is the packet itself; this voice
record doubles as the Stage-2 ledger entry (00_PLAN.md is the
hash-bound topic artifact and is not appended to). Working files —
direction spec, per-section WAVs, stitch record, ASR reports and clip
checks, and the TTS journal with the one 429 post-mortem — are kept at
~/workspace/studio-work/runtime/e6/voice/.

## Flat redo (owner ruling 2026-11-20)

The owner watched E5 in full and rejected per-section voice direction:
differently styled sections create audible seams at the boundaries
("voice direction is terrible"). New rule: ONE flat, consistent delivery
per episode — the single style "Investigative, conversational" for all
ten sections, the locked text byte-identical, the same 7 inline
<short pause> tags, the same pre-planned sentence cut points. The
directed master (633.48 s, SHA 896374ed...) is preserved on disk as
narration_master_directed.wav and must NOT ship; the flat master below
replaces it.

Flat sections (all verified under the same two-pass standard; accepted
takes in runtime sections-flat/):

| Beat | Duration | SHA-256 (first 12) | Notes |
|---|---|---|---|
| B1 | 48.04 s | b64a8b9a032b | flat1; tokenization noise only |
| B2 | 48.70 s | 70b519af1514 | flat1 + sentence-1 splice fix (below) |
| B3 | 47.04 s | 34eadbc0b25d | flat1; number forms only |
| B4 | 52.52 s | b79a1d6c898d | flat1 + sentence-4 fragment-split repair (below) |
| B5 | 54.24 s | 50e0518fc193 | flat1; number form only |
| B6 | 55.90 s | f5c750db316b | flat1 + sentence-5 splice fix (below) |
| B7 | 43.72 s | 853626bc2240 | flat1; jitter pairs only |
| B8 | 61.00 s | d9d71114ffd1 | flat1; number forms, values exact |
| B9 | 43.84 s | 9184ee4278a8 | flat1; number forms + tokenization |
| B10 | 96.72 s | 7c2424afabd5 | flat1; locked "is" heard as "it's" (contraction equivalence) |

**FLAT MASTER: narration_master.wav — 551.72 s, SHA-256
7824585ba88dfd4d20b58a4823d941e2cba8ddb381e474e80c3a3532874e1d84**
(24 kHz mono; simple concatenation, gap 0). Listening MP3 at
~/workspace/your_files/e6-wildcat-narration-audio.mp3 now carries the
flat master.

Sentence-level fixes:
- B2 sentence 1: flat1 spoke "with THE killing" for locked "with A
  killing". A sentence-1 unit was generated, verified 100.00% clean,
  spliced at the pre-planned boundary, and the spliced section
  re-verified in full (clip hears "with a killing").
- B6 sentence 5: flat1 spoke "borrowed dollars OR paid in" for locked
  "WERE paid in" (full-section pass + two clips). A sentence-5 unit was
  generated on the newest key, verified (only number-form renderings of
  5,000 / 15,000, values exact; "were" present), spliced at the
  silencedetect pause midpoints, and the spliced section re-verified in
  full — zero genuine deviations.
- B4 sentence 4 — DETERMINISTIC DROP, diagnosed and repaired: the word
  "dollars" in "carrying nearly four million dollars of nominal capital"
  was omitted in SIX independent generations (directed section take,
  flat section take, two flat sentence-unit takes, a clause-only take,
  and a fragment ending on the word) — word timings showed "million"
  immediately followed by "of" with zero gap; even the directed master's
  B4 lacks the word (it passed the directed adjudication unnoticed).
  Plain re-rolls are futile. Repair: fragment split BEFORE the word —
  fragment A (sentence 4 up to "...four million") joined to fragment C
  ("dollars of nominal capital.", verified 100.00%, "dollars" spoken as
  the fragment's first word at full energy). The assembled sentence was
  verified, spliced into B4 at the pause midpoints, and the section
  re-verified in full. One recognizer artifact along the way: one
  full-section pass hallucinated a second "dollars" from the decay tail
  of "million"; an RMS profile proved no second articulation exists
  (tail ~30 dB below speech), and the tail was trimmed in the final
  splice.

Full-master ASR adjudication (flat): strict 1,401/1,484 = 94.41%.
Classified — number forms (all values exact), compound tokenization
(tenpenny / brandnew / noteholders), the capital/capitol homophone, 8
insert/delete jitter pairs, and three loci resolved by targeted clips
plus acoustic profiles: B4 "dollars" (present exactly once — 4 clips +
energy profile), B6 "paper" not "papers" (no /z/ frication segment
before "standing"; the pre-/st/ segment is the voiced /r/), B7 "at" not
"in" (a ~50 ms stop-closure silence gap before "bank", incompatible
with a nasal-final "in"). **Genuine deviations remaining: ZERO.
Adjudicated adjusted coverage: 100%.** (Detail: runtime
asr-report-flat.json, asr-classification-flat output,
asr-adjudication-flat.json.)

Quota / keys: there are now FOUR distinct Gemini projects — A
(API-Gemini.txt and API-Gemini-2.txt are the same key), B
(API-Gemini-3.txt), C (API-Gemini-4.txt), and D (API-Gemini-5.txt,
supplied by the owner during this redo; byte-distinct from all others,
classic AIza form, TTS probe passed, saved mode 0600). The B6/B4 fixes
and the probe used 6 of project D's 10 daily requests. Projects A/B/C
were capped during the redo and reopen Sat 2026-11-21 ~07:55-08:04 UTC.
The directed-era quota note above ("two effective projects") is
superseded by this paragraph.
