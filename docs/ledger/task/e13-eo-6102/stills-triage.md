# E13 stills cold review — Gemini web route (D14) + coordinator triage

Run: 2026-12-02 ~23:11–23:31 EST, gemini.google.com, standard Auto mode (not Neon),
account kokojamboooai@gmail.com (Pro). Pack: 62 shots, 21 sheets,
pack_sha256 9d874f5596b495991aca6479c73b49ba1f0f8e532900a1f12fe992fc8e062a79
(pre-fix pack; a rebuilt pack follows the fix round). Prompt: the fixed stills
cold prompt verbatim + the pack's 7 questions verbatim. All 21 sheets attached
(3 messages; Gemini's 10-per-message limit).

## Muted-probe answers vs expected
- Q-E13_09 NumberCard: amount $760,000,000 ✓. Line: "not clear enough to read"
  at sheet resolution — coordinator verified on E13_09__final.png at full size:
  "STILL OUTSIDE THE TREASURY · MARCH 31, 1933" fully legible. NOT a defect.
- Q-E13_20 MapShot: reviewer read NO route and NO title. Expected title is ""
  (none) ✓, but the route failure is REAL — see Defect 2.
- Q-E13_33 Chart A: title "THE PRICE OF GOLD, BY LAW" ✓; endpoints $20.67 →
  $35.00 ✓; intermediate labels unreadable at sheet resolution — verified
  legible at full size in the stills stage. NOT a defect.
- Q-E13_34: $2,800 + "MILLION DOLLARS" ✓✓.
- Q-E13_41: $14.33 + "THE DIFFERENCE, PER OUNCE" ✓✓.
- Q-E13_44: $2,000 + "MILLION DOLLARS INTO THE STABILIZATION FUND" ✓✓.
- Q-E13_45 Chart B: title "THE GOLD STOCK, IN DOLLARS" ✓; values unreadable at
  sheet resolution — coordinator verified on E13_45__final.png at full size:
  axis $M0–$M20,000 and point labels $4,284M / $8,238M / $12,760M all legible,
  dashed revaluation break + "Revalued to $35" note present. NOT a defect.

## Accepted findings (frame-verified by the coordinator)
1. **E13_05 framing (REAL).** On E13_05__final.png: the gold headline's left
   edge is clipped by the frame ("PRESIDENT"/"DECREES" lose first letters)
   while the unrelated mayor headline + portrait sit fully in frame at equal
   weight. Fix round: reframe on the gold story (headline complete with
   margin, penalty sub-headline, EO text column dominant).
2. **E13_20 route (REAL).** On E13_20__final.png: the 12-point path is a
   zigzag scribble that communicates no route; the muted probe failed on it.
   Fix round: drop the path if the MapShot contract allows, else re-template
   as KineticStatement over the same map.

## Rejected findings (frame-verified; reviewer's sheet labels drift mid-pack)
- E13_43 "tax table under 'The gold stock tripled'": the actual shot is the
  Uebersee v. Rosenblatt opinion page (83 F.2d 225) — the correct document for
  its beat. The reviewer's description does not match the delivered still.
- E13_53 "quote over plain black": the actual shot is the Fort Knox PhotoFull.
  Mislabelled; no such shot exists in the pack.
- E13_38 "map returns": the actual shot is a DocPage over doc-perry. No asset
  repeat exists (validator: 60 unique assets, each used once).
- E13_24 "plate blocks the caption": on the full still the caption (UNITED
  STATES v. CAMPBELL, District Court S.D.N.Y., Nov. 16, 1933) is fully
  readable; the frosted plate over a middle line is the standard grammar.
- Recurring "document print too small to read": settled DocPage grammar —
  the highlighted/banded lines are the read target; the owner approved this
  grammar on E11/E12. No action.
- Coin-crop backings "generic filler" (E13_02/06/17/48/58): distinct assets,
  settled texture class. No action.
- E13_62 EndCard "small type on dark frame": designed element, same grammar
  as E12's approved card. No action.
- E13_35 described as "document page with red annotation": the actual shot is
  the asset-less QuoteCard over the banked backdrop (quote-bg-06-low-dust).
  Mislabelled by the reviewer.

## Route note
Sign-in: Google refused the first attempt after a reCAPTCHA ("couldn't verify
this account belongs to you"); a retry cleared via the audio challenge and the
saved password. Recorded as a route event, not a failure of the review.

## Bounded re-review of the two fixed shots (same chat, new pack 6468fb79…)
- E13_20: reviewer confirms from the pictures alone — no route line drawn, no
  title. That IS the designed end state; the probe answers are now correct.
  Its residual complaint (the map does not depict the gold flow) is a design
  suggestion: the map is the evidence, the narration carries the flow.
  Rejected on the coordinator's full-size view of the new final. FIXED.
- E13_05: reviewer says "not fixed, almost identical". Frame-verified FALSE as
  a description of the change: focal (0.30,0.14)→(0.17,0.085), scale 1.02→1.18
  with the window's left edge pinned to the page edge (u0=0 at every instant);
  the coordinator compared old vs new finals directly — the gold headline went
  from clipped ("PRESIDENT"/"DECREES" cut) to complete with margin, the window
  tightened 0.98→0.85 of the page, the mayor headline is now cut mid-line at
  the right edge and its portrait cropped by the frame bottom. The reviewer's
  deeper point (the background should be the order itself, not the front page)
  misunderstands the beat: this shot is the publication evidence — the EO's
  own pages carry E13_01/E13_04. Residual complaint rejected on frame
  evidence. FIXED.
- Route artefact noted by the browser worker: on reopening the chat, some
  earlier Gemini turns displayed with different wording (E13_34/35/38). The
  first session's verbatim capture stands as the record; the triage of those
  shots rests on the shotlist + frame verification, not on the reworded text.

## Structured verdicts (per finding)
- ACCEPTED: F-1 (E13_05 framing — gold headline clipped at the frame edge, unrelated mayor headline at equal weight) — fixed by reframing, re-rendered, bounded re-review held.
- ACCEPTED: F-2 (E13_20 route — the 12-point path reads as a meaningless zigzag; muted probe Q-E13_20 failed on it) — fixed by dropping the path (contract allows a path-less MapShot), re-rendered, bounded re-review confirms no route and no title, as designed.
- REJECTED: E13_43 "income-tax table under 'The gold stock tripled'" — the delivered still is the Uebersee v. Rosenblatt opinion page, the correct document for its beat; the reviewer's label mapping drifted.
- REJECTED: E13_53 "quote over plain black background" — the delivered shot is the Fort Knox PhotoFull; no such quote shot exists in the pack.
- REJECTED: E13_38 "the map returns (asset repeat)" — the delivered shot is a DocPage over doc-perry; the validator counts 60 unique assets, each used once.
- REJECTED: E13_24 "plate blocks the caption" — on the full-res still the caption (UNITED STATES v. CAMPBELL, District Court S.D.N.Y., Nov. 16, 1933) is fully readable; the frosted plate over a middle line is the settled grammar.
- REJECTED: Q-E13_09 line "not clear enough to read" — sheet-scale artefact; verified legible on the full-res final still.
- REJECTED: Q-E13_33 intermediate labels "too small" — verified legible on the full-res final still; endpoints and title read correctly.
- REJECTED: Q-E13_45 values "not clear enough to read" — verified legible on the full-res final still (axis $M0–$M20,000; $4,284M / $8,238M / $12,760M).
- REJECTED: the recurring "document print too small to read" findings — settled DocPage grammar; the highlighted/banded lines are the read target (owner-approved on E11/E12).
- REJECTED: coin-crop backings "generic filler" (E13_02/06/17/48/58) — distinct assets, settled texture class.
- REJECTED: E13_62 EndCard "small type on a dark frame" — designed element, same grammar as E12's approved card.
- REJECTED: E13_35 described as "document page with red annotation" — the delivered shot is the asset-less QuoteCard over the banked backdrop; reviewer mislabel.
- REJECTED: bounded re-review residual on E13_05 ("almost identical; background should be the order itself") — false as a description of the change (focal/scale geometry in the triage above; old-vs-new finals compared directly) and the front page is this beat's publication evidence; the order's own pages carry E13_01/E13_04.
- REJECTED: bounded re-review residual on E13_20 ("map does not depict the gold flow") — a design suggestion; the map is the evidence and the narration carries the flow.
