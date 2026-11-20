# Voice — 1873-crime-of-73 E5 (Stage 2, 2026-11-20)

Recorded under the owner's full-autonomy directive (kit docs/DECISIONS.md,
2026-11-19/20). Gate: `episode_state.py verify … voice` → "Stage gate OK:
voice may run; previous stage text_lock is recorded and intact." The spoken
text is the TEXT-LOCKED narration, unchanged — not one word altered.

## Direction layer (lever 8, first use)

`voice-direction.md` in this packet: per-section `speech_metadata.style`
directions following the tension arc (B1 cold open urgent → B2 measured →
B3 wry → B4 grave → B5 building → B6 inexorable → B7 panic accelerating →
B8 accusation heated → B9 verdict quiet/grave → B10 resolved), replacing
the single flat style used through E4, plus inline vocal tags in the
delivery copy: 6× `<short pause>` (B1, B2, B4, B6, B7, B9) and 1× `<sigh>`
(B10, before the final line). Tags are directions, never spoken; stripping
them reproduces the locked text byte-for-byte (asserted at build time
against the locked draft SHA-256 d9bcd719…, 1,466 words).

## Generation

Route `gemini_interactions_tts` (the E4 mechanics, kit
`audioflow.providers.gemini_tts`), model `gemini-3.8-flash-tts`, voice
Charon, one request per section carrying that section's style, stitched
with gap 0 exactly as the pipeline stitches. Audio lives in
`~/workspace/studio-work/runtime/e5/voice/` (sections/, narration_master.wav,
narration.mp3; listening MP3 also at `~/workspace/your_files/e5-1873-narration-audio.mp3`).

| Section | Seconds | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| B1 | 48.04 | 2,313,628 | `5dcdc2ea9bc3b120c7fda2a79245c8b46538db6032718a898032e097716ce65a` |
| B2 | 80.52 | 3,872,668 | `a6bc7d338478b7b0c93e42a1bdd329b6a65f1b675c1f48c86465d8ca83bf1a6b` |
| B3 | 62.04 | 2,985,628 | `d17ef13d948f9135984bb4b8f57f852a1f8117b64b2daa07f7bc1528fae5ecff` |
| B4 | 67.48 | 3,246,748 | `9317b7218ac6bd8a21e5ea370fc89727d66a47a1216f742cbf442f31b14551c5` |
| B5 | 65.00 | 3,127,708 | `ceaa22971ec6eb7c8ace36b8a314fdbcd269b2532e69aeab0327bfaebea5aee9` |
| B6 | 71.12 | 3,421,468 | `a74ea5af5e4e42a01c928b2664904ef7afa0b0f9790293e0050650125fc257d6` |
| B7 | 43.36 | 2,088,988 | `04a9073e7f3b7aea07aed613e048c1ebb9b5c1e977a4c9781881d7706e42e3a7` |
| B8 | 55.32 | 2,663,068 | `be73c57ad40c9ac11e1d9898948f0c9e94030e3cbc1a332f7272d2fc342bbdf7` |
| B9 | 59.28 | 2,853,148 | `0b384045f9d19716e5ec8bc036739baa37c55f0e5260fbfc1eeeaaae8ce0361d` |
| B10 | 55.92 | 2,691,868 | `1d9756e803e4cda957816a083fb2a8096e7c013752162f3c7aa225feb1984f44` |

Master: `narration_master.wav` — 608.08 s (10:08.1), 24 kHz mono PCM,
29,187,884 bytes, SHA-256 `24283fc0cc0616130f1e9964894a27f1d574c989aa7f067919e227f1410b89d2`.

## ASR verification (E4 method: Groq whisper-large-v3 words vs locked text)

Derivative: lossless 16 kHz mono FLAC (`asr_audio.prepare`, split at
silences into 3 chunks), word timestamps merged, both streams compared
through the kit `norm()` tokenization (1,454 locked norm-tokens vs 1,466
words by the narration token rule). Strict token match: 1,383/1,454 =
95.12%. Every deviation classified:

- Number-form equivalences (Whisper writes digits/`$` forms for the same
  spoken numbers): 42 tokens — e.g. "sixty-five"→"65", "three hundred and
  seventy-one"→"371", "about a dollar thirty"→"about $1.30",
  "about five hundred and fifty thousand dollars"→"about $550,000".
- Proper-name / homophone ASR orthography (spoken correctly; Whisper
  cannot know the spelling): 9 tokens — Cooke→Cook ×2, Jay→J, Lode→load,
  Kelley→Kelly, Seyd→side/Saeed, Seyd's→Saeeds, Hayes's→Hayes.
- Compound tokenization splits: 3 tokens (assay-offices, gold-standard,
  Bland–Allison). Possessive orthography: 1 ("Mint's door"→"mints doors" —
  the word "door" is spoken). Alignment jitter insert/delete pairs (word
  present in both streams): 11 tokens.
- Adjusted coverage: 1,449/1,454 = 99.66%.

Residual genuine deviations — exactly 5 locked tokens at two loci, both
confirmed by two independent Whisper passes (full master + isolated
clips), both PENDING RE-ROLL (see below):

1. B5 (t≈283.6 s): "run the arithmetic on the deleted **coin**" is heard
   as "corn" in take 2. (Take 1 had the reverse trade: "coin" clean but
   "Had the Mint's **door**" heard as "mint store"; take 2 fixed "door".)
2. B7 (t≈394.4 s): "**Onto this** slow squeeze, **the** panic dropped" is
   heard as "On to the … **that** panic dropped" (function words only).
   Plus one unconfirmed single at B3 (t≈174.1 s): "was **a** definition"
   heard as "was the definition".

## Provider cap — pending follow-up (required)

Re-rolling B7 on 2026-11-20 hit the Gemini free-tier cap for
`gemini-3.8-flash-tts`: HTTP 429, "limit: 10 requests per day on Free
Tier", retry after 22h41m (error received 09:26 UTC → quota resets
≈2026-11-21 08:07 UTC). Per the hard-stop rule no further Gemini request
was made in this run. REQUIRED follow-up after the reset: re-roll B5 and
B7 with the identical locked text, section styles and voice; re-stitch;
re-run the ASR verification and the two clip checks; amend this file and
re-record the voice stage. Until then the master above is the episode's
voice artifact with the two documented loci.

Transport note (ASR): urllib chunked reads of Groq responses truncated
reproducibly through the sandbox proxy (IncompleteRead at ~31–71 KB;
identical failure to E4's ASR attempt 1). Post-mortemed in the run
journal; the fix was transport-only — a curl `send` injected into the
kit's `groq_words` adapter, carrying the identical kit-built payload to
the identical endpoint, kit parsing and SHA bindings unchanged.

## Correction — B5/B7 re-roll COMPLETED (2026-11-20, later the same day)

This section supersedes the B5 and B7 rows of the table above, the master
line above, and the "Provider cap — pending follow-up" section, which is
now CLOSED. The follow-up ran the same day instead of waiting for the
reset: the owner supplied a second Gemini API key (classic AIza format),
stored at `~/workspace/user/files/API-Gemini-2.txt` (location recorded
only, never the value; the original `API-Gemini.txt` was not modified).
A TTS probe on that key returned HTTP 200 at 2026-11-20 12:20 UTC, and
the re-roll ran immediately on it. Identical locked text (direction tags
included), identical per-section styles, voice Charon, model
`gemini-3.8-flash-tts`, same route and stitch (gap 0).

New accepted takes (the two rejected early-attempt takes in
`runtime/e5/voice/takes-rejected/` were not reused):

| Section | Take | Seconds | Bytes | SHA-256 |
| --- | --- | ---: | ---: | --- |
| B5 | reroll3 | 67.52 | 3,248,668 | `7ab46944eca88b995e05765960af4faf2c6f1dd65706a74d22c6e56950ac7ee6` |
| B7 | reroll1 | 46.00 | 2,215,708 | `7239dce736263954dff1c43fd8c10e0bfcd702da7772c1349b608b74d3e0f20b` |

Two-pass verification (Groq whisper-large-v3, full-section diff +
independent clip passes):

- B5: full-section deviations are number-form only. Independent clip
  passes confirm ALL FOUR unstable loci clean: "deleted **coin**",
  "Had the Mint's **door**", "Silver's price **slid**", "carried their
  **bullion** to the Mint". The old 'on' deletion ("profit on every
  dollar") is also gone.
- B7: full-section deviations are name orthography (Cooke→Cook) and
  number forms only. The independent opening clip hears "Onto this slow
  squeeze, the panic dropped" exactly — the function-word defect is gone.

New master: `narration_master.wav` — 613.24 s (10:13.2), 24 kHz mono
PCM, 29,435,564 bytes, SHA-256
`e9be25f17705151b2066ce64f706b7582232355ee91e6d9b67fc22d9c33d7534`.
Section durations changed for Stage 3b boundary re-conform: B5 = 67.52 s
(was 65.00), B7 = 46.00 s (was 43.36); all other sections are the
byte-identical original takes. Listening MP3 regenerated (96 kbps) and
replaced at `~/workspace/your_files/e5-1873-narration-audio.mp3`.

Full-master ASR re-verification (chunk cache cleared first — the cache
is keyed by chunk index only): strict 1,393/1,454 = 95.80%. Classified
(number-form 37, name orthography 8, tokenization 2, jitter pairs 8) →
mechanical adjusted 99.59%. The classifier's 4 residual entries
(6 tokens) were each adjudicated with an independent clip pass on the
new master; all four are ASR-side artifacts, not speech errors:

- B2 "three hundred and seventy-one and a quarter" — clip hears "371
  and a quarter grains of pure silver" (number form).
- B3 "The dollar coin was **a** definition" — clip hears "was a
  definition" exactly; the previously unconfirmed B3 single is resolved
  CLEAN.
- B7 "forty years **before**" — clip hears "40 years before" (the full
  pass's insert/delete was alignment jitter).
- B9 "when **the** bill arrived" — clip hears "when the bill arrived.
  But politics, in the end, answered back." (the full pass had merged
  the next sentence's "But").

Genuine deviations remaining: ZERO. Adjudicated adjusted coverage:
1,454/1,454 = 100%. The voice stage was re-recorded in
`episode-state.json` against this amended file.

### Lessons from the correction

1. The Gemini TTS free-tier quota reopens GRADUALLY (rolling window):
   a single successful probe call does NOT mean the daily cap has
   reset. On 2026-11-20 a probe plus two generations succeeded on the
   original key and the third request hit HTTP 429 ("retry in
   19h44m16s"). Never treat one probe success as a full reset; budget
   generations accordingly and keep the hard stop on 429.
2. B5 of this episode has FOUR unstable TTS loci — "deleted coin",
   "Mint's door", "bullion", "price slid" — and across four takes each
   failed a different one. Rule: a re-rolled section is accepted only
   when a full-section ASR diff AND an independent clip pass agree it
   is clean at every known unstable locus.
3. A second API key on a separate project is a working route around a
   per-project daily cap (quotas bind to the project, not the key).
   The key that unblocked this correction lives at
   `~/workspace/user/files/API-Gemini-2.txt`. (The AQ-format key in
   `API.txt` remains unusable — Google rejects it on every surface
   with 401 ACCESS_TOKEN_TYPE_UNSUPPORTED.)

## Correction 2 — external-review text fixes (2026-11-20)

This section supersedes the B4, B8 and B9 rows of the table above and
the 613.24 s master line in Correction 1. An external independent review
of the locked script (owner-relayed; every finding vetted against the
claim ledger before anything was acted on) found three spoken defects —
one new, two already sitting in the internal re-review's watch items
(see `review.md`, "Correction — external review, 2026-11-20"). The text
was amended in exactly three sentences (1,466 → 1,460 words) and
`text_lock` was re-sealed (narration.md SHA-256
`a205a908779deab639fcc9c9d97494750e519ca330aa7570f06867f78a874d46`):

1. B4 — "Milton Friedman, no enemy of the gold standard, put it plainly
   a century later: the omission was intentional." → "Milton Friedman
   put it plainly a century later: the omission was intentional." (The
   characterization was historically backwards and unsourced; C24
   sources only the intentionality judgment. Deleted, no substitute.)
2. B8 — "the man who had carried the bill through the House" → "the man
   who had introduced the bill in the House" (C21's source wording).
3. B9 — "No trace of the bribe money has ever been found." → "No
   evidence of the bribe money has ever been produced." (C23's scope is
   "scant evidence"; the old sentence overstated it.)

Generation history: the first correction attempt stopped on the
provider quota per the hard rule — B4 and B8 takes were generated on
the second key, then both keys returned HTTP 429 before B9. Nothing was
spliced. The resume ran the same day on a third owner-supplied key
(`~/workspace/user/files/API-Gemini-3.txt`, separate project; location
recorded only, never the value): a minimal probe returned valid audio
(2.36 s), and B9 was generated on that key. Identical amended text,
per-section styles, voice Charon, model `gemini-3.8-flash-tts`, same
route and stitch (gap 0).

New accepted takes:

| Section | Take | Seconds | Bytes | SHA-256 |
| --- | --- | ---: | ---: | --- |
| B4 | fix2-1 | 67.36 | 3,240,988 | `89dacc963a085b98044ab256fcfa38460a2f10d3a44edc086323dbcb3e77c4f7` |
| B8 | fix2-1 | 56.92 | 2,739,868 | `d492efdfbe391a8b90e6c24e99dc50cbf743239a3e6e361b0217e1ee0fe14ef6` |
| B9 | fix2-1 | 58.96 | 2,837,788 | `f8cfd571e1038c95b4aa5d92c966676b614d38cb55a462c4cf6762ecf5cda944` |

Two-pass verification (Groq whisper-large-v3, full-section diff +
independent clip passes on each changed sentence):

- B4: strict 98.58%; deviations are initial/homophone orthography only
  (Jay→J, Lode→load — "load" is the homophone spelling). The clip pass
  hears the amended sentence exactly: "Milton Friedman put it plainly
  a century later, the omission was intentional."
- B8: strict 91.89%; deviations are name orthography (Kelley→Kelly,
  Seyd→Sade) and number forms (£100,000 / $550,000). The clip pass
  hears the amended phrase exactly: "the man who had introduced the
  bill in the House".
- B9: strict 96.80%; deviations are name orthography (Seyd→Sade ×2),
  one tokenization split (gold-standard) and one alignment jitter pair
  on the repeated "and"s of the closing passage. Clip passes hear the
  amended sentence exactly — "No evidence of the bribe money has ever
  been produced." — and the closing passage complete.

New master: `narration_master.wav` — 614.40 s (10:14.4), 24 kHz mono
PCM, 29,491,244 bytes, SHA-256
`2d69417d27eb3d1581dcf4a4ad040dbc00ffa2ecda4d46ca62157075488cb410`.
Section durations changed for Stage 3b/4 boundary re-conform: B4 =
67.36 s (was 67.48), B8 = 56.92 s (was 55.32), B9 = 58.96 s (was
59.28); all other sections are byte-identical to the Correction 1
master. Listening MP3 regenerated (96 kbps) and replaced at
`~/workspace/your_files/e5-1873-narration-audio.mp3`.

Full-master ASR re-verification (chunk cache cleared first): strict
1,388/1,448 = 95.86%. Classified (number-form 42, name orthography 7,
tokenization 2, jitter pairs 6) → mechanical adjusted 99.79%. The
classifier's 3 residual entries were each adjudicated with an
independent clip pass on the new master; all are ASR-side artifacts:

- B3 "The dollar coin was **a** definition" — clip hears "was a
  definition" exactly (CLEAN; same locus as Correction 1).
- B8 "Ernest **Seyd**" — clip renders the name "Sade", the same
  orthography the section passes produce for this take (Whisper's
  spelling of the spoken name varies by pass — B9's instances render
  "Saeed" in the master pass); the clip's one-off "people" for
  "pounds" is contradicted by two fuller passes that hear "pounds".
- B9 "**He** objected, in writing" — clip hears "He objected" present;
  the chunk pass dropped the word.

Genuine deviations remaining: ZERO. Adjudicated adjusted coverage:
1,448/1,448 = 100%. The voice stage was re-recorded in
`episode-state.json` against this amended file. Process lesson recorded
as L353: independent-review watch items must be resolved or explicitly
waived before text lock seals, and characterizations riding next to a
sourced claim need their own source check.

## Run-record note

The episode ledger for this packet is the packet itself; this voice
record doubles as the Stage-2 ledger entry (00_PLAN.md is the
hash-bound topic artifact and is not appended to). Working files —
direction spec, per-section WAVs, stitch and ASR reports, clip checks,
and the TTS/ASR journals with every failure post-mortem — are kept at
~/workspace/studio-work/runtime/e5/voice/.
