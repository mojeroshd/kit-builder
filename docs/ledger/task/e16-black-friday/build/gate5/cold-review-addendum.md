# E16 Gate 5 — final-film cold review: triage and the one fix (2026-12-09)

Reviews ran on ONE 480p copy of the shipped Gate 5 film
(sha256 c37b144e…), uploaded by the agent to each reviewer, per the
standing review-copy rule.

- Gemini (Google AI Studio, Gemini 3.8 Flash, direct upload):
  https://aistudio.google.com/prompts/1TYSDC2SRklfWkaJl6uqPvKQlrEnrOtrO
  — facts clean, sound clean; one finding (G1).
- Qwen (chat.qwen.ai, Qwen3.8-Omni-Flash):
  https://chat.qwen.ai/c/91cf3e7f-6556-4482-bb73-23fcc1424186
  — sound clean; nine findings (Q1–Q9).

## Per-item verdicts (frame / asset / record verified; nothing else changed)

- G1 ($9.42 mint-price card) — REFUTED. Shot E16_60 is a NumberCard2
  with count:true — one continuous count-up to $20.67 (claim C02).
  Frames: 562.0 s = $1.27 · 562.6 = $12.24 · 563.0 = $19.18 ·
  563.3 and 564 = $20.67 held. $9.42 is a passing instant (~562.4 s),
  not a dwell or placeholder.
- Q1 (Speyers attribution, 00:08) — REFUTED. The sealed narration
  "Albert Speyers, James Fisk's broker…" is bound to claim C24
  (corrected form); research-brief §9 records the same attribution
  from the LOC guide / FRBNY chronicle / Ackerman.
- Q2 (steamer photo, 03:34) — REFUTED. Shot E16_23, asset
  photo-steamer; the narration names no vessel ("aboard a Boston
  steamer"); the on-screen credit names the photograph exactly
  ("Fall River steamer Bristol in drydock · New York Public
  Library"); design amendment A8 records the caveat.
- Q3 (the check, 04:23) — CONFIRMED DEFECT (minor), the only one.
  Shot E16_29 (262.7–269.6 s, cue E16_049), KineticStatement over
  asset doc-check-1869. While the narration says "Gould gave him a
  check for ten thousand dollars", the check's face was legible:
  "THE CITY BANKING COMPANY OF MACON", "Macon, Ga. June 14, 1869",
  "Pay to the order of The Nassau Bank — New York", "$182.12",
  drawn on the National City Bank of New York. Qwen's particulars
  were partly wrong (amount is $182.12, not $182.17; date June 14,
  1869, not 1870) — the substance stands. The pool record itself
  stated the asset is "a period check of the kind Gould handed
  Butterfield, not that check itself", but judged strictly under
  documents-are-evidence, a legible contradicting document is a
  defect. Fixed — see below.
- Q4 ("LARES" statute heading, 02:29) — REFUTED. The asset itself
  (doc-public-credit-act.jpg, full resolution) is 16 Stat. 1 —
  "CHAP. I. — An Act to strengthen the public Credit", "APPROVED,
  March 18, 1869" — exactly the S15 Public Credit Act page. A 480p
  confabulation.
- Q5 (Gould portrait, 05:59) — REFUTED. Shot E16_39, asset
  photo-gould-c = LOC item 2005691512, "Jay Gould, three-quarter
  length portrait, seated" — a younger, age-correct 1869 likeness
  (he was 33). (Pool prose nit only: "clean-shaven" sits oddly
  beside the visible mustache — a record wording blemish, not an
  identity error.)
- Q6 (repeated Harper's engraving) — REFUTED. 00:04 =
  photo-panic-floor ("SCENE IN THE GOLD ROOM… SEPTEMBER 24, 1869");
  07:41 = photo-stock-board ("THE NEW YORK STOCK EXCHANGE BOARD IN
  SESSION, SEPTEMBER 25, 1869"). Two distinct plates, two distinct
  assets.
- Q7 (wrong-period B-roll ×3) — ACCEPTED-BY-DESIGN. Each object's
  true date is disclosed in its own on-screen credit — 1877 $50
  Half Union pattern (E16_27), Winslow Homer "In the Wheatfield"
  (1873) (E16_54, wheat-fall beat C33), U.S. Military Telegraph
  Corps, Richmond 1865 (E16_46, Treasury-telegram beat).
- Q8 (cropped "THE GOLD INDICATOR", 00:16) — REFUTED. Frames at
  20 s and 23 s show the complete credit line "Medbery, Men and
  Mysteries of Wall Street (1870), plate 'THE GOLD INDICATOR' ·
  Internet Archive" wholly inside the frame.
- Q9 (quote fragment, 05:46) — REFUTED. quotes-plan.json binds
  C17's card text exactly as displayed ("very much annoyed by your
  speculations. You must close them as quick as you can."); the
  narration supplies "the President was" outside the quotation
  marks, matching the letter's record.

## The fix (asset level, smallest)

Route taken: re-crop doc-check-1869 in place to the check's own
engraved vignette. The verso was fetched and rejected: Smithsonian
NPM object 2011.2005.711 verso (ids.si.edu id NPM-2011_2005_711b)
carries a legible blue "PAID / JUN … 186…" stamp and the mirrored
$182.12 — it fails the same test.

- Crop via the pipeline's own operations on the raw
  (src-raw/check-1869.jpg, 3000×1466): explicit CROP entry in
  runtime process_assets.py — fractions (0.0094, 0.0192, 0.3633,
  0.5076) → box px (28, 28, 1090, 744) → new asset 1062×716,
  sha256 1508d3c0f2079f59…, saved at the canonical
  assets/doc-check-1869.jpg (JPEG quality 92, pipeline-identical).
  Contents: the vignette (three children reading), the GEORGIA
  strip, guilloche texture, pencilled "57", faint mirrored
  endorsement scrawl at the right edge (illegible show-through).
  No bank header, check number, date, payee prompt or name,
  amount, drawee, or signature. Measured before cropping: date
  line at raw x≥1348, filled payee swash top at raw (1097, 738) —
  excluded by the right edge (1090); payee-prompt ascender tops at
  raw y≈749 — excluded by the bottom edge (744); vignette bottom
  at raw y≈738 < 744.
- Ink-box audit re-run on the cropped asset: margins
  [0.0, 0.0, 0.0, 0.0], worst one-sided 0.0 — PASS.
- Originals preserved: uncropped source (3000×1466) at
  assets-original/doc-check-1869.jpg; the pre-crop working file
  (2560×1251) at assets-original/check-1869-filled-face-2560.jpg.
- Face/focal re-measured fresh on the crop (frozen
  face_overlap.enumerate_backing): faces [0.5582, 0.2942, 0.6461,
  0.4584] score 0.891 (principal) and [0.38, 0.3683, 0.463, 0.5129]
  score 0.881; focal {x: 0.6021, y: 0.3566}. Updated for this asset
  only in the runtime face-measurements.json + focals.json; packet
  pool.json gained the face update + a crop_note field (identity /
  licence text unchanged); shotlist.json E16_29 props.focal updated
  to match.
- Commits: eb21d6e (crop + records), 5c849b4 (preflight amendment).

## Preflight amendment

Full preflight re-run on the corrected tree — PASS, all blocking
layers (validator, layout, geometry, word_sync, assembly,
window_gates, stills_pack, band_fit, face_stage, endcard,
chart_plate_margin, spec_parity, audio_denylist). Advisory only:
face_overlap FAIL 67 findings, zoom_framing FAIL 47 findings
(E16_29 contributes 4 face_overlap + 1 EYE_TARGET zoom findings —
judged on the viewed stills and the corrected film's frames: the
statement plate crosses the standing girl's eye line at frame 0;
the principal face (the boy) is clear in both stills and in the
film frames; same non-defect class as Gate 4's advisory findings
on engravings under plates). New preflight record sha256
3f702a90376d06f959320e30d873307a2db9862383315eda9c7e24cdef619aaa,
receipt commit eb21d6e, dirty=false. scene_sample re-recorded
against it; episode_state check clean (two advisory layers noted).
E16_29 stills re-rendered (old 3 deleted first) and viewed: no
legible amount/payee/date anywhere; statement text untouched;
credit unchanged.

## Re-render (box, Gate 5 pattern)

New inputs package inputs-fix.zip, 333,340,119 B, sha256
b07567139e14b52a2680b5ec4825bfaa3e7ef6425a2638854621de874c0de48e;
--verify-inputs PASS on the extracted tree. Pushed in 99 raw parts
of 3,400,000 B via dvb exec stdin, sequentially (parallel pushes
all failed), per-part remote sha256 verified; assembled zip sha
matched local.

Encoder incident: the one re-rendered chunk (SegB frames
1800–2699, the E16_29 chunk) carried an x264 core 165 r3222 SEI /
30-byte SPS, while every Gate 5 chunk carries core 164 r3108 /
42-byte SPS (VUI-tail difference only; profile, level, dims,
colour, rate, time_base identical; the packaged compositor
binaries are sha-identical between the two input packages). The
SegB join proof therefore failed chunk-contract + parameter-sets.
Rather than chase the encoder-selection mechanism, SegB was made
internally uniform with the current encoder: all other SegB
chunks re-rendered fresh from the same verified inputs, SegB
re-joined (join proof PASS). assemble_final checks only one
dimensions tuple across segments; the film additionally passed a
full decode pass locally (see below).

Corrected film: sha256
186e6179c6ab6318b8f42073e33e65f74c199f3a942382d72d69047681869863,
777,415,007 B, 18,120 frames, video 604.00 s / audio 604.01 s,
−14.83 LUFS. Gates on the corrected film: join_proof every leg
PASS (all segments + assembly); determinism_check PASS;
check_render PASS (0 blocking, per the full-pass outcomes);
final_gates 7/8 PASS — frame_count 18120/18120, av_parity,
silence (0 events), black (0 events), loudness, media,
sync_offset all PASS; only flash FAIL, the identical single
cluster as Gate 5 (edges [16.367, 16.467, 16.567, 16.667]),
already disproven by luma trace at Gate 5 (one hard cut into a
brighter shot); advisory class, topic closed by owner ruling
2026-11-30. Frames at 263/265/267/269 s extracted from the
corrected film and viewed: vignette backing only, no legible
amount/payee/date, statement text complete, credit unchanged.
Local pull verified slice-by-slice (990 slices, per-slice sha256);
local film sha == box sha; local full decode pass zero errors;
frames at the segment boundaries (~201 s, ~400 s) viewed clean.

## Upload

Corrected film uploaded PRIVATE on Time And Ledger (channel
UC60bHFNe0g4hlUEC1dyTdog), title = titles.md title 1, file sha256
re-verified == the checked corrected film immediately before the
call. New video id + read-back: see fix-upload-record.json beside
this addendum. The superseded private upload jOTqKB00wLY was then
deleted and verified gone. No thumbnail/captions/schedule changes.
One upload incident, repaired the same day: the first insert's
title lost its two "$1" sequences to shell expansion in the launch
command ("…: 5 Million … 00 Million Vault"); the title was
repaired via videos.update (snippet only, privacy untouched) and
verified by length + sha256 + equality against titles.md title 1
(fix-title.py beside this addendum).
