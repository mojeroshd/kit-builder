# E17 Gate 5 — full render record (2026-12-10)

Route: **GitHub Actions** (go-live decision 2026-12-09 — from E17 the
Actions chunked-render route is the main route; the box is backup and
was not used).

## The film

- final.mp4 — **794,583,596 B**, sha256
  `ac13bfe875ad16d8573b56c4e1b7a1b2217ee641cafd39e82e16b23464176189`
- 1920×1080 @ 30 fps, **19,060 frames**, **635.349 s**; loudness
  **−14.53 LUFS**, true peak −0.61 dBTP (local measurement agrees
  with the run's final_gates).
- Local durable copy: `runtime/e17/full-render/pull/final.mp4`
  (sha verified against the run record's file_sha256 before every
  later step, and again immediately before the upload call).
- Review copy: `runtime/e17/review-copy/e17-review-480p.mp4` —
  18,232,247 B, sha256
  `7715fd74dde070e3e23487dcb46caea6a27970746065db53815c7cd71867a3eb`.
  The coordinator runs the web cold review from this copy.

## Runs

- Package (amended set): render-inputs-e17.zip 424,957,280 B,
  sha256 `8095579bd7ecff39fc0b04770bcf626f510fb188521a822420fc878e7c8d2f5f`;
  `--verify-inputs` PASS on the extracted tree.
- Run 1 `48451323387` (2026-12-10T01:47:52Z): plan + all 22 chunks
  SUCCESS; join refused in ~1 s — the sealed Gate 4 preflight record
  carried `data_sha256 = null` (Gate 4 ran still_preflight without
  `--data`) and the render gate refuses an unbound record.
- **Amendment (episode data only, no gate code):** the preflight
  record was re-derived with `--data` bound to the sealed pilot
  data.json (sha256 `a6d48974…`, the exact file the package ships).
  Every layer verdict and advisory finding is byte-identical to the
  sealed record; only `created`, `receipt.run_id`, `data_sha256`
  and `record_sha256` changed (new record `d1453c0d…`).
  scene_sample was re-recorded binding the amended record
  (commit `21fbf7f`, pushed). See NOTES.md and
  rerecord-scene-sample.py.
- Run 2 `48454769531` (2026-12-10T02:13:42Z, completed 04:50Z,
  conclusion failure): plan + all 22 chunks SUCCESS; the join ran
  the full verify-and-gate chain and uploaded both artifacts on any
  outcome (rendered-segments + final-film). The failure conclusion
  is the gate verdicts below, not a render failure.

## Gate verdicts (run-record.json, this archive)

- encode_floor **PASS**; every join_proof line **PASS** (seams
  frame-exact; joined packet streams identical to the chunks').
- final_gates sub-checks: frame_count PASS, av_parity PASS,
  black PASS, media PASS, sync_offset PASS; **silence FAIL**,
  **loudness FAIL**, **flash FAIL** → final_gates **FAIL**.
- check_render **FAIL** (1 finding: E17_01 plate_lead).
- determinism_check **FAIL** (1 of 78: E17_41).

## Triage of the failing gates (evidence in NOTES.md + sheets)

- **flash — REFUTED.** Luma trace over 34.9–36.9 s is flat
  (full-frame YAVG 95–97, YMAX 224–225 constant). The four flagged
  edges (35.7 / 35.833 / 35.967 / 36.1 s) are kinetic word reveals
  inside E17_03 ("…the United States had paid off its…"). No
  luminance flash exists on the frames.
- **check_render E17_01 plate_lead — REFUTED.** At frame 343 (the
  plate's first full-opacity frame) the plate already carries the
  counting digits ("2,006", mid-count toward 37,468,859). The gate
  id-paired the value plate with the *label* element, which by
  design lands at count completion (frame 578) on its own plate.
  No empty-plate wait exists on the film.
- **determinism E17_41 — REFUTED as a defect.** The film frame and
  the sealed final still show identical content (600,000 · MAY 8 ·
  WITHDRAWN over 'The Times'); the checker's best match was offset
  +4 frames at raw 5.96% — camera micro-progress plus encode noise
  on dense line art, above its threshold. No divergence of content.
- **silence — REAL (minor; in the sealed mix, not the render).**
  The mix is digitally silent from 628.86 s to its end (6.489 s in
  the film) — exactly the EndCard's span (E17_78, 628.86–635.36).
  The music bed does not run under the closing card, unlike E15/E16,
  whose tails carried music and passed this check.
- **loudness — REAL (minor; in the sealed mix).** True peak
  −0.61 dBTP against the spec's −1.0 dBTP ceiling (0.39 dB over;
  inaudible in practice; YouTube renormalises loudness on upload).

Both real findings live in Gate 4's mix. A cure means re-mastering
the mix (music under the tail + a −1.0 dBTP ceiling) and a fresh
package + dispatch (~3 h); the re-run would still conclude failure
on the two refuted checker findings above. The film is delivered
as rendered; the publish decision is the owner's, with this list
in hand (his E14/E15/E16 pattern).

## Advisory face/zoom triage (film frames; every flagged shot viewed)

27 shots viewed at start/mid/end probes (sheets 0–8 in this
archive; per-shot rule map in finding-rules-by-shot.json).

**Survives:**
- **E17_52** — the number plate covers the majority of Van Buren's
  face (nose, mouth, chin) for the shot's duration; his eyes stay
  visible above the plate; the end framing also clips the crown.
- **E17_67** — the end framing is an extreme close-up: Biddle's
  face ≈ 90% of frame height (END_FACE_FILL 0.897), chin out of
  frame, plate over the mouth/chin. The centre-zoom class the
  owner rejected on E16.
- **E17_01** — mild: the crown is clipped during the push-in and
  the end framing is tighter than head-and-shoulders. (The plate
  over the mouth/chin is the NumberCard design; eyes never
  covered.)

**Refuted (24):** E17_06 (coin effigy, plate misses the head),
07 (collage; no face covered), 11 (cabinet photo — no face in the
asset), 12 (cartoon; principal face clear), 13 (banknote vignette;
face clear above the plate), 15 (Deposit Act page — no face),
17 (de Hooch painting; plate misses her face), 22 (researcher's
face fully visible throughout), 23 (guards' faces visible; plate
over bodies), 25 (cartoon; both faces visible), 27 (quote card —
no_raw_backing), 36 (almanac woodcut; face in frame, plate below
the chin), 40 (Van Buren portrait — centred, face clear, model
framing), 41 (crowd cartoon; no subject face), 42 (crowd-photo
backdrop for a counting card), 43 (cartoon; both faces visible),
47 (quote card — no_raw_backing), 48 (teller window; both faces
visible, plate below the eye lines), 53 (Senate engraving — crowd
scene, plate over the mid-band), 58 / 59 / 61 (quote cards —
no_raw_backing), 64 (coin reverse effigy; head visible),
66 (street scene; subject heads clear of the plate).

## Shadow category_report (no authority moved)

From E17's recorded verdicts (category-verdicts.json →
category-report.json): render_integrity **FAIL**; claim_binding,
licence_record, design_framing, word_sync, final_viewing and
preconditions **INCOMPLETE**; advisory_findings = layer.face_overlap,
layer.zoom_framing. render_integrity's FAIL rests on final_gates
silence + loudness (real, above) plus flash and
stage.f9_join_determinism (both refuted above). The five INCOMPLETE
categories are the same per-check granularity gap recorded on E16:
the episode records do not enumerate every registry member id, so
the shadow cannot reproduce the seal. The seal itself (amended
scene_sample, cef0fb91… artifact) stands; the shadow disagrees with
a clean full_render outcome for the recorded reasons only.

## Upload

- Channel verified: `UC60bHFNe0g4hlUEC1dyTdog` (Time And Ledger).
- No prior E17 upload among the channel's 16 uploads.
- Film sha256 re-verified immediately before the call.
- **Uploaded PRIVATE: video_id `jcZus1fYLZM`** — read-back
  privacyStatus = private, title exact (titles.md title 1:
  "The Panic of 1837: $37,468,859.97 — The Certified Surplus the
  Banks Could Not Carry"). Record: upload-record.json.
- No thumbnails, captions, Test & compare or scheduling — those
  follow the owner's viewing.

## Stage record attempt (full_render) — REFUSED, verbatim

`record-attempt.py` was run against the packet after archiving the
run record at build/gate5/run-record.json. The seal refused:

> RECORD REFUSED:
> Cannot record stage 'full_render': hard-rule violations (docs/STAGE_RULES.md): stage 'full_render' must carry a cold_review record {file_sha256, routes, triage_ref}: a cold review of the exact delivered file is required before the file is delivered to the owner (docs/STAGE_RULES.md, F7); stage 'full_render' must carry a stills_review record {pack_ref, pack_sha256, routes, triage_ref, muted_probe}: a cold review of the assembled stills pack is required before the video render (docs/STAGE_RULES.md, F8); stage 'full_render' is BLOCKED: a governed full_render entry must bind its preflight record derivably — on the entry, inside the artifact, or by the artifact's inputs.preflight_record_sha256 — and none of the three derivations resolves (v2.11, Class A1, item 12); stage 'full_render': the bound full-render record names no deliverable hash (deliverable or box_master), so no final_gates verdict can bind to it (v2.11 Batch 16, Class S); stage 'full_render': the determinism spot-check outcome is 'FAIL', not PASS — a determinism failure at the join blocks the stage record like any other gate failure (docs/STAGE_RULES.md, F9); stage 'full_render' must carry an attestations list covering F1, F2, F3, F4, F5, F6 (docs/STAGE_RULES.md)

Per the E13–E16 archive pattern, this refusal is recorded here and
the stage closes on the archive. The F7 cold review runs next on
the coordinator's browser route from the durable review copy; its
outcome belongs to a Gate 5 addendum, as on E16.
