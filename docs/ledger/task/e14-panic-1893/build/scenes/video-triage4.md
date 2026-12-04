# E14 — video cold review, ROUND 4 (the natural-framing-round file): structured triage (D14/F8)

File under review: `e14-samples.mp4`, sha256
`a760c350bdcb32ad7cb3200d73ae0a05c00bb9f0aa79fe2c626ea6bd2aad50bb`,
14,278,222 bytes, 1802 frames, 60.067 s, 960x540, 30 fps — the D12
windows (beginning 0–20 / middle 315.112–335.178 / end
631.545–651.545) carrying the FULL MIX (sealed narration master +
the episode's music bed) and the natural-framing round's re-aimed
face framings. Excerpt map: build/scenes/factual-pass-record.md
(built from the sealed shotlist before the review ran; a timed
finding naming content absent from the map is rejected outright).
Routes: Gemini web (sound+vision, standard mode) and ChatGPT web
(visual only), both on the CRF-28 review encode of this exact file
(sha256 `e6b0641359af505bc11d5c619f84f032a17496340c0b9f4038ff5d1d37174f04`,
release `e14-samples-20261204`); every finding below was triaged
against the master at full resolution, audio claims by ASR on the
exact span. Detailed per-route records: build/scenes/video-review-gemini4.md
(sha256 `fe3a9a0303303e969ed31bfff6ab691543273cbbb3ed9b1bd6a505f53153e13c`)
and build/scenes/video-review-chatgpt4.md (sha256
`3593386a57b24aea808dfe626a6dd7a35303c8fa87962c126fd3504330e2ac60`).
Rounds 1–3 triages (video-triage.md, video-triage2.md,
video-triage3.md) bind the earlier cuts and are cited, not repeated.

**Accepted Gate 4 defects on this file: NONE.** Every finding on
both routes is REJECTED or BY DESIGN below, each on frames,
timings, the sealed records, or measurement. The fresh-eyes factual
viewer pass on the same file (build/scenes/factual-pass-record.md)
found zero factual mismatches inside the three windows; its scope
is the windows only — see the seal amendment's caveat in
build/scene-sample-record.json (the packet-wide factual position is
the external sweep's, and a verification-and-fix round on the
packet follows before Gate 5).

## Gemini route (sound+vision) — detail: video-review-gemini4.md

- G4-1. W1 (00:18–00:20): narration cut mid-sentence at the window
  join — REJECTED (sample-window edge, D12: window A ends at ep
  20.000 inside cue E14_003; the narration master is one sealed
  continuous take).
- G4-2. W2: clean — no finding.
- G4-3. W3 (00:40): stray final syllable "-s" at the cut start —
  REJECTED (sample-window edge: window C opens inside the spoken
  word "begins."; the fragment measures ~18 dB below the speech
  that follows; ASR of the span recovers clean speech).
- G4-4. W3 (00:40–00:42): screen shows both sentences, window
  narration speaks only the second — REJECTED (sample-window
  construction: window C opens 1.444 s into E14_74; text and
  narration are one unit in the episode).
- G4-5. W3 (00:59–01:00): a voice asks "Is there any news?" over
  the EndCard — REJECTED (ASR confabulation over the music bed:
  ASR of the exact span returns no such words; two bed-only
  controls confabulate two different sentences — the hallucination
  signature, same class as rounds 1–3).

## ChatGPT route (visual only) — detail: video-review-chatgpt4.md

- C4-1. 00:00: one completely black opening frame, then fade-in —
  BY DESIGN (the fade head; the samples scan found no black stretch
  >= 0.5 s anywhere in the file).
- C4-2. 00:08–00:16: the $62,315,400 graphic obscures the document
  underneath — REJECTED / BY DESIGN (E14_02 is a NumberCard over a
  texture backing under the shot's recorded `band_none` discipline;
  no spoken or claimed content lives under the plate; the figure
  itself was verified against claim C11 by the factual pass).
- C4-3. 00:28–00:30: caption break — isolated em dash + incomplete
  phrase — REJECTED (mid-build sampling: the settled frame shows
  the complete statement in three full lines; the dash is the
  locked sentence's own punctuation).
- C4-4. 00:32–00:35: "every" briefly alone on a third line during
  the reveal — REJECTED (mid-build sampling; the settled frame
  shows line 3 complete).
- C4-5. 00:41–00:43: text over the banknote faint / low-contrast
  during appearance — REJECTED (mid-reveal sampling: the incoming
  group at partial opacity; one second later the same text is fully
  opaque, white on its dark band).

## Round outcome

No Gate-4-blocking defect on either video route. The round's two
proven defects are stills-route findings, triaged in
build/scenes/stills-review4.md and accepted for E14 as MINOR in
the seal amendment (build/scene-sample-record.json,
attestation_notes.round4_triage): S4-h (E14_27's coin legibly
dated 1900) and the referred kicker observation (NumberCard
kickers authored but never emitted by the layout manifest).
