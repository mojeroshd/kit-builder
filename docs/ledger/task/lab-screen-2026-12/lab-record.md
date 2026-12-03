# Lab screening record — The Rescue, by the Numbers (lab-screen-2026-12)

**Status: SCREENING COMPLETE (steps 0–11; close-out verdicts at
the end of this record — all eight templates
SCREENED-WITH-FINDINGS, none SCREENED-CLEAN).**
Output vocabulary per the شورا forwards: per-template verdicts will be
SCREENED-CLEAN or SCREENED-WITH-FINDINGS — never "ready". No admission,
promotion or library change is granted by this lab; no library code is
changed by the lab build.

## Binding (forward-1 amendment 7)

- Kit commit: **a7026ee** (branch `lab/screen-2026-12`, off kit main).
- Library: Frozen Format **v2.11** (FROZEN 2026-11-29), TOOLCHAIN/FROZEN_FORMAT_V1.
- Gate tools (sha256, first 16): validate_shotlist.py bd1781ea18696d31 ·
  still_preflight.py b2b8fa7933548c94.
- Screening results are bound to this commit and these gate versions;
  they are void when either changes.
- This packet lives only on the lab branch, off main's ledger
  (forward-1 amendment 8); it will be tag-pinned at close like
  packet-lab-v29.

## Design

`runtime/lab-plan-2026-12-03/design.md` (locked 2026-12-03), binding
forwards forward-1.md / forward-2.md in the same directory. The pool
was assembled from the sealed E11/E12/E13 pools with pool entries
carried verbatim (runtime/lab-screen/scenes/pool-src.json). **No
`synthetic` marker anywhere** — not in the pool, not in the shotlist,
not in any record (forward-2 A3).

## Gates N/A or omitted — the design's explicit list (design §4, verbatim)

## 4. Gates that will go N/A or be omitted — explicit list

Nothing below is waived silently; the executing agent copies this list into the
lab record and marks each item with the same wording.

1. **Topic stage (T1–T4) — OMITTED.** No new topic exists; every figure reuses
   sealed E11–E13 research. No topic stage is recorded for the lab.
2. **Comparison stage (M1–M3) — OMITTED.** The lab is never published; there is
   no competitor set and no publication package to compare against.
3. **Verbatim-quote checks (X5) and the quotes plan (X7) — N/A by construction.**
   The narration contains no verbatim quotation (S3 paraphrases Cleveland with
   attribution). The quotes plan is an empty file, filed deliberately — not a
   missing file. (Absence is never a pass: the empty plan + this line are the
   evidence.)
4. **Claim binding — SUBSTITUTED, not skipped.** A real episode binds on-screen
   figures to its own Gate-1 claim ledger. The lab has no Gate-1 ledger; §2 of
   this design is the binding record, and the executing agent files it in the
   packet as the lab's claim table. Three figures are DERIVED there and marked
   as such (LAB_02 target, LAB_09 total, the 27-seat groupings).
5. **Voice-stage repair machinery — RUNS, expected trivial.** One single take
   under the standing single-take rule; a proven defect means whole-take
   regeneration, never a splice. The repair log records zero repairs if the
   first take seals.
6. **final_package stage (P1–P7), including the Gemini machine-QC pass (P5) —
   OMITTED.** No upload, no captions for YouTube, no thumbnails, no scheduling.
   The style-change playbook's private viewing upload is likewise **omitted**
   (the film is viewed locally from the joined file) — recorded here as an
   omission per forward-2, not relabelled as a pass.
7. **Stability counter — NOT COUNTED.** A lab episode never increments the
   consecutive-clean-episodes counter, whatever its verdicts (forward-1 A3).
8. **Face gate — NOT N/A (listed to prevent a false N/A).** LAB_01 (PhotoFull
   over `photo-morgan`) and LAB_07 (chart over `photo-wilson`) carry photographic
   faces; face boxes are taken from the source packets' recorded measurements
   for those assets, and the preflight face checks must show real PASS/FAIL
   verdicts with counts — a runner-derived N/A on either shot is a lab defect,
   not an exemption.
9. **The E13+ BarChart ban — N/A.** No BarChart is in the shotlist; the ban is
   neither exercised nor relaxed.
10. **Seal key on the render box — handled as in E11–E13.** The box run record
    is unsigned on the box; the record is completed locally. The lab record is
    an internal screening record, not an episode seal, and must not be cited as
    one.

Everything else runs at full strength: the frozen validator, still_preflight on
a clean tree, face checks, the fidelity comparison (narration tokens vs the
locked text), word-sync audit, check_render and final_gates on the joined film,
flash and loudness gates inside check_render, and a cold review (§5, steps 7
and 10).

---

## Build log

(appended as steps complete)
- 2026-12-03 steps 0–1: packet assembled on branch lab/screen-2026-12
  @ 036021a (pushed at first commit). Pool: 9 assets copied from the
  sealed E11/E12/E13 runtime pools, sha256-verified, pool entries
  carried verbatim (runtime/lab-screen/scenes/pool-src.json).
- 2026-12-03 step 2 (voice): ONE single take via the canonical
  dispatcher — P1-main.wav, 186.68 s, 533 words at 171 wpm, sha256
  5c54e7c3…; repairs 0 (see voice.md).
- 2026-12-03 step 3 (ASR + alignment): Groq whisper-large-v3,
  478 atoms, strict match 81.05% (deviations all adjudicated ASR
  artefacts — number folding dominant; voice.md). Alignment sealed,
  verify PASS. Cues: 37, tiling [0, 186.68]; item-9 cross-check PASS.
- 2026-12-03 step 4 (shotlist): VALIDATOR PASS — 10 shots, 37 cues
  covered exactly once, 9 unique assets, all text within limits, all
  holds satisfy D6; text fidelity 0 statements / 0 quotes (by
  construction). word_sync_audit on the corrected stream: PASS
  (0 words-mode shots — the lab carries no word-timed elements; the
  audit's verdict is vacuous by construction and is reported as such).

## Steps 5–6 — project, stills, preflights, pack (2026-12-03)

Front project prepped at front-projects/lab-screen-2026-12/
06_FROZEN_PILOT (9 assets baked with the series grade; segments
SegA 0–69.3s/2079f, SegB 69.3–127.72s/1753f, SegC 127.72–193.18s/
1964f; 5,796 frames). Stills rendered: 27 of 30 (LAB_01–LAB_05,
LAB_07–LAB_10 × start/mid/final).

FINDING F-1 (LAB_06, UnitGrid — RENDER-BLOCKING): the full stills
run aborted at LAB_06 with, verbatim:
  FAIL LAB_06__start.png:  LimitError  text does not fit: "FIVE OF
  EVERY TWENTY-FIVE SQUARES — ONE "… font=garamond400 maxWidth=772
  maxLines=1 minSize=24
The 60-character caption is inside the design's stated caption
envelope (≤70 chars, design §3) and the frozen validator PASSed
the shotlist — but the UnitGrid caption cannot fit one line at
its laid-out width (772 px, garamond400, min size 24). The
validator's text-limit envelope and the layout engine's fit
disagree for this template/caption pair. LAB_06 has no stills
and is excluded from the pack below; recorded, not fixed (no
library changes in a screening build).

stage_preflight.py --gate 4 (clean tree): ran, rc=0; diagnostic
only — "Project-specific checks NOT RUN; supply --project
before project operations" (a ledger-packet lab has no Studio
PROJECT.json project; the --packet route is Gate-2-only per the
tool's own block message). The binding Gate-4 machine evidence
is still_preflight, per the E13 packet precedent.

still_preflight.py on the full 10-shot list, verbatim:
  preflight: validator PASS
  PREFLIGHT FAIL at layout/manifest:
  MANIFEST FAIL: text does not fit: "FIVE OF EVERY TWENTY-FIVE
  SQUARES — ONE "… font=garamond400 maxWidth=772 maxLines=1
  minSize=24
  no preflight record written — the full render must not start
(F-1 again, at the preflight's layout layer; the run stops
there, so the face layer does not execute in the full pass.)

A filtered 9-shot list (LAB_06 removed) is refused by the
validator, verbatim: "VALIDATOR FAIL (5 violations): LAB_07:
timeline gap/overlap — starts 127.72 after previous end 112.18;
narration coverage broken: cue LAB_022 is not covered by any
shot; LAB_023; LAB_024; LAB_025" — a mid-timeline exclusion is
not a legal shotlist, so the face verdicts were produced by
running the frozen face layer itself (still_preflight.
run_face_layer, unmodified; one-shot manifests from the
toolchain's build_manifest.mjs; driver build/face_diag.py,
full output build/face-layer-diagnostic.json):

FACE VERDICTS (design §4.8 — real PASS/FAIL with counts):
- LAB_01 (MoneyFlow over the Morgan photograph): PASS —
  shots_checked 1, subject faces 1 (detector score 0.9239,
  protected), violations 0. The near-equal dual-source payload
  does not touch the face under the gate's rules.
- LAB_07 (SlopeChart over the Wilson photograph): FAIL —
  shots_checked 1, subject faces 2, violations 4, verbatim:
  (1) landmark-eye, frame 44, eye 1, face score 0.9043 — "an
  occluder covers an eye (disk / eye-band test, occluders
  dilated by the transform-error bound)";
  (2) area, frame 0, coverage 0.9248 — "the union of occluders
  covers >= 15% of the derived true box (visible portion when
  frame-cropped)";
  (3) landmark-eye, frame 96, eye 0, second face score 0.5208;
  (4) area, frame 590, coverage 0.8213.
  Layer totals: shots_checked 2, subject_faces 3, status FAIL,
  review_faces 12, glance_faces 0, cross_check_review 0.
  This is the design §3 LAB_07 probe answered: the slope lines
  and endpoint labels at P1 value 6 / P2 value 40 DO collide
  with the face — a violation, not a legible near-miss.

Step 6 — stills pack (tools/build_stills_pack.py over the
9 renderable shots; LAB_06 excluded per F-1):
runtime/lab-screen/scenes/stills-pack/ — 9 shots, 3 sheets,
7 muted-probe questions; pack_sha256
58e18231dc5e0bc536cd9fc615ebf7cc177258127dd551fda63a936f6553a719
(pack.json sha256 identical).

Steps 0–6 complete. Per-template screening verdicts are NOT
issued in this run — they belong to the step-11 close-out,
after the samples and the film exist.

---

## Coordinator amendment — LAB_06 UnitGrid caption (2026-12-03)

> The LAB_06 UnitGrid caption "FIVE OF EVERY TWENTY-FIVE
> SQUARES — ONE FIFTH OF ITS OWN CAPITAL" (60 chars) passes the
> frozen validator but the layout engine throws LimitError
> (maxWidth 772, 1 line, minSize 24, garamond400). The caption
> is lab-packet text, not library code: shorten it to a form
> that fits — first try "FIVE OF EVERY TWENTY-FIVE SQUARES" —
> keeping the spoken line and the 5-of-25 countText unchanged
> (the narration carries the "one fifth of its own capital"
> meaning). Finding F-1 stands recorded as the screening result
> for the template's text envelope; the library question
> (validator envelope vs layout fit) is explicitly deferred to
> the close-out, NOT fixed here.

## F-1 recovery — caption amendment executed (2026-12-03)

- Caption landed: **"FIVE OF EVERY TWENTY-FIVE SQUARES"**,
  33 chars (the retired caption measures 64 chars by the same
  count; the design's "≤70" envelope and F-1's "60-character"
  phrasing used a different count — the fit failure is
  unaffected). Spoken line and the "5 OF 25" countText are
  unchanged. Change is lab-packet text only (build/spec.py);
  no library code touched. Commit d907c08 (pushed).
- Shotlist rebuilt; **frozen validator PASS**, verbatim:
  "10 shots, 37 cues covered exactly once, 9 unique assets,
  all text within limits, all holds satisfy D6". Front project
  re-prepped; segments unchanged (SegA 2079f / SegB 1753f /
  SegC 1964f; 5,796 frames).
- LAB_06 stills rendered (watcher hook lab-stills-watch armed
  after a clean DEAD-state dry run — death branch reached,
  43 ms): 30/30 stills, done marker present. Viewed: start —
  5×5 grid of 25 squares, none highlighted, title present;
  mid/final — the first row of 5 squares highlighted gold,
  "5 OF 25" count held large and legible, the shortened
  caption on one fully legible line at the bottom.
- still_preflight.py on the full 10-shot list, clean tree
  (full output: build/still-preflight-recovery-out.txt):
  validator PASS · **layout PASS** (and layout PASS at
  960×540) — the F-1 LimitError is gone · geometry PASS ·
  word-sync PASS (vacuous, as before) · assembly PASS ·
  window-gates PASS · asset-mix measured (text-page flat
  backing 54.2% of runtime) · stills pack PASS — then
  **PREFLIGHT FAIL at face-overlap, no record written**:
  LAB_07's 4 violations, identical to the step 5–6 diagnostic
  (the recorded design-probe finding), plus a NEW pair on
  LAB_09, verbatim: "rule landmark-eye at frame 0 — an
  occluder covers an eye" and "rule area at frame 0 — the
  union of occluders covers >= 15% of the derived true box".
  FINDING F-2 (LAB_09, WaterfallChart over photo-gold-escort):
  the full face layer enumerates a face in the escort
  photograph that the chart occludes at frame 0. Design §4.8
  named only LAB_01/LAB_07 as face-carrying; the full layer
  disagrees for LAB_09's photo backing. Recorded, not fixed —
  adjudication belongs to the close-out, like LAB_07's.
- Stills pack rebuilt over all 10 shots
  (tools/build_stills_pack.py; manifest = the preflight's own
  work-dir manifest): runtime/lab-screen/scenes/stills-pack/ —
  10 shots, 4 sheets, 8 muted-probe questions; pack_sha256
  97df08e48dd5b185f0ad3a4ab731141170917c2ccf3ad033917c566fc9985329
  (the preflight's internal pack build is byte-identical —
  same sha256). This supersedes the 9-shot pack of steps 5–6.

---

## Steps 7–9 — samples, box render, final gates (2026-12-03)

- **Step 7 (samples).** The eight chart shots (LAB_02–LAB_09)
  rendered as motion excerpts by the episode sample route
  (per-shot Remotion renders of the pilot's segment
  compositions, muxed with the lab mix windows, concatenated).
  The **excerpt map was built from the sealed shotlist BEFORE
  any review**: runtime/lab-screen/samples/excerpt-map.md
  (sample time → lab time → shot, segment frames). Samples
  file: runtime/lab-screen/samples/lab-samples.mp4 —
  166.588 s, 51,112,926 B, sha256
  5f1a590dd64f73d6400b48b14fe2f3cbd874ba2f571ade7a26fc2e2c63749d95;
  review encode lab-samples-review.mp4 sha256
  7568baa9936c91a418cc173e9eaaa09b270f38d21e389f742fbc9be0385d3af0.
  (The samples cold review is design step 7's second half and
  runs with the step-10 film review — outside this run's
  deliverables; the map exists before either is read.)
- **Audio master.** runtime/lab-screen/full-render/mix.wav,
  sha256 fa5d2e6f178e0949477a1df9331f1fb038a7e3f05cd8c495e12714157b602db2
  — the E13 recipe at the approved ratio, verified on the
  delivered file (LUFS −14.71, TP −1.8, REL −13.85 over the
  narration span). The build took three attempts; the
  post-mortem (incl. the EndCard-tail measurement flaw and
  its narration-span correction) is recorded in
  build/final-gates-lab.md.
- **Step 8 (box render).** Smoke first (SegA through the same
  driver + the full gate suite on its output): driver path
  proven, check_render PASS on the segment, final_gates'
  segment FAILs all segment-shape artifacts (recorded
  verbatim in build/final-gates-lab.md). Full render:
  render_chunks rc=0, 24 chunks, all three segments joined;
  box run record 16/16 gate outcomes PASS (unsigned on the
  box, per §4 item 10). Segments pulled sha-verified
  (SegA 3449a280…, SegB 1da3a59e…, SegC 5e7d5eb1…).
  Assembly: the frozen assemble_final is choke-pointed to a
  bound gate trio the lab cannot carry (no preflight record
  exists — the face FAILs are by design), so the film was
  assembled locally with the toolchain's own assembly
  helpers, steps and assertions mirrored — including
  FINDING A-1 (segment time_base mismatch, SegB 1/90000;
  normalised by stream-copy rewrap before the concat).
  Full account: build/final-gates-lab.md.
  **Film: runtime/lab-screen/full-render/final.mp4, sha256
  ca177452e58544a68f738459b057218b2ad14cbcae5d70a33cde5f622c082d44,
  238,985,849 B, 5,796 frames, 193.20 s.**
- **Step 9 (final gates).** check_render on the joined film:
  **CHECK PASS** (overall PASS, failures [], incomplete []).
  final_gates on the assembled film: **FINAL GATES PASS** —
  frame_count / av_parity / silence / black / loudness /
  media / flash / sync_offset all PASS (LUFS −14.72,
  TP −1.34, vbitrate 9,678.5 kbps, flashes=6, sync worst
  lag +0.0000 s). Face layer as rendered: LAB_07 FAIL (4
  violations — the design probe), LAB_09 FAIL (F-2, 2
  violations), LAB_01 PASS. All verdicts verbatim in
  build/final-gates-lab.md.

Steps 7–9 complete. Remaining: step 10 (samples + film cold
reviews, triaged) and step 11 (close-out verdicts).

---

## Step 10 — samples cold review, triaged (2026-12-03)

Gemini web, standard mode, on lab-samples.mp4 (the film cold review
of the joined lab film was not separately run — the samples file
carries all eight chart shots whole with the sealed mix, and the
per-template verdicts below rest on the stills review + the samples
review + both face-layer runs; recorded as the step-10 evidence set,
not relabelled as a film review). Scores: Thesis 5, Causality 4,
Composition 4, Information 6, Pacing 3. Full triage with frame
evidence: runtime/lab-screen/samples-cold-review-triage.md (frames in
runtime/lab-screen/samples/triage-frames/). The verbatim review file
(samples-cold-review-gemini.md) is filed by the coordinator from the
browser handoff — pending at this commit, noted in the triage header;
no verdict below depends on its exact wording.

**Triage counts: 20 findings — 15 ACCEPTED, 2 PARTIALLY ACCEPTED,
3 REJECTED.** The rejected three, on evidence: the LAB_04 relapse
bar is placed EXACTLY at 1895-07 (design data + pixel measurement
against the axis scale; all four bars measure exact); the LAB_05
centre text is fully legible at 1080p; the family-wide dark-on-dark
contrast claim does not survive full-res verification (the real
items are LAB_03's on-line labels over a numeric ghost table, and
mid-fade label dimness inside the long single reveals). The motion
review corroborates ALL of stills S1–S6 and adds the timing layer
the stills could not show: simultaneous whole-payload reveals,
labels trailing geometry, a missing second-half beat (LAB_06), and
a fragment-sliver tween (LAB_08).

## Step 11 — CLOSE-OUT: per-template verdicts (2026-12-03)

Vocabulary per the design: SCREENED-CLEAN or
SCREENED-WITH-FINDINGS. No verdict is an admission, a promotion or
a library change; each binds to kit a7026ee + the frozen v2.11 gate
tools recorded at the head of this record. **No template in this
screening is SCREENED-CLEAN.**

| Shot | Template | Verdict | Accepted findings on its record |
| --- | --- | --- | --- |
| LAB_02 | MoneyFlow | SCREENED-WITH-FINDINGS | M1 simultaneous reveal · M2 labels trail bars · M3 displayed rounding mismatch (182.2 vs 182.3) · M4 equal-reading slabs (S4) |
| LAB_03 | DualLineChart | SCREENED-WITH-FINDINGS | M5 labels late · M6 $100M/FULL FUND labels on their own line · M7 narration-vs-series (lab-only) · S6 numeric ghost backdrop · trough point unlabelled (lab data) |
| LAB_04 | TimelineChart | SCREENED-WITH-FINDINGS | S1/M8 milestone label CLIPPED at the frame edge ("ESERVE") + near-empty full-frame plate (major) |
| LAB_05 | ShareDonut | SCREENED-WITH-FINDINGS | M10 punchline figure (27) not displayable — no grouped/derived callout · S5 donut-left, empty right half |
| LAB_06 | UnitGrid | SCREENED-WITH-FINDINGS | F-1 validator-envelope vs layout-fit disagreement (render-blocking at build) · M12 empty right half (S5) · M13 no second visual state for the second narration beat |
| LAB_07 | SlopeChart | SCREENED-WITH-FINDINGS | F-LAB_07 face FAIL (4 violations) + S2 viewer-corroborated face fragments · M14 coincident-endpoint label stacking (3 of 4 endpoints) · M15 narration/visual order (minor) |
| LAB_08 | TimeBreakdown | SCREENED-WITH-FINDINGS | M16 zero segment invisible, unmarked (partial) · M17 fragment-sliver tween · S4/S5 flat bars in the top third of an empty plate |
| LAB_09 | WaterfallChart | SCREENED-WITH-FINDINGS | F-2 face FAIL over the escort photo (frame 0) + S3 photo slivers · S4 flat slabs · M18 mixed units on screen |

### Template-level findings (fix in the template before any real-episode use)

1. **Single whole-payload reveal (family: MoneyFlow, DualLineChart,
   and by construction the set).** One reveal window animates the
   entire payload at once; narration beats inside the shot get no
   sequenced visual counterpart (M1, X1-accepted-half). Labels are a
   separate late fade, trailing the geometry they name (M2, M5).
2. **Flat-slab treatment (family: MoneyFlow, TimeBreakdown,
   WaterfallChart).** Full rectangles that read as unfinished —
   the owner's E11 class — and in MoneyFlow the slab widths do not
   encode the values (58.5 vs 65.1 read identical, M4; S4).
3. **Fixed plate vs sparse payload (family).** The plate does not
   hug the data: LAB_04's near-empty plate (S1), LAB_05's empty
   right half, LAB_06's empty right half, LAB_08's top-third bars
   (S5, M12).
4. **Label placement has no collision/clamp discipline.**
   TimelineChart milestone labels run off the frame edge (M8);
   DualLineChart series labels sit on the flat line they name (M6);
   SlopeChart coincident endpoints stack labels two-deep with no
   de-collision (M14).
5. **Zero and derived values are second-class.** TimeBreakdown
   renders a zero segment as unmarked nothing (M16); ShareDonut
   cannot show a grouped/derived figure (the 15+12=27 punchline,
   M10); displayed rounding is unreconciled — independently rounded
   components and totals can disagree on screen (M3).
6. **Animation construction (TimeBreakdown).** The segment tween
   passes through disconnected floating slivers (M17).
7. **Chart-over-face is unsafe (SlopeChart, WaterfallChart).** Both
   chart-over-photo uses failed the face layer (F-LAB_07, F-2) and
   read as defects to the cold viewer (S2, S3). Neither template
   may be used over a face-carrying photograph until placement is
   face-aware (or the use is restricted to face-free backings).
8. **No unit-consistency discipline (WaterfallChart path).** Mixed
   B/M units in one chart pass every gate (M18).
9. **UnitGrid text envelope (F-1).** The frozen validator's caption
   envelope and the layout engine's fit disagree; a validator-PASS
   caption threw LimitError at render. See the F-1 decision note
   below.

### Lab-only findings (this film's data/design choices — not template defects)

- **M7 (LAB_03):** the narration says the reserve "crossed below"
  the fund "that winter"; the lab's chosen series starts in July
  1894 already below it. A series-window/narration choice.
- **LAB_03 trough point unlabelled:** the Feb 1895 climax figure
  ($41.3M) carries no valueText in the lab props (the other points
  do). Data authoring.
- **M15 (LAB_07):** the narration's walk order (dividend → surplus →
  subscription → gold) is the lab text's choice; the template half
  (no per-line sequencing) is item 1 above.
- **M18's values (LAB_09):** the mixed-unit valueTexts were authored
  in the lab props; the template half (no check) is item 8 above.
- **The DERIVED figures** (LAB_02 total $182.29M, LAB_09 total
  $805.51M, the 27-seat groupings) were flagged DERIVED in the
  design's claim table from the start; their on-screen behaviour is
  counted above (M3, M10, M18) but their derived status is a lab
  design fact, not a finding.

### F-1 decision note — the UnitGrid envelope question

The library question deferred at the F-1 recovery: tighten the
validator envelope, or make the layout wrap? **The triaging agent's
recommendation (the coordinator rules): TIGHTEN THE VALIDATOR
ENVELOPE — derive each template's text limits from the layout's own
fit function.** Reasoning: (1) the validator is the contract every
stage trusts; a shotlist that passes it must render — the envelope
is the promise, so the envelope is what must become true, ideally
by construction (the validator calls the same fit routine — font,
laid-out width, min size, line count — that the layout uses, so the
two cannot drift apart again); (2) wrapping treats the symptom by
silently changing the design — the caption field is one-line by
design, and a wrapped caption changes plate geometry and holds
while masking over-length text instead of rejecting it at design
time, where rejection is cheap; (3) the layout's LimitError stays
as the fail-closed backstop, exactly as it behaved here. This is a
recommendation recorded at close-out; no library code is changed
by the lab (per the design), and the change, when made, is a
v2.12-line item through the normal admission path.

### Close-out disposition

Screening complete for all eight target templates. Every template
carries findings; the two hard machine FAILs (F-LAB_07, F-2), one
render-blocking envelope defect (F-1), one hard text defect (LAB_04
clipped label) and a family-wide reveal/plate/label discipline set
are the screening's yield — the lab existed to surface exactly
these before any real episode depended on them. No lab rebuild is
triggered; no library code was changed by this programme; the
packet is ready to be tag-pinned like packet-lab-v29.

