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
