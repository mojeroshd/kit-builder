# E17 Gate 5 — full render step log (2026-12-09/10)

Route: GitHub Actions FIRST (go-live decision 2026-12-09, after the
3-episode parity calibration). Box is backup only.

## Sealed set (Gate 4)
- Branch episode/e17 @ f4db5b7; scene_sample entry cef0fb91…;
  preflight record afd20327… (packet build/preflight-record.json).
- Blocking layers all PASS. Advisory: face_overlap FAIL (108
  findings / 22 shots), zoom_framing FAIL (28 / 13 shots) —
  triage map: advisory-findings-by-shot.json (this dir).
- Segments: SegA 6498 + SegB 6323 + SegC 6239 = 19,060 frames,
  1920x1080@30. Mix: runtime/e17/samples/mix-mastered.wav,
  sha256 4c5ccc3e…, 635.36 s, REL −13.94 dB, −14.53 LUFS.

## Package
- Staging = Gate 4 pilot copied to staging/ (node_modules
  excluded), package.json bumped to the production pin Remotion
  4.0.546 (@remotion/cli + remotion + @remotion/layout-utils —
  the calibration pattern); package-lock.json generated clean
  from package.json alone (zero "link": true; resolves 4.0.546).
  data.json in staging hashes a6d48974… == the pilot's.
  (First bump attempt silently skipped: the tar extract exited
  nonzero on ownership warnings and broke the && chain; the lock
  regenerated after the bump was verified in place.)
- Bindings verified against the sealed record before packaging:
  shotlist / pool / cues / manifest / stills-pack pack.json all
  hash-equal (record's data_sha256 field is null; the packager's
  own --verify-inputs re-derivation is the binding proof).
- First packager run died at 416 MB with EDQUOT (home quota).
  Freed ~2.0 GB of reproducible build products of CLOSED
  episodes (hashes stand in their packets' Gate 5 records):
  e10 scenes samples zips x4, e12/e13/e14 full-render inputs.zip,
  e1 frozen render-inputs zip, e7 frozen render-segments zip,
  mlai kit-builder zip. Partial zip deleted; rebuild clean.
- render-inputs-e17.zip: 424,957,247 B, sha256
  fa52e13c6317bcd3abd18c46ca1274b54e223fbdc09bad8903cb51a82a269ee2.
  Audio master packaged at gates/audio-master.m4a (packaged
  sha256 6276533d…); 78 determinism key stills at gates/stills/;
  plan.json final_gates {segment SegA, plan_frames 19060}.
- --verify-inputs on the extracted package: PASS ("preflight
  record verified (self-hash + shotlist binding; package
  derives FULL)").

## Dispatch
- Prerelease `e17-inputs` on mojeroshd/kit-builder, target main
  @ e9376e4, asset render-inputs-e17.zip 424,957,247 B,
  draft=false verified via API before dispatch (the ep3 draft
  lesson).
- Workflow run 48451323387 dispatched 2026-12-10T01:47:52Z from
  main @ e9376e4: inputs_tag=e17-inputs,
  inputs_sha256=fa52e13c…, chunk_frames=900, all segments.
- Watcher: watch-actions.sh (5-min poll, state changes only).

## Run 1 failure + amendment (2026-12-10)
- Run 48451323387: plan OK, all 22 chunks OK, JOIN FAILED in ~1 s:
  render_chunks refused — "preflight record binds no data_sha256".
  Gate 4 ran still_preflight WITHOUT --data, so the sealed record
  carries data_sha256 = null. No final-film artifact was produced.
- Fix (episode data only, no gate code): still_preflight re-run
  with --data = the sealed pilot data.json (sha256 a6d48974…, the
  exact file the package ships). New record d1453c0d…: every layer
  verdict and advisory finding byte-identical to the sealed record;
  only created / receipt.run_id / data_sha256 / record_sha256
  differ. scene_sample re-recorded binding the amended record
  (rerecord-scene-sample.py; first attempt refused on a missing
  triage_sha256 in the passed dict — supplied the file's true hash,
  accepted). Commit 21fbf7f on episode/e17, pushed.
- Package rebuilt: render-inputs-e17.zip 424,957,280 B, sha256
  8095579bd7ecff39fc0b04770bcf626f510fb188521a822420fc878e7c8d2f5f.
  --verify-inputs PASS on the extracted tree. Release asset
  replaced on e17-inputs (size verified via API, draft=false).
- Run 2 dispatched: 48454769531, 2026-12-10T02:13:42Z.

## Run 2 outcome (48454769531, completed 2026-12-10T04:50Z, failure)
- All 22 chunks + plan SUCCESS. Join ran the full chain (~2.3 h in
  the join step; the workflow's own projection for a full-episode
  join is ~3.6 h) and uploaded artifacts on any outcome:
  rendered-segments (740 MB) + final-film (756 MB artifact).
- FILM: final.mp4 794,583,596 B, sha256
  ac13bfe875ad16d8573b56c4e1b7a1b2217ee641cafd39e82e16b23464176189
  (verified locally == the run record's file_sha256). 1920x1080@30,
  19,060 frames, 635.349 s, LUFS -14.53, TP -0.61 dBTP (local
  loudnorm agrees with final_gates).
- Gate outcomes (run-record.json): encode_floor PASS; every
  join_proof line PASS (seams frame-exact, packet streams
  identical); determinism_check FAIL (1: E17_41); check_render
  FAIL (1: E17_01 plate_lead); final_gates FAIL (3: silence,
  loudness, flash). frame_count / av_parity / black / media /
  sync_offset PASS.
- Triage (full record: gate5-record.md):
  * flash REFUTED — luma trace 34.9-36.9 s flat (YAVG 95-97,
    YMAX 224-225 constant); the 4 "edges" at 35.7-36.1 s are
    kinetic word reveals inside E17_03.
  * check_render plate_lead REFUTED — at frame 343 the plate
    already carries the counting digits ("2,006"); the gate
    paired the value plate with the label element, which by
    design lands at count completion on its own plate.
  * determinism E17_41 REFUTED as a defect — film frame and the
    sealed final still show identical content (600,000 / MAY 8 ·
    WITHDRAWN over 'The Times'); residual is camera
    micro-progress + encode noise on dense line art (best match
    offset +4, raw 5.96%).
  * silence REAL (minor, in the sealed mix): the mix is digitally
    silent from 628.86 s to its end — exactly the EndCard's span
    (E17_78, 628.86-635.36). The music bed does not run under the
    closing card, unlike E15/E16 whose tails carried music.
  * loudness REAL (minor, in the sealed mix): true peak
    -0.61 dBTP vs the spec's -1.0 ceiling (0.39 dB over;
    inaudible; YouTube renormalises regardless).
  Both real findings live in the Gate 4 mix, not the render. A
  cure means re-mastering the mix (music tail + TP ceiling) and
  a fresh package + dispatch (~3 h); the re-run would still
  conclude failure on the two refuted checker findings. The
  film is uploaded as rendered; the decision is the owner's,
  with this list in hand (his E14/E15/E16 pattern).

## Advisory triage (film frames, EVERY flagged shot viewed)
27 shots viewed at start/mid/end probes (triage sheets 0-8).
SURVIVES:
- E17_52 — number plate covers the majority of Van Buren's face
  (nose/mouth/chin) for the shot's duration; eyes stay visible;
  end framing clips the crown. (face area + FACE_OUT_OF_FRAME)
- E17_67 — end framing is an extreme close-up: Biddle's face
  ~90% of frame height, chin out of frame; plate over the
  mouth/chin. (END_FACE_FILL 0.897) The E16 centre-zoom class.
- E17_01 — mild: crown clipped during the push-in; end framing
  tighter than head-and-shoulders. Plate over mouth/chin is the
  NumberCard design; eyes never covered.
REFUTED (24): E17_06 (coin effigy), 07 (collage, no face
covered), 11 (no face in the asset), 12 (cartoon; principal face
clear), 13 (note vignette face clear), 15 (document page, no
face), 17 (painting; plate misses the face), 22 (face fully
visible), 23 (faces visible; plate over bodies), 25 (cartoon
faces visible), 27 (quote card, no backing), 36 (woodcut face in
frame, plate below chin), 40 (model framing, face centred and
clear), 41 (crowd cartoon, no subject face), 42 (crowd-photo
backdrop), 43 (cartoon faces visible), 47 (quote card),
48 (both faces visible, plate below eye lines), 53 (assembly
crowd scene), 58/59/61 (quote cards), 64 (coin effigy),
66 (street scene, subject heads clear).

## Review copy
- runtime/e17/review-copy/e17-review-480p.mp4: 18,232,247 B,
  sha256 7715fd74dde070e3e23487dcb46caea6a27970746065db53815c7cd71867a3eb,
  854x480, 635.349 s. (First encode at CRF 30 came out 27.0 MB —
  above the ~17-26 MB band; re-encoded at CRF 34.)

## Shadow category_report
- From E17's recorded verdicts (category-verdicts.json):
  render_integrity FAIL; claim_binding / licence_record /
  design_framing / word_sync / final_viewing INCOMPLETE;
  preconditions INCOMPLETE; advisory_findings = the two layers.
  Same granularity gap as E16 (episode records do not enumerate
  every registry member id). render_integrity's FAIL rests on
  final_gates silence + loudness (real, above) + flash
  (refuted) and stage.f9_join_determinism (refuted). The shadow
  therefore disagrees with a clean seal for recorded reasons;
  no authority moved.

## Upload
- Driver verified channel UC60bHFNe0g4hlUEC1dyTdog; no prior
  E17 upload among 16 channel uploads; film sha re-verified
  immediately before the call. Uploaded PRIVATE:
  video_id jcZus1fYLZM. Read-back: privacyStatus=private,
  title exact (titles.md title 1). No thumbnails / captions /
  Test & compare / scheduling — those follow the owner's viewing.
