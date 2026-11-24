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
