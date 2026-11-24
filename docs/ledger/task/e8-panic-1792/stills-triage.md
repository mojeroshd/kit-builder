# E8 stills cold review triage (D14)

## Round 1 — pack SHA-256 `b33769a958e183686745f25cd1fa38f1dffe52da860220a435ef4fb1ea19e819`

Route: gemini-web (chat https://gemini.google.com/app/b0e9b78ba163e13c);
22 contact sheets in three messages (10 + 10 + 2); stills cold prompt
verbatim with the pack's 17 questions appended. Coordinator compared every
answer with questions.json and verified readings on the full-size probe
stills (E8_52 additionally on the 1920×1080 held frame).

### Muted-probe results (17 questions)

- Q-E8_09 — **mismatch**: the reviewer read "$65M"; the expected reading is
  "$64.5M". The card itself renders "$65M" — a genuine defect of the card,
  not a reading error (ACCEPTED as library fix L2 in
  cold-review-triage-samples.md). The sub-line was verified correct at full
  size by the coordinator.
- The other 16 — **match**: every amount, chart title and value set, and
  both map routes/titles agree with questions.json when read at full size.
  The reviewer could not read chart titles/values, map titles, or any
  sub-line at contact-sheet scale and said so without guessing; the
  coordinator verified each at full size on the probe stills (number-card
  sub-lines read personally on E8_09, E8_46, E8_58 — one template, one
  size; chart frames read on E8_12, E8_22, E8_32, E8_35, E8_36, E8_47;
  routes read on E8_03 and on E8_52's 1080 held frame: Wall Street route
  over land along the street grid; Hudson route north along the river).

### ACCEPTED

1. **E8_38 statement misquotes the locked narration.** Screen text reads
   "'TOO LONG AND TOO PAINFUL TO REPEAT.'"; the locked (source-verified)
   narration reads "too long and too Painful to detail". DATA defect →
   statement text corrected to DETAIL in the scene fix round.
2. **E8_04 statement capitalizes a common noun.** Screen text reads "the
   crash that Page answered" — "Page" capitalized mid-sentence reads as a
   person's name (both video reviewers stumbled on it independently); the
   locked narration has lowercase "page". DATA defect → corrected to
   "page" in the scene fix round.
3. **E8_48 statement plate covers Jefferson's eyes.** The center-zone
   two-line plate sits directly over the eye line of the close-up Peale
   portrait. DATA defect → statement zone moved to "lower" in the scene
   fix round, frame-verified after the change.
4. **E8_14 statement plate covers John Jay's mouth/lower face.** Same
   class, milder. DATA defect → zone "lower" in the scene fix round,
   frame-verified after the change.

### REJECTED

- "E8_23 reuses the E8_01 portrait": the two shots use different pool
  assets (`duer-oval`, the oval miniature, vs `duer`, a different
  portrait); the reviewer could not distinguish them at sheet scale. No
  asset is repeated in the episode (validator-enforced).
- E8_24 Macomb portrait "grainy / low-res": the owner-supplied miniature
  (346×414) is the only obtainable portrait of the correct Alexander
  Macomb (1748–1831); recorded limitation, no better source exists.
- All "tiny at sheet size" readings (credits, quote text, chart labels,
  sub-lines, name tags): sheet-scale artifacts; every named element was
  verified legible at delivered size on the full-size stills.
- Repetition of the statement-over-print layout across rows: the frozen
  format working as designed; the standing format-level watch item.
- E8_31 first frame dimmer: the start probe falls inside the designed
  fade-in; the video review raised no such point.
- E8_55 / E8_59 first frames showing one word ("A", "And"): the
  word-by-word reveal at its first probe; held frames show the full
  sentences. Settled design.

## Disposition

Round 1 verdict: **PASS WITH FIXES** — four data-level items above go to
the scene fix round (after library v2.3 lands); the pack is rebuilt and
round 2 runs before the scene_sample seal, appended to this file.
## Round 2 — pack SHA-256 `6b26b39fc1a547d6480dc49614079c0068f63d231aec8b3e9c3383ded135fba5`

Route: gemini-web (chat https://gemini.google.com/app/8c0d1ec7fff9fc82);
22 contact sheets in three messages (10 + 10 + 2); stills cold prompt
verbatim with the pack's 17 questions appended. This pack was rebuilt
after library v2.3 and scene fix round 1. Coordinator compared every
answer with questions.json and verified readings on the full-size probe
stills.

### Muted-probe results (17 questions)

- All 17 — **match**: the 9 amounts were read correctly by the reviewer
  (including "$64.5M" — the v2.3 decimal fix confirmed by the probe);
  the sub-lines, chart titles and values, and both map routes/titles
  were hand-verified by the coordinator against the full-size stills,
  by the same method as round 1.

### ACCEPTED

1. **E8_11 NumberCard panel covers George Washington's eyes/nose on
   the held frame.** Coordinator frame-verified on
   stills/E8_11__final.png (asset `washington.jpg`, 1920×2514, focal
   {0.47, 0.28}). DATA defect → fixed in scene fix round 2 at data
   level only: props.focal for the washington asset {0.47, 0.28} →
   {0.49, 0.39} (the measured centre of the face; the old focal sat on
   the hairline) plus props.camera {scaleFrom 1.02, scaleTo 1.16,
   txFrom −1.2, txTo 1.2} on E8_11. No library change. Frame-verified
   after the change (scene-build-report.md, fix-round 2 addendum).

### REJECTED

- E8_23 two-different-portraits claim: the settled record stands —
  two different portraits, correctly credited (round-1 disposition).
- E8_24 and E8_29 plate-over-eyes claims: the eyes are clear on the
  full-size stills; the E8_24 plate sits over the forehead edge only.
- E8_35 unlabeled mid-January point: chart design — callouts are for
  the first, peak and last points only; the mid-January point is a
  plotted point, not a missing label.

### Disposition

Round 2 verdict: **PASS WITH ONE FIX** — the E8_11 data fix above
(scene fix round 2). The pack was rebuilt on the fixed shotlist; round
3 runs on the new pack and is appended below.

## Round 3 — pack SHA-256 `3390788b4973af7a1afaac25bb0e7870d18c5f7f8e4a98231c89d102939c11aa`

Route: gemini-web (chat https://gemini.google.com/app/416cdbee8bb0fe33);
22 contact sheets in three messages (10 + 10 + 2); stills cold prompt
verbatim with the pack's 17 questions appended. This pack binds the
final shotlist after scene fix round 2. Coordinator compared every
answer with questions.json and verified readings on the full-size probe
stills.

### Muted-probe results (17 questions)

- All 17 — **match**: 9/9 amounts read correctly by the reviewer;
  E8_11's sub-line "CAPITAL OF THE BANK OF THE UNITED STATES" was
  verified by the coordinator on the new held still; all other shots
  are unchanged since the round-2 verification.

### ACCEPTED

None. The E8_11 fix is confirmed by this route: no face finding
anywhere in the round, and $10,000,000 with its sub-line reads
correctly.

### REJECTED

- E8_21 "third line clipped by the plate": the line the reviewer
  quoted, "AND NO WAY TO TAX IT BACK", does not exist anywhere in the
  episode's text — shotlist, cues and manifest were searched; the real
  E8_21 held frame shows two lines fully inside the plate with clean
  margins, coordinator-verified.
- E8_46 / E8_54 "periods instead of commas" in the held figures: the
  held frames show $243,000 and $5,000,000 with commas,
  coordinator-verified; the reviewer misread mid-count frames at sheet
  scale.

### Disposition

Round 3 verdict: **PASS** — zero accepted defects on the final pack.
The scene_sample stage is sealed on this pack with this triage as its
D14 record.
