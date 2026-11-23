# E7 — Stills triage (full_render, STAGE_RULES F8)

Stills pack: `stills-pack/` in the episode build tree
(`~/workspace/studio-work/runtime/e7/frozen/stills-pack/`).
**Pack status: NOT BUILT — the pack builder fails closed (see the
blocker section below). 162 of 165 probe stills exist; the three
missing stills all belong to E7_32, which the renderer refuses to
render. No pack.json, no pack SHA.**
Review route: gemini-web (mandatory) — run by the coordinator with the
cold-review skill's stills prompt. ChatGPT-web when available.

## ⛔ BLOCKER — E7_32 cannot be rendered (fitGuard FIT FAIL)

Found by the pre-render proxy render (all six segments rendered at
960×540 from the real renderer, chunks frame-verified), 2026-11-23.

- Symptom: chunk SegD-000900-001799 fails deterministically with
  `FIT FAIL: "153" placed at 75px in a 110px box, browser fit says
  73.1px`. Reproduced in isolation at 960×540 AND at 1920×1080
  (`"153" placed at 150px in a 219px box, browser fit says 146.3px`)
  — scale-invariant, not a proxy artifact.
- Shot: E7_32, the anchored NumberCard counting to **153** ("PEOPLE
  LIVED", SegD frames 1585–1751). The fitGuard (templates.tsx) checks
  the value element's final text.
- Root cause (measured): layout.mjs `measureText` prices "153" in
  playfair900 at 219.4 px @150 px — the font-metrics table's digit
  widths (1=392, 5=489, 3=512 per 1000) plus the 1.05 width safety
  factor. The browser's own fit measurement (Remotion
  layout-utils against the @fontsource Playfair Display 900 the
  renderer actually loads) prices the same string at 224.5 px — the
  metrics table underestimates these digit advances by ~7.5%, more
  than the 5% safety factor covers, so the value's own bbox (derived
  from the layout measure) is ~2.5% too narrow and the guard throws,
  fail-closed, on every frame of the shot.
- Extent: E7_32 is the ONLY blocker in the episode. Every other
  chunk of every segment rendered and frame-verified at 540p
  (17,816 of 17,982 frames; the 166 missing frames are exactly
  E7_32's). Two sub-chunks around the shot (SegD 900–1584 and
  1751–1799) rendered clean, so E7_29/E7_30/E7_33 stills exist.
- No episode-data lever exists: the NumberCard layout derives the
  value's font size (fixed level) and bbox (from its own measure)
  entirely inside the library; no prop widens the box or steps the
  size down. The fix belongs to the library (regenerate
  font-metrics.json from the shipped @fontsource font with
  tools/measure_fonts.py, or raise the width safety factor) — a
  coordinator decision under STAGE_RULES F5. (The library WAS later
  touched on this branch for the three owner steering items — see
  section D of the steering appendix; the font-metrics fix is not
  among them and remains the coordinator's decision.)
- Consequence: the stills pack cannot be completed
  (`build_stills_pack: FAIL — shots without stills: E7_32`), and
  Phase 2 (the 1080p Actions render) was NOT started — the brief's
  condition (Phase 1 must leave no unresolved contradiction) is not
  met. The full mix was not built; nothing was packaged or
  dispatched.

## Muted-viewer probe (questions.json)

Expected readings are extracted from the manifest/shotlist by
`tools/build_stills_pack.py`. **questions.json was not produced —
the pack build fails on E7_32 (blocker section above), so the
muted-viewer probe cannot run until the library fix lands and the
pack is rebuilt.** The reviewer's readings and the mismatch notes
are filled in by the coordinator after the stills review.

| Shot | Question (key frame) | Expected reading | Reviewer reading | Note |
|---|---|---|---|---|
| _(pending pack)_ | | | _(left empty — coordinator)_ | |

## OCR unexpected-text scan — flags and adjudication

Scan: `tools/unexpected_text_scan.py` over the pack stills
(non-document shots only; document-class shots are out of the scan's
scope by design — their page text is content the band pipeline owns).
Per-shot machine reports: `stills-pack/ocr-per-shot/<shot>.json` in
the build tree (resumable driver `build/run_ocr_scan.py`; the first
parallel attempt was lost to a VM replacement with zero durable
output, and the tool writes only at the end of a whole run — the
per-shot driver is the working pattern).

**Result: no foreign or unexpected text found on any in-scope shot.**
684 words flagged across 21 shots; every flag adjudicates to the
backing's OWN printed content or to low-confidence OCR fragments of
print/texture. The scan's target class (a foreign running head or an
unrelated institution's text surfacing on a non-document shot — the
HOUSEKEEPING class it caught on the pre-fix samples stills) does not
occur. Per shot:

- **E7_04 (428 flags)** — NumberCard over the Oct. 3, 1857 front page
  (raft.jpg): the flags are the page's printed survivor narrative
  itself (HERNDON, HATTERAS, PASSENGER, SHIPWRECK, THRILLING...). They
  CORROBORATE the pool identity. Backing content, not a defect.
- **E7_28 (119 flags)** — PhotoFull over the "MOONLIGHT IN THE
  TROPICS" page (moonlight.jpg): the engraving sits centred as
  recorded; the flags are the page's flanking fiction columns
  (gun-boat, Jamboo, Malays...) at the frame edges — the backing's own
  page content, small and dimmed, not presented as content. Frame:
  stills/E7_28__final.png. Not a defect; the stills review sees the
  same frame in the pack.
- **E7_13 (25) / E7_18 (16)** — MapShots: the flags are the maps' own
  place labels and lettering fragments (E7_18: CHAGRES, CRUCES,
  FRIJOL, GALUN — the Panama route's printed labels). Declared
  content.
- **E7_01 (2)** — fragments of the shot's own engraving headline/
  caption area. **E7_02 (2)** — crowd-photo texture noise (LAKE/PALA,
  conf <50; no legible foreign text; the backdrop itself is watch
  item 1). **E7_05 (1)** — "MBER" = the backing's own SEPTEMBER.
  **E7_19 (4)** — the backing page's own print (LOSS/TOOK legible).
- **E7_08 (5), E7_09 (6), E7_11 (9), E7_15 (5), E7_16 (1), E7_17 (8),
  E7_29 (1), E7_34 (19), E7_36 (6), E7_44 (11), E7_54 (2), E7_55 (4),
  E7_57 (10)** — low-confidence fragments (most conf <60) of the
  backings' print and texture; no complete foreign word, name, or
  institution reads on any of these stills. OCR noise.

The 4 reports from the first (pre-steering) run (E7_01/02/04/05) were
re-used only where the shot's stills did not change; E7_04's stills
are unchanged by the steering work, E7_01/02/05 likewise (their
segments were not re-rendered). All other reports were produced by
the resumed driver on the final stills.

**Extraction correction (my error, caught by the stills):** the first
150-DPI extraction of the three replacement pages was off by one PDF
page (wreck-p619.jpg first held printed p. 620 — the rejected
Bible-lands page; wreck19-p594.jpg held p. 595; wreck19-p595.jpg held
the never-read p. 596). The identity READS were correct; the extraction
mapping was wrong. Corrected extraction, verified by the printed folio
on each file: wreck-p619.jpg = printed 619 ("A QUEEN'S REVENGE"
visible), wreck19-p594.jpg = printed 594, wreck19-p595.jpg = printed
595. Downscale proofs in `reread-wreck/fix-*.jpg` in the build tree.
The pilot's baked copies were refreshed by the prep re-run, and the
SegF proxy chunks were re-rendered from the corrected files.

## Samples watch items carried into the full render

1. **E7_02 crowd backdrop** (election-crowd behind the static
   "$1.2 MILLION" card) — flagged twice by the samples cold reviewer
   as an election-night crowd, not a gold-consignment scene; kept at
   the seal because the card's text carries the line and the crowd is
   period Wall Street. **Open for the F8 stills review:** if the
   stills reviewer flags it again cold, swap to a sourced
   manifest-page asset.
2. **E7_39 Buchanan backdrop** (wreck19-p608, the cartoons/ads page) —
   kept through the samples rounds; the page's true identity is now
   recorded (see the wreck re-read below). **Open for the F8 stills
   review.**
3. **Buchanan quote single treatment** — the statement appears once
   as KineticStatement groups (E7_39) and once as the asset-less
   QuoteCard (E7_57), both splitting cue B9_S8; verified in the
   shotlist: exactly these two shots touch B9_S8, no third use.
4. **wreck-\* texture family re-read** — DONE at this stage (below);
   three backings swapped, nine identities corrected.

## Wreck texture family re-read (Phase 1a, full render)

Method: every pooled wreck-\*/wreck19-\* page re-read at render size
from the pool files themselves (the fix-round-2 standard: what a
viewer can actually read), identities compared against
`build/make_pool.py`. All corrections are in make_pool.py (the pool's
single source); pool, shotlist and project data regenerated and
re-validated (validator PASS, check_render section A PASS).

### Swaps (visible content fought the line)

- **E7_52 ← wreck19-p594** (was wreck19-p604). The old page is
  dominated by a large portrait of "REV. WILLIAM ADAMS, D.D." with
  his biography — an unrelated clergyman visually claiming the Echo
  verdict line. Replacement: printed p. 594 of the same Sept. 19,
  1857 issue — an editorial page carrying "POSTPONEMENT OF THE
  ATLANTIC TELEGRAPH ENTERPRISE" and "EASILY FRIGHTENED" (a panic
  sensibility editorial), dense text, no illustrations.
- **E7_53 ← wreck-p619** (was wreck-p613). The old page's left column
  is the Louisville fair report but its dominant illustration is
  "GATEWAY OF THE GREAT TEMPLE OF JUGGERNAUTH" with a long India
  article — the same defect class as the E7_37 India backing.
  Replacement: printed p. 619 of the Sept. 26, 1857 issue — dense
  serialized fiction ("HONORA LEE" conclusion, "A QUEEN'S REVENGE"),
  no illustrations.
- **E7_56 ← wreck19-p595** (was wreck19-p605). The old page continues
  "A CRUISE AMONG THE MALAY PIRATES" with prominent tropical
  engravings ("MOONLIGHT IN THE TROPICS", "FLEEING VILLAGE AND
  JUNGLE") — the same class as the removed jungle-road and mission
  engravings. Replacement: printed p. 595 of the Sept. 19, 1857
  issue — dense text (North Conway letter, poems, theatre gossip),
  no illustrations.

Candidate pages read and rejected: Sept. 26 p. 620 (Bible-lands
travel, Tiberias engravings + a Sepoy article), p. 621 (full-page
"PREPARING TO BLOW THE SEPOYS FROM THE CANNON'S MOUTH"), p. 624
(cartoons/ads — same family as p. 608, not needed); Sept. 19 front
page p. 593 (Nazareth travel engravings). No web source was needed;
all replacements come from the local Harper's Weekly archive PDFs,
extracted at the pool's 150 DPI and identity-read from the print.

### Identity corrections (kept, record now tells the truth)

- **wreck-p609** (E7_24): front page of the Sept. 26 issue —
  masthead over "THE HAUNTS OF FASHION" with a fashion plate and the
  poem "SONG ABOUT NOTHING". Generic period front matter; nothing on
  the page illustrates the wheat line. Kept as texture; **flagged
  borderline here** for the stills reviewer.
- **wreck-p611** (E7_10): p. 611 gossip columns ("PRATTLE AND
  TATTLE", "THE MAN ABOUT TOWN", the Saratoga-trunk anecdote). Kept.
- **wreck-p615** (E7_21): p. 615 FOREIGN NEWS columns (telegraph,
  France, India, Siam, Turkey, China, Algeria), text only. Kept
  under the fix-round-2 text-page standard.
- **wreck-p616** (E7_32): NOT a text page — the LEFT half of the
  two-page engraving "THE COLLINS STEAMER 'ADRIATIC'". The caption
  names another ship; the subject (a large sidewheel steamer) is
  consonant with the survivor-count line and the shot never captions
  it as the wreck. Kept; **flagged here** for the stills reviewer.
- **wreck-p617** (E7_49): the RIGHT half of the same Adriatic
  engraving ("…THE LARGEST SHIP IN THE WORLD"). Kept on the same
  terms; **flagged here**.
- **wreck-p618** (E7_25): "THE NEW COLLINS STEAMSHIP ADRIATIC"
  technical article over serialized fiction, text only. Kept.
- **wreck19-p606** (E7_41): Malay-pirates conclusion + anecdotes +
  "A BABY SONG", text only. Kept.
- **wreck19-p607** (E7_43): "WEEKLY MARKET SUMMARY. New York, Monday
  Evening, September 14, 1857" with price tables + ads — a genuine
  financial page; the old vague record undersold it. Kept.
- **wreck19-p608** (E7_39): cartoons/ads page ("A DUCK OF A MAN",
  bathing cartoon, "THE MONEY QUESTION" panic cartoon, book ads) —
  watch item 2 above; the stills review decides.
- wreck-p612 exists only as an unpooled source file (Louisville
  agricultural exhibition page); not part of the pool, nothing to do.

Removed from the pool: wreck-p613, wreck19-p604, wreck19-p605
(files stay on disk in pool-src-files; make_pool.py no longer
references them, and the regenerated pool has no unused assets).

## Gemini stills verdict

_(left empty — coordinator)_

---

## Owner steering items folded into Phase 1 (2026-11-23)

### A. E7_33 DocPage — band on the wrong text + unreadable landing (owner-found; coordinator frame-verified)

Root cause (band): the band was derived in make_pool.py by anchoring on the
tesseract line "THE DEAD AND THE LIVING." (a narrative sub-heading, not a list
heading) and taking the next 6 lines of a "column" filtered by line-centre
distance < 0.18 — wide enough to admit a neighbouring column's line — and the
selected lines' content was never read. The band in fact covered the narrative
paragraph beginning "Some of the incidents occurring before or about that time
were truly thrilling…". Root cause (zoom): the banded landing math caps the
end zoom at 2.0 over a height-capped whole-page base, so the page landed at
~64–70% of frame width and the band's lines landed at ~7.6 px/line at
1920x1080 — the format's remedy for this case (props.crop, an excerpt whose
centre is the spoken lines) was not exposed by the episode's docpage() helper.

Page read in full at render size (hw-wreck-doc.jpg, Harper's Weekly
Sept. 26, 1857, printed p. 614): the page prints NO name lists anywhere.
The Sept. 19 issue was also searched (printed pp. 597–604): no wreck coverage
at all — its press run predates the announcement (the Sept. 26 editorial
itself: "Since our last issue the country has been startled by the
announcement of the loss"). The lists the narration names ran in the daily
papers; no daily is in the local archive. Per the steering's fallback, the
closest truthful treatment on this page is used.

Fix (episode data): the band now sits on the 10 body lines of the page's own
"LOSS OF THE 'CENTRAL AMERICA.'" editorial paragraph — the page's printed
accounting of the dead ("three-fourths of her passengers and crew… some six
hundred souls") and of the gold ("about a million and a half of dollars in
treasure") — selected by a new make_pool.py selector (band_on_paragraph)
that anchors the column by left edge and prints every selected line to the
build log; the heading itself is NOT banded (body text only). The shot now
uses props.crop {x0 0.295, y0 0.300, x1 0.530, y1 0.452} so the excerpt lands
readable and the caption zone falls on the blank inter-section gap below the
excerpt (page y .4497–.452; THE GALE heading at y .4527 is outside the crop).
Caption corrected to the banded section's own heading: "THE LOSS OF THE
'CENTRAL AMERICA.' — SEPT. 26, 1857". The pool record was rewritten
truthfully (the earlier record's list claim is marked WRONG in it).

Landed measurements at 1920x1080 (manifest-full.json + frames
triage-frames3/e33-1080-landed.png, rendered from the full data):
band bbox {x 579, y 578, w 762, h 286} — 28.6 px per line over the 10
banded lines, band fully in frame with margin on all sides; the banded
paragraph was transcribed word-for-word from the landed frame and matches
the selection in the build log exactly. Caption: the plate overlaps the
printed "THE GALE." section HEADING below the excerpt (frosted plate; the
heading stays legible through it; no body words are covered). A crop
shifted down 0.006 was tried and REJECTED — it moved the plate onto the
gale section's first body line instead, which is worse. The gap between
the heading and its first body line (~15 px) cannot hold the ~50 px
plate; heading overlap is the least-bad landing on this excerpt and is
recorded here for the coordinator's adjudication.

### B. E7_35 DocPage check (same two checks)

Band content: the old selection's rectangle also covered advertisement lines
("bargain", "1000 new style") from the adjacent ADVERTISEMENTS column. The
selection is now restricted to exactly the financial column's closing
sentence — 2 lines: "The week is expected to be very severe, and many per- /
sons watch the course of the Banks with great apprehen-" — inside crop
{x0 0.085, y0 0.375, x1 0.320, y1 0.530}. FRAME-VERIFIED at 1920x1080
(triage-frames3/e35-1080-landed.png): the band covers exactly those two
lines (band bbox {x 585, y 767, w 749, h 82} = 41.2 px per line), the
third line "sion." sits below the band unbanded, and the caption plate
sits on blank paper below the column — no printed words covered. CONTENT VERDICT: CONDITIONAL —
the banded lines are the column's own closing sentence on the Banks, but
they do not state the spoken sentences (the Oct. 14 suspension; the failure
crossing the Atlantic): no line on this page states them — the column is
dated Monday Evening, Oct. 12, 1857, two days BEFORE the suspension. The
coordinator adjudicates. Computed landed document bottom ~781 px at 1080,
so the caption zone falls on black (frame-verify pending).

### C. E7_47 DocPage check (band_none — reason stands; no band added)

Content check PASS: the page (Fourth Circuit opinion p. 4) prints the
spoken claim at page y ~.72–.88: "In the mid-1980s, Thomas G. Thompson
undertook to locate the wreck of the S.S. Central America and to recover
its cargo of gold, valued at approximately $1.2 million in 1857." Crop
{x0 0.0, y0 0.58, x1 1.0, y1 0.97} added so the passage centre sits at the
crop centre and the caption zone maps to the blank margin below the last
text line (~.875) and above the page number (~.935). FRAME-VERIFIED at
1920x1080 (triage-frames3/e47-1080-landed.png): the caption plate sits on
the blank margin directly above the page number "4" — no printed words
covered — and the credit reads in full ("U.S. Court of Appeals, Fourth
Circuit", CreditEl fix below). Two observations for the stills review:
(a) the passage's lines run off the right frame edge mid-word (a property
of the centred zoom on a full-width text block; the spoken sentence's
substance — Thompson, S.S. Central America, $1.2 million in 1857 — is
fully on screen); (b) over the page's light margin the credit's designed
unfrosted plate reads lower-contrast than over black, though the text
stays legible.

### D. Library touch — statement plates, credit letterSpacing, chart entrance (branch task/e7-full-render)

1. **KineticStatement per-line plates** (layout.mjs + templates.tsx): the
   statement's single block plate is replaced by one plate PER LINE. Each
   plate hugs its own line's measured width (18·s horizontal / 12·s
   vertical padding, the v1.7 hug values) and enters with its own line's
   first word (0.15 s lead, inside the plate-lead allowance). Line slots
   are spread by the plates' combined vertical padding (24·s) so a line's
   plate never overlaps the neighbouring line's text — the plate-hug,
   foreign-text and plate-lead gates verify every line plate against its
   own line's text element, unchanged and passing (full-data CHECK PASS,
   346 elements). Templates affected: KineticStatement only — QuoteCard,
   caption plates and the NumberCard value plate were audited and do NOT
   pre-cover unrevealed text (their plate and text enter together).
   check_render.py: the complexity budgets now collapse a statement's
   per-line plates/texts to one unit before counting (the budgets cap
   DISTINCT competing texts; the lines are one statement — the gates
   above still verify each line element individually). negative_tests.py
   updated to the per-line model with stronger assertions (every line
   plate's window equals its own line's first-token onset).
2. **CreditEl letterSpacing** (Addendum 2): layout.mjs creditElement now
   records letterSpacing = 0.6·s on the element; templates.tsx CreditEl
   renders and fit-checks with that value (was: hardcoded unscaled 0.6 px,
   which at 960x540 made the rendered credit ~11 px wider than measured
   and pushed the last letter off the plate — E7_47's "Fourth Circui…").
   At 1920x1080 the value is unchanged (0.6), so 1080 renders are
   unaffected; sub-1080 renders are fixed.
3. **Chart composed entrance** (Addendum 3, the "background flash"):
   chartScaffold's plate and pushChart's chart element now enter at the
   shot's first frame, and the draw starts at min(reveal start, 0.15 s);
   the draw END (the narration-synced completion) does not move. Applies
   to all 11 chart templates incl. ShareDonut and MoneyFlow (E7_48:
   plate/chart from frame 0, draw 0.15→3.567 s; before: plate at 0.25 s,
   donut 0.4→3.567 s over a bare page).

Goldens: all 18 re-rendered at frame 150 / 1920x1080 against the touched
library — **0.000% pixels changed on every template** (the golden KS is a
single-line statement; chart goldens are captured after draw completion;
the credit fix is scale-neutral at 1080). goldens.json unchanged. Suites:
negative_tests PASS, gate_negative_tests PASS,
render_pipeline_negative_tests PASS, stills_pack_negative_tests PASS.
A mid-reveal multi-line KS golden case does not exist; adding one is
proposed to the coordinator, not done here.

Before/after frames (runtime/e7/frozen/triage-frames3/, BEFORE = the
sealed samples file b725a044…, AFTER = the re-rendered samples file
9fa53976…): e37-t1-{before,after}.png (E7_37 at +1.0 s — after: only line
1's own plate, hugging the line; before: the full block plate),
e37-t5/e37-t10 (mid/late reveal), e38-solo-{before,after}.png (E7_38
group 1 alone — after: the plate hugs the single line's width and
height), e38-full, e47-credit-{before,after}.png (credit in full; caption
on the blank margin), e48-p01/p03/p06/p10-{before,after}.png (E7_48
entrance — after: plate + title present from +0.1 s, no bare page),
e33-landed-{before,after}.png. Re-rendered samples file:
audio-samples/e7-samples.mp4 SHA-256
9fa53976d8633ded0224b6ac092444169e4555eac1b8e6b8b008818df521f51a
(audio recipe unchanged: REL -13.77 dB, -14.66 LUFS — the mix is
byte-equivalent in construction; the sealed file is preserved beside it
as e7-samples-sealed-b725a044.mp4).

### E. Background-flash audit (Addendum 3) — uncovered-backing intervals

Method: frames at shot start +0.1/+0.3/+0.6/+1.0 s, before (sealed samples
file / first proxy render) and after (re-rendered segments).

| shot | template | before | after | note |
|---|---|---|---|---|
| E7_48 | ShareDonut | plate at 0.25 s, donut draws 0.4→3.567 s over the bare court page | composed from frame 0 (plate+chart present; draw 0.15→3.567 s) | fixed by the chart entrance clamp |
| E7_02 | NumberCard | card enters at 6.74 s (plate from 6.59 s) | unchanged — see reasoning | multi-cue shot: the backing illustrates the shot's first sentences; the card is anchored to its own spoken line |
| E7_04 | NumberCard | composed from 0 (card at ~0) | unchanged | — |
| E7_16 | NumberCard | card enters at 8.51 s | unchanged — see reasoning | multi-cue, as E7_02 |
| E7_32 | NumberCard | composed from ~0 | unchanged | (shot itself blocked by the font-metrics defect) |
| E7_34 | NumberCard | card enters at 5.69 s | unchanged — see reasoning | multi-cue, as E7_02 |
| E7_44 | NumberCard | card enters at 9.07 s | unchanged — see reasoning | multi-cue, as E7_02 |
| E7_49 | NumberCard | card enters at 3.63 s | unchanged — see reasoning | multi-cue, as E7_02 |

NumberCard reasoning (for the coordinator's adjudication): the flash class
is a sub-second unexplained image immediately covered by its own graphic.
A NumberCard shot's backing is the intended visual for the shot's first
sentence(s) — narrated over for seconds — and the card is anchored to its
own spoken line by the settled count-sync rule; samples fix round 1
deliberately REMOVED cards that preceded their counts by 5–6 s (accepted
defect). Forcing the card in from frame 0 would resurrect that defect and
put an unexplained number on screen during a different sentence. No timing
change was made; if the coordinator rules otherwise it is a design ruling
against fix round 1, not a silent choice.
