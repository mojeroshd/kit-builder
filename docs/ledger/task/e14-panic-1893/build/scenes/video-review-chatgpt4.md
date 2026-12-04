# E14 Gate 4 — cold video review, round 4 (ChatGPT) + triage

Date: 2026-12-04. Reviewer: ChatGPT (web, visual-only), given the
verbatim cold-review prompt and the review encode of the round-4
scene samples. Triage: coordinator, against the master file at full
resolution (frames extracted from the master, not the encode).

## Artifact binding

- Review encode reviewed: `e14-samples-review.mp4`, sha256
  `e6b0641359af505bc11d5c619f84f032a17496340c0b9f4038ff5d1d37174f04`.
- Master judged: `e14-samples.mp4`, sha256
  `a760c350bdcb32ad7cb3200d73ae0a05c00bb9f0aa79fe2c626ea6bd2aad50bb`
  (re-verified by sha256 at this triage). All frames cited below are
  master frames.
- Excerpt map as in `factual-pass-record.md` (file 20.033–40.100 =
  ep 315.112–335.178; file 40.100–60.067 = ep 631.545–651.545).

## C4-1 — 00:00: one completely black opening frame, then fade-in

**BY DESIGN.** Frame 0 is the fade head: master frame at t=0 is
black, at t=0.07 the picture is already emerging, at t=0.2 it is
near-full. The samples scan's black detection found no black stretch
of 0.5 s or longer anywhere in the file ("the only black is the fade
head", `scene-sample-record.json`). A short fade-in at the head is
the series' opening convention, not a rendering fault.

## C4-2 — 00:08–00:16: the $62,315,400 graphic obscures the document underneath

**REJECTED / BY DESIGN.** E14_02 is a NumberCard: the card is the
shot's content and the AR 1895 page is its texture backing — the
shotlist records the discipline on the shot itself (`band_none`:
"document shown as texture under the episode's own typography; no
specific printed line of it is spoken"). At full resolution the page
text above and below the plate is legible; the plate covers only the
middle band, and no spoken or claimed content lives under it. The
figure itself was verified against claim C11 by the fresh-eyes
factual pass. Nothing the viewer needs is hidden.

## C4-3 — 00:28–00:30: caption break — isolated em dash + incomplete phrase

**REJECTED — mid-build sampling.** The cited frames (master file
29.0) catch E14_44's statement mid-reveal: the second line has built
as far as "— a number in a Treasury statement." with the last word
still at partial opacity. The em dash is the locked sentence's own
punctuation ("…had been Washington's problem — a number in a
Treasury statement."). The settled frame (file 35.5) shows the
complete statement wrapped in three full lines with no orphan and no
isolated dash. Judged on the settled state, there is no break.

## C4-4 — 00:32–00:35: "every" briefly alone on a third line during the reveal

**REJECTED — mid-build sampling.** Same mechanism as C4-3: during
the word-by-word build, line 3 transiently holds its first word
alone. The settled frame (file 35.5) shows line 3 complete: "every
bank counter in the country: is my money still there?" A transient
state of a timed reveal is not a layout defect.

## C4-5 — 00:41–00:43: text over the banknote faint / low-contrast during appearance

**REJECTED — mid-reveal sampling.** Master frame at file 41.0
catches E14_74's second sentence group ("A reserve is a promise with
a number on it.") mid-fade — the word-reveal's incoming group at
partial opacity. One second later (file 42.0) the same text is fully
opaque, white on its dark band, high-contrast over the greenback.
The settled state is clean; the faintness is the reveal animation
itself, sampled mid-flight.

## Summary

Accepted Gate 4 defects from this review: **NONE.** One finding is
the designed fade head; one is the NumberCard-over-texture design
(recorded on the shot); three are mid-animation states of the
word-by-word reveal, each clean in its settled frame.
