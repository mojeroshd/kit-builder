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
- Machine QC (P5): gemini_qc run on the final film 2026-12-01
  (4 requests of the 5-request budget: video, audio, stills, text) —
  report at runtime/e12/full-render/gemini-qc-report.json; outcome
  recorded here on completion.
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
