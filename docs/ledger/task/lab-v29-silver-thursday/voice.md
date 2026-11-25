# LAB v2.9 — Voice record

Route (V3): Gemini TTS, model gemini-3.8-flash-tts, voice Charon,
provider gemini_interactions_tts; alignment ASR: Groq Whisper
(whisper-large-v3). One flat style for the whole episode (V2):
"Investigative, conversational" — identical style string on all four
pieces, no per-section variation.

Plan binding (V4): `build_spec.py` asserts the narration file's
SHA-256 equals the text_lock artifact digest
(5685d1db52db3519f3309f861ebc44e9d47df6bc94c6be9f442727bb824eaf98)
before any synthesis; pieces split only at paragraph boundaries (real
breath points). Spec: runtime/lab-v29/voice/spec.json.

## Takes (V1: 4 synthesis requests, 0 repairs)

| Piece | Paragraphs | Words | Take | Duration | SHA-256 |
|---|---|---|---|---|---|
| 1 | P1–P2 | 56 | P1-main | 22.83 s | b6ca33dcaaa254c116aa8099f69e6988eeff6a553484e4f9e91428bcd8ddc5d9 |
| 2 | P3–P4 | 181 | P2-main | 64.35 s | ad67f289ff59ab950e87c5b4459e423e55ba65db199b80e5574f1b2e22e33393 |
| 3 | P5–P6 | 151 | P3-main | 53.70 s | 75f027350458185a76197a98681aeb9a26b55cd7ce0c631410317696b019534b |
| 4 | P7–P8 | 159 | P4-main | 57.09 s | 3644de6a45e460047d0abae49ebf5cd9948fed52731a33662496f4adc485b944 |

All four synthesized on the first stored Gemini key in one attempt
each (no retry, no rotation needed). TTS journal:
runtime/lab-v29/voice/tts-journal.jsonl.

Master: narration_master.wav, 197.97 s, 24 kHz mono,
sha256 b1da85c37b7131badfa151dfb50afe70dd109b33de4a5df49738c9c6ef06a728
(runtime/lab-v29/voice/).

## Verification (V5, V6)

Per-piece Groq ASR vs the locked text (verify_part.py):
- P1: 98.18% strict; sole deviation "whose"→"whos" (ASR orthography).
- P2: deviations all number-format normalizations (spoken number
  words transcribed as digits: 195, 340, $1, $96.8).
- P3: deviations all ordinal/format normalizations (10th, 26th,
  $10.80, $30).
- P4: two apparent word-order transpositions in the whole-piece ASR
  ("brothers for liable", "backs and a market"). Per V6, ASR
  disagreement alone does not authorize resynthesis: both windows
  were re-transcribed in isolation (clip_asr.py, whisper-large-v3)
  and both read in the locked order — "found the brothers liable for
  conspiring" (36.32 s "liable", 36.74 s "for") and "whose money
  backs a market, and who pays" (53.86 s "a", 54.36 s "and"). The
  transpositions are whole-file ASR artifacts; the main takes stand,
  no repair was made (repair_requests: 0).

Join listen-through (V5): pieces concatenated raw; measured silence
at the three seams = 0.24 s / 0.24 s / 0.23 s (uniform, no clip, no
cavern). Internal paragraph joins ride inside the pieces as
synthesized.

Master ASR (run_asr_master.py; run twice for reporting, same master
file): 511 words timed; strict token match 88.99% — the gap is the
same normalization classes as above plus ASR proper-noun spellings
(Bache→"Bosch", Engelhard→"Englehart", position→"possession" in the
master pass only; the per-piece pass heard all three correctly).
asr-words.json is the alignment input for the scene stage; any
correction the assembly needs will be documented in an
asr-correction record, never edited silently.

V7 scan: 0 words with impossible timestamps in asr-words.json; no
exclusions, no uncovered words on timestamp grounds.
