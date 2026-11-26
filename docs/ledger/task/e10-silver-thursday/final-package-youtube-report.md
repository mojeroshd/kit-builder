# Episode 10 — Final package: YouTube side (report)

Date: 2026-11-26. Video: `CwjC5YqtrvQ` — "Two Brothers, All the World's
Silver: The Six Days of Silver Thursday". The owner watched the private
viewing upload and approved it; this report covers the YouTube steps of
the final package only. No episode-state seal is recorded here —
full_render and final_package seals are the coordinator's, later.

All operations ran through the upload tool's own verified pieces
(`TOOLCHAIN/SYSTEM/scripts/python/youtube_upload.py`): channel binding
verified before anything else, captions via `insert_captions` +
`verify_captions`, thumbnail via `set_thumbnail`, scheduling via
`_scheduled_publish_ats` + `validate_publish_slot` then
`videos.update`. Drivers: `runtime/e10/final-package-youtube.py`,
`runtime/e10/final-package-youtube2.py`.

## Channel verification

`verify_channel` passed: the OAuth token is bound to Time And Ledger
(`UC60bHFNe0g4hlUEC1dyTdog`), exactly.

## Captions

Source: `runtime/e10/scenes/captions.srt`.

- Pre-upload check: the SRT carries 87 cues, and its cue texts joined in
  order are identical to the locked narration body
  (`narration.md`, `[S#]` source markers stripped, whitespace
  normalised) — full-text MATCH.
- `captions.insert` (language `en`, name "English", not draft)
  succeeded.
- Read-back (`verify_captions`): a non-ASR English track is serving;
  its downloaded cue texts match the local SRT cue-for-cue.
  **Served cue count: 87.**

## Tags

Read back from `videos.list` (`snippet.tags`) and compared with the
package (`~/workspace/your_files/e10-publication-package.md`). YouTube
serves tags sorted alphabetically, so the comparison is on the set:
**SET MATCH, 11 tags**:

1980 financial crisis · bunker hunt · comex · economic history
documentary · hunt brothers · margin call · sec report · silver price
1980 · silver thursday · time and ledger · wall street history

(One `videos.update` carrying the package order was sent during the
first pass; the served set was already correct and is unchanged.)

## Thumbnail

`thumbnails.set` with `runtime/e10/package/thumbnails/01_A.jpg`.
Read-back (`snippet.thumbnails`) shows a custom thumbnail serving at
all sizes: default, medium, high, standard, fhd, maxres.

## Scheduling

- Existing channel publishAts before the update:
  `2026-11-26T21:00:00Z` (E8, Thu 11-26 16:00 ET) and
  `2026-11-27T21:00:00Z` (E9, Fri 11-27 16:00 ET).
- `validate_publish_slot("2026-11-28T21:00:00Z", …)` passed: exactly
  16:00 America/New_York on Saturday 2026-11-28, and no other video
  holds that New York date.
- `videos.update` carried the existing snippet unchanged and set
  `status.publishAt`, keeping `privacyStatus` private and
  `selfDeclaredMadeForKids` false.

Final read-back of the video:

- `status.privacyStatus`: **private**
- `status.publishAt`: **2026-11-28T21:00:00Z** (Sat 2026-11-28 16:00
  America/New_York) — exact
- `status.selfDeclaredMadeForKids`: false
- `snippet.title`: Two Brothers, All the World's Silver: The Six Days
  of Silver Thursday

Remaining owner-only Studio steps (no API exists): A/B Test & compare
pairings and location, per the publication package.
