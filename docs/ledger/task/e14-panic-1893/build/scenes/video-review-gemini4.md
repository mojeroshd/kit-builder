# E14 Gate 4 — cold video review, round 4 (Gemini) + triage

Date: 2026-12-04. Reviewer: Gemini (web, standard mode), given the
verbatim cold-review prompt and the review encode of the round-4
scene samples. Triage: coordinator, against the master file and the
production records, per the cold-review method (every claim judged
from full-resolution frames; audio claims by ASR on the exact span;
a finding naming content absent from the excerpt map is rejected
outright).

## Artifact binding

- Review encode reviewed: `e14-samples-review.mp4`, sha256
  `e6b0641359af505bc11d5c619f84f032a17496340c0b9f4038ff5d1d37174f04`
  (CRF-28 encode of the master below; asset of release tag
  `e14-samples-20261204`).
- Master judged: `e14-samples.mp4`, sha256
  `a760c350bdcb32ad7cb3200d73ae0a05c00bb9f0aa79fe2c626ea6bd2aad50bb`
  (14,278,222 bytes; re-verified by sha256 at this triage).
- Excerpt map (from `factual-pass-record.md`, binding): file
  0–20.000 = ep 0–20.000 (E14_01/02/03); file 20.033–40.100 =
  ep 315.112–335.178 (E14_43/44/45); file 40.100–60.067 =
  ep 631.545–651.545 (E14_74 from 1.444 s in / E14_75 / E14_76).

## G4-1 — W1 (00:18–00:20): narration cut mid-sentence at the join

**REJECTED — sample-window edge (D12), not an episode defect.** The
cut is the sampler's, exactly where the excerpt map puts it: window A
ends at ep 20.000 while cue E14_003 ("…three and a half million
ounces of gold coin, at least half of it to be procured in Europe…")
runs ep 16.480–23.440. The narration master is one sealed continuous
take; nothing is cut in the episode. Same construction, same
adjudication as rounds 1–3 (G3-1 and its predecessors).

## G4-2 — W2: clean

No finding. Recorded.

## G4-3 — W3 (00:40): stray final syllable "-s" at the cut start

**REJECTED — sample-window edge.** Window C opens at ep 631.545,
which lands inside the spoken word "begins." (corrected-ASR atom
ep 631.201–632.421, cue E14_091 "But begin where the paper begins.").
What reaches the file is that word's tail: on the narration stem the
window head (ep 631.545–631.70) measures mean −35.2 dB against
−16.8 dB for the speech that follows — a word fragment ~18 dB down,
not a separate syllable or an audio defect. ASR (Groq
whisper-large-v3) of file 39.7–42.7 recovers clean speech from "A
reserve is a promise with a number." (no_speech_prob 0.005), with no
stray segment before it. In the episode the word is whole; only the
sample window slices it. Same class as round 3's G3-3.

## G4-4 — W3 (00:40–00:42): screen shows both sentences, window narration speaks only the second

**REJECTED — sample-window construction.** Window C opens 1.444 s
into E14_74. The first sentence's speech (ep 630.101–632.421)
precedes and straddles the window head; the window's audio therefore
begins at "A reserve is a promise…" while the shot's on-screen
statement — one statement over one shot — already shows its first
sentence. In the episode, text and narration are the same unit over
the same shot; the mismatch exists only inside the sample's audio
window. Documented in advance by the factual-pass record's excerpt
map (window C geometry).

## G4-5 — W3 (00:59–01:00): a voice asks "Is there any news?" over the EndCard

**REJECTED — ASR confabulation over the music bed; no such words
exist in the mix.** This is the recurring music-tail claim (round 3
heard "the redwoods" at the same place; each round's pass invents a
different sentence). This triage ran whisper-large-v3 on the exact
spans:

- Delivered mix, file 53.0–60.067 (the EndCard span): the only
  segment returned is " once." at 0.00–0.40 s — the tail of E14_75's
  narration ("…everyone asks for it at once." ends ep 645.05, inside
  the span head). The remaining ~6.6 s return NO segments at all.
  There is no "Is there any news?" anywhere in the span.
- Control 1 — the identical music bed alone (`mix-bed-full.wav`,
  ep 645.0–651.55, the same material that plays under the card):
  Whisper confabulates " Thank you." (no_speech_prob 0.722).
- Control 2 — a different bed-only span (ep 200–207): Whisper
  confabulates " the".

Pure music makes the recogniser invent a different sentence every
time; that is the signature of the claim. The EndCard span of the
delivered mix carries music only.

## Summary

Accepted Gate 4 defects from this review: **NONE.** Four findings
are the D12 sample-window geometry (documented in the excerpt map
before the review ran); one is the recurring ASR-over-music
confabulation, disproven on the exact span with two bed-only
controls.
