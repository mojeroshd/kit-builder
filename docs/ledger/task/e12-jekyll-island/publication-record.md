# E12 — Publication record (final_package, executed by hand under the Gate 5 council ruling + owner approval)

The sealed-record route (set-visibility) cannot run for E12: full_render
has no machine entry (see gate5-council-ruling.md — the same frozen-gate
limitation as E11), so the final_package verify has nothing to bind.
Publication therefore proceeds under the ruling, with each step executed
and read-back verified by the coordinator through the YouTube Data API
v3 — the substance of P1–P7, without the record that cannot honestly
exist.

- Video: PSUJTDuzYAc — "Jekyll Island 1910: The Secret Fed Meeting"
  (publication package, recommended title 1 of 3).
- Upload: private viewing draft, 2026-12-01; the upload record
  (gate5/upload-record.json) binds sha256
  aa1c600bef31919eaea4d40d6fb7aeb28ae4c8a59c912ae3b20619e3075a95d2
  (the ruling's file). Channel verified UC60bHFNe0g4hlUEC1dyTdog (P2).
- Council + owner ruling: شورا ACCEPT ×3 (Xingchi; Sim conditional,
  A/B/C all met; Duck, both conditions met) — gate5-council-ruling.md.
  Owner viewing + approval 2026-12-01 21:21 EST («تاییده میتونه بره
  اسکجول» — approved, it can go to schedule; «هیچ چشمکی دیده نشد» —
  no flash seen, the finding having been disclosed to him in plain
  words before he watched). His approval is the episode-only bitrate
  release (7,901 kbps vs the 8,000 floor).
- Captions (P3): captions.srt inserted as a separate English track;
  read-back verification compared cue-by-cue — 89 cues matched the
  local file (publish_e12_phase1.py, 2026-12-01).
- Metadata read-back (P7): title as above; 14 tags from the package;
  category 27; default language en / audio en; madeForKids false;
  description 1,498 bytes as packaged.
- Playlists: added to "Gold & Silver | Time And Ledger"
  (PLM0mXuLjdWnw) and "Panics & Crashes | Time And Ledger"
  (PLHmbfiC1TpXQ); membership verified by read-back for both.
- Scheduling (P1): slot rule checked (no other scheduled videos);
  publishAt set to Thursday 2026-12-03 21:00 UTC (16:00
  America/New_York) via videos.update; read-back confirms
  privacyStatus private + publishAt 2026-12-03T21:00:00Z.
- Machine QC (P5): gemini_qc run on the final film 2026-12-01 —
  3 requests served of the 5-request budget across two runs (run 1:
  text + audio; run 2: stills; the video pass was refused by the
  provider with HTTP 503 on both runs, 0 requests served). Full
  combined outcome in the "Machine QC" section at the end of this
  record. (This line corrects an earlier draft of itself that said
  "4 requests" and implied all four passes ran in run 1 — they did
  not; flagged by the v2.12 شورا verification pass, 2026-12-01.)
- Thumbnail (P4): the owner rendered 12 images (Nano Banana,
  2026-12-01 zip) from the coordinator's three prompts; the
  coordinator viewed all 12 and picked one per pairing, typeset the
  texts (NotoSansDisplay-Black, white with black stroke, 1280×720;
  runtime/e12/thumbs-final/):
  1. ★ T1-table.jpg (sha256 a2f3111a…) — the six men around the table,
     text "THE SECRET FED MEETING", paired with the recommended
     title. SET via thumbnails.set; read-back shows the custom maxres
     thumbnail live.
  2. T2-hunters.jpg (sha256 d52d54c4…) — the private car and the
     hunters, text "THEY HID THEIR NAMES", paired with title 2.
  3. T3-document.jpg (sha256 b57417bd…) — the Reserve Association
     document, text "THE PLAN THAT BECAME THE FED", paired with
     title 3.
  T2/T3 are held for the owner's Studio Test & compare. Two of the
  twelve renders were defective and were not used: one document
  render is upside down (its title reads inverted) and one repeats
  "OF AMERICA" in its title; the owner was told plainly.
- Owner's manual Studio steps (flagged once, not gating): A/B Test &
  compare (with pairings 2/3), video location.

## Machine QC (Gemini API route) — combined outcome, 2026-12-01

Two runs (budget 5 requests/episode; 3 used):
- Text pass (run 1): CLEAN — every claim in the narration supported.
- Audio pass (run 1): 34 findings, ALL triaged as artefacts of the QC
  input file (it carried the packet header + section headings, which
  the pass counted as dropped words; "per cent" vs transcript
  "percent"; the third heard "dollars" is a transcript phantom — the
  locked narration contains exactly two, verified). The sealed Gate-3
  word-sync audit is authoritative; no real defect.
- Stills pass (run 2): CLEAN — the 2 film stills + all 3 final
  thumbnails checked: highlight bars correctly aligned with the
  document lines, text fully legible, no clipping or overflow, no
  duplicate visuals.
- Video pass: NOT COMPLETED — Gemini returned HTTP 503 ("model
  experiencing high demand") on both runs, 0 requests served. This is
  a provider outage, not a film finding. The film itself was
  frame-verified by the coordinator (152+ frames across the E11/E12
  checks), cold-reviewed by three routes at Gate 4, and viewed and
  approved by the owner. Retry 3 ran 2026-12-02 (~03:51 EST): the
  provider dropped the connection without a response, again 0
  requests served (total QC spend unchanged: 3 of 5). One final retry
  is planned on Dec 3 before publication; if the provider is still
  down, the waiver will be carried by a registered, episode-scoped
  exceptions-register row (not by this prose alone — defect-hunt
  finding, ChatGPT round, 2026-12-02) and publication proceeds on the
  completed evidence.
