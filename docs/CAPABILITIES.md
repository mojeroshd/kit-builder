# Capability registry

Dated, proof-based record of routes this operation has actually executed.
An entry exists only after a live run proved it; "proven" dates below are
execution dates, not adoption or intention dates. When a route breaks,
update its entry with the failure date instead of deleting the history —
a dead route recorded plainly is what stops the next agent re-trying it.
Active rules remain in docs/RULES.md; this file records what works,
through which route, and where it stops working. Last updated 2026-12-10.

## Research and competitor intelligence

### Competitor transcripts (yt-dlp captions)

- **Capability:** full spoken-content transcripts of competitor videos
  for the comparison stage (hooks, structure, figure density, endings).
- **Route:** yt-dlp caption fetch, agent-side; VTT + cleaned text +
  SHA-256 manifest per run (e.g.
  `runtime/growth/competitor-intel-2026-12-10/transcripts/`).
- **Proven:** 2026-11-19 (first competitor-transcript runs);
  2026-12-10 re-run obtained 23/24 transcripts across 7 target queries.
- **Limits:** a video with no automatic captions and no subtitles
  yields nothing — 2026-12-10: `U5IyUFqUN88` (90 min, 153,278 views)
  had neither; its spoken content stayed unverified and only
  description/comments could be used. Record such a gap plainly;
  never substitute description text for spoken content. Transcripts
  are required for competitor analysis — descriptions/chapters alone
  were ruled insufficient by the owner 2026-12-10.
- **DownSub is a provenance label only.** It names the owner's own
  retrieval method for files he supplies when agent retrieval fails
  (labelled `owner_supplied`, K25); no agent route retrieves through
  DownSub, and the label is not independent authentication.

### Competitor comments (YouTube Data API `commentThreads.list`)

- **Capability:** top comments of competitor videos for viewer-demand
  mining (what viewers ask, correct, and request next).
- **Route:** official YouTube Data API v3 `commentThreads.list`,
  `order=relevance`, `maxResults=50`, one batched `videos.list` for
  statistics. Standing step recorded in docs/DECISIONS.md 2026-12-10.
- **Proven:** 2026-12-10 live run — 7 queries, 24 videos, 262 comments
  fetched for ~26 quota units total.
- **Limits:** comment volume exists only where distribution already
  happened (19 of the 24 videos had ≤4 comments, mostly the channel's
  own pinned question) — absence of comments is itself the finding,
  not a fetch failure. Quota cost is per call, so batch statistics
  and cap `maxResults` before widening the video set.

## Production

### Render (GitHub Actions main route, box backup)

- **Capability:** full-episode film render from the sealed shot list.
- **Route:** GitHub Actions is the main render route from Episode 17;
  the Boxes.dev box is the backup route. kit-builder is public, so
  Actions minutes are unlimited on the free allowance.
- **Proven:** parity calibrations completed 2026-12-08/09 across three
  episodes — box and Actions films agree on everything the viewer
  sees and hears (on-screen text word-for-word identical, audio
  identical); first main-route render was Episode 17.
- **Limits:** the two routes are **not byte-identical** — parity is
  judged on decoded frames, text regions and audio, never on file
  hashes across routes. Encode determinism holds only at threads=1;
  ABR+VBV at threads=3 is not repeatable, so parity thresholds are
  calibrated only on deterministic encodes. The box pauses when idle:
  a long box render needs periodic contact and a watcher, and a
  relaunch must first prove the old render pair is dead by PID.

### Archive image discovery (Arkivism)

- **Capability:** one search across 51 open archives (Library of
  Congress, Met, Smithsonian, Rijksmuseum, NASA, and others) for
  episode imagery, by plain-language description and visual
  similarity.
- **Route:** arkivism.com as the image stage's discovery front-end;
  every item backlinks to its original institutional record. Search
  needs no account.
- **Proven:** adopted 2026-12-05 and used from Episode 15 onward.
- **Limits:** its public-domain label is a pre-filter, **not proof** —
  the pool entry binds the licence from the original source page,
  never from Arkivism's label alone. Discovery success does not
  waive the per-image permission check.

### Thumbnails (Google Flow)

- **Capability:** thumbnail base images, agent-built, three per video.
- **Route:** Google Flow (flow.google.com) in the cloud browser on
  the owner's Pro account: New Project, model Nano Banana 2.1,
  aspect 16:9, outputs x4 (the x2 default must be changed). One
  prompt per thumbnail, 3 prompts = 12 images, prompts queued
  back-to-back; project menu → Download project gives one zip.
  The agent then typesets the text itself at exactly 1280×720.
  Every prompt includes the phrase "YouTube Thumbnail".
- **Proven:** route verified end to end 2026-12-02 (4 JPGs at
  1376×768 per x4 generation, 0 credits charged); used per episode
  since (E13 on 2026-12-03, E14 on 2026-12-04).
- **Limits:** account-bound — the Pro subscription moved accounts on
  2026-12-04 after the first account's Pro was deactivated; verify
  the signed-in account holds Pro before a session. If none of 4
  variants fit, re-roll or revise the prompt; generation is free.
  Flow output is the base image only — text is never trusted to the
  image model.

### Final-film QC review (Gemini ladder)

- **Capability:** cold first-viewer review of the finished film
  (factual, visual and audio defects) before the owner watches.
- **Route:** the ladder as actually used — Gemini web and AI Studio
  routes plus Qwen as the audio+video reviewer, on one compressed
  review copy (480p, ~17 MB for a ten-minute film) shared by all
  reviewers. Gemini Neon is reserved for consultations and
  bottlenecks, not routine QC.
- **Proven:** in continuous use through E15–E17 final reviews
  (2026-12-07 → 2026-12-10); E17 cold review found no factual error
  in the narration.
- **Limits:** the Gemini **API** QC route is dead — repeated 503s
  since Episode 9; do not plan a review around it. Web routes can
  fail provider-side (E12 published under a sealed waiver after four
  failures) — a failed review is recorded as incomplete, never
  reported as a pass, and the same compressed copy is reused for
  every reviewer so verdicts stay comparable.

## Publication

### YouTube API upload and metadata

- **Capability:** private-draft upload, captions, thumbnail,
  scheduling, and metadata updates (description, chapters, playlist
  membership) through the official YouTube Data API v3, with
  read-back verification.
- **Route:** `scripts/youtube_upload.py` with the channel-bound OAuth
  token (permanent, In-production app since 2026-11-20); channel
  binding verified via `channels.list` before any upload. Studio
  work (Test & Compare, location, recording date, comment pinning)
  runs in YouTube Studio under the editor-access account granted
  2026-12-03.
- **Proven:** every episode upload E11–E17; 2026-12-10 repackaging
  run updated descriptions E1–E17, added missing chapters and fixed
  playlist membership, all read-back verified, schedules untouched.
- **Limits:** the API **refuses title updates while a Test & Compare
  test is running** — executed 2026-12-10 on E1–E10, error
  `UPDATE_TITLE_NOT_ALLOWED_DURING_TEST_AND_COMPARE`. Title changes
  during a test are applied in Studio by editing the Test & Compare
  pairs. Studio also rejects a future recording date — set it on
  publication day. Set the base custom thumbnail before configuring
  Test & Compare; uploading it afterwards wipes options 2 and 3.

### Daily Shorts upload (youtube_upload `shorts` subcommand)

- **Capability:** one Short per day at 16:20 America/New_York,
  private insert then scheduled `publishAt`, recording date =
  publish day, read-back verified; resume-safe via `uploaded.json`.
- **Route:** `scripts/youtube_upload.py shorts --batch-dir DIR
  --tags TAGS.json [--dry-run]` — manifest items carry file, date,
  episode, episode_id, title, hook, hashtags; tags are copied from
  the source episode; category 27; description carries the
  full-episode link. Folded into the gated youtube_upload binding
  2026-12-10 (the runtime driver it replaces called the gated upload
  calls directly, which the WS4 gate proof refuses).
- **Proven:** batch 1 uploaded and scheduled 2026-12-11→17
  (DECISIONS 2026-12-10, publishAt read-back verified); the
  subcommand's dry-run against that batch reproduces its seven
  publishAt values exactly.
- **Limits:** related video and location have no API — Studio-only,
  set by the daily-short-verify cron. Never upload a Short file
  still being encoded (batch 1 lost two uploads that way);
  ffprobe-verify duration/dimensions/audio first. Publish time is
  computed in America/New_York, so EDT days publish 20:20Z, not
  the EST 21:20Z.

### Publication checklist — playlist read-back

- After an episode is added to its playlist(s), **read the membership
  back** (API `playlistItems` or the Studio playlist view) and verify
  the episode is present in at least one playlist before calling the
  publication step done; record the playlist name(s) with the
  publication record. A playlist add that was sent but never read
  back counts as not done.
- **Proven:** 2026-12-10 repackaging — new playlist "Central Banks &
  the Fed | Time And Ledger" created, membership gaps fixed
  (E2/E4/E6, E6), read-back verified; every episode E1–E17 is in
  ≥1 playlist. Playlists-before/after evidence:
  `runtime/growth/audit-2026-12-10/`.

## Consultation routes

### Infinall (Fable 5.2 / GPT-6.2 Astra, one voice family)

- **Capability:** external consultation/audit answers from Fable 5.2
  and GPT-6.2 Astra for شورا rounds, coding and reviews.
- **Route:** owner-provided Infinall account, signed in through the
  Secure Vault with an owner-relayed one-time code when needed.
  The two models return near-identical answers, so they count as
  ONE voice family in شورا, never two independent voices.
- **Proven:** provided 2026-12-03; access restored 2026-12-09 and
  Fable 5.2 answered the Episode 17 شورا round the same day.
- **Limits:** both models are live under a promotional unlimited
  tier that may end without notice — re-verify before planning a
  round around them. No GitHub connector exists on Infinall; never
  paste the production GitHub token there. Lumosel is out of the
  roster (HTTP 403 paid-plans-only, 2026-12-06; DECISIONS roster
  entry 2026-12-10) — do not route consultations to it.
