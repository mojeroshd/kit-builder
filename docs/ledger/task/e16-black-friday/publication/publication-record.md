# Episode 16 — Black Friday 1869: publication record

Status: SCHEDULED — publication package applied and read back
2026-12-09; publication fires Saturday 2026-12-12 16:00
America/New_York; publication-time steps run by the
`e16-publication-verify` job at 16:10 that day (below).

## Gate 5 entry state

- Corrected film (post cold-review fix, E16_29): sha256
  186e6179c6ab6318b8f42073e33e65f74c199f3a942382d72d69047681869863,
  777,415,007 B, uploaded PRIVATE as **RkHlOVcKutA**; the
  superseded first upload jOTqKB00wLY was deleted (HTTP 204)
  and verified gone. Cold-review triage: build/gate5/
  cold-review-addendum.md (commit b31c087).
- Owner viewing: the owner watched the corrected private film
  in full on 2026-12-09 and ruled: **publish AS-IS**
  («قسمت ۱۶ همین‌طور منتشر شود»). Two defect classes found by
  the owner ship with the episode BY HIS RULING and are fixed
  by design from E17, not by re-rendering E16:
  1. Static number displays — 26 of 27 number displays in the
     film are static; only the $20.67 mint-price card counts.
  2. Portrait zooms aim at the photo's centre, not the eyes.
  Both are recorded in the publication package header.

## Thumbnails (2026-12-09, build/gate5/typeset.py)

Flow project "Dec 09 - 18:38" (jungelmangels, Nano Banana 2.1,
16:9, x4 = 12 images, 1376×768):
https://flow.google.com/u/1/project/9e937914-0d9e-427a-9d36-49e7627a6c64
All 12 viewed at full size; picks, rejections and reasons in
build/gate5/titles-and-thumbnails.md. Typeset outputs
(runtime/e16/package/):
- T1.jpg — sha256 1b351efcc56dd9663d22b8bcce0f87bdf9cf70b8d21da6694b321349b1220930, 306,999 B — "15 MILLION / AGAINST 100 MILLION", 88 pt, top-center
- T2.jpg — sha256 959d98222654e46dbacef467dcc9cee98432dd42daac3ad2fa1c37b28cffbbb5, 312,057 B — "162½ → 133 / IN 15 MINUTES", 110 pt, top-left (arrow glyph in DejaVuSans-Bold — the standing font has no U+2192; recorded in the titles-and-thumbnails record)
- T3.jpg — sha256 3fdde548b570fed3a71dfe84c3762f46e3b74274d433c2f3273f0e77867f470e, 254,587 B — "THE LETTER / THAT BROKE IT", 64 pt, top-center, max_width 470 (both faces clear — verified on the rendered files)
All three verified at 1280×720, 320×180 and 160×90: legible,
no clipping, no subject covered.

## Metadata (2026-12-09, Data API — build/gate5/publish_e16_phase1/2)

Applied to RkHlOVcKutA and read back byte-exact:
- Title: "Black Friday 1869: $15 Million of Gold Against a $100 Million Vault" (titles.md title 1 — already set at upload; phase 2 re-applied it from the package and asserted equality)
- Description: 3,704 B, sha256 0f6f4525ecd2e3732fd2b7920c495409116e76057682ea7cab58d2fc5d6e9792 (package description, applied and read back exact)
- Tags: the package's 14, set-equal on read-back
- Category 27, default language en, audio language en,
  madeForKids false

## Captions (2026-12-09, build/gate5/publish_e16_phase2/2b)

runtime/e16/scenes/captions.srt (98 cues, built at the scene
stage from the sealed alignment; last cue ends 00:09:57,480 =
597.48 s, the narration end; sha256
0c40b2f2148c458d0511b49203efb8dd726b34e587afe6e9e765a92ab9677c6c)
inserted as a separate English track and read back cue-by-cue:
98/98 cues match. The insert reported success immediately but
the track needed a propagation beat before the verify could
see it serving (phase 2b) — the E13/E15 shape.

## Playlists (2026-12-09, build/gate5/publish_e16_phase3/3b)

- Gold & Silver (PLM0mXuLjdWnw): member (items: 1)
- Panics & Crashes (PLHmbfiC1TpXQ): member (items: 1; the first
  read-back raced propagation, 0 items; the phase-3b re-check
  after a settle confirmed the membership — the E15 shape)

## Scheduling (2026-12-09, build/gate5/publish_e16_phase3b)

- publishAt **2026-12-12T21:00:00Z** = Saturday 2026-12-12
  16:00 America/New_York; privacyStatus private until then.
  Slot rule passed (the only other held slot is E15's
  2026-12-10T21:00:00Z).
- Status-part-only update — no snippet write, NO thumbnails.set
  call (the E14/E15 route), so the Test & compare experiment
  survives.
- Final independent snapshot (build/gate5/publish_e16_verify.py):
  title/description exact, tags set-equal, category 27,
  private, publishAt exact, madeForKids false, captions 98
  cues matched, both playlists members — all checks pass.

## Studio steps — SEPARATE DISPATCH (not in this package run)

Set the base custom thumbnail (T1.jpg) FIRST, then configure
Test & compare with the three title/thumbnail pairs, and set
the location to United States — the standing Studio order.
The recording date cannot be set before publication (Studio
refuses future dates); it is set by the verification job below
on publication day.

## Publication-time verification (2026-12-12)

Runonce job `e16-publication-verify`, Sat 2026-12-12 16:10
America/New_York: verify the video is public; append E16 to
docs/series-catalogue.json on episode/e16 (topic "Black Friday,
1869", video RkHlOVcKutA, date 2026-12-12) with commit + push;
confirm Test & compare is running; set the Studio recording
date to 2026-12-12 and verify by reopening the edit page; then
one short plain-Persian report to the owner.
