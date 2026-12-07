# E15 — Publication record (final package + scheduling, executed 2026-12-07)

Owner decision, 2026-12-07: publish the film AS-IS. The owner
viewed the private film, approved it («تاییده»), and directed that
this episode be scheduled unchanged — no rebuild. The two known
defects (the DocPage document shake in five push-in shots; the
E15_26 caption wording "H.R. 1491 · THE BILL, AS READ ALOUD") are
fixed at the root for future episodes only, by his order. This
record covers the final package and the scheduling step.

- Video: 8rJ3FRsYJVE — "The Bank Holiday of 1933: 12,737 Banks
  Allowed to Reopen" (publication/publication-package.md,
  recommended title 1 of 3).
- Film: 738,088,407 bytes, SHA-256
  be372ef68471a9d76dbc65c4e5dee4744608cd70379cfc4086a05c873d8713de
  (Gate 5 fix-round-2 film; build/gate5/gate5-record.md). Viewing
  upload 2026-12-07, private; upload record
  build/gate5/upload-record.json. Channel verified
  UC60bHFNe0g4hlUEC1dyTdog.
- Route: the sealed set-visibility route cannot run for E15 —
  the box run record is unsigned and the episode-state
  `record full_render` seal was refused (recorded verbatim in
  build/gate5/gate5-record.md), the E11–E14 standing position.
  Publication therefore ran through the YouTube Data API v3 with
  the toolchain's own youtube_upload module, in the E13 phase
  order: phase 1 survey (read-only), phase 2 metadata + captions,
  phase 3 playlists + status-only scheduling (the E14
  schedule_e14.py pattern). Execution scripts and run logs
  (working layer, archived with this record):
  build/gate5/publish_e15_phase1.py/.log, publish_e15_phase2.py
  (+ phase2/phase2b logs), publish_e15_phase3.py (+ phase3/phase3b
  logs), publish_e15_verify.py/.log.
- Metadata: the viewing upload had carried only the working
  title "The Bank Holiday, 1933", three placeholder tags and a
  viewing note. The package metadata was applied in phase 2 and
  read-back verified: title as above; description 3,830 bytes,
  SHA-256
  42687181b5167e233eda4ce1a7a708c473b175f6959540cef5d69034fe188531,
  byte-identical to the package; 14 tags from the package
  (read-back set-equal, exact strings — YouTube returns tags
  sorted); category 27; default language en / audio en;
  madeForKids false.
- Captions: runtime/e15/scenes/captions.srt (SHA-256
  438c1baf83c85facf4de7bffa3f4c045dd87961e1d4ea5a58659f9db2d4ff5a8)
  inserted as a separate English track (name "English", kind
  standard); read-back verification compared cue-by-cue — 115
  cues matched the local file (the E13 method; the local file's
  last cue ends at 586.88 s, the sealed narration's end). The
  auto-generated ASR track remains alongside, as on E13.
- Playlists: added to "Gold & Silver | Time And Ledger"
  (PLM0mXuLjdWnw) and "Panics & Crashes | Time And Ledger"
  (PLHmbfiC1TpXQ) — the same two E13 and E14 joined; membership
  verified by read-back for both. The channel's third playlist,
  "Trend News", is not a series playlist and was not used. (The
  Panics & Crashes insert returned HTTP 200 while its first
  membership read-back still showed 0 items — propagation; the
  re-check 60 s later and the final verify both show the
  membership. Log: build/gate5/publish_e15_playlist-recheck.log.)
- Slot rule: the channel's only other held publishAt was
  2026-12-08T21:00:00Z (E14); the target satisfies the daily-slot
  rule (16:00 America/New_York, free date).
- Scheduling read-back: the status-only update's response
  carried publishAt **2026-12-10T21:00:00Z** — Thursday
  2026-12-10 16:00 America/New_York. The immediate read-back
  raced propagation (publishAt still null); an independent
  read-back 60 s later confirmed privacyStatus private +
  publishAt 2026-12-10T21:00:00Z, and a final full verification
  snapshot (build/gate5/publish_e15_verify.py) re-confirmed
  every field at once: title, description hash, tags, category,
  madeForKids and the thumbnail key set all unchanged by the
  status-only update. NO thumbnails.set call was made in this
  step — a standalone thumbnail would delete the Test & compare
  experiment.
- Test & compare and the remaining Studio steps: NOT done in
  this step — they run on the live Studio/browser route, as on
  E13/E14, and are handed to the parent agent with everything
  prepared: (a) generate the three thumbnail images in one
  Google Flow project (prompts in
  build/gate5/titles-and-thumbnails.md; Nano Banana 2.1, 16:9,
  x4 per prompt, picks to runtime/e15/package/flow/), typeset
  with build/gate5/typeset.py to T1/T2/T3.jpg at exactly
  1280×720; (b) save the 3-pair Test & compare in Studio with
  titles 1/2/3 paired to T1/T2/T3 (it starts at publication);
  (c) set location United States and recording date 2026-12-10
  in Studio; (d) set the video's base thumbnail (pair 1) in
  Studio before publication — the E13 record's lesson: Test &
  compare is ineligible until the video is public, and the API
  thumbnails.set route refused E13's scheduled private video
  (HTTP 403), so the base thumbnail is a Studio step. Deadline
  for (a)–(d): before Thu 2026-12-10 16:00 ET.
- Publication verification: cron `e15-publication-verify`
  (runonce, 2026-12-10 16:10 America/New_York) mirrors
  `e14-publication-verify`: verify the video is public, append
  the E15 entry to docs/series-catalogue.json (topic "The Bank
  Holiday, 1933", video ID 8rJ3FRsYJVE, publication date
  2026-12-10) with commit + push on episode/e15, confirm Test &
  compare started, and send the owner ONE short plain-Persian
  report.
- NOT done here, by design: the series-catalogue append runs at
  publication time as its own step (the cron above).
