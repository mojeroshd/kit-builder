# E7 scene samples — cold-review triage (scene_sample stage)

Sample file under review: `e7-samples.mp4` (960×540, 3,743 frames,
124.77 s — six representative windows of the locked episode: Exhibit
PhotoCard + NumberCard, KineticStatement + MapShot, banded DocPage +
NumberCard, the Ledger card family, court DocPage + ShareDonut,
Buchanan groups + the asset-less QuoteCard on the banked lower-ray
backdrop). SHA-256 recorded in scene-sample-record.json; Studio
prerelease `test-e7-samples-20261123-01`.

## Route status

- **Gemini API defect pass (scripts/gemini_qc.py, video pass):**
  attempted 2026-11-23 — HTTP 503 "This model is currently
  experiencing high demand" (provider-side), verdict INCOMPLETE,
  0 generate requests consumed. Same standing provider pattern as
  E1/E5/E6. Report: runtime gemini-qc-samples.json.
- **Gemini web (MANDATORY, D13):** PENDING — runs by the coordinator
  (browser route) on this exact file with the verbatim cold prompt
  from the cold-review skill. Findings, when returned, are triaged
  below with frame evidence; any genuine defect fixed and the file
  re-rendered + re-reviewed before the stage seals.
- **ChatGPT web (visual only):** PENDING — coordinator, when available.

## Producer-side funnel findings (Stage A–C, all frame-verified)

ACCEPTED and FIXED before review:

1. **Decimal counters rendered the wrong figure.** The library's
   counters are integer-only in both count paths (anchored counts
   format with Math.round; formatCount rounds too): the $1.2M card
   finished on "$1 MILLION" and $12.5M could not render at all.
   Fixed at the design level: decimal millions are counted as
   integer thousands with anchored sync — "$1,200 / THOUSAND
   DOLLARS — REGISTERED TREASURE, SHIPPER BY SHIPPER" and "$12,500 /
   THOUSAND DOLLARS, PUT UP BY HIS INVESTORS". Verified on the
   rendered final frame of SampleA.
2. **A Delhi procession engraving behind the Buchanan quote.**
   tex-1121-p697 (Harper's Weekly, Nov. 21, 1857) was identity-read
   at full size during Stage C: its printed caption reads "…WITH
   RAJAH, ELEPHANTS, AND ARMED FOLLOWERS" — a Delhi procession,
   unrelated to any E7 line. Removed from the pool; the Buchanan
   shot now sits on a wreck-issue text page (wreck19-p608) and the
   Echo opener on another (wreck19-p604).
3. **Cue-boundary drift on number sentences (captions + windows).**
   The ASR renders spoken number phrases as single figure tokens
   ("425", "153"), which matched no locked token, so three cue
   spans started at the figure token's end — up to ~2 s late.
   Repaired by the recorded rule in build/fix_cues.py (boundary
   pulled back to the straddling figure token's onset, guarded
   against the previous cue's own last word); captions.srt
   regenerated from the fixed spans. 3 boundaries moved.
4. **QuoteCard rule collisions, resolved inside the format.** The
   Herald quote became a KineticStatement group card; the cannon-shot
   and Childs QuoteCards took real printed backings (the matte
   first-reveal rule) and wider windows (the D6 quote hold);
   Buchanan's two fragments became a group card plus the asset-less
   QuoteCard on the lower-ray backdrop, its reveal completing
   exactly at the spoken onset.

## Machine gate results on the delivered sample file

- validate_shotlist.py (Stage A): PASS — 55 shots, 110 cues covered
  exactly once, 53 unique assets, D6 holds satisfied.
- build_manifest + check_render (Stage B probes at element start):
  CHECK PASS — appearance audit clean; map path on-line fraction
  0.86 (≥ 0.75).
- Contact sheets (Stage C): reviewed by the producer; narration line
  printed under every shot; findings 1–2 above came from this pass.
- final_gates.py on e7-samples.mp4: PASS — 3,743/3,743 frames,
  0 silence events, 0 black events, −14.66 LUFS, TP −1.36 dBTP.
- Audio: REL −13.77 dB on the shipped file (approved −13.83,
  Δ 0.06); small_speaker_check PASS. Music = the real EBB track,
  bed self-leveled, constant gain, one loudnorm bus; no SFX.

## Awaiting the web routes

_(Coordinator: append the Gemini-web (and ChatGPT-web) findings here
with ACCEPTED / REJECTED verdicts and frame evidence, per the
cold-review skill. A re-render invalidates the review — re-review
the new file and update the SHA above and in the record.)_

## Gemini web cold review — 2026-11-23 (coordinator-run, chat "SS Central America Documentary Critique")

Reviewed file: `e7-samples.mp4` SHA-256 `d95c5e9e94806645ccf03540ed3e4d4231f3806bec070897bd230f5158b37dd4`
(124.77 s) via its 540p review encode (review-copy rule). Verbatim cold
prompt from the cold-review skill. Every finding frame-verified by the
coordinator on the delivered file (frames in runtime `triage-frames/`).

### ACCEPTED — fixed before the stage seals

1. **MapShot route is geographically wrong (E7_13).** Frames at sample
   36 s / 41 s: the drawn route runs down the California coast, then
   cuts overland across Mexico, touches the map's bottom edge below
   Texas, and runs diagonally through the US interior to an endpoint
   ring over Virginia — while the narration says "Down the Pacific,
   across Panama, up the Atlantic" and the label reads "THE NEW GOLD
   CAME BY SEA". Fix: redraw the path as the sea route — offshore down
   the Pacific, Panama at its true longitude, up the Caribbean/Atlantic
   along the coast, endpoint on the coast at New York. Re-check the
   second MapShot (E7_18) path geography the same way.
2. **NumberCard plate precedes its count by ~5–6 s (E7_02).** Frame at
   sample 8 s: the dark plate + "THOUSAND DOLLARS — REGISTERED
   TREASURE…" subline are on screen with the figure area EMPTY until
   the count starts at the spoken figure (~sample 10.5 s). The
   standing rule: a plate is keyed to its element's own reveal window.
   Fix: key each NumberCard's plate to its count window; audit all 7
   NumberCards for the same gap.
3. **"$1,200 THOUSAND DOLLARS" misreads at a glance.** Frame at sample
   13 s: the figure "$1,200" is ~5x the subline's size; a muted viewer
   reads $1,200, not $1.2 million. Fix: the held final state must read
   unambiguously in millions ("$1.2 MILLION", registered-treasure
   subline kept). Same for the $12.5M card.
4. **"HOUSEKEEPING." running head on the E7_02 backing engraving.**
   Visible at the top edge in frames at sample 8 s / 13 s. Fix:
   reframe/crop the backing so the page furniture is out of frame;
   check every other use of the same asset.
5. **Credit partially covered by the caption plate (court DocPage,**
   **SampleE).** Frame at sample 97 s: the bottom-left credit
   "U.S. Court of Appeals, Fourth Circu…" runs under the centred
   caption plate. Fix the layout so credit and caption are both fully
   visible (credit text itself stays bound to the pool record).

### REJECTED — frame or machine evidence against, or settled decision

- **"No prominent music bed."** The small-speaker gate on the
  delivered samples file: PASS, bed:narration REL = −13.77 dB against
  the approved −13.83 ± 1.5 dB; bed measured present in all 26
  narration gaps. Reviewer under-hearing, same pattern as E6.
- **"$4 MILLION counter steps $0 → $3 → $4."** Frames at sample
  62.4 / 62.7 / 63.0 s show $0 → $1 MILLION → rolling upward: the
  count is continuous; the stepping is the reviewer's ~1 fps sampling
  of a fast anchored count.
- **Opening ship "out of sync" (Sonora vs Central America).** Frame at
  sample 2 s: the Exhibit opens on the ship itself, titled and
  credited on screen ("SS CENTRAL AMERICA — New York-bound from
  Panama — September 1857"). The two-ship route is the B3 map's job —
  fixed under ACCEPTED 1.
- **"The four hundred and twenty-five" lacks "lives".** Locked-text
  phrasing (شورا lock); in the full episode the Break section has
  already established the 425 as the drowned passengers before the
  Ledger card settles the account. The samples window opens at the
  Ledger.
- **1996 settlement "sudden jump".** Sample-window artifact: the full
  Echo section builds the recovery bridge, and the court page on
  screen itself names Thompson and the mid-1980s recovery (frame at
  sample 97 s, body text legible).
- **Newspaper page "visual filler".** Frame at sample 54 s: the
  DocPage starts at ~62% of frame width (readable start), the band is
  drawn on the spoken item, and the caption directs the eye. Genre
  impression, no rule breached.
- **Ledger banner "repetitive / text-heavy".** The three-column Ledger
  card is the locked story format's recurring card; style impression.
- **Quote style switch near the end.** By design: the closing
  QuoteCard is the asset-less card on the owner's banked lower-ray
  backdrop — one of the sample's stated test cases.
- **2–3 s silence at the finish.** The closing quote's D6 reading
  hold at the samples file's tail; the full episode's EndCard follows.
- **Voice "slightly flat".** One flat delivery per episode is the
  owner's settled rule (E5 reversal); settled decisions outrank
  reviewer suggestions.
- **"Visuals lag the voice" (general).** Word-sync is governed by the
  anchored windows and the funnel's audits; the one real instance is
  ACCEPTED 2.

### Route status after this round

- Gemini web: DONE (above). ChatGPT web: pending at triage time —
  folded in if it lands before the fix round closes.
- The ACCEPTED fixes change the file: the samples re-render, then the
  cold review re-runs on the new file before scene_sample seals (D13).

## ChatGPT web cold review — 2026-11-23 (coordinator-run, visual route only)

Same file, same verbatim cold prompt (chat "Video review feedback").
ChatGPT cannot judge sound; its audio section declines subjective
judgment and notes only a continuous track, no clipping, no prolonged
silence — consistent with the gates.

### Corroborates ACCEPTED items (no new fix, evidence added)

- **Map route unclear / reads as overland** (its "Critical" item) —
  ACCEPTED 1 stands; the redrawn sea route answers it.
- **Empty panels before figures, TWICE** (0:06–0:12 and 0:57–1:00,
  the $4M card as well as the $1.2M card) — ACCEPTED 2 stands; the
  audit-all-NumberCards scope is confirmed necessary.

### ACCEPTED — added to the fix round

6. **Donut centre label "100% THE LOCATED GOLD"** is ungrammatical.
   Fix the chart label to "100% OF LOCATED GOLD" (design text in the
   shotlist props, not locked narration).

### VERIFY in the fix round

- **Newspaper DocPage push-in (E7_33):** ChatGPT read the page as
  left fully visible with a small highlight. Verify on frames that
  the DocPage push-in lands on the band and holds at the final size
  for the spoken lines (land-and-hold rule); if the landing is
  missing or weak, that is a defect — fix and report.

### REJECTED — frame/measurement evidence or settled decision

- **"Completely black opening frame (~1 s)."** Measured on the
  delivered file: mean luma at 0.2 s = 109, at 0.6 s = 146, at 1.0 s
  = 146 (black would be ~16). The ship engraving is present from the
  first frames. Player artifact on the reviewer's side.
- **Court document "relatively small, hard to read".** Frame at
  sample 97 s: the page fills the frame height and the body text is
  legible (Thompson paragraph readable). The accepted defect on this
  shot is the credit/caption overlap (ACCEPTED 5), not the size.
- **Newspaper "too small to read" as stated** — see the Gemini-web
  rejection (readable start size, drawn band, directing caption);
  the push-in landing is verified separately above.
- **Repetitive panels / static holds / pacing impressions** — the
  panel-and-card language is the locked frozen format; the Ledger
  sequence's stillness is the format's settling beat. Style
  impressions, no rule breached.
- **Abrupt ending / no fade-out** — the reviewer itself notes this
  may be the excerpt boundary; it is (the samples file ends at the
  closing quote's reading hold; the episode's EndCard follows in the
  full render).

## Fix round — 2026-11-23 (agent-executed, frame-verified)

The six ACCEPTED fixes were applied at the design/data level only
(spec.py + build_shotlist.py + three pool source files); the frozen
library was NOT edited. The samples were re-rendered in the same six
windows and the full funnel re-run. **New samples file:
`e7-samples.mp4` SHA-256
`5f41fa7bd5195a25e6714c18eebb2bed7cfef0d2b98789dde41f802f078c9f02`,
3,743 frames, 124.77 s, 960×540** (record:
runtime/e7/frozen/scene-sample-record.json; fresh 540p review encode
alongside it). The cold reviews above were on the superseded file
(`d95c5e9e…`) and are invalidated by this re-render — the coordinator
re-reviews the new file before scene_sample seals (D13).

1. **MapShot routes (ACCEPTED 1).** E7_13 redrawn as the true sea
   route on the Colton map: offshore Pacific descent, a bottom-edge
   run at Panama's true longitude, Florida Strait, offshore Atlantic
   ascent, endpoint ring ON New York (frame: joined file 41.5 s).
   check_render map registration drift ≤ 1.4 px; on-line fraction
   0.79 (≥ 0.75). Note for the re-review: the checker's warmth test
   samples 14 points; the 3 samples on the horizontal bottom leg
   score low against the Gulf's warm paper (the line itself measures
   full gold, centre R−B 68–75) — the fraction passes at 0.79.
   E7_18 re-checked and corrected: the old path ran the WRONG
   DIRECTION over the middle of the line only, and the 16:9 cover
   crop put both endpoints off-frame by construction. The asset was
   reframed onto a 16:9 canvas filled with the map's own paper
   colour (same map, identity record unchanged) and the path now
   runs the full printed railroad Panama City → Aspinwall, the
   narration's direction (verification-segment frames: route
   complete, ring at Aspinwall, label present).
2. **NumberCard plates (ACCEPTED 2).** Root cause in the episode
   builder: `nc()` hardcoded the label reveal at [0.3, 1.0] while
   anchored counts start at their first anchor; the layout keys the
   plate to min(value, label). Builder fix: with anchors, the label
   reveal = [anchors[0].at, +0.7]. Audit of all 7: E7_02 (6.74 s),
   E7_16 (8.51 s), E7_34 (5.69 s), E7_44 (9.07 s) had the gap and are
   fixed; E7_04 and E7_32 start at ~0 and were already correct.
   Frame evidence: joined 8.0 s — no plate on E7_02, the backing
   carries the sentence; joined 60.0 s — no plate on the $4M card;
   joined 63.5 s — plate present, count rolling ($3 MILLION);
   verification segments — E7_16 plate absent at 5.0 s, counting at
   10.0 s; E7_44 plate absent at 5.0 s, held $150 MILLION at 11.5 s.
3. **Decimal millions (ACCEPTED 3).** The library's counters are
   integer-only, so a millions figure counted in thousands cannot
   hold as millions in one card. E7_02 is now a static millions
   card: held text "$1.2 MILLION", subline "REGISTERED TREASURE,
   SHIPPER BY SHIPPER" kept, revealed across the spoken figure
   phrase [6.74, 8.38] (frame: joined 13.5 s). E7_49: held figure
   "$12.5" with subline "MILLION DOLLARS, PUT UP BY HIS INVESTORS"
   — the format's 12-char value cap ("$12.5 MILLION" is 13) puts
   MILLION at the head of the subline; the held state can no longer
   read as $12,500 (verification frame at 6.5 s; plate absent at
   2.0 s). Trade-off recorded: these two cards no longer roll; the
   alternative (split counting + static shots) needed two new
   pool assets, and Wikimedia returned HTTP 429 (hard stop) with
   the Library of Congress route at 403 — the static treatment
   satisfies the fix's prescribed end state with the assets on hand.
4. **Page furniture (ACCEPTED 4).** Cropped at the source:
   mining-dance (E7_02's backing) x ≥ 0.075, y ≥ 0.105 — the
   "HOUSEKEEPING." head, the previous engraving's sliver and the
   body-text column are out of frame (frame: joined 8.0 s). Same
   page, same class: mining-housekeeping (E7_16) carried "CHINESE
   MINERS." over its scene — cropped identically (verification
   frame at 5.0 s clean). Every other use of both assets is the
   single shot each (no-repeat rule). jungle-road's top strip was
   frame-checked in the producer round and is illegible under the
   chart plate + dimming; left alone.
5. **Court DocPage credit/caption (ACCEPTED 5).** Caption shortened
   to "THE INSURERS' SUIT" (design text; the credit itself names
   the court). Manifest geometry: credit box x 31.68–258.30,
   caption plate x 379.22 — ~121 px clear; both fully visible
   (frame: joined 98.5 s). RESIDUAL, library-level, NOT fixed here:
   the credit's final "t" still fades at its own plate's right edge
   at 960×540. Root cause, code-verified: layout measures the
   credit with letterSpacing 0.6·s (layout.mjs creditElement)
   while CreditEl renders letterSpacing 0.6 px unscaled
   (templates.tsx:294) — at s = 0.5 the rendered text overflows
   its measured plate by ~11 px; at the full render's 1920×1080
   (s = 1) the two agree and the overflow vanishes. PROPOSAL for
   the library (coordinator's call): scale CreditEl's
   letterSpacing by the element's font scale, or measure with the
   unscaled 0.6 in layout. The same overflow exists on E7_48's
   credit but is invisible there (dark chart plate behind).
6. **Donut centre label (ACCEPTED 6).** Now "100% OF LOCATED GOLD"
   (frame: joined 103.5 s). Note: the pre-fix centre read "THE
   RAISED GOLD" in the spec, not "THE LOCATED GOLD" as the review
   transcribed; the prescribed end state is applied either way.

**VERIFY — E7_33 land-and-hold: VERIFIED, no defect.** Page width
measured on joined-file frames: 408 px at +0.5 s → 585 px at
+2.0 s → 593 px at +4.0 s, constant 593 px at +6/+8/+9.4/+10.8/
+12.8 s (62% of frame width). The push-in lands (layout land_s =
2.5 s) and holds at final size for the spoken lines; the highlight
band draws on across its window on the spoken item and is visible
in the landed view (frame at +12.8 s). ChatGPT's "left fully
visible" impression is the landed state itself, not a missing
landing.

**Funnel on the new file:** validate_shotlist PASS (55 shots, 110
cues, 53 unique assets, D6 holds); check_render CHECK PASS
(appearance audit clean; map items above); final_gates PASS
(3,743/3,743 frames, 0 silence, 0 black, −14.66 LUFS, TP −1.36);
small_speaker_check PASS (REL −13.77 dB on the mix); contact
sheets regenerated and reviewed. word_sync_audit FAIL — 17
violations, ALL pre-existing in E7_46/E7_51/E7_53 (none in any
shot this round touched): ASR spells number words out ('eighty'
vs token '80') and merges tokens ('stillunaccounted') — the
parked ASR-normalization class, out of this round's scope.
Gemini API QC retried once on the new file: HTTP 503, 0 requests
consumed (gemini-qc-samples-fixround.json) — recorded route
failure, not a blocker.

## Gemini web re-review (post-fix file 5f41fa7b…) — coordinator triage, 2026-11-23

The six fixes verified present (map sea route, millions cards, donut
label, furniture crop, credit/caption clearance, E7_33 land-and-hold).
One NEW finding is ACCEPTED and blocks the seal:

### ACCEPTED — texture-page identity failure (E7_37, class: pool audit misread)

Gemini: the Ledger banner's background text is "about British India /
Bengal / Clive / Hastings". Frame-verified by the coordinator at
joined 75 s: CONFIRMED, worse than reported — the left page's large
print reads "the British supremacy in India… Clive and Hastings…
the dominion of Bengal… the East India Company" and the right half
is a map of INDIA (DELHI legible). The pool audit for this asset
(tex-fin-1024b family) records "weekly market summary / financial
columns" — the audit's identity read is factually wrong. This is the
disclosed binding sub-shape (ii): an audit that itself misread the
asset; the designed catch (Stage C) missed it; the cold review
caught it. The Ledger is the format's hero recurring card — strictest
binding applies.
Also flagged for re-read: E7_38's backing (tex-1003-p634) is a
literary/story page (frame at 85 s: fiction dialogue, "SECOND
SIGHT"), not finance; and E7_12's "mission" engraving, whose audit
says only "mission-like building, atmosphere" while Gemini read a
"Mount Lebanon" caption.
FIX ROUND 2 SCOPE: re-read every tex-* texture asset and "mission"
at render size for what a viewer can actually read; correct each
pool identity record to the truth; swap every backing whose visible
content fights its line (Ledger backings to verified 1857 financial
pages); re-render the affected windows; funnel; frames.

### REJECTED (this round)

- Ship-name mismatch (repeat): the Exhibit opens on the sunken ship,
  titled on screen; adjudicated in round 1, stands.
- Map "stiff segments / no stop labels": frame-verified sea route
  (41.5 s); straight segments are the template's drawn path; stops
  are dotted and the narration names them.
- Sept 19 vs Sept 26 credit: the shown artifact IS the Sept. 26
  drowned-list page, honestly captioned; the narration's date is the
  news cycle, not this issue.
- Court page "Robol mismatch": the document is the case's own
  opinion (pool audit verified: page 4, Fourth Circuit, Thompson
  passage on the same page, frame 97 s round 1); band_none reason
  recorded; the caption carries the line.
- $4M count "artificial": settled counting design, frame-proven
  continuous (round 1).
- Donut centre "100% reads as total": it IS the total being split;
  label now grammatical.
- $1.2M card hold / centre bars / pacing impressions: locked format
  + D6 holds; style impressions.
- Music "synth drone, no sound design": the bed is a real track at
  the gate-measured approved ratio (REL −13.77 dB, PASS); SFX are
  banned by the owner. Voice "flat": settled rule.
- Ending trail-off: samples-file tail, adjudicated round 1.

## FIX ROUND 2 — EXECUTED 2026-11-23 (texture-page identity)

Method: every tex-* asset (17) plus "mission" re-read at RENDER SIZE
(960 px wide downscales of the pool files, checked against the full
source pages in src-docs/). The question for each: what can a viewer
actually READ or recognize in the rendered frame? Records corrected
in build/make_pool.py (the pool's single source of truth);
pool.json/pool-src.json regenerated from it. Four assets failed the
test and were swapped; the swapped-out assets were removed from the
pool (round-1 Delhi precedent; files stay on disk).

### Re-read outcomes — kept, record corrected (old claim → truth)

- tex-fin-1024 (E7_03): "Oct. 24 market summary / financial columns"
  → TRUE in substance: p.687 — market summary + financial/commercial
  across the left ~40%, the rest ads incl. a large "500,000 GIFTS
  AND BOOKS" display ad. Record now states the page number and mix.
- tex-fin-1031 (E7_06): "financial page, Oct. 31" → p.703: market
  summary + financial/commercial lower-left, rest ads/book notices.
- tex-poem (E7_07): record VERIFIED accurate as written (p.610:
  "LOSS OF THE 'CENTRAL AMERICA.'" poem + wreck editorial). The one
  tex-* record that needed no correction.
- tex-fin-1010 (E7_20): "financial page (market summary)" → p.655:
  financial/commercial + market summary in the left column, ads rest.
- tex-fin-1121 (E7_22): "financial page" → p.751: financial columns
  at left, ads rest.
- tex-fin-1107 (E7_23): "financial page" → p.719: financial columns
  centre, jokes left, ads right incl. a "THE FINANCIAL CRISIS" head.
- tex-fin-1114 (E7_26): "financial page" → p.735: market summary +
  financial/commercial lower-centre, verse/jokes ("BACCHUS") above.
- tex-fin-1114b (E7_14): vague texture claim → p.734 is serialized
  FICTION (Manila story; heads "MY LAST COMFORT", "THINGS WISE AND
  OTHERWISE") — NOT a financial page despite the asset name. Nothing
  readable fights the line; record corrected, asset kept.
- tex-fin-1121b (E7_42): vague claim → p.750 literary page
  (Thackeray essay, "RETRENCHING" hard-times verse, stories). Kept.
- tex-fin-1024c (E7_45): vague claim → p.688 cartoon page:
  "DREADFUL EFFECTS OF THE FINANCIAL CRISIS", the "PANIC" horse
  cartoon, "THE FINANCIAL CRISIS" ad — on-theme satire. Kept.
- tex-fin-1107b (E7_46): vague claim → p.720 cartoon page: "IRISH
  BEGGAR… 'I niver takes country money'", dry-goods descent,
  "s-u-s-pend" joke — money satire. Kept.
- tex-fin-1031b (E7_51): vague claim → p.704 cartoon page:
  "DREADFUL EFFECTS OF THE CRISIS", savings-bank beggar-sign
  cartoon, liquidation-sale ads. Kept.
- tex-1017-p666 (E7_27): vague claim → p.666 literary page (poem
  "THE RED PETTICOAT AND THE WHITE", Bulwer Lytton chapter,
  "LECTURE ON CONCHOLOGY"). Nothing readable fights the line. Kept.
- tex-1010-p642 (E7_50): vague claim → p.642 EDITORIAL page: "THE
  LESSON OF THE DAY" panic editorial, "OUR CREDIT ABROAD",
  "UNPUNISHABLE CRIMES" (mentions the Herndon safety rumour). Kept —
  an upgrade: genuinely crisis editorials.

### Swaps (old asset → truth → replacement)

1. E7_37 (Ledger opener): tex-fin-1024b — record implied a texture
   page of the Oct. 24 issue; the page (p.680) is "HISTORY OF THE
   EAST INDIA COMPANY" (Clive, Hastings, Bengal) + a relief map of
   INDIA with DELHI legible. → tex-fin-1003: Oct. 3, 1857, p.639 —
   "FINANCIAL AND COMMERCIAL" (Sept. 28, 1857; its print reports
   the Pennsylvania, Baltimore, Washington and New Jersey banks
   suspending payment) + "WEEKLY MARKET SUMMARY". Frame-verified:
   statement over genuine market print, credit Oct. 3, 1857.
2. E7_38 (Ledger second): tex-1003-p634 — p.634 is fiction ("COLD
   IN THE HEAD—A CONFESSION", "SECOND SIGHT", a California mining
   tale). → tex-fin-0926: Sept. 26, 1857, p.623 — "WEEKLY MARKET
   SUMMARY" (Sept. 21, 1857). Frame-verified, credit Sept. 26, 1857.
3. E7_12: "mission" — record claimed "a landscape with a fortified
   mission-like building; no text legible; photograph". TRUTH: the
   printed caption ON the image reads "BEITEDDIN—IN MOUNT
   LEBANON—RESIDENCE OF THE DRUSE EMIR" — a Lebanese palace
   engraving (content_class was also wrong). → tex-1024-p686:
   Oct. 24, 1857, p.686 — "THE SORROWS OF A MONEYED MAN", a panic
   tale whose print is a bank run (depositors demanding money;
   "all the banks… had SUSPENDED SPECIE PAYMENTS"). band_none
   declared per the document-in-KineticStatement rule (the first
   validator run this round caught its absence — the gate working).
   Frame-verified: the statement reveals over the page with the
   bank-run print legible around it. NOTE on method: the local
   archive's unused financial pages were exhausted (every verified
   market page is already pooled — no repeats allowed), and the
   remaining unused engravings were foreign or off-subject; p.686
   is period US print whose own subject is the call-loan machinery
   breaking. No web fetch was needed or attempted.
4. E7_30 (Childs QuoteCard backing; outside the sample windows):
   tex-1017-p665 — record claimed a text page of the survivors'
   issue; p.665 is a full-page SIDEWAYS engraving "ON THE INDIAN
   MUTINEERS / SIR COLIN CAMPBELL TO THE RESCUE!". → tex-1017-p658:
   Oct. 17, 1857, p.658 — top-left column a survivor's narrative
   (brig Mary of Greenock rescue; Grant and Dawson named in print)
   + "WHO IS TO BLAME?" editorials. Verified on a dedicated
   render-verify segment (VerifyE, 648 frames): quote over the
   survivors'-account page, credit Oct. 17, 1857.

### Funnel on the new file

- validate_shotlist: PASS — 55 shots, 110 cues exactly once, 53
  unique assets, D6 holds (after the band_none declaration above).
- check_render: CHECK PASS — appearance audit clean; E7_13 map
  registration ≤1.4 px, on-line fraction 0.79.
- final_gates: PASS — 3743/3743 frames, 0 silence, 0 black,
  −14.66 LUFS, TP −1.36 dBTP.
- small_speaker_check: PASS — REL −13.77 dB (approved −13.83 ±1.5);
  audio chain untouched this round.
- word_sync_audit: FAIL, unchanged — the same 17 pre-existing
  violations in E7_46 (4), E7_51 (12), E7_53 (1); none in any shot
  this round touched (parked ASR-normalization class).
- Contact sheets regenerated (3 sheets, 12 sampled shots).

### New deliverable

- e7-samples.mp4 SHA-256:
  063d6ce2675b6762260502eeee9fc87c2c3bf1ca0c286876ef0c8ebe756c27a1
  (supersedes 5f41fa7b…; 3,743 frames, 124.77 s, 960×540)
- Fresh review encode: e7-samples-review540.mp4 (CRF 28).
- scene-sample-record.json updated (fix_round_2 block; round-1
  record preserved as fix_round_1).
- Status: NOT sealed — coordinator cold re-review of the new file
  (Gemini web, D13) comes first.

### Flagged for the coordinator (out of this round's scope)

- The wreck-* texture family carries the same vague audit pattern
  ("Printed page of the wreck issue… no specific printed claim is
  drawn from it") — wreck-p609/p611/p613/p615/p616/p617/p618 and
  wreck19-p604…p608 were NOT re-read this round (the brief scoped
  tex-* + mission). hw-wreck-doc (p.614) and hw-financial-doc
  (p.671) do carry real reads. A wreck-* re-read round is the
  coordinator's call.

## Gemini web round 3 (post-fix-round-2 file 063d6ce2…) — coordinator triage, 2026-11-23

Positives recorded: map route, counter, donut label, closing card,
hook all praised; round-2 swaps verified on frames by the coordinator
(E7_37 financial page; E7_12 "SUSPENDED SPECIE PAYMENTS" legible in
the backing print behind the loans line).

### ACCEPTED (1) — E7_48 jungle backdrop (same loose-atmosphere class as "mission")

Gemini: a one-second tropical riders cut before the settlement chart
is unexplained. Frame-verified at joined 100.5 s: CONFIRMED — the
ShareDonut shot opens full-frame on the "jungle-road" engraving
(horsemen/mule train under palms; the source page's own text is a
Luzon/Philippines travel tale). The pool audit records the image
honestly, but as the opening visual of the 1996 settlement split it
reads as a random foreign cut — the same class fixed at E7_12.
FIX ROUND 3: swap E7_48's backing to a verified fitting asset
(settlement/gold/financial subject or neutral texture), SampleE
re-render only, re-join, funnel, frames.

### REJECTED (this round)

- Opening title announces the loss / "September" vs spoken "August":
  the Exhibit artifact names the episode's subject (the wreck is the
  premise, not a spoiler); the dates belong to two different, both
  correct, events (August consignment list; September sailing/loss).
- Crowd engraving behind the $1.2M card "disconnected" (repeat):
  a California mining-crowd of the gold's origin community behind
  the hero figure; the card carries the line. Noted as a watch item
  for the full render's F8 stills review.
- $1.2M card hold; kinetic statements duplicating narration; Ledger
  text walls; pacing impressions: the locked format (word-by-word
  typography, D6 holds, the recurring Ledger card) — settled by the
  owner, not reopened by a sample review.
- Panama line "cuts across land": the route DOES cross the isthmus
  overland (the railroad); the reviewer praised the route overall.
- Highlight box small at 00:51: round-1 measurements stand (readable
  start, band draws on the spoken item, land-and-hold verified);
  the review encode is 540p, the full render is 1080p.
- Two crowd engravings "blur together": different assets, different
  shots, 40+ s apart; no repeat.
- "Ghost text" at ~01:34: the samples file's join dissolve between
  segments D and E (frames 93.2 s and 94.5 s verified clean on both
  sides). In the episode these shots are not adjacent; no such join
  exists in the full render.
- Court label "buried": round-1 fix verified (caption clears the
  credit by ~121 px; band_none reason recorded; the caption carries
  the line by design).
- Buchanan statement backdrop (wreck19-p608 cartoons/ads page):
  same-issue period texture, plate fully legible (frame 112 s);
  no competing narrative. Watch item for F8.
- Quote split across two treatments: the samples deliberately test
  both QuoteCard variants; in the episode the quote keeps one
  treatment (watch item for the full render).
- Music "synth drone": settled recipe, gate-measured REL −13.77 dB
  PASS on this file; SFX banned by the owner.

## FIX ROUND 3 — EXECUTED 2026-11-23 (E7_48 backdrop swap)

The round-3 triage's single ACCEPTED finding. Method: the local
archive was exhausted first — every unused candidate was read from
the image/page itself before any was chosen; the winner needed no
web fetch, so the photo-access stop rule never triggered.

### The swapped-out asset's true identity

"jungle-road" was recorded as a palm-lined tropical road,
"atmosphere backing; no text is legible on it". Its source page —
Harper's Weekly, Oct. 31, 1857, p.697 (src-docs x1031-p9) — carries
two engravings: "INTERIOR OF A COTTAGE AT MANILLA" and, below it,
the road scene captioned on the page "MACANDOSO ROAD NEAR
MANILLA". It is a Luzon/Philippines travel illustration. As the
full-frame opening of the 1996 settlement chart it read exactly as
the reviewer said: a random foreign cut.

### Candidates read and rejected (identity from the image)

- wreck-p612 — filename says wreck issue; the page (Sept. 26, 1857,
  p.612) is the FIFTH EXHIBITION OF THE UNITED STATES AGRICULTURAL
  SOCIETY at Louisville (fair tent, machinery hall, portrait of
  Marshall P. Wilder). Not wreck coverage; off-subject.
- tex-fin-1024d — Oct. 24, 1857, p.681: "A CHART IN RELIEF OF
  BRITISH INDIA" (the India relief map; same family as round 2's
  E7_37 failure).
- tex-1121-p697 — the Delhi procession ("…WITH RAJAH, ELEPHANTS,
  AND ARMED FOLLOWERS"), removed in round 1.
- tex-1003-p634 (fiction), tex-1017-p665 (Indian Mutineers),
  "mission" (Beiteddin, Mount Lebanon) — round-2 removals.
- Full pages whose engravings are already pooled as crops (Oct. 3
  "MINING LIFE IN CALIFORNIA" p.632 and FARO/MONTE p.633; Nov. 7
  "THE ELECTION" p.713) — using the page would repeat assets.
- The remaining unused Harper's pages (Bible-lands travel notes,
  Damascus, Hebron) — foreign; the Dickens fiction page (Nov. 7,
  p.714, "THE LAZY TOUR OF TWO IDLE APPRENTICES") — off-subject.

### The swap

E7_48 (ShareDonut) backing: jungle-road → **court-doc-p5** — page 5
of the U.S. Court of Appeals, Fourth Circuit opinion in the SS
Central America salvage litigation (the same opinion as E7_47's
court-doc, a different page; no asset repeated). Identity read from
the rendered pool file (200 dpi, same preparation as court-doc):
filing header printed on the page "Appeal: 14-1950, Doc: 34,
Filed: 06/22/2015, Pg: 5 of 23"; the body prints that
Columbus-America located the wreck 160 miles off the coast of
South Carolina, conducted salvage operations from 1988 until 1991
"recovering large amounts of gold and other artifacts", and that
in 1995 the court determined Columbus-America was entitled to a
salvage award of 90% of the value of the gold and artifacts
recovered and the insurance companies that had paid claims for
portions of the lost gold were entitled to the remainder, after
which the parties "divided the treasure in specie" — the award
the chart's 8%/92% split descends from. Credit bound to the pool
record ("U.S. Court of Appeals, Fourth Circuit", the chart's
source line). props.band_none declared at shot level for the
document-class backing; validate_shotlist PASS on the first run.
jungle-road removed from the pool (files stay on disk); pool
edited at the single source (build/make_pool.py), regenerated —
53 assets, 55 shots, no repeats, none unused.

### Funnel on the new file

- validate_shotlist: PASS — 55 shots, 110 cues exactly once, 53
  unique assets, D6 holds.
- check_render: CHECK PASS — appearance audit clean (manifest +
  probe); E7_48 centre-content gate @chart-done within limits;
  E7_13 map registration ≤1.4 px, on-line fraction 0.79.
- final_gates: PASS — 3743/3743 frames, 0 silence, 0 black,
  −14.66 LUFS, TP −1.36 dBTP.
- small_speaker_check: PASS — REL −13.77 dB (approved −13.83 ±1.5);
  audio chain untouched (mix measurements identical to round 2).
- word_sync_audit: FAIL, unchanged — the same 17 pre-existing
  violations in E7_46 (4), E7_51 (12), E7_53 (1); none in E7_48 or
  any shot this round touched (parked ASR-normalization class).
- Contact sheets regenerated (3 sheets, 12 sampled shots).
- SampleE only was re-rendered (342 frames verified); the other
  five segments are byte-identical to round 2.

### Frame verification (producer, new joined file — fix3-frames/)

- Joined 100.4 s (E7_48 opening): full-frame on the opinion page —
  "Columbus-America salvage rights in the ship and its cargo…
  recovering large amounts of gold… entitled to a salvage award
  of 90% of the value of the gold and artifacts recovered… various
  insurance companies that had paid claims… entitled to the
  remainder" legible around the frame. The foreign cut is gone;
  the shot now opens on the settlement's own record.
- Joined 101.2 s: chart plate revealed over the page, title "THE
  1996 SETTLEMENT", Fourth Circuit credit bottom-left; the opinion
  text ghosts through the frosted plate.
- Joined 104.5 s (held): donut complete — "100% OF LOCATED GOLD",
  THE INSURERS 8% / DISCOVERY TEAM 92% — over the page texture,
  the wreck passage ("the wrecked ship 160 miles off the coast of
  South Carolina") visible at the top edge.

### New deliverable

- e7-samples.mp4 SHA-256:
  19f30f21adc07297594e75d0df4d6fadfd5dac19bb3e27d597e9a94cc6a0baf3
  (supersedes 063d6ce2…; 3,743 frames, 124.77 s, 960×540)
- Fresh review encode: e7-samples-review540.mp4 (CRF 28).
- scene-sample-record.json updated (fix_round_3 block; the round-2
  block renamed fix_round_2, content unchanged).
- Status: NOT sealed — coordinator cold re-review of the new file
  (Gemini web, D13) comes first.

## Gemini web round 4 (post-fix-round-3 file 19f30f21…) — coordinator triage, 2026-11-23

### ACCEPTED (1, minor) — E7_01 opening framing slices the engraving's printed caption

Gemini: cropped source text along the bottom edge looks sloppy.
Frame-verified at joined 0.3 s: CONFIRMED — the artifact's own
printed caption ("…APPEARANCE OF THE 'CENTRAL AMERICA,' CAPT. WM. L.
HERNDON, U.S.N., COMMANDER, AS SHE LEFT THE PORT OF ASPINWALL, ON
SEPT. 7TH, 1857, BOUND FOR NEW YORK VIA HAVANA…") runs across the
bottom of the frame sliced at both edges for the shot's first
~1.5 s, until the push-in carries it out. The caption is genuine and
non-contradictory, but an edge-sliced print line in the episode's
first frame reads as careless framing (the furniture class).
FIX ROUND 4: reframe E7_01 so the caption line is fully out of
frame from the start; the printed headline "LOSS OF THE 'CENTRAL
AMERICA.'" stays. SampleA re-render only.

### REJECTED (this round)

- "Newspaper page reads November 28, 1857": frame-verified FALSE
  (landed frame 55 s shows the Sept. 26 page's columns; no such
  masthead is visible; the pool identity — p.614, Harper's Weekly,
  Sept. 26, 1857, "LOSS OF THE CENTRAL AMERICA", band on THE DEAD
  AND THE LIVING list lines — is the verified record). A 540p
  misread, hedged by the reviewer itself. The Sept. 19 narration
  date vs the Sept. 26 artifact stands adjudicated (round 3).
- Counter "flashes $0/$1M": intermediate values during a count are
  the owner's settled counting design (round 1 frames).
- Music "swells against the voice" at 00:21/00:34: the bed is
  constant-gain by construction (gentle self-leveler only, ±4 dB);
  the binding measurement on this file is REL −13.77 dB, PASS.
- All other points are repeats of items adjudicated in rounds 1–3
  (crowd backdrop — watch item; $1.2M hold; map dots/segments;
  Ledger walls; court texture; Buchanan backdrop — watch item;
  samples-tail ending; flat voice) and are closed by reference.

## FIX ROUND 4 — EXECUTED (producer), 2026-11-23

**New samples SHA-256: `b725a0447909915fe1ad0210eca1ba0712d96c0d96c7b846236d50e61aab9f0e`**
(supersedes `19f30f21…`), 3,743 frames, 124.77 s. Fresh review
encode at `e7-samples-review540.mp4` (CRF 28). The round-4 review
above was on the superseded file and is invalidated by this
re-render (D13); coordinator re-review of the new file is next.

### The fix — asset crop, no library or props change

E7_01's PhotoCard framing is the library's recorded camera
(scaleFrom 1.04 → scaleTo 1.20, centre-anchored); `props.focal`
cannot move the vertical window for this asset (cover fit leaves
no vertical overflow in the img box), so the fix follows the
round-1 furniture-crop precedent at the pool level:

- Per-row ink profile of `pool-src-files/ship-ca.jpg` (640×342):
  headline ink at rows 6–17; the printed caption line's ink at
  rows 324–329; rows 312–323 blank.
- Cropped the pool copy at row 318 (640×342 → 640×318): the
  caption band is removed entirely with margin; the bottom of
  the image is now sea fading to the paper edge. Headline and
  ship untouched.
- Recorded in the pool's single source (`build/make_pool.py`
  ship-ca identity now documents the crop and quotes the removed
  caption); `pool.json`/`pool-src.json` regenerated. Shotlist
  regenerated **byte-identical** (SHA `eaeadfac…` unchanged) —
  no shot data moved.
- Re-bake: only ship-ca.jpg re-baked through the series grade
  (52 assets cached unchanged). SampleA only re-rendered
  (651 frames verified); the other five segments are
  byte-identical to round 3. Re-joined through the unchanged
  audio machinery — mix measurements identical (REL −13.77 dB,
  −14.66 LUFS, TP −1.36 dBTP). Pre-fix artifacts backed up under
  `build/fix-round4-backup/`.

### Frame verification (producer, new joined file, fix4-frames/)

- **0.3 s:** headline "LOSS OF THE 'CENTRAL AMERICA.'" complete
  at the top of the frame; the bottom edge is sea and paper
  only — no caption line, no sliced print anywhere; the credit
  plate sits over sea.
- **1.0 s / 2.0 s:** the title card (SS CENTRAL AMERICA /
  New York-bound from Panama — September 1857) and the credit
  are in their recorded positions; the ship is whole (bow and
  stern in frame) and remains the subject; no new edge
  artifacts. The headline leaving the top as the push-in
  proceeds is the pre-existing camera behaviour, unchanged.

### Funnel on the new file

validate_shotlist **PASS** (55 shots, 110 cues exactly once, 53
unique assets, D6 holds) · check_render **CHECK PASS**
(appearance audit clean; E7_13 registration drift ≤ 1.4 px,
on-line fraction 0.79) · final_gates **PASS** (3,743/3,743
frames, 0 silence, 0 black, −14.66 LUFS, TP −1.36) ·
small_speaker_check **PASS** (REL −13.77 dB) · word_sync **FAIL
unchanged** — the same 17 pre-existing violations (E7_46 ×4,
E7_51 ×12, E7_53 ×1), none in E7_01 · contact sheets
regenerated.

## Gemini web round 5 (post-fix-round-4 file b725a044…) — coordinator triage, 2026-11-23

No new defect class. The round-4 fix verified in the review itself
(the sliced-caption complaint is gone). All points are repeats
adjudicated in rounds 1–4 or settled-format items, closed by
reference: ship/route muddle (Exhibit design), crowd backdrop
(watch item), route geometry (frame-verified 41.5 s; the bottom leg
runs below the coastline at Panama's latitude on this map — the
reviewer's "across Texas" reading is contradicted by the frame and
by round 3's praise of the same route), Sept. 19/26 dates (round 4),
counter intermediates (counting design), "425" (sample-window
artifact), court texture (by design), word-by-word mid-reveal state
at 00:22 (the locked typography working as designed), groups-mode
card builds and D6 holds, flat voice, music bed, missing tick SFX
(SFX are banned by the owner).

One new factual claim, checked and REJECTED: "the narrator says
'our manufacturer suspended'". The voice stage's own clip check of
this exact word survives (clipcheck-p5-manufactures) and the sealed
master's verified spoken-body record reads "we find our
manufactures suspended". A mishearing of the 540p encode. The
"tiny hitch" before "thousands of useful laborers" is the quote's
own em-dash breath, inside the owner's timing tolerance.

Samples cold review CLOSED on this file, subject to the ChatGPT
second-route pass on the same file.

## ChatGPT web (second route, final file b725a044…) — coordinator triage, 2026-11-23

ChatGPT reviewed the final file (visual only; it expressly declined
audio judgment — recorded, no audio claims taken from this route).
No new defect class: no wrong content, contradiction, misbinding or
timing error. Its points are the standing format complex, closed by
reference to the rounds above: text panels heavy/repetitive and
long holds (the locked format — plates hug the text, D6 holds are
the owner's rule), small secondary text and document readability
judged on the 960×540 sample (the deliverable renders at
1920×1080, every size doubling), the panel "almost empty" at 01:46
(groups-mode reveal working as designed), closing quote size
(QuoteCard design; the samples test both variants). One reviewer
error: it names the chart "THE 1856 SETTLEMENT" — the frame reads
THE 1996 SETTLEMENT (coordinator frame j-104.5). One design note
carried forward, not a blocker: MapShot stop labels — the narration
names each stop as its dot lands, and the F8 muted-viewer probe at
the full render tests exactly this reading; if it fails there, the
library gains labels.

SAMPLES COLD REVIEW CLOSED. Disposition of the stage: seal
scene_sample on file b725a0447909915fe1ad0210eca1ba0712d96c0d96c7b846236d50e61aab9f0e,
routes gemini-web + chatgpt-web, this file as the triage record.
Watch items carried to the full render: (1) E7_02 crowd backdrop —
if the F8 stills reviewer flags it again cold, swap to a sourced
manifest-page asset; (2) E7_39 Buchanan backdrop (cartoons/ads page)
— same condition; (3) the Buchanan quote keeps ONE treatment in the
episode; (4) wreck-* texture family re-read (fix round 2 flag)
before the stills pack is built.
