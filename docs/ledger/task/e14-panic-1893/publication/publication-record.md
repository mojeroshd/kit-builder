# E14 — Publication record (scheduling, executed 2026-12-05)

Owner decision, 2026-12-05: publish the film AS-IS. The owner
viewed the private film, reported two findings (a chart value
label reading as if it spills off its plate in E14_35; kinetic
words appearing ahead of the narration and waiting in several
places), and directed that this episode be scheduled unchanged —
no rebuild — with both defects fixed at the root for future
episodes instead. This record covers the scheduling step only.

- Video: Mps-0B6Wbnc — "The Panic of 1893: The Gold Ran Out"
  (publication/publication-package.md, recommended title 1 of 3).
- Film: 775,953,761 bytes, SHA-256
  6a98d2a06b881be22f3227fcce2cf92f57edb1a994d547f05ecb2740c6bd55a0
  (Gate 5 repaired assembly; build/gate5/gate5-record.md). Viewing
  upload 2026-12-05, private; upload record
  build/gate5/upload-record.json. Channel verified
  UC60bHFNe0g4hlUEC1dyTdog.
- Route: the sealed set-visibility route cannot run for E14 —
  episode-state.json carries no machine stage entries (the box run
  record is unsigned; the verify-and-sign bridge of programme item
  (b) refuses this record because it binds the pre-repair assembly
  hash), and the upload record carries checked_sha256: null. The
  E11–E13 standing position. Scheduling therefore ran through the
  YouTube Data API v3 with the toolchain's own youtube_upload
  module (the E13 phase-3 path), as a status-part-only
  videos.update. Execution script (working layer, archived with
  this record): build/gate5/schedule_e14.py; run log
  build/gate5/schedule_e14.log.
- Slot rule: the channel's only other held publishAt was
  2026-12-05T21:00:00Z (E13); the target satisfies the daily-slot
  rule (16:00 America/New_York, free date).
- Scheduling read-back (API, after the update): privacyStatus
  private + publishAt **2026-12-08T21:00:00Z** — Tuesday
  2026-12-08 16:00 America/New_York. Title, description (3,442
  bytes, SHA-256
  0bc96703c9afee8d2fc27e8544b615e8c8ea323037c3c5b82c91b9fc420c363d),
  14 tags, category 27, madeForKids false — all byte-identical to
  the pre-update read-back; nothing but the status part was sent.
- Test & compare: the 3-pair experiment was set up and saved in
  Studio on 2026-12-05 (parent agent, Editor grant). NO
  thumbnails.set call was made in this step — a standalone
  thumbnail would delete the experiment. The experiment is not
  exposed by the Data API; the video's thumbnail set reads back
  unchanged (default/high/maxres/medium/standard), and the
  status-only update cannot touch the experiment. The test starts
  when the video publishes.
- Playlists: set at Gate 5 with read-back verification — Gold &
  Silver (PLM0mXuLjdWnw) and Panics & Crashes (PLHmbfiC1TpXQ).
- NOT done here, by design: the series-catalogue append
  (set-visibility --catalogue) runs at publication time as its
  own step; a post-publication verification (the flip at
  2026-12-08 16:00 ET) remains to be run after the slot.
