# E8 cold review triage — scene samples (D13)

## Round 1 — samples file SHA-256 `3db1e1bfcf217a2ffe5acedad3e5b39daf885c29abe44c605788e780b162a95c`

Routes: gemini-web (chat https://gemini.google.com/app/f0b91764f7c91bac) and
chatgpt-web (chat https://chatgpt.com/c/6b05810c-2ae0-83ea-bc1f-ce88fccd4baa),
both on the compressed review encode of the samples file (review-copy rule);
video cold prompt verbatim. Every specific claim was frame-verified by the
coordinator on the delivered stills / shotlist data / locked narration before
any verdict below.

### ACCEPTED

1. **E8_66 EndCard kicker clipped — "NEXT" renders as "NEX".** Seen by both
   reviewers; coordinator-verified on the held-final still (the T is cut to a
   tick). Data is correct (`props.card.kicker = "NEXT"`); the rendering clips
   a letter-spaced fitted string. TEMPLATE defect → library fix L1.
2. **E8_09 NumberCard counts to the wrong displayed value — held frame shows
   "$65M" while the narration and the declared text say "$64.5M".** Seen by
   Gemini web and confirmed in the stills review (Q-E8_09). Data is correct
   (`props.value.text = "$64.5M"`, count with no anchors); the counter's
   display formatting rounds the decimal away. TEMPLATE defect → library
   fix L2.
3. **E8_35 LineChart final-point label "95" collides with the endpoint
   marker at the plot's bottom-right corner and is hard to read.** Gemini
   web; coordinator-verified on the held-final still (110 and 126 are clear;
   95 sits inside the endpoint ring at the edge). TEMPLATE defect → library
   fix L3.

### REJECTED

- "Cell vs sell" in the voice (Gemini web): the TTS input text and the voice
  stage's Whisper ASR transcript both read "William Duer got a cell"
  (spoken-body.txt). The reviewer's hearing is the outlier.
- E8_58 "giant gold O / drop cap" (Gemini web): the element is the digit 0
  of a static NumberCard whose declared text is "0"; frame-verified.
- E8_11 / E8_54 intermediate count values "feel arbitrary" (Gemini web):
  counts roll continuously through the spoken anchors by the owner's settled
  design; intermediate values mid-count are not defects.
- E8_03 route "doesn't sit cleanly along Wall Street" (Gemini web):
  frame-verified — the route follows the lower-Manhattan street grid to the
  East River marker; check_render registration and visibility pass (0.86).
- E8_32 date labels "small and dark" (Gemini web): frame-verified legible
  ivory-on-dark at full size (DEC 29 / MAR 9 under the bars).
- "MANUFACTURES" as a chart label (Gemini web): deliberate short label; the
  narration speaks the body's full name. Not a typo.
- AreaCompare block proportion (ChatGPT web): the template scales by AREA;
  the $75 square's side is √0.75 ≈ 0.87 of the $100 square's side, which is
  the correct geometry for an area comparison. Frame-measured.
- "It runs ever since" grammar (ChatGPT web): the EndCard subline reproduces
  the locked narration verbatim; changing it would break text-lock fidelity.
- E8_01 opening portrait crop (ChatGPT web): deliberate close framing of an
  oval miniature; the face is fully in frame, focal recorded, geometry pass.
- Mid-reveal statement fragments ("Page answered", caption-box pops, quote
  pop-in) (both routes): the word-by-word / staged reveal working as
  designed; held frames show the complete sentences. The owner's ruling on
  word-by-word reveal is closed.
- Static stretches, chart-style sameness, "template-heavy" rhythm (both
  routes): shot durations are bound to their narration; the frozen format
  is the settled channel format. Recorded as the standing format-level
  watch item (repetition), not a sample defect.
- MoneyFlow comprehension effort (both routes): the narration speaks the
  $25-down / installments / three-quarters-in-sixes steps; the chart shows
  the settled result and is verified readable at full size (Q-E8_12).
- Music / sound design (Gemini web): no SFX exist by the owner's standing
  order (narration + music only); the bed is measured on the delivered file
  at REL −13.80 dB against the approved −13.83 ± 1.5 (small_speaker PASS).
  ChatGPT web gave no subjective sound verdict, per its route limits.

## Disposition

Round 1 verdict: **PASS WITH FIXES** — the three ACCEPTED items are all
template-level and go to the library fix round (v2.3) before the
scene_sample seal; two statement-text data errors and two plate-zone data
items were additionally caught by the stills review (see stills-triage.md).
A re-render invalidates this review; round 2 runs on the fixed samples
file and is appended to this file before sealing.
