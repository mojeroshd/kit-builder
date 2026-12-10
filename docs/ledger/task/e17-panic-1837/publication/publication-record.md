# Episode 17 — The Panic of 1837: publication record

Status: PACKAGE PREPARED 2026-12-10 — owner approved AS-IS
and ordered scheduling; planned slot **Tue 2026-12-15
16:00 America/New_York**. Metadata application, thumbnails,
Studio steps and the publishAt scheduling are the steps
that follow this package (checklist below); nothing has
been applied to YouTube from this package yet.

## Gate 5 entry state

- Film: sha256
  ac13bfe875ad16d8573b56c4e1b7a1b2217ee641cafd39e82e16b23464176189,
  794,583,596 B, 635.35 s, rendered on the GitHub Actions
  route (first episode on that route; box not needed),
  uploaded PRIVATE as **jcZus1fYLZM** with title 1 set at
  upload and read back exact (build/gate5/upload-record.json).
- Owner viewing: the owner watched the private film in
  full on 2026-12-10 and ruled: **publish AS-IS**
  («تاییده», «اسکجول کن»), publication Tue 2026-12-15
  16:00 ET.
- Known items shipping by his ruling (also in the
  publication package header): the 6.5 s silent EndCard
  tail — the music track (AETHER) is shorter than the
  film, so the bed runs out before the closing card;
  acceptable for E17 only. Standing rule set by the owner
  the same day, from E18: when a track ends, the next
  rotation track is placed on the timeline — the bed
  never runs out before the film ends. Also: three number
  plates over portrait mouths/chins (worst: Biddle,
  ~9:00); several later-era atmosphere photographs; the
  de Hooch scales painting (thematic only); the Second
  Bank floor plan under the deposit-bank transfers line
  (wrong institution, owner-found while watching).

## Package contents (this folder)

- publication-package.md — titles, chapters, description,
  tags (the metadata source, applied byte-exact by the
  steps that follow).
- titles-and-thumbnails.md — the three title/thumbnail
  pairs, the three Flow prompts, and the typeset plans.
  Generation + typeset are a separate step; picks are
  recorded in that file when it runs.
- captions.srt — 93 captions, one per sealed cue span,
  built from the sealed narration alignment (scene stage;
  runtime/e17/scenes/captions.srt, sha256
  626158fa6c358665df645199f72e82ffcfac491332e91849218adb64c8db22ce).
  Count check at packaging: 93 captions == 93 cues, every
  caption's timing range and text verified equal to its
  cue span (0 mismatches); last cue ends 00:10:28,860 =
  628.86 s, the narration end.

## Studio / application checklist (in order)

1. Apply metadata from publication-package.md (title 1,
   description, tags; category 27, default language en,
   audio language en, madeForKids false) and read back
   byte-exact.
2. Upload captions.srt as the English caption track;
   read back cue-by-cue (expect 93/93).
3. Add to the two series playlists: "Gold & Silver"
   (PLM0mXuLjdWnw) and "Panics & Crashes" (PLHmbfiC1TpXQ)
   — the same two E13–E16 joined; verify membership by
   read-back.
4. Set the base custom thumbnail (T1.jpg) FIRST in
   Studio, then configure Test & compare with the three
   title/thumbnail pairs — uploading a standalone
   thumbnail after configuring the test wipes options 2
   and 3.
5. Set location to United States.
6. Schedule: publishAt **2026-12-15T21:00:00Z** (Tue
   2026-12-15 16:00 America/New_York), privacyStatus
   private until then, via a status-part-only update (no
   snippet write, no thumbnails.set call — the E14/E15/
   E16 route, so the Test & compare experiment survives).
7. Recording date: NOT set before publication — Studio
   rejects future dates. It is set on publication day
   (2026-12-15) by the verification job below.

## Publication-time verification (2026-12-15)

Runonce job `e17-publication-verify`, Tue 2026-12-15
16:10 America/New_York: verify the video is public;
append E17 to docs/series-catalogue.json on episode/e17
(topic "The Panic of 1837", video jcZus1fYLZM, date
2026-12-15) with commit + push; confirm Test & compare
is running; set the Studio recording date to 2026-12-15
and verify by reopening the edit page; then one short
plain-Persian report to the owner.

## Studio steps — DONE 2026-12-10 (verified by reopening the edit page)

- Metadata saved: title 1 exact; description read back
  character-for-character against publication-package.md;
  the 14 package tags exact (263/500).
- Captions: captions.srt uploaded as English (United
  States) and published in the subtitle editor.
- Playlists: added to "Gold & Silver" and
  "Panics & Crashes" (read-back: 2 playlists).
- Base thumbnail T1.jpg uploaded FIRST and saved.
- Test & compare saved with the three pairs; it starts
  at publication (Studio shows it ineligible while the
  video is not yet public — expected).
- TITLE 3 TRIM (coordinator-approved at the Studio
  step): the package title 3 is 103 characters, over
  YouTube's 100-character limit; Studio refused to save
  the test. Saved form (99 characters): "The Panic of
  1837: The President Who Answered a Banking Collapse by
  Divorcing Government From Banks" — "the" removed
  before "Government"; meaning unchanged. The packet
  title above remains the Gate-2 candidate of record.
- Location: United States. Schedule read back:
  public Tue 2026-12-15 16:00 ET. Recording date: none
  (set on publication day by the verification job).
