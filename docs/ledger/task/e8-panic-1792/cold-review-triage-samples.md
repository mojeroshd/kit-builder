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
## Round 2 — samples file SHA-256 `e4ad8d2bca8370484d012d285874011fd196a64791ce25be135a37bfc725aa2b`

Routes: gemini-web (chat https://gemini.google.com/app/b516d62c4db4d6c9)
and chatgpt-web (chat
https://chatgpt.com/c/6b058f17-338c-83ea-b497-c68d67ad6cc4), both on the
compressed review encode of the samples file (review-copy rule); video
cold prompt verbatim. This round reviewed the file rebuilt after library
v2.3 and scene fix round 1; all three round-1 ACCEPTED template defects
read as fixed (the reviewer read $64.5M and NEXT correctly). Every
specific claim was frame-verified by the coordinator before any verdict
below.

### ACCEPTED

None on the video routes. The round's single ACCEPTED finding —
**E8_11, the NumberCard panel covering George Washington's eyes/nose on
the held frame** — arrived through the stills route and is recorded with
its fix in stills-triage.md (round 2).

### REJECTED

- Mid-count values read as errors (both routes): counts roll
  continuously through the spoken anchors by the owner's settled
  design; every held value was verified correct.
- Word-by-word fragments read as broken sentences (both routes): the
  locked reveal design; held frames show the complete sentences.
- "Cell/sell" and "Ticks" mishearings (gemini-web): the ASR-verified
  voice master governs — the spoken words are "cell" and "Sixes".
- "~2 s black opening" (chatgpt-web): refuted — the portrait is fully
  present at 0.3 s.
- "Col." in the E8_01 credit (gemini-web): the credit reproduces the
  Library of Congress's own printed title for the asset.
- E8_09 "no citation on screen" (gemini-web): the credit is present
  bottom-left and reads in full at full size.
- MoneyFlow arithmetic shortcut (gemini-web): the chart is correct —
  the $25 down payment is cash; three quarters of the remaining $375 in
  installments = $281.25 paid in sixes; cash = $25 + $93.75 = $118.75
  ≈ $119; $281 + $119 = $400.
- Bar-proportion claims (gemini-web): the bars are data-linear,
  verified against the shotlist data.

### Disposition

Round 2 verdict: **PASS WITH ONE FIX** — no video-route finding
accepted; the single accepted finding (E8_11) is recorded in
stills-triage.md and was fixed at data level in scene fix round 2 (no
library change). The re-render invalidates this review; round 3 runs on
the new samples file and is appended below.

## Round 3 — samples file SHA-256 `703d7e4a0095b09e46c14953c04b82ef6b68427597ad2523605e6aa949f5873a`

Routes: gemini-web (chat https://gemini.google.com/app/f297aaa2bd9a3ea0)
and chatgpt-web (chat
https://chatgpt.com/c/6b059649-9244-83e9-a5fe-f5baa363a843), both on a
fresh compressed review encode of the samples file; video cold prompt
verbatim. This round confirms scene fix round 2 (E8_11) on the final
samples file. Every specific claim was frame-verified by the
coordinator before any verdict below.

### ACCEPTED

None. The E8_11 fix is confirmed by this route as well: no face finding
anywhere in either review, and the Washington card's held value reads
$10,000,000.

### REJECTED

- E8_36 bar-encoding claim (chatgpt-web): the values the reviewer
  quoted (−80% and +5%) do not exist in the chart; the designed data is
  magnitude bars — BANK OF U.S. −30%, MANUFACTURES −45%, BANK OF N.Y.
  −20% — with signed labels under the title "WHAT FELL HARDEST",
  tallest = hardest fall; coordinator frame-verified on
  stills/E8_36__final.png.
- E8_48 plate claim (chatgpt-web): Jefferson's eyes are fully clear on
  the full-size still; the plate crosses the nose/mouth line — the
  accepted disposition, same as E8_24.
- Seton sentence-fragment note (chatgpt-web): the locked narration text
  governs — a deliberate rhetorical fragment in the sealed text.
- 540p note (chatgpt-web): the review encode is a proxy by design; the
  master is 1080p.
- "Starts on black" (chatgpt-web): refuted — the portrait is present
  at 0.3 s.
- "Ticks" mishearing (gemini-web, repeated from round 2): the
  ASR-verified voice master governs — the spoken word is "Sixes".
- MoneyFlow arithmetic shortcut (gemini-web, repeated from round 2):
  the chart is correct — see the round-2 arithmetic above.
- Standing taste classes (both routes): template repetition,
  quote-card type size, map stop labels, static holds — recorded; no
  action at this stage.

### Disposition

Round 3 verdict: **PASS** — zero accepted defects on the final samples
file. The scene_sample stage is sealed on this file with this triage as
its D13 record.
