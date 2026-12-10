# E7 — Stills triage (full_render, STAGE_RULES F8)

Stills pack: `stills-pack/` in the episode build tree
(`~/workspace/studio-work/runtime/e7/frozen/stills-pack/`).
**Pack status: BUILT (Phase 2 continuation, 2026-11-23) — 55 shots,
19 sheets, 10 muted-probe questions; pack_sha256
`98f7a2b79dd9a5525a9c6b19b3f708fc750e23e6c2f11e2e5b2e6d25a2c936fe`.
The Phase 1 blocker below is RESOLVED — see the Phase 2 continuation
section at the end of this file.**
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
`tools/build_stills_pack.py`. **questions.json is now produced
(10 questions, questions_sha256
`644816534351fb4ab18d4171348253c63d56db73aa9881004061d0c22435a4f1`).**
The reviewer's readings and the mismatch notes are filled in by the
coordinator after the stills review — left empty here by design.

| Shot | Question (key frame) | Expected reading | Reviewer reading | Note |
|---|---|---|---|---|
| _(see stills-pack/questions.json)_ | | | _(left empty — coordinator)_ | |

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

---

## Phase 2 continuation — coordinator decisions 1–4 (2026-11-23)

### Decision 1 — font-metrics regeneration: EXECUTED, zero change; blocker cleared on the production route

The regeneration was run exactly as approved
(`tools/measure_fonts.py` over the channel TTF copies, which are the
identical font file as the shipped @fontsource Playfair — verified by
decompressing `@fontsource/playfair-display@5.3.0`'s latin woff2:
same font, "Playfair Display Black, Version 1.203", hmtx advances
equal). **Measured outcome: ZERO changed characters in all five font
keys.** playfair900 digit widths before AND after: 1=392, 5=489,
3=512 (per 1000); PIL's string measure of "153" is 1382/1000
(kerning included). The stored table already IS the shipped font's
advances — no metrics commit exists because the regeneration
produced no file change (an empty commit would be a false record).

The Phase 1 fit price (224.5 px @150 px) therefore does not come
from the font file: it matches a 0.5 em-digit fallback serif
(Liberation Serif, installed on this system: digits 500/1000 →
225.0 px), i.e. the proxy/repro setup measured a FALLBACK font for
this 3-unique-character string — the exact evasion the L382 comment
in templates.tsx describes (layout-utils' fallback detection needs
>4 unique characters). **Re-test on the production route** (the
prepped pilot project, `render_chunks.py --chunk SegD:1585-1751`,
1920x1080): **PASS — 167/167 frames verified, no FIT FAIL**; the
held frame (runtime triage-frames3/e32-1080-held.png) shows true
Playfair glyphs, "153" measuring ~210 px at the 150 px size (table
price 208.9 px), inside the 219 px box, "PEOPLE LIVED" held over
the Adriatic engraving. The blocker is cleared; the Phase 2 render
proceeds on the packaged production route, whose driver fails
closed per chunk if any runner ever measures the fallback again.

Suites after the regeneration: negative_tests PASS,
gate_negative_tests PASS, stills_pack_negative_tests PASS.
render_pipeline_negative_tests: ONE expectation FAIL — the
garbage-output case still fails closed (exit != 0, no traceback)
but via the driver's freshness branch ("is not the file this render
produced") instead of the probe branch whose substring the test
expects. No library byte changed in this session; recorded as an
environment-sensitive test-expectation mismatch, not a driver
regression, and NOT silently patched here (gate-file changes are
the coordinator's).

Goldens: the library is byte-identical to the state Phase 1
diffed (git tree clean after the regeneration), so Phase 1's
18/18 at 0.000% stands; spot re-render of G-NumberCard at frame
150 against the current library: **0.000% pixels changed, mean
delta 0.00 — golden_diff PASS**. No golden regenerated.

### Decision 2 — E7_35: full-issue search done; NO suspension line exists; converted to band_none

Search (2026-11-23): the complete Harper's Weekly Oct. 17, 1857
issue in the local archive (src-docs/hw-1857-10-17.pdf, printed
pp. 657–672, all 16 pages) was searched through its OCR text layer
for susp* / specie / New-York collocations, and the candidate
columns were read. Findings: the editorial (p. 658) debates whether
banks OUGHT to suspend — no report that they did; the news columns
(p. 662) report PENNSYLVANIA's legislature debating a bill to
legalize suspension of specie payments by Pennsylvania banks, and
failed mercantile FIRMS that "have suspended"; the market report
(p. 671) mentions specie exports only; the FINANCIAL AND
COMMERCIAL column itself is dated Monday Evening, Oct. 12, 1857 —
two days before the suspension. **No printed line in the issue
states that New York's banks suspended specie payment on Oct. 14.**

Per the decision's fallback, E7_35 is converted to band_none with
the reason recorded in spec.py (FIN_BN) and in the pool record,
mirroring E7_47's: no single printed line states the spoken
sentence; the page is shown as the panic's own printed record; the
caption carries the line. The crop was extended
({0.085, 0.391, 0.320, 0.566}) so the column's closing lines land
in frame and the caption plate sits over the "WEEKLY MARKET
SUMMARY." section heading below them — the same frosted
caption-over-heading landing the coordinator accepted for E7_33;
no body words are covered (frame:
triage-frames3/e35-bandnone-1080-landed.png — the closing sentence
"The week is expected to be very severe, and many persons watch
the course of the Banks with great apprehension." reads in full
above the plate, credit in full). Validator PASS; manifest
rebuilt (345 elements); check_render section A CHECK PASS. The
shot's three pack stills were re-extracted from the 1080
production-route render, as were E7_32's.

### Decision 3 — NumberCard flash non-change: ACCEPTED as recorded. No timing change made.

### Decision 4 — E7_33 caption-over-heading residual: ACCEPTED as recorded. No change made.

---

## Phase 2 render + funnel — COMPLETE (2026-11-23/24)

**Stills pack:** BUILT — 55 shots, 19 sheets, 10 muted-probe
questions; pack_sha256
`98f7a2b79dd9a5525a9c6b19b3f708fc750e23e6c2f11e2e5b2e6d25a2c936fe`,
questions_sha256
`644816534351fb4ab18d4171348253c63d56db73aa9881004061d0c22435a4f1`.
muted_probe readings and the Gemini verdict are EMPTY by design —
the coordinator's F8 review fills them.

**Packaging:** data-full re-verified against the current shotlist
before packaging (segments 2153+3793+3194+3251+3484+2107 =
17,982 frames, all 1920x1080). Two packaging fixes: (a) the pilot
had NO package-lock.json — first generated from the pilot's
symlinked node_modules farm, which produced EMPTY lock entries
(@remotion/cli with no version/bin); regenerated from the registry
in a clean directory (300 packages, @remotion/cli 4.0.534 with its
bin) and proven with a local `npm ci` (.bin/remotion present).
(b) prep_project.py copied src/index.tsx from the E6 pilot, which
carries the silent `?? 960`/`?? 540` default the packager rejects
— prep now copies the fail-closed index.tsx from E1's packaged
project. Inputs zip sha256 (final):
`4eb790b953078ebdf5d5d823408f92710b537217b6686cac49da07a5c2977c05`
(prerelease render-inputs-e7-full-20261123).

**Actions route — two proven failures, then the brief's local
fallback:** Run 45248342797 (first zip): all 23 chunk jobs failed
— "remotion CLI not found" from the corrupt farm-generated lock
(above). Run 45249244206 (fixed lock): 21/23 chunks rendered and
verified on the runners; two failed for distinct proven reasons:
(1) SegD 900-1799 — FIT FAIL "153" (browser fit 146.3 px), the
SAME fallback-measurement poisoning as Phase 1's repro: when a
render process reaches E7_32 after other shots' frames, the
3-unique-character string is measured in a fallback serif and the
wrong price is cached; a chunk STARTING at E7_32 measures true
Playfair and passes. The stored metrics are correct (Decision 1);
the defect is the in-browser measurement path for short strings,
recorded here for the coordinator (a library-side hardening —
e.g. forcing the face load before measuring short strings — is an
F5-class follow-up, NOT folded into this build). (2) SegE
900-1799 — `/img/quote-bg-04-low-thinline.jpg` 404: the v2.1
QuoteCard backdrops are synced into the host public/img but
package_render_inputs packs only data-named images + grain.png,
so the backdrops never reach the runner. Packaging gap recorded
for the coordinator; locally the assets exist.

**Local fallback render (brief-authorized, same tools):** SegE
900-1799 rendered locally — 900 frames verified. SegD 900-1799
rendered as three sub-chunks split at E7_32's boundaries
(900-1584: 685 verified; 1585-1751: 167 verified — the Decision 1
re-test chunk; 1752-1799: 48 verified), stream-copy concatenated
and re-verified (900 frames, 1920x1080). All 23 chunks then
verified and joined by render_chunks.py --join-only (every chunk
and every joined segment decoded-frame-verified fail-closed):
SegA 2153 + SegB 3793 + SegC 3194 + SegD 3251 + SegE 3484 +
SegF 2107 = **17,982 frames**. Segments stream-copy joined to
render-full-joined/Full.mp4 — independently re-verified at
17,982 decoded frames, 1920x1080.

**Mix:** build_audio_e7_full.py (sealed master
d4d46334…, EBB bed, REL_V3 recipe, loudnorm bus) produced
audio-full/e7-full.mp4. The build's own final-verify log was lost
when a runtime restart killed the process after the mux; the mix
was therefore re-verified independently by the funnel below.

**Final funnel on audio-full/e7-full.mp4:**
- final_gates: **PASS** — frames 17982/17982, vdur=adur=599.40 s,
  silence_events 0, black_events 0, LUFS -14.8, TP -1.43.
- small_speaker_check: **PASS** — REL on the delivered mix
  **-13.84 dB** (approved -13.83 ± 1.5). Note: the checker crashed
  on a 0.08 s stem-length difference (narration stem 599.32 s vs
  bed stem 599.40 s); the narration stem was silence-padded to
  599.40 s for the checker's window alignment — measurement input
  only, the mix untouched.
- check_render (full, all sections): **CHECK PASS** —
  "appearance audit clean (manifest + probe)", 345 elements
  probed, zero failures (log: runtime check-full.log). Executed
  on GitHub Actions via the one-off check-e7-full workflow (run
  45295642131, success, checker elapsed 2751.5 s) because the
  metered local VM killed three local attempts across runtime
  replacements; the furthest local attempt (run 2) had already
  cleared sections A + B (345/345) + black-screen (55/55) +
  centre-content through E7_17 with zero failures, consistent
  with the runner's full pass. The checker ran UNMODIFIED on the
  real joined segments (prerelease
  render-segments-e7-full-20261124, zip sha256
  e228b5f4ed874b3503e6dc9e96c31a682bd2b8b96b1aae7d84795d2ce9d0fbc8);
  the scratch workflow is marked drop-at-merge in its commit.
- contact sheets: 14 sheets covering all 55 shots
  (runtime contact-full/, with per-shot cue lines).
- word_sync_audit: not re-run in Phase 2 — the samples-era result
  stands (17 pre-existing violations in E7_46/E7_51/E7_53, the
  parked ASR-normalization class new_2, unchanged by this build).

**Deliverables:** full file
`runtime/e7/frozen/audio-full/e7-full.mp4`, **SHA-256
`46d9cefd5b2f5fd63eb871817699510e262ee8146fdbd97fb27022840564daca`**,
443,570,201 bytes, 17,982 frames, 599.40 s, 1920x1080.
540p review encode: `runtime/e7/frozen/e7-full-review540.mp4`
(20,821,264 bytes) for the coordinator's F7 cold review.
full_render is NOT sealed by this build; no upload anywhere.

---

## F8 STILLS COLD REVIEW — coordinator triage (2026-11-24)

Route: Gemini web (chat https://gemini.google.com/app/06fc34834b56ade6),
signed in as the agent account; the skill's stills cold prompt verbatim +
the pack's 10 questions appended. Pack reviewed: pack_sha256
98f7a2b79dd9a5525a9c6b19b3f708fc750e23e6c2f11e2e5b2e6d25a2c936fe
(19 sheets, 55 shots). Gemini's 10-attachment cap forced the sheets
into two messages in one chat (00-09, then 10-18); the complete
second reply covers all 19 sheets and all 10 questions.

### Muted-viewer probe — readings vs expected (all resolved on the
### full-size key stills, coordinator-verified)

- Q-E7_02: Gemini read "$1.2 MILLION" — MATCH. Sub-line "not clear
  at this resolution": sheet-scale artifact; the key still reads
  REGISTERED TREASURE, SHIPPER BY SHIPPER clearly. MATCH.
- Q-E7_04: Gemini read 425 in early frames and 37 in the last probe,
  unsure of the final. The key still E7_04__final.png shows 425 /
  OF 578 ABOARD — MATCH. The 37 is a mid-count probe value (counts
  roll through anchors by design); sheet probes are not the held
  final frame.
- Q-E7_13: Gemini described a southern coastal arc, start/end and
  title "not clear". Key still: title THE NEW GOLD CAME BY SEA,
  route complete, endpoint ring on New York, sea route throughout —
  the reading substantially MATCHES the drawn route; the unclear
  parts are sheet resolution. MapShot stops carry no printed labels
  by template design; the narration names each stop as its dot
  lands (standing design note from the samples ChatGPT round —
  the probe's route description is correct, so no label change).
- Q-E7_16: "$20" — MATCH (sub-line sheet-resolution, key still
  verified in Phase 1 funnel probes).
- Q-E7_18: title read correctly (MAP showing the line of the
  PANAMA RAIL-ROAD) — MATCH. Route start/end "not clear" at sheet
  scale; key still + check_render map registration (drift 9.6px,
  on-line 0.93) stand. MATCH.
- Q-E7_32: Gemini read 153 then 28, unsure of the final. Key still
  E7_32__final.png shows 153 / PEOPLE LIVED in true Playfair —
  MATCH. The 28 is a mid-count probe value.
- Q-E7_34: "$4 MILLION" — MATCH.
- Q-E7_44: "$150 MILLION" — MATCH.
- Q-E7_48: Gemini read the title only partially ("THE ...
  SETTLEMENT") and the centre as "100%". Key still
  E7_48__final.png shows THE 1996 SETTLEMENT, THE INSURERS 8%,
  DISCOVERY TEAM 92%, centre 100% OF LOCATED GOLD — MATCH against
  the manifest. NOTE: questions.json's expected for E7_48 was
  recorded EMPTY (title "", values []) — a pack-tool extraction
  gap for ShareDonut, logged with the pack fixes below; the
  comparison above is against the manifest's recorded values.
- Q-E7_49: "$12.5" — MATCH.

No muted-probe mismatch survives at full size; every mismatch above
is noted with its resolution as F8 requires.

### Findings triage

ACCEPTED (1):
- E7_29 backing framing: Gemini flagged an awkward waist-down crop
  of a man holding a coat. Coordinator frame-verified on the
  start/mid/final stills and the pool asset (grant.jpg, 919x1484):
  the asset is the FULL-LENGTH portrait of Alexander Grant, fireman
  of the Central America (Harper's Weekly, Oct. 17, 1857, Brady
  photograph), identity audit correct — but the shot's cover-fit +
  push-in framing shows only the torso/legs for the whole 11.5 s;
  the portrait's head is never in frame behind a line that names
  Herndon and the boats Grant survived by. Root cause: no focal
  recorded for a portrait-orientation backing, so the framing
  centred mid-body (the pool records no face box for this asset —
  the disclosed face-geometry gap). FIX: props.focal on the head/
  upper body for E7_29, segment re-render, pack rebuilt; the
  fix's stills are coordinator-verified (see the fix addendum).

REJECTED with frame evidence:
- "Backward/truncating text" on KineticStatement rows, "cards
  vanish in frame 3", "route gone in frames 2-3", "E7_56 out of
  sequence": contact-sheet probe artifacts. The pack's three
  probes per shot are element-boundary frames, not a chronological
  viewing sequence; statement groups replace by design (the locked
  word-by-word/group format), number cards exit when their spoken
  line ends, and rows are packed by shot id while the episode's
  play order is the manifest's (E7_57 plays inside the Ledger
  sequence). The video cold reviews of the samples (rounds 1-5)
  watched the same templates in motion and raised none of this;
  check_render's appearance audit on the full render is clean.
- "Sub-lines too small to read" (all NumberCards, E7_55, E7_57):
  sheet-scale readings; the same lines read clearly on the
  1920x1080 key stills (verified above) and passed the funnel's
  readability probes. The full render is 1080p; the sheets are
  downscaled composites.
- E7_33 "frame 3 harder to read" / E7_35 "frame 3 pulls back":
  probe frames at different zoom moments; the landed frames were
  coordinator-verified in Phase 1 (E7_33 28.6 px/line on the
  banded paragraph; E7_35's closing sentence readable in full).
- E7_47 right-edge text exit + lower contrast in frame 3: the two
  observations recorded in Phase 1 stand as adjudicated (cropped
  document page; credit verified in full). No new element.
- E7_01 "label vanishes, strip appears at top": the shot's second
  designed caption element (the paper's own headline) entering on
  its spoken line — composed entrance, not a jump cut.
- E7_51 "frame 3 leaves just 'In'": mid-reveal probe of the
  word-by-word reveal — the locked typography working as designed
  (settled, closed 2026-11-22).

Watch items from the samples rounds — closed:
- E7_02 crowd backdrop: period California miners engraving, the
  gold's origin community — stands (round-3 adjudication).
- E7_39 Buchanan backdrop: same-issue cartoons/ads page; the final
  still shows the per-line plates hugging each spoken line exactly
  per the owner's plate rule; the Buchanan quote keeps ONE
  treatment in the episode (E7_39). Closed.
- E7_47 observations: recorded above. Closed.

### Pack-tool defects found by this review (library hardening list,
### not episode defects — the review still functioned)
1. Sheets print "SAYS:" with NO spoken line under any row, and
   headers print "0.0s-0.0s" — build_stills_pack.py's spoken-line
   and timing fields come out empty. Fix before the next episode's
   pack: print each shot's spoken line and real time window.
2. questions.json records an EMPTY expected for ShareDonut
   (E7_48) — the extractor does not read chart title/values.
3. Probe selection picks element-boundary frames that read as a
   non-chronological sequence; order probes chronologically and
   prefer the held-final frame for the last probe.

F8 verdict: PASS with the single accepted fix (E7_29 focal). The
stills_review record for the full_render seal binds the REBUILT
pack (post-fix) and this triage file.

## F8 FIX ADDENDUM (2026-11-24, fix-round agent)

The accepted fix is applied and the full file rebuilt. Data-level
only; the library was not touched.

**What changed for E7_29** (episode spec `build/spec.py`; shotlist
rebuilt through the normal path and re-validated, 55 shots PASS):
- `props.focal` {x: 0.47, y: 0.053} on the grant.jpg backing (the
  library's focalFor/PhotoBg object-position mechanism).
- Statement zone "center" -> "lower" (the library's recorded
  lower statement zone), so the three statement plates sit at
  y 604/705/807 of 1080, below the face.
- `props.camera` {scaleFrom: 1.02, scaleTo: 1.06, txFrom: -1.2,
  txTo: 1.2} (the library's cameraFor props override).

**Why focal alone could not pass** (measured on rendered frames,
single-shot iteration): the head's true span on the asset is
y 0.0495-0.2227 (0.173 of the asset height; on-asset visual
grounding under-measures the hair/beard fringe). Under cover-fit
the head occupies ~0.55 of the frame height at the seed camera's
1.20 end-zoom, so with centred plates it cannot both stay whole
and clear the first plate. Focal {0.47, 0.13} (the brief's start)
clipped the hair at the final frame; focal {0.47, 0.06} + lower
zone still clipped the hair at 1.20. The recorded camera above
keeps the head at ~0.53 of frame height, whole, with the beard
clear of the first plate.

**Before / after** (probe stills, start / mid / final):
- Before: the head was never in frame in any probe; the frame
  showed torso/legs only for the whole 11.5 s.
- After (final production stills, 1920x1080, extracted from the
  rebuilt SegD segment): start - head y 30-540/1000, no plate
  present; mid - head fully in frame, face clear of the two
  plates present; final - head y 10-540/1000 (hair ~11 px inside
  the top edge), first plate top at 558/1000 (beard clearance
  ~19 px), credit "Harper's Weekly - Oct. 17, 1857 (photograph
  by Brady)" in full in all three.

**Rebuild**: only the chunks containing E7_29 were re-rendered
(SegD 0-899 and SegD 900-1584, same local render_chunks route as
Phase 2's fallback); SegD-000900-001799 rebuilt by stream-copy
concat with the untouched 1585-1751 and 1752-1799 sub-chunks.
Every other chunk byte-identical; the re-join verified all six
segments fail-closed and SegA/B/C/E/F are md5-identical to the
Phase 2 assembly. Incident: the first SegD 900-1584 render's
output file was lost to a runtime restart after its verify
printed; it was re-rendered and re-verified (685 frames) before
use.

**New deliverable**: `audio-full/e7-full.mp4` SHA-256
`793b88bbd75850a72875c7b0bedbdf5ea4bd90a20043966d09690664b7b1a6e9`,
442,575,316 bytes, 17,982 frames, 599.40 s. The previous file is
preserved at `audio-full/e7-full-prev-46d9cefd.mp4`.
**Audio identity**: the new file's audio stream (ffmpeg stream
copy) hashes to
`11d260afd40ea9109301038d9035e3a47d0d4a39f0a283bb44ae50e7390bb88e`,
byte-identical to the previous file's audio stream; the mix was
rebuilt by the unchanged build_audio_e7_full.py from the sealed
master (its final verify: LUFS -14.8, TP -1.43, REL -13.84 dB).
**Gates on the new file**: final_gates PASS (17982/17982 frames,
vdur=adur=599.40, silence 0, black 0, LUFS -14.8, TP -1.43);
check_render scoped to SegD CHECK PASS (section A manifest math
on the full manifest incl. the new E7_29 geometry; pixel probes
for SegD's 8 shots; appearance audit clean); small_speaker PASS
(REL -13.84 dB, narration stem silence-padded 599.32->599.40 s
for window alignment, measurement input only - the same
disposition as Phase 2).
**Stills pack rebuilt**: 55 shots, 19 sheets, 10 questions; NEW
pack_sha256
`432f53e653556413e2f97292c026db4cf1d260584c2109350fadb50280f6c214`
(supersedes 98f7a2b7...). E7_29's three stills in the pack are
now 1920x1080 extractions from the rebuilt segment (the other
shots' stills remain the 960x540 extractions; the pack tool
thumbnails uniformly). The 540p review encode
`e7-full-review540.mp4` was regenerated from the new full file.

