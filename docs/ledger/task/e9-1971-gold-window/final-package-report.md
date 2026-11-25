# E9 final_package — PART 2 report (2026-11-25)

The owner viewed the private upload and approved the film AS-IS
(`owner-decision-20261125.md`). This part schedules and packages the
video, then seals the stage. Artifact of record:
`final-package-record.json` (this report + the part-1 report are its
seal evidence). Tooling: the kit's `youtube_upload` module via
`runtime/e9/package/publish_e9_part2.py` + `publish_e9_part2b.py`;
channel verified via `channels.list` (module-hard-bound) before
every call: **Time And Ledger (UC60bHFNe0g4hlUEC1dyTdog)**.
'Submit for verification' never touched.

Video: **`hnH-hPPhCIE`** — https://www.youtube.com/watch?v=hnH-hPPhCIE
(the sealed `e9-full-v2.mp4`, sha256 `ce8c0eba…`).

## 0. Fix2 cleanup check (owner stopped fix2; no E9 re-render)

Verified before anything else: the stopped fix2 agent changed
nothing. Worktree git status clean (only the pre-existing untracked
fix1 `preflight-work/` directory), no fix2 commits (HEAD `ea477d1`
= part 1), no stash, no worktree file modified after 13:10 UTC and
no `runtime/e9` file modified after 13:25 UTC (the fix2 window).
The production data hashes exactly to the sealed corrected state —
`runtime/e9/frozen/shotlist.json` `d997c73b…`, `pool.json`
`1f39bdf4…`, `manifest.json` `c62a1916…`. Nothing to revert; the
episode proceeds on the sealed state. (The packet's own
`shotlist.json` remains the scene-sealed `40963508…` by design —
the corrected state is bound by the full-render record, per the
post-seal correction disclosure.)

Environment note: `stage_preflight.py --gate 5` cannot run in this
VM (no `/data` sandbox layout — the same documented gap as at the
full_render seal); the episode-state gate itself ran and passed.

## 1. Schedule (P1, P2)

- Slot rule applied by the module before any change:
  `_scheduled_publish_ats` read the channel's held publishAts —
  `2026-11-25T21:00:00Z` (E7) and `2026-11-26T21:00:00Z` (E8) —
  and `validate_publish_slot` confirmed the target free and exact.
- Applied via `videos.update` on the existing video: status
  private + **publishAt `2026-11-27T21:00:00Z`** = **Fri
  2026-11-27 16:00 America/New_York** (EST, UTC−5).
- **Read-back VERIFIED** (after propagation, see §4):
  `privacyStatus` **private**, `publishAt` exactly
  **`2026-11-27T21:00:00Z`**, title and description unchanged.

## 2. Captions (P3)

- Inserted `runtime/e9/package/captions.srt` (sha256
  `d6c7db22…`, 108 cues; part 1: `validate_srt` PASS, max adjacent
  overlap 0 ms, the F24 exactly-333 ms trap does not bite).
- **Read-back VERIFIED** — the only proof that counts: one en
  standard (non-ASR) track is serving; `verify_captions` downloaded
  it and matched **all 108 cue texts** to the local SRT; an explicit
  timing comparison found **108 timed cues, max start/end deviation
  0 ms**.

## 3. Tags

Set in the same `videos.update` (the part-1 DRAFT set of 13; no tag
set was recorded in the packet). **Read-back VERIFIED set-equal:**
nixon shock · gold window · bretton woods · gold standard · richard
nixon · john connally · camp david 1971 · robert triffin · time and
ledger · economic history · financial history · money history ·
american history.

## 4. One honest wrinkle (recorded, not hidden)

Part 2's first script applied the update (HTTP 200) and asserted
out on its immediate read-back: `publishAt` read back as None —
YouTube propagation lag, not a failed update. A fresh read-back
minutes later showed the publishAt and all 13 tags in place.
`publish_e9_part2b.py` re-verified schedule + tags with retries,
then ran captions and thumbnail. No duplicate scheduling exists:
one video, one publishAt, confirmed by the final read-back
(`runtime/e9/package/publish-part2-result.json`).

## 5. Thumbnails (P4) — agent fallback set

The owner provided no Nano Banana images for E9, so the agent
fallback was generated: three dramatic scene-style candidates from
the episode's own material, polished programmatically to exactly
1280×720 with crisp gold serif text (E8 polish route; downscale/
crop from native 1920×1280 generations, never enlarged). The
toolchain `thumbnail_contract.py` checker **PASSES** the directory
(3 distinct decodable JPGs, 16:9 within 1%, ≥1280×720, ≤2 MB).
Files in `runtime/e9/package/thumbnails/` (+ sources in
`thumb-src/`, polish script `polish_thumbs.py`); mobile-size
legibility was inspected on 320×180 previews.

Three pairings (packet title candidates, `00_PLAN.md`) for the
owner's Studio A/B Test & compare:

1. ★ **SET on the video** — title 1: *"Temporary" for Fifty Years:
   The Sunday Night America Closed the Gold Window* × `01_A.jpg`
   (sha256 `83a1fdd6…`) — Nixon's Sunday-night address, text
   "TEMPORARY" / FOR FIFTY YEARS. Read-back: thumbnail serving in
   all sizes (default/high/maxres/medium/standard).
2. Title 2: *Three Dollars of Claims for Every Dollar of Gold…* ×
   `02_B.jpg` (sha256 `8b136717…`) — gold bars vs the towering
   paper claims, text 3 CLAIMS / 1 BAR OF GOLD.
3. Title 3: *The Warning Was Eleven Years Old: Triffin, Nixon, and
   the End of the Gold Dollar* × `03_C.jpg` (sha256 `50d9a505…`) —
   the Camp David lodge table, text ONE SECRET WEEKEND.

**Owner note:** these are the fallback set — the owner can swap in
his own thumbnails in Studio at any time before publication
(Fri 2026-11-27 16:00 ET); his own versions take priority.

## 6. Owner's remaining Studio steps (flagged once, not gating)

**A/B Test & compare** with the three pairings above, and
**location** — both are Studio-manual steps with no API. The
schedule does not wait for them.

## 7. Machine QC (P5)

Executed inside its code-enforced budget at every stage; the
Gemini API route returned provider HTTP 503 at scene, full-render
and package attempts (0 requests consumed, budget 0 of 4) —
recorded **gemini-api-incomplete**; the hear+see cold review of
record stands on the routes bound at the full_render seal.
