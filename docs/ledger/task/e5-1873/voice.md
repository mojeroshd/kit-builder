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

## Run-record note

The episode ledger for this packet is the packet itself; this voice
record doubles as the Stage-2 ledger entry (00_PLAN.md is the
hash-bound topic artifact and is not appended to). Working files —
direction spec, per-section WAVs, stitch and ASR reports, clip checks,
and the TTS/ASR journals with every failure post-mortem — are kept at
~/workspace/studio-work/runtime/e5/voice/.
