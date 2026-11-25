# E9 final_package — PART 1 report (2026-11-25)

Scope of this part: prepare the publication package and upload the film
PRIVATE for the owner's viewing. NOT done here, by design: no
scheduling (no publishAt), no captions insert, no tags set, no
thumbnail, and final_package is NOT sealed — all of those wait for the
owner's approval of the private viewing.

Artifact: `e9-full-v2.mp4`, sha256
`ce8c0eba34ee5916c0e6715487fa47ef68236158007c78157d2784d5b91ad74b`,
571.133 s, 17,134 frames, 1920×1080 (the sealed full_render artifact,
commit dc20111, state_sha256 79b7f6fa…).

Runtime package area: `~/workspace/studio-work/runtime/e9/package/`
(`captions.srt`, `captions-measurements.json`, `metadata.json`,
`gemini-qc-v2-report.json`, `publish_e9_part1.py`, `upload-part1.log`,
`upload-part1-result.json`).

## 1. Captions prep

Built from the packet's final cues (`cues.json`, cues_sha256
`b164741eab9f…`, bound by `preflight-record-fix1.json` against the
corrected data state — shotlist `d997c73b…`): one cue per locked
sentence span, 108 cues, E8 house style (single line per cue).

- SRT: `runtime/e9/package/captions.srt`
- SRT sha256: `d6c7db224c539444ae53fc85c05baa70a7f8272882db21399e7d0bd9f5e50996`
- Adjacent-cue overlaps, measured on the rounded millisecond values
  the SRT carries: **none — maximum overlap 0 ms.** All 107 cue
  boundaries are exactly contiguous (0 ms gap, 0 ms overlap); the last
  cue ends at 565.920 s (narration end; the film's remaining ~5.2 s is
  the silent EndCard hold).
- Harvest-5 F24 check: **no cue pair sits at exactly 333 ms** (no pair
  overlaps at all), so the known validator trap — an exactly-333 ms
  overlap FAILING although the owner's 2026-11-18 ruling accepts
  strictly-under-1/3 s — does not bite on this episode. Nothing was
  retimed and no pass was forced.
- Validation: the kit's `publication_step.validate_srt` PASSes the SRT
  against the locked narration word stream (narration.md body, [S#]
  apparatus stripped). One recorded tolerance note, no correction
  applied: cue 11 displays 80 ms under its reading-time floor,
  accepted under the 333 ms timing tolerance (owner decision
  2026-11-18).
- The SRT is prepared only; it is NOT inserted on the video in part 1.

## 2. Metadata

Title (packet-recorded, verbatim): `00_PLAN.md` title candidates,
candidate 1, starred at the topic stage:

> "Temporary" for Fifty Years: The Sunday Night America Closed the Gold Window

Description: **no publication description is recorded in the packet.**
The uploaded description was composed at this step in the E8 house
pattern (narration hook + channel frame + chapters + sources) from
packet materials only; chapter timestamps are the first-cue starts of
the eight locked sections (cues B1–B8, floored to whole seconds) and
the sources are the source map's principal entries (S1–S15). Full
text and provenance: `runtime/e9/package/metadata.json`. The
coordinator/owner can amend it in Studio or at part 2 without any
re-upload.

Tags: **no tag set is recorded in the packet.** A DRAFT set of 13 was
prepared (marked DRAFT in `metadata.json`) and is NOT set on the
video in part 1:

nixon shock · gold window · bretton woods · gold standard · richard
nixon · john connally · camp david 1971 · robert triffin · time and
ledger · economic history · financial history · money history ·
american history

## 3. Gemini API QC retry

One run of the kit route against the v2 file (video pass,
`gemini-3.8-flash`, high media resolution, the default protected key
file; report `runtime/e9/package/gemini-qc-v2-report.json`, run log
alongside it):

- Result: **HTTP 503** from the provider ("This model is currently
  experiencing high demand… UNAVAILABLE"), verdict INCOMPLETE,
  exit code 3. Budget accounting: planned 1 request, **0 requests
  consumed** (the generate call was refused before execution), so the
  episode budget stands at 0 of 4 used (tool budget 5).
- Route recorded **gemini-api-incomplete** for this stage as well.
  Per instructions the attempt was made once and not retried; no
  findings exist to triage.

## 4. Upload — PRIVATE, for the owner's viewing

Tooling: `TOOLCHAIN/SYSTEM/scripts/python/youtube_upload.py` via
`runtime/e9/package/publish_e9_part1.py` (the E8 publication script's
shape, minus slot/thumbnail/captions), OAuth token
`~/workspace/user/files/YouTube-OAuth-Token.json`.

- Channel verified FIRST via `channels.list` through the module's
  hard-bound check: **Time And Ledger (UC60bHFNe0g4hlUEC1dyTdog)** —
  the only channel the module accepts; any other channel raises and
  stops the upload.
- Local file hash re-verified against the sealed artifact hash
  before upload (ce8c0eba…, match).
- Uploaded in one resumable insert: packet title + the description
  above, category 27, languages en/en (module defaults, rule P7),
  privacy **private**, **no publishAt**, tags empty, no captions, no
  thumbnail. 'Submit for verification' / 'Verify Branding' never
  touched.
- **Video ID: `hnH-hPPhCIE`**
- **URL: https://www.youtube.com/watch?v=hnH-hPPhCIE**
- Read-back verified field by field: title equal, description equal,
  tags unset, categoryId 27, defaultLanguage en, defaultAudioLanguage
  en, privacyStatus **private**, publishAt absent. Duration: the
  first read-back during processing returned P0D; re-checked after
  processing: **PT9M32S** (YouTube's whole-second rounding of the
  571.133 s master).

## What remains (part 2, after the owner's approval)

Schedule into the next free daily slot 16:00 America/New_York, insert
captions.srt + verify by read-back, set the tag set (draft above, or
as amended), thumbnails + the owner's Studio steps (A/B Test &
compare, location), then seal final_package.
