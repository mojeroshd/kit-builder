# E10 — stills cold review triage (coordinator)

Stage: scene_sample. Route: Gemini web (mandatory), three passes —
the full pack review on the original build, then one focused
re-review per fix round on the rebuilt pack's affected sheets.
Reviewer verbatim replies: pass 1 in the coordinator's session
record of 2026-11-25 (chat c6f9bbe4c1a3c5a3); pass 2 chat
68b3127e82a69e81; pass 3 saved at
`runtime/e10/scenes/cold-review-stills-fix2-gemini-web.md`
(chat 509094b6101e16da).

Final pack (after fix round 2): pack_sha256
88f05d5de81273653d9abb114c2a59f103ee62440419e2a65fdf50a74e4a7571,
bound by preflight record da696928be2a… (its internal pack build
21c031a8… is byte-identical; the standalone hash differs only by
the disclosed chart-values fill in questions, identical to round
1's filled questions, 68ff330f…).

## Muted-viewer probe (pass 1, 11 questions)

- Q-E10_07 (map route) — match.
- Q-E10_10 (5,000 OZ) — match.
- Q-E10_16 (AreaCompare) — mismatch, reviewer misread: it read
  the second area as 145.0M; the card shows 195M OZ / 144.6M OZ
  (shotlist props; full-res frame verified by the coordinator).
  No defect.
- Q-E10_18 (climb chart) — mismatch, legibility non-answer:
  values "not clear enough" at sheet scale. At full resolution
  the chart is legible and was verified on the shipped file.
  This pass also exposed the real defect fixed in round 1: the
  chart then carried a third point (JAN 17 $50) beyond its
  spoken line; after the fix it carries exactly JUL 1979 $9.00
  and JAN 1980 $35.00.
- Q-E10_19 ($6.6B) — match. Q-E10_21 (19,350) — match.
- Q-E10_35 ($44M) — match.
- Q-E10_40 (fall chart) — mismatch, legibility non-answer (same
  sheet-scale cause); all four values (JAN 17 $50.00, JAN 22
  $34.00, MAR 10 $40.55, MAR 27 $10.80) verified at full
  resolution on the shipped file.
- Q-E10_43 ($1,750M) — match. Q-E10_44 ($1,100M) — match.
- Q-E10_45 ($702M) — match.

## Pass 1 — full pack (original build), dispositions

ACCEPTED (real defects, fixed in round 1):
- E10_18 chart's third point ($50) one beat early — removed.
- E10_33 backing (Beaufort satellite view) unrelated to its
  line — replaced with the NYSE facade (CC0).

REFUTED by full-resolution evidence:
- "Period instead of comma" on E10_10 and E10_21 — both cards
  use commas; full-res crops read by the coordinator.
- E10_16 second figure (see probe above).

REJECTED — settled format / design, per the triage rules:
duplicate-line readings on E10_36/37 and E10_46/47 (single cues
spanning two shots by design); E10_39 backing misidentified by
the reviewer (it is a document page); E10_58 report-cover reuse
(deliberate bookend); DocPage and quote-design complaints
(settled format); era motif backings E10_13 / E10_20 / E10_24
(identity-consistent, accepted at this pass; E10_24 was later
questioned by the owner himself — see the fix-round-2 scope
note in scene-sample-fix-round-2.md: the swap was proposed to
the owner and is NOT in the fix scope without his word).

## Pass 2 — focused re-review after fix round 1 (sheets 05 + 10)

- Q-E10_18: the reviewer reads the title and a single climb and
  reports NO $50 point and no third point — fix 1 confirmed
  cold. Values again "not clear enough" at sheet scale (known
  limitation; verified at full res).
- E10_33: the reviewer notes the NYSE imagery "actually
  connects to finance and lending" — fix 2 confirmed cold.
- Remaining critique (E10_16 green blocks, E10_17 document wall,
  E10_31 gavel "generic/cliché", E10_32 generic building) —
  settled design/motif class, rejected; EXCEPT the gavel, which
  the video cold review then flagged independently on meaning
  grounds and which became fix round 2's Fix 1.

## Pass 3 — focused re-review after fix round 2
## (sheets 02, 03, 04, 09, 10, 12; verbatim reply saved above)

CONFIRMED COLD:
- E10_31: "The archival trading-floor photo has great energy
  and fits the subject." — the gavel swap is confirmed. Its
  only reservation (the amount spelled as words) is the settled
  statement format; rejected.
- E10_37: "Finally, a DocPage that works… the viewer can
  actually read the highlighted quote as it's spoken." — the
  band relocation + containment fix is confirmed; no clipping
  of the banded text is reported on any of the five reworked
  shots (E10_08 / 12 / 15 / 29 / 37).

REJECTED, with grounds:
- E10_37 "left margin cut off in frames 2–3": the crop is the
  document camera's frame edge during its move, not the band;
  the coordinator verified on the shipped file (t=365 s) that
  every banded line's ink sits inside the band with margin.
  Settled camera design.
- "Unreadable wall of text" on E10_08 / 12 / 15 / 29 and the
  "static page" reading of E10_29: sheet-scale judgement. At
  delivery resolution the banded passages are legible (the
  coordinator read all five band frames at 1080p on the shipped
  file); the shots carry camera moves the stills cannot show.
  Settled DocPage design, triaged identically in earlier
  episodes.
- E10_33 "labeled NEW YORK STOCK EXCHANGE while the line names
  E.F. Hutton": no contradiction — Hutton was an NYSE member
  firm and the facade illustrates the market's institutions in
  the rescue week; the building's own name is true text, not a
  false claim. Adjudicated at the round-1 fix and confirmed
  again here.
- E10_10 separator "reads like a decimal point": refuted at
  full resolution in pass 1 (comma verified).
- E10_38 (show the Tiffany ad itself), statement bars over
  documents (E10_11 / 28 / 39), spelled-out numbers (E10_13 /
  30 / 31), E10_07 route-line weight: suggestions against
  settled format or unchanged shots already triaged in the
  full reviews; no defect.

## Outcome

Both fix rounds are confirmed cold. No accepted finding remains
open. The stills review covers the final pack (88f05d5d…).

## Fix round 3 addendum (2026-11-26)

Round 3 changed only E10_37's camera move (pan-h → pan-zoom; see
scene-sample-fix-round-3.md). Focused stills re-review of the rebuilt
pack (final pack_sha256 fe6a33c5…): sheet 12 (E10_37, E10_38, E10_39),
Gemini web, verbatim stills prompt; verbatim reply at
runtime/e10/scenes/cold-review-stills-fix3-gemini-web.md.

- E10_37 "frame 1 badly cropped" — REJECTED: the first probe frame is
  the camera move's start state (z 2.0, right-hand excerpt); the move
  lands at 2.5 s on the quote's passage. Same camera-frame-edge class
  as the round-2 "left margin cut off" item, verified on the shipped
  file (coordinator frames at t=362 s draw-on mid-state and t=365 s
  hold state: band on the quote's own four lines, all ink inside).
- E10_37 "highlight way too weak" — REJECTED with measurement: on the
  true band rect the warmth delta measures 13.7 at the probe moment
  and 22.8–23.4 in the hold state against the gate threshold of 6.0
  (diagnosis file: e37-highlight-proof-diagnosis.md). The pale beige
  wash is the fixed template style, identical on the shots whose
  deltas measure 15.9–24.6; the weakness is a sheet-scale judgement.
  The reviewer does see the highlight over the spoken quote in
  frames 2–3.
- E10_37 "sloppy bottom vignette" — REJECTED: the dark bar at the
  bottom left is the credit plate (settled credit design, deliberately
  unfrosted, permitted over the page; its legibility is proven by
  check_render section F).
- E10_38 (Tiffany-ad suggestion, statement bars over a document page)
  and E10_39 (same-backing fatigue, statement layout) — REJECTED:
  unchanged shots; every item is a class already adjudicated in the
  round-2 pass of this triage (settled format; statement backings are
  the story's own report pages; no printed text contradicts the
  spoken line).

Outcome: no accepted finding. The fix-3 change is confirmed cold; the
stills review covers the final pack (fe6a33c5…), superseding the
round-2 pack hash named above.
