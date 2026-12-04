# E14 Gate 4 — cold stills review, round 4 (Gemini) + triage

Date: 2026-12-04. Reviewer: Gemini (web, standard mode), given the
verbatim cold-review prompt and the 26 stills sheets. Triage:
coordinator, against the production stills at full 1920×1080
resolution (the sheets are downscaled contact sheets; every text
claim below was re-judged on the full-resolution frames).

## Artifact binding

- Stills pack reviewed: sha256
  `bab7461f5733f6ff438199224f003a5f1be782296fbab6aa07da83badaf59c16`
  (26 sheets, as bound in `scene-sample-record.json`).
- Frames judged: the packet's production stills
  (`E14_XX__start/mid/final.png`, 1920×1080), the same frames the
  pack was built from. Probe definition (`render_stills.py`):
  start = shot start + 12 frames, mid = midpoint, final = end −
  13 frames.
- Coverage: sheets 00–13 and 15–25 were reviewed in the main pass.
  **Sheet 14 (E14_43, E14_44, E14_45) was reviewed separately** on
  Gemini web (standard mode, jungelmangels account, fresh
  conversation `https://gemini.google.com/app/f5a3570a895c1713`)
  with the same verbatim prompt; Gemini's complete reply was
  "sheet-14.jpg is clean." — no findings for those three shots.
  With that, all 26 sheets are covered by this record.

## S4-a — "faint clipped word ghosting past the text box edge" at start/mid frames (26 shots)

Shots named: E14_05, 06, 07, 13, 15, 16, 26, 34, 36, 37, 38, 39, 41,
42, 46, 48, 51, 52, 53, 56, 58, 59, 65, 66, 71.

**REJECTED — mid-animation sampling artefact of the word-by-word
reveal.** The "ghost" is the reveal's incoming word at partial
opacity, caught by the start (+12f) and mid probes. Demonstrated at
full resolution: E14_05 start shows "This" solid and "is" mid-fade;
E14_05 mid shows "how" mid-fade; E14_37 mid shows "gold" mid-fade.
In every case the word sits INSIDE the statement's pre-sized plate —
nothing renders past the plate edge; at sheet scale the half-faded
word near the plate's end reads as a ghost escaping the box. The
settled state is clean: END stills viewed at full res (E14_02, 04,
31, 49, 69, 70, 71) show every word fully opaque, and settled video
frames of the same mechanism (master file 35.5 and 42.0) are clean.
Same adjudication as rounds 1–2 (word-timed build / reveal
transitions).

## S4-b — "background document/table/newspaper text severely blurred / illegible" (14 shots)

Shots named: E14_02, 04, 16, 31, 32, 36, 42, 46, 50, 51, 54, 60, 62,
69.

**REJECTED — contact-sheet downscale artefact.** Finals viewed at
full resolution for ten of the fourteen (E14_02, 04, 16, 31, 32, 35,
49, 54, 60, 69): the backings are full-resolution report pages,
tables and newspaper pages whose text is legible wherever a plate
does not cover it (e.g. E14_32's AR 1893 table figures read cleanly;
E14_04's source sentence stating $41,340,181 is visible below its
card). What a plate covers is texture under the recorded discipline
— no specific printed line of a texture backing is spoken or claimed
(shotlist `band_none`; fresh-eyes factual pass). The blur exists
only at sheet scale (~1/6 linear).

## S4-c — NumberCard plate covers document text, clipped words at the edges (E14_02, 04, 49, 69)

**BY DESIGN.** The card is the shot's content; the page beneath is
its texture (see S4-b). The "clipped words peeking at the edges" are
the page's own lines continuing behind the plate — the expected
geometry of a card laid over a full-bleed page, visible in the
E14_02/E14_04 finals at full res. (E14_69's overlay is a statement
plate, not a NumberCard; the substance is the same.) No spoken line
is hidden under any of the four plates.

## S4-d — DocPage page under-scaled, centred, large black areas both sides (E14_20, 29, 57, 73)

**BY DESIGN — measured, not inherited.** All four shots were viewed
at full resolution and the page's frame coverage measured (bright-
region bounding box on the final stills): the page occupies
54.9–61.2% of frame width × 98.6–100% of frame height, centred —
E14_20: 58.4% × 100%; E14_29: 54.9% × 100%; E14_57: 61.2% × 98.6%;
E14_73: 55.6% × 100%. A portrait document page shown WHOLE cannot
fill a 16:9 width without cropping its height away; full-height
presentation on the series' dark matte is the design, and the side
areas are that matte, not missing image. The "illegible" limb fails
at full res: the body text of all four pages reads cleanly (the
Sherman Act, Cleveland's August 1893 message, the Repeal Act of
November 1, 1893, the Gold Standard Act). The spoken content rides
the narration and each page's title plate.

## S4-e — all three frames identical, full text from the start (E14_10, 23, 63, 67)

**REJECTED as stated; the underlying behaviour is BY DESIGN
(recorded mechanism).** The frames are not identical: all twelve
stills are hash-distinct, and the mean absolute pixel difference
start→mid measures 7.9–20.8 (the backing camera move). The full
text from the start is the spec's recorded groups mode
(`spec.py`, `KSG`: "Groups mode (one group per cue): for shots whose
last word lands <0.55 s before the window end, words mode cannot
satisfy the tail rule — the group onset carries the completion
instead (E13's S9/S14 pattern)"). A single-cue shot therefore
carries one group, revealed at the cue's onset (shotlist props:
`reveal: [0.05, 0.9]`). Six single-cue shots use it: E14_09, 10, 12,
23, 63, 67 (53 statement shots use word-level or staggered-group
sync). Noted cost, for the parent's awareness: on the 14.9 s single
cue E14_67 the whole statement is on screen from 0.9 s — inherent to
the recorded pattern, not a violation of it.

## S4-f — currency bill cropped leaving a black/grey strip (E14_09 right; E14_14, 33 top)

**REJECTED — measured.** Edge analysis of all nine probes of the
three shots: zero fully-black rows at the top and zero fully-black
columns at the right edge in any probe — the notes cover the frame
throughout their camera moves. The darker bands are the notes' own
engraved borders plus the series vignette: E14_33's final top-20-row
mean luma is 14 (dark, but textured note border — no flat matte row
exists); E14_09's right-edge mean luma (88) is in fact brighter than
its left (58). At sheet scale the dark border reads as a strip; at
full res there is none.

## S4-g — E14_17: start frame completely black; quote text tiny in mid/end

**REJECTED.** The start still is not black: it is the QuoteCard's
dark matte with its gold rule already drawn (mean luma 23.8, vs
24.6/24.9 for mid/final — the start is not darker than the settled
frames in any material way); the quote fades in after the +12f
probe. The settled quote is two lines of italic serif at production
size, fully legible at 1080p, with its attribution ("— J. P. Morgan,
to the Senate committee, as reported in the New York Times ·
February 1895"). Sheet-scale artefact on both limbs.

## S4-h — E14_27: the background coin is dated 1900 (episode timeline 1893–95)

**PROVEN DEFECT — minor (visual anachronism).** The final still
shows the date "1900" in large, legible digits at the centre-bottom
of the frame, on the shot whose narration is "The Treasury paid
gold. And then the note did not die." — the February 1895
redemption passage. The pool record for `photo-gold-eagle`
discloses the fact openly: "…date 1900 legible below the bust…
DATE NOTE: the coin is dated 1900, not 1890s", and passed the asset
as a modern museum photograph of the period TYPE (Liberty Head
$10 eagle, struck 1838–1907). The type is period-correct, the
narration names no coin date, and the credit names no date — no
spoken or printed claim is contradicted. But the specimen's date is
prominently readable on screen, and unlike the 1877 double eagle at
E14_03 (a specimen that could circulate in 1893), a coin struck in
1900 could not exist in the scene the shot illustrates. Reported
for the parent's decision; not fixed here.

## S4-i — chart labels too small/faint (E14_35, 60); donut centre label "158" tiny/low-contrast (E14_49)

**REJECTED — sheet-scale artefact.** At full resolution every
painted label is legible: E14_35 (DualLineChart2) shows "$101.0M"
and "$100M" and its month axis (MAR/APR/AUG/SEP 1893); E14_60
(TimelineChart2) shows all four milestone labels and both band
labels; E14_49 (ShareDonut2) shows the centre "158 / BANKS
SUSPENDED" in gold on the dark hub with a legible legend (RESUMED
86 / RECEIVERS 65 / EXAMINERS 7). The one genuine absence in
E14_35 — the last-point value callouts do not paint — is item G,
already accepted and logged in `scene-sample-record.json`
(DualLineChart2 `frontFrac=1` callouts); it is not a new defect and
is not re-opened here.

## S4-j — E14_76: EndCard subline small/faint

**REJECTED.** At full resolution the subline ("The week America
closed every bank.") is legible italic serif beneath "THE BANK
HOLIDAY"; its smaller size against the title is the EndCard
template's hierarchy (kicker / title / subline), not a contrast
failure.

## Referred observation — E14_02's kicker never renders (from `factual-pass-record.md`)

**PROVEN DEFECT — minor (spec/design-vs-render divergence).** The
kicker "THE CONTRACT · FEBRUARY 8, 1895" is authored in the spec
(`spec.py` S2, `kicker=`) and carried in the shotlist props, and
`design.md` Amendment 15 records "label and kicker unchanged" when
the four static cards were ruled. But the layout manifest emits NO
kicker element for any NumberCard — the only kicker element in the
episode's manifest is the EndCard's "NEXT" — and the renderer
paints manifest elements only. The kicker therefore renders at no
frame of the shot: verified across E14_02's start/mid/final stills
and the master window frames (file 7.42–16.48), and the same
absence holds for the other five kicker-carrying NumberCards (E14_04
"AT THE SIGNING", E14_31 "THE SILVER ACCOUNT · 1890–1893", E14_33
"TREASURY NOTES OF 1890", E14_54 "NEW YORK · SUMMER 1893", E14_70
"ABOVE THE OLD LINE AGAIN" — each checked against its final still /
manifest elements). Nothing false is shown and no claim is lost —
February 8, 1895 is spoken in E14_01 and printed in E14_04's label —
but authored, design-recorded text silently never reaches the
screen: a divergence in the layout layer of exactly the class the
no-silent-downgrade rule exists to catch. Reported for the parent's
decision; not fixed here.

## Summary

Accepted Gate 4 defects from this review: **TWO, both minor** —
S4-h (the 1900-dated eagle at E14_27) and the referred kicker
observation (NumberCard kickers authored but never laid out). Every
other class is rejected on frame evidence or is the recorded design
(groups mode, DocPage full-height presentation, plates over texture
backings, reveal-animation sampling). Sheet 14 returned clean in its
separate review (see Artifact binding).
