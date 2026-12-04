# E14 — video cold review: structured triage (D14/F8)

Review: Gemini video cold review of the joined samples file
e14-samples.mp4 (sha256
aad265de092d71eb03e887adae3f760aeaef6f0cb5b14207c3f9fb14a72997f9),
three 20 s excerpts at 960x540 judged ONLY against the excerpt
map (build/scenes/excerpt-map.md): file 0–20 s = episode
0.000–20.000 (E14_01/02/03); file 20–40 s = episode
226.012–246.012 (E14_35 only); file 40–60 s = episode
625.045–645.045 (E14_73 tail / E14_74 / E14_75). The joins at
file 20 s and file 40 s are sample-construction seams.
Triaged 2026-12-04 by frame verification (frames extracted from
the samples file at the cited times; production-resolution
stills in runtime/e14/scenes/stills/) and by audio verification
against the sealed voice record (accepted take r12, master
sha256 406d86b17a48acd96e25a80e52dfe22417b195308d65fdb951531cfcb3aa5203
== narration_master.wav == the shotlist's master_sha256; the
samples' audio was cut from that master by
build_samples_e14.py, which verifies the hash before cutting).

**Outcome: the one serious finding (A) is disproven — a
reviewer mishearing manufactured by the sample's own seam; the
take is clean and there is NO voice-stage escape. Findings
B–F: no Gate 4 defect. One triage-discovered discrepancy
(item G, found while verifying B) is confirmed against the
template mechanism and referred to the parent as library
programme work. No frame was changed, no fix was applied, and
the still_preflight PASS stands unaltered.**

## A. 00:18–00:20 — "3.5 million ounces of time" — REJECTED (reviewer mishearing; the take says "gold coin")

Settled with audio evidence, in order:

1. **Locked text.** The cue playing at episode 18–20 s is
   E14_003 (episode 16.48–23.44, shot E14_03), locked
   narration.md, Exhibit: "In return, the bankers would
   deliver 3,500,000 ounces of gold coin, at least half of it
   to be drawn from Europe."
2. **Sealed alignment + accepted take's ASR record.**
   narration-alignment.json (narration_sha256 a9e6ceae…, the
   text-lock digest; asr_sha256 e2d6f8db…) times the words:
   "deliver" 17.90–18.28, num<3500000> 18.28–19.46, "ounces"
   19.46–19.80, "of" 19.80–20.02, "gold" 20.02–20.22, "coin,"
   20.22–20.88. The r12 full-take Groq ASR report
   (build/voice/, asr-report.json) records exactly ONE
   deviation at this locus — the established number-folding
   class, locked "3,500,000" heard as "3.5 million" (t=18.28)
   — and its context string reads verbatim: "return, the
   bankers would deliver 3.5 million ounces of gold coin, at".
   The voice audit's zero-genuine-deviation verdict covers
   this locus; there is no "time" in it.
3. **Fresh independent Groq clip pass on the master**
   (episode 16.5–23.5 s, whisper-large-v3, master_sha256
   406d86b1…, derivative_sha256 a4d91d89…): "In return, the
   bankers would deliver 3.5 million ounces of gold coin, at
   least half of it to be drawn from Europe." — verbatim.
4. **Fresh Groq clip pass on the samples file itself**
   (file 14–24 s, master_sha256 aad265de…, derivative_sha256
   a57d4584…): heard "…deliver 3.5 million ounces of dime."
   at the truncated locus — a short-clip ASR garble of the
   cut-off word, matching neither the text nor the reviewer;
   it proves only that short-clip ASR is unreliable at a
   truncated locus. The master clip pass (3) governs.

**Where the reviewer's "time" came from — the seam, proven
from the map and the ASR timings.** The beginning window ends
at episode 20.000, mid-sentence: the last complete word inside
the window is "of" (ends 20.02); "gold" begins at 20.02 and
"coin," at 20.22 — both outside the window. The middle window
opens at episode 226.012, mid-word inside cue E14_043's
"time." (225.94–227.14; "…one dated figure at a time."). The
splice therefore presents "…3.5 million ounces of" + the tail
of "time." as one phrase. The word "time" is real audio — it
belongs to cue E14_043, 206 s later in the episode, not to the
ounces sentence. The episode itself contains no such phrase
and no such error.

## B. 00:20–00:39 — CHART A "no dollar labels along the vertical axis"; narration's "it" antecedent — NOTED-AND-REJECTED as a defect (axis observation factually correct, and it is the template's design); antecedent = excerpt-window artefact

**Which value labels CHART A renders — the precise record.**
CHART A is E14_35 (DualLineChart2, episode 221.905–250.117).
Frame-verified on the samples (file 25 / 32 / 38.5 s) and on
the 1920×1080 start/mid/final stills:

- There is **no y-axis tick scale at all** — DualLineChart2
  carries no axis labels on the vertical axis by design. The
  only axis labels rendered are the four x-axis month labels
  (MAR 1893 · APR 1893 · AUG 1893 · SEP 1893; layout manifest
  registration chart-label 1–4, role "axis-label").
- The value labels rendered are **exactly two point
  callouts**: "$101.0M" at the RESERVE first point (MAR 1893)
  and "$100M" at the THE CUSTOM first point (MAR 1893) —
  crisp at native resolution in the final still (crops
  viewed). No other value text paints at any probed time.
- The remaining spoken values are carried by the narration
  at their bound onsets, per the design (design.md §CHART A;
  A12 per-point anchors in cues 044/045/046): $101,000,000
  (cue 044), $97,011,330 (cue 045), ≈$96,000,000 in August
  1893 and ≈$93,000,000 by September 30 (cue 046). The
  shotlist's valueText on the APR point is data under the
  family's first/peak/last callout discipline (layout.mjs
  requires valueText on first/peak/last points only; RESERVE
  peaks at its first point), not a painted callout.

So the reviewer's literal observation is correct — there are
no dollar labels along the vertical axis — and it describes
the successor family's settled design, not an episode defect:
the scale is anchored by the two first-point callouts and the
values are spoken at their onsets. Recorded here so the
record is precise either way.

**The "it" antecedent.** Cue E14_043 (episode
221.905–227.137) names the antecedent in its first words:
"And the reserve told the story in public, one dated figure
at a time." Cue 044's "In March 1893 it stood at about
$101,000,000" follows immediately. The excerpt window opens
at episode 226.012 — 4.1 s into cue 043, after "the reserve"
was spoken — so a cold viewer dropped into the window meets
"it" before its naming. In the episode the antecedent is
intact and adjacent. A comprehension point about locked,
red-teamed narration text, manufactured by the window;
noted-and-rejected.

## G. Triage-discovered — CHART A's last-point callouts never render — CONFIRMED render-vs-design discrepancy (NOT a reviewer finding; referred to the parent)

Found while verifying B. Design amendment (design.md,
amendment 16 block) records: "CHART A's last points gain
their valueText callouts ($93.0M / $100M — the first/peak/last
rule)." The layout manifest does carry them
(preflight-work/manifest.json, E14_35 chart element
callouts[1] "$93.0M" at (1726, 828), callouts[2] "RESERVE"
series name, callouts[4] "$100M" at (1733, 271), callouts[5]
"THE CUSTOM" — all with dl2 frontFrac = 1). They can never
paint: templates.tsx (DualLineChart2 callout branch) computes
a callout's opacity as baseO × clamp((prog − frontFrac)/0.05)
with prog = u (the series carry no binding window: manifest
series win = null), and u is springProgress of a value clamped
to [0, 1] — so at frontFrac = 1 the opacity is clamp((u−1)/0.05)
= 0 at every frame. Frame proof: the final still (shot end
−13 frames, episode ≈249.7, long after the draw completes at
shot-local frame 635 ≈ episode 243.1) shows the SEP 1893
points bare — native-resolution crop of (1600–1920 × 760–920)
viewed: the gold endpoint ring with no "$93.0M" and no
"RESERVE"; the samples frames at file 32 / 38.5 s agree.

This is a template-mechanism defect (the M5 mechanism of
fix-design v2), not an E14 assembly error: the layout and the
preflight treat the manifest callouts as present, and no
check compares a frontFrac-1 callout's renderability against
rendered frames. The chart as rendered still carries its
title, both series, both first-point anchors and the spoken
figures at their onsets, so the episode's evidence chain is
unaffected; but the design record promises two callouts the
render cannot produce. Disposition is the parent's — the
root fix (a callout whose frontFrac is 1 must reach opacity
inside the draw window) belongs to a future library version
through lab screening, not a mid-episode edit. Recorded in
the friction log (both copies) with this evidence.

## C. 00:39–00:41 — narration "clipped/stitched" from "August 1893" into "reserve in statute" — REJECTED (sample-construction seam artefact)

The cited span straddles the file-40 s seam. On the episode
side of the seam: cue E14_046 (episode 239.897–250.117) is
one continuous sentence — "It kept falling while Congress
debated the repeal — about $96,000,000 in August 1893, about
$93,000,000 by September 30." The middle window cuts it at
episode 246.012. On the end side: cue E14_115 (episode
620.761–630.101) is one continuous sentence — "In 1900, the
law finally did what custom never could, and set a gold
reserve in statute: $150,000,000, in gold coin and bullion."
The end window opens at episode 625.045, mid-cue; the
accepted take's ASR word timings show the phrase unbroken
("…set" 624.52, "a gold reserve" 624.62–625.2, "in" 625.2,
"statute," 625.44, "$150" ≈625.5, "million" 627.3, "in gold
coin and bullion" 627.72–629.18). In the episode, the legal
document (E14_73) comes on at episode 618.461 under cue
E14_114, 2.3 s BEFORE cue 115 begins, and the $150,000,000
figure is spoken over the page inside the same cue — there
is no cut and no stitch at either locus. The "stitched"
impression is the seam joining two unrelated mid-sentence
points 379 s apart. Rejected per the seam rule.

## D. 00:40–00:44 — Gold Standard Act page "unreadable wall of text"; 1900 introduced mid-story — NOTED-AND-REJECTED (DocPage evidence role by design; the 1900 turn is the locked Echo text)

Frame-verified (samples frame at file 43 s = episode
628.045): E14_73 is a DocPage over doc-gold-standard-act with
a push-in; the framed page is the Gold Standard Act itself
(31 Stat. 45; credit line in frame), captioned "THE GOLD
STANDARD ACT · 1900". The page's own text is the evidence —
the §8 reserve passage is legible in the frame ("…the gold
coin and bullion in the reserve fund… shall not exceed the
maximum sum of one hundred and fifty million dollars"). A
DocPage is framed as a document, not typeset to be read line
by line; this one ships unbanded under the recorded
band_none verdict (bands-plan.md: the spoken passage is
carried by the framed page itself; the frozen line measurer
cannot ground a derived band on this scan). The "1900
mid-story" point is a comprehension opinion about the locked
narration: cue E14_115 is the Echo section's closing turn
("The lessons were written down the slow way. In 1900, the
law finally did what custom never could…"), written and
red-teamed at Gate 2. Not a Gate 4 defect.

## E. 00:45–00:49 — statement banner across the middle of the $20 note "partially obscuring the denomination" — REJECTED on the frames

Frame-verified (samples frame at file 48.5 s = episode
633.5): the shot is E14_74 (KineticStatement, episode
630.101–634.721) over photo-greenback-2 — the $20 United
States Note, Series of 1880 (pool identity as viewed). The
statement plate sits on the shot's recorded zone ("center")
and covers the note's central medallion — that much of the
description is accurate — but the denomination is NOT
obscured: "Twenty Dollars" reads in full at bottom centre,
"LEGAL TENDER FOR TWENTY DOLLARS" along the top, "SERIES OF
1880" at top left and the Hamilton portrait at left all sit
clear of the plate. The plate is the shot's designed
statement treatment (the statement is the shot's content;
plate placement is the measured-zone class adjudicated in
the stills triage, class 7). The finding's load-bearing claim
— the denomination is obscured — is disproven by the frame.

## F. 00:50–00:59 — "long static Cash Room shot"; title card "pops up at 00:50, late for a topic title" — NOTED-AND-REJECTED (Echo closing card by design; the shot is not static)

Frame-verified (samples frames at file 50.5 / 55 / 59 s):
E14_75 (PhotoCard, episode 634.721–645.05) over
photo-cash-room. The card "A PROMISE WITH A NUMBER ON IT /
THE PANIC OF 1893" is the shot's own card (shotlist props:
card title + subline, anchor "top", reveal [0.35, 1.05]
shot-relative) — it appears at file ≈50.1–50.8 because the
shot begins at file 49.67; it is not late for anything. It
is the Echo section's closing title card, carrying the
episode's final cue (E14_118, the closing line the reviewer
itself praised) — an end card, not an opening topic title.
The shot is not static: the framing at file 50.5 vs file 59
differs visibly (the recorded camera move across the shot's
focal (0.62, 0.47) — the later frame is pushed in and
shifted, the ceiling beam entering at top). A single
photograph held under the closing line for the shot's
10.33 s is the designed Echo treatment. Noted-and-rejected.

## Positives — recorded, no action

Opening hook; the $62,315,400 callout over the 1895 report
page (E14_02, file ≈8–16 s); source credits; the chart's
drop; the closing line. Reviewer-confirmed strengths of the
sealed design; nothing to triage.

## Fixes applied

None. No reviewer finding survived verification as a Gate 4
defect, so no frame was re-rendered and still_preflight was
not re-run; its recorded PASS (build/scenes/preflight-record.json,
pack_sha256 766e2f9d…) remains the standing verdict. Two items
are referred, not fixed: item G (the frontFrac-1 callout
mechanism) to the parent as library programme work, and the
sample-window cutting note (finding A's seam) to future
sample builds via the friction log — sample windows should
be cut at cue boundaries so a window cannot end mid-sentence
and splice into the next window's mid-word opening.

This file is the video half of the cold_review evidence for
the scene_sample record (triage_ref); the stills half is
build/scenes/stills-triage.md.

---

# Addenda at Gate 4 close (2026-12-04)

## G — disposition: ACCEPTED-AND-LOGGED (accept-and-log; no design-level remedy exists)

Item G's disposition, deferred to the parent in the section
above, is settled here as accept-and-log, on evidence gathered
at the close:

**(1) The 0.97 remedy is not available at design level.**
frontFrac is not an authoring input. layout.mjs (the
DualLineChart2 layout builder) computes it at line 2469 as
`round2(cum[i] / acc)` — the point's cumulative arc-length
fraction along its own series; for the last point cum[n−1]
is identically acc, so frontFrac is identically 1, whatever
the geometry. The point grammar the builder reads carries
only label / value / valueText (callout construction over
indices {0, peak, n−1}); no frontFrac, callout-timing or
reveal field exists in the shotlist, the scene spec or the
shotlist builder (grep-negative across shotlist.json,
build/scenes/spec.py, build/scenes/build_shotlist.py).
Setting a reachable fraction would require editing the
frozen library (barred mid-episode; the root fix is already
queued in the programme via the friction log) or adding a
fabricated trailing data point so SEP is no longer last
(barred by the verified record: the chart's window ends at
SEP 1893 and the locked narration speaks exactly the four
recorded points). The binding-window variant changes
nothing: with a series win, templates.tsx computes prog as
window progress, still clamped to [0, 1], so a frontFrac-1
callout's opacity is clamp((prog − 1)/0.05) = 0 at every
frame either way. E14_35's series carry win = null, so
prog = u; the conclusion is the same.

**(2) No adjacent treatment already carries the value.**
A shotlist-wide search for the SEP figure as display text
finds exactly one occurrence: E14_35's own valueText
("$93.0M"). Cue 046 — the cue that speaks "about $93,000,000
by September 30" — plays inside E14_35 itself, over the bare
SEP points (final-still proof in section G). The following
shot, E14_36 (cue 047, KineticStatement: "Cleveland wrote
that the decline itself was the danger."), carries no
figure, and no NumberCard anywhere in the episode displays
the SEP value. The honest-carrier test fails.

**(3) Accept-and-log.** The narration states both SEP
values at their bound onsets (cue 046 for the reserve's
≈$93,000,000; THE CUSTOM's $100M is the flat line anchored
by its painted first-point callout "$100M"); the chart's
title, both series and both first-point callouts paint; the
end callouts and both series names are blocked by the named
library defect (DualLineChart2 M5: a frontFrac-1 callout can
never reach opacity), whose root fix belongs to a future
library version through lab screening (friction log,
2026-12-04). The design record's promise (amendment 16) is
therefore met in speech and in the chart's anchors, and
unmet only in the two end labels the mechanism cannot
paint; the episode's evidence chain is unaffected. No frame
was re-rendered for item G, so the samples file is
byte-identical to the file both cold-review routes reviewed
(sha256 aad265de…), and the reviews stand as reviewed.

## ChatGPT route — video cold review of the same file (second route)

Review: ChatGPT web (visual only) on e14-samples.mp4
(sha256 aad265de…), the same three windows against the same
excerpt map. Frame-verified at Gate 4 close (frames extracted
from the samples file at the cited times; blackdetect re-run
at the most sensitive setting, d=0.1, pix_th=0.10). Outcome:
no finding survives as a new Gate 4 defect; the one point of
substance (the chart's unexplained series) is item G, already
confirmed and dispositioned above.

### CG-1. Opening ~1 s "essentially black" — REJECTED on the frames

blackdetect over the whole file at d=0.1 finds exactly one
black stretch: 0.021–0.121 s (0.1 s — the fade head). Frames
at file 0.2 / 0.5 / 1.0 s show the Cleveland portrait present
from the fade (dim at 0.2 s, full at 0.5 s, credit line in
frame) and the statement already revealing word by word
("On February 8," at 1.0 s). There is no ~1 s black opening;
the claim is disproven by the frames and the detector.

### CG-2. Text reveal "feels mechanical" — NOTED-AND-REJECTED

The word-by-word reveal is the frozen KineticStatement
grammar, timed to the spoken words (the preflight word-sync
layer PASSes on every statement shot). "Mechanical" is a
taste description of the series' settled typography, not a
defect claim with evidence.

### CG-3. $62,315,400 plate covers much of the document; holds ~9 s — NOTED-AND-REJECTED

Frame at file 10.0 s: E14_02's NumberCard plate sits centre
over the AR 1895 page; the page's text remains framed and
legible around the plate and the credit line is in frame.
The plate is the shot's content — cue E14_002 states the
figure and the card is its Exhibit treatment (the Gemini
route recorded this same treatment as a positive). The
~9 s is exactly the cue's own span (episode 7.42–16.48 =
9.06 s): the hold is the narration's duration, not a stall.
The card is one of the four static NumberCards of design
amendment 15 — known/recorded in the stills triage (class
8), not a new finding.

### CG-4. Coin sentence "feels incomplete" at the window edge — REJECTED (window artefact)

The beginning window ends at episode 20.000, mid-sentence:
cue E14_003 runs episode 16.48–23.44 and its sentence
completes at 23.44 in the episode and in the sealed take
(the voice audit covers the locus; see Finding A for the
same seam). A sample window's edge is not an episode cut.

### CG-5. CHART section — length, label size, unexplained series, busy background — NOTED-AND-REJECTED, with the series point ACCEPTED as item G

- Length: the window shows 20 s of one whole shot (E14_35,
  episode 221.905–250.117, 28.21 s, four bound cues
  043–046). A window's length is not episode pacing.
- Label size: judged on the 960×540 sample encode. The
  production stills at 1920×1080 were verified crisp at
  native resolution (section B); readability is judged on
  the 1080p stills (D14), the samples being 540p by rule
  (D12).
- Unexplained series: the one substantive point — it is
  item G. The series names RESERVE / THE CUSTOM are among
  the frontFrac-1 labels that never paint; the narration
  names the reserve at cue 043 and the custom is the
  regarded $100,000,000 line of the text. Confirmed,
  dispositioned at item G above; no new defect.
- Busy table background: the backing is doc-ar1894-reserve
  — the Treasury reserve table itself — used as texture
  under the frosted chart plate by recorded design
  (design.md §CHART A; the shot's band_none entry; the
  manifest's chart-plate, plate: true). The chart geometry
  sits on the frosted plate, not on raw table text.

### CG-6. Gold Standard Act page "static, with black side space" — NOTED-AND-REJECTED

The same shot as Finding D (E14_73). Frames at file 41.5 /
43.0 s: the statute page is framed on the series' dark
ground, the credit line ("Gold Standard Act · 31 Stat. 45")
occupying the left band, and the caption plate ("THE GOLD
STANDARD ACT · 1900") arrives inside the window — the shot
carries the recorded push-in (Finding D's frame
verification across the full shot). The side space is the
credited ground of the DocPage framing, not an error; a
DocPage is evidence framing, not a full-bleed photograph.

### CG-7. Bill plate covers the central design — REJECTED on the frames

The same class as Finding E (E14_74). Frames at file 45.5 /
48.5 s: the statement plate crosses the $20 note's central
medallion — the designed statement treatment, the statement
being the shot's content — while "Twenty Dollars", "LEGAL
TENDER FOR TWENTY DOLLARS", "SERIES OF 1880" and the
Hamilton portrait all sit clear and legible. The
load-bearing claim (the design/denomination obscured) is
disproven by the frames.

### CG-8. Cash Room — "static"; heading repeats the spoken promise line; plate area empty at 0:50 — REJECTED / NOTED-AND-REJECTED

- Static: REJECTED. The framing at file 49.9 vs 50.6 s
  already differs, and Finding F's frames (50.5 / 55 / 59 s)
  show the recorded camera move across the shot's focal
  (0.62, 0.47) — the later frame is pushed in and shifted.
- Heading repeats the promise line: NOTED-AND-REJECTED.
  The card "A PROMISE WITH A NUMBER ON IT / THE PANIC OF
  1893" is the Echo closing title card — the episode's own
  title card arriving with the final cue (Finding F). An
  end card carrying the episode's title is the format, not
  a redundancy defect.
- Plate area empty at 0:50: REJECTED as a defect. The
  card's recorded reveal is shot-relative [0.35, 1.05] s and
  the shot begins at file 49.67 s: at file 49.9 s the
  photograph plays clean (its credit fading in) and by file
  50.6 s the card is fully present. The ~0.7 s of clean
  photograph is the reveal timing working as recorded;
  before the card there is no plate waiting for content —
  the photograph is the content.

### CG-9. Printed source URLs (civilwaref.blogspot.com, picryl.com, …) — REJECTED (reviewer fabrication)

No such URL appears anywhere in the packet, the pool or the
on-screen credits. The episode's sources are the recorded
pool assets with their credits in frame (Library of
Congress; U.S. Treasury Annual Reports; National
Numismatic Collection; 31 Stat. 45). Provenance invented by
the reviewer is a reviewer defect; the production cites
none of it.

## Fixes applied at Gate 4 close

None. No ChatGPT finding survived verification as a Gate 4
defect, and item G's remedy does not exist at design level
(disposition above), so no frame was re-rendered, the
samples file stands byte-identical to the reviewed file
(sha256 aad265de…), and the still_preflight PASS
(build/scenes/preflight-record.json, pack_sha256 766e2f9d…)
remains the standing verdict. This file, with both routes
triaged, is the cold_review evidence for the scene_sample
record.
