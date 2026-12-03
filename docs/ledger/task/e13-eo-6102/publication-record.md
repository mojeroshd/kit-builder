# E13 — Publication record (final_package, executed by hand under the Gate 5 coordinator ruling + owner approval)

The sealed-record route (set-visibility) cannot run for E13: full_render
has no machine entry (the box run record is unsigned — the same
frozen-gate limitation as E11 and E12; `episode_state.py verify
final_package` was run 2026-12-03 and returns BLOCKED for exactly that
reason), so the final_package verify has nothing to bind. Publication
therefore proceeds under the ruling, with each step executed and
read-back verified through the YouTube Data API v3 — the substance of
P1–P7, without the record that cannot honestly exist.

- Video: C-9568b9wqU — "Executive Order 6102: The Day America Had to
  Hand Over Its Gold" (publication/publication-package.md, recommended
  title 1 of 3).
- Upload: private viewing draft, 2026-12-03; the upload record
  (build/gate5/upload-record.json) binds sha256
  33acd28aaf797cb8348d1fb98b9216cd7db88141a8797b6c6be3e4fbf86c8caf
  (the fix-round film accepted at Gate 5 under
  build/gate5/coordinator-ruling-fix1.md). Channel verified
  UC60bHFNe0g4hlUEC1dyTdog (P2).
- Owner viewing + approval: 2026-12-03 17:46 EST («ویدیو رو دیدم.
  تاییده» — saw the video, approved).
- Metadata read-back (P7): title as above; description 2,479 bytes,
  byte-identical to the package; 14 tags from the package (read-back
  set-equal, exact strings — YouTube returns tags sorted; the first
  read-back after the update raced propagation and showed the viewing
  draft's tags, the settled read-back verified); category 27; default
  language en / audio en; madeForKids false.
- Captions (P3): build/captions.srt (sha256
  fac49a329c778c62625ecbe8faa569bef2bf47b2d2f80f63c668af13a4625138)
  inserted as a separate English track — track
  AUieDaZqb0BEtdtKb_kE0Ew0QGbM1SRxfRPgtnjIO2txsvbIKCE0kGil, name
  "English", kind standard, status serving; read-back verification
  compared cue-by-cue — 75 cues matched the local file.
- Playlists: added to "Gold & Silver | Time And Ledger"
  (PLM0mXuLjdWnw) and "Panics & Crashes | Time And Ledger"
  (PLHmbfiC1TpXQ); membership verified by read-back for both. The
  channel's third playlist, "Trend News", is not a series playlist
  and was not used.
- Scheduling (P1): slot rule checked (no other scheduled videos);
  publishAt set to Saturday 2026-12-05 21:00 UTC (16:00
  America/New_York) via videos.update; read-back confirms
  privacyStatus private + publishAt 2026-12-05T21:00:00Z.
- Machine QC (P5): see the section below. The video pass could not be
  completed (provider-side HTTP 503 on both attempts); publication
  proceeds under registered exceptions-register waiver **W8** (rule
  P5, this episode's final_package stage only, owner Nikita, expires
  2027-03-03), following the W6 (E12) precedent pattern.
- Thumbnail (P4) and the Studio steps (Test & compare with titles
  2/3, location, recording date): a separate task, run by the agent
  under the owner's Editor grant; not part of this record and not
  gating the schedule.
- Execution scripts (working layer, archived with this record):
  build/gate5/publish_e13_phase1.py (survey), publish_e13_phase2.py +
  publish_e13_phase2b.py (metadata + captions), publish_e13_phase3.py
  (playlists + scheduling).

## Machine QC (Gemini API route) — combined outcome, 2026-12-03

Budget 5 requests/episode; 3 used in total:

- Audio pass (Gate 3, on the sealed narration master): OK — 1 request
  (build/gate5/gemini-qc-audio.json). Its findings are ordinal-suffix
  artefacts of the QC transcript ("th"/"st" heard after spoken dates);
  the sealed Gate-3 word-sync audit is authoritative; no real defect.
- Text pass (on the final film's run): CLEAN — 52 factual claims
  checked against the provided sources (research brief + both Gate 1
  verification addenda, closed corpus); the script is fully supported,
  no factual defects or unsupported claims. 1 request.
- Stills pass: CLEAN — the four fixed shots' frames from the final
  film (E13_11, E13_23, E13_33, E13_45) checked for clipping,
  overflow, face framing, highlight overlap, generic labels and
  duplicates; no defects. 1 request.
- Video pass: NOT COMPLETED — Gemini returned HTTP 503 ("model
  experiencing high demand") on the high-resolution run and again on
  the RUNBOOK's recorded default-resolution fallback run, 0 requests
  served by either (build/gate5/gemini-qc-report.json,
  build/gate5/gemini-qc-report-video-retry.json). This is a provider
  outage, not a film finding — the same failure E12 met. The film
  itself was cold-reviewed in full, its three accepted defects were
  fixed in the fix round and frame-verified by the coordinator in the
  delivered file, and the owner viewed and approved it. The remaining
  budget is not spent on further video-pass attempts; waiver W8
  carries the incomplete pass.

## Main thumbnail — API set attempt, 2026-12-03 (~18:15 ET)

The video's Test & compare (configured in Studio) is ineligible until
the video is public, so the video needs its own thumbnail set for the
moment of publication. Attempted via the YouTube Data API
(`thumbnails.set`, toolchain `youtube_upload.set_thumbnail`, channel
verified `UC60bHFNe0g4hlUEC1dyTdog`) with
`runtime/e13/thumbs/T1.jpg` (223,410 B, verified 1280×720 JPEG):

- Result: **REFUSED — HTTP 403**, domain `youtube.thumbnail`, reason
  `forbidden` ("The thumbnail can't be set for the specified video.
  The request might not be properly authorized."). The same refusal
  came back on a second direct call with `uploadType=media` added, so
  the refusal is on the video, not the request shape.
- Read-back (`videos.list`, snippet.thumbnails) confirms NO custom
  thumbnail is present: only the auto-generated frames (served from
  i9.ytimg.com). For comparison, E11's and E12's videos both carry
  custom thumbnails (served from i.ytimg.com) — the API route serves
  this channel's other videos; it refuses this scheduled, private
  video. The schedule was NOT touched to test the hypothesis.
- Remaining route: set the base thumbnail in the Studio edit page
  (browser task) before publication, Sat 2026-12-05 16:00 ET.
