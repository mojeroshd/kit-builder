# v2.11 Batch 16 — the targeted re-check fix round
# (seal trust, presentation-timeline sync proof, derivation/
# proof independence, spec schema validation, flash region
# accounting, assembly binding, roll-up identity, publish path)

Base: 7d907f9 (Batch 15 acceptance). Source of the scope:
`runtime/v211-triage/recheck/SYNTHESIS.md` — eight root
classes (S, T, G, P, F, A, R, U), the partials/residuals,
the six decided شورا inputs (council-duck.md), and the
explicit NOT-in-scope list. Every confirmed construction
lives in the verifier reports (verify-a/b/c/d/e,
recheck-xingchi-output-final, report4-windows,
mutation-sweep/report) with its reproduction script; those
scripts are the fixture seeds.

Discipline (Batch 14/15 discipline + this round's standing
rule): inventory recorded BEFORE any code change; baseline
sweep run TO COMPLETION before the first edit (PM-B12-1);
every fixture RED first at the pre-batch tree for the
designed reason, receipts kept; pre-registered CE list —
any verdict/metric/exit moving outside it is a defect until
adjudicated here with evidence; **every fix ships with its
±1-field VARIANT as a fixture alongside the literal
construction (report #4's pattern; a fix verified only
against its literal fixture is unfinished)**; one full
END-TO-END CLI run per touched tool; post-mortem in this
ledger BEFORE any retry; a suite's receipt is its final
line + exit, never a grep count (PM-B14-2); lessons
append-ready to `runtime/v211-triage/lessons-pending-
batch16.json` only (append_lesson.py never run on this
branch). Fix by CLASS per the synthesis directions — never
patch a single literal construction. Where a direction and
the code disagree, follow the direction and note the
deviation here.

## 0. Verification-run matrix (updated AS WE GO)

| # | Run | Commit | Result |
|---|---|---|---|
| 0.1 | Baseline sweep (run_suites.sh baseline) at the untouched tree | 7d907f9 | PARTIAL — lines through test_v211_batch14 rc=0 are the true baseline; later lines tainted (PM-B16-1) and superseded by 0.1b |
| 0.1b | Baseline-rest (batch15, batch15_h, batch2–9, youtube_upload, negative suites, py313 set) on the PRISTINE worktree kit-wt-v211-b16base | 7d907f9 | DONE — all rc=0 under the correct interpreters. The two rc=1 lines in the first (plain-python3) pass (batch6, fix3_face_negative_tests) are interpreter artifacts: both suites need cv2 and their py313 lines read rc=0 (PM-B16-3) |
| 0.2 | Corpus grid PRE (corpus_replay on a fresh copy of 7d907f9) | 7d907f9 | PENDING |
| P.1 | test_v211_batch16 section P (30 fixtures) | working tree (Class P edits) | ALL PASS |
| F.1 | test_v211_batch16 section F (13 fixtures) + exhibit re-runs (inv 21 FAIL / redphase 39 FAIL / patch PASS — pinned counts preserved) | 6312ee0 | ALL PASS |
| T.1 | test_v211_batch16 sections P+F+T (64 fixtures) | working tree (Class T edits) | ALL PASS (run b16-run11) |
| T.2 | Hark addendum fixture B16-T9 (600 s, 230 s substituted between the old windows) + honest 600 s control | working tree | ALL PASS (run b16-run13; T9/T9c inside the 66) |
| F.2 | Dither addendum fixtures B16-F8 set (60 px + 12 px, 5 Hz and Hark's 3 Hz; full-field 3 Hz boundary control) | f6ffdda | ALL PASS (run b16-run15; 72 fixtures total) |
| S.1 | Full suite run b16-run16 | working tree (S/A edits landing concurrently) | rc=1, PROVISIONAL (edits landed mid-run): S1 set PASS; S2/S2v/S2c failed on two root causes fixed in code the same night (planted-seal check ran after load(); S2c lacked attestations) |
| S.2 | Full suite run b16-run17 (settled tree, buffered) | working tree | DIED SILENTLY mid-section-A (PM-B16-4). Before dying: P/F/T ALL PASS, section S ALL PASS (24 fixtures incl. the S2/S2c fixes). Section A: A1 PASS; A1c/A1v/A1w/A2 FAIL — root cause is a FIXTURE defect (PM-B16-5), fixed |
| S.3 | Full suite run b16-run18 (unbuffered, setsid) | working tree | rc=1 by CRASH at A6v's assert (traceback in log — the unbuffered log did its job). P/F/T/S ALL PASS (110 fixtures). Section A: A1 FAIL + A6 FAIL + crash — two fixture defects and ONE code defect (below) |
| S.4 | Full suite run b16-run19 | c8bb2d8 | DIED at 28 PASS lines — the runtime service restarted mid-run (PM-B16-6); superseded by S.5 |
| S.5 | Full suite run b16-run19b (committed tree) | c8bb2d8 | **179 PASS, ALL PASS** |
| S.6 | Fresh-copy run b16-run20 (corpus-tree-post, a different path; includes the S5f corpus fix + the final trigger condition) | c865d9a tree | **180 PASS, ALL PASS** |
| C.1 | Corpus grid PRE (packets E1, E3–E10, LAB from batch15's corpus-tree-pre) | 7d907f9 + packets | DONE (row 0.2's PENDING resolved here and below) |
| C.2 | Corpus grid POST, first pass | c8bb2d8 tree | ONE diff: E8 full_render/final_package — E8's shipped v2.3-era doc carries `final_gates` as a PROSE STRING and the era-content trigger misread it as era content (fixed in c865d9a: a `final_gates` key counts only when it is a structured dict; fixture B16-S5f pins E8's exact shape) |
| C.3 | Corpus grid POST, second pass | c865d9a tree | **ZERO diffs PRE vs POST** |
| A.1 | Acceptance sweep (run_suites.sh acceptance, all suites 0–16 + negatives + py313 set) | c8bb2d8 tree (see the timing note in §5 addendum) | DONE — every rc mover adjudicated in the §3 addenda / §5 addendum; zero unexplained diffs |
| A.2 | Post-adjudication re-runs on the final tree: render_pipeline_negative_tests; test_v211_batch7; test_v211_batch15_h; test_v211_batch16 | final tree | render_pipeline **PASS** (closed by the §H scoping, §5 addendum); batch7: D2 PASS, D1 stands as the recorded deviation (§5 addendum); batch15_h: only the two CE-B16-P1 H8 plant failures; batch16 run21 (b16-run21-final.log): **180 PASS, ALL PASS** |
| E.1 | E2E final_gates on E10's REAL master (562.43 s, plan 16873) + shipped spec | final tree | RAN END TO END: sync_offset PASS (113 tiled windows, both decodes, worst |offset| 0.0003 s), frame_count/parity/silence/black/loudness PASS; media FAIL on E10's known shipped non-conformances (no faststart, elst present, sRGB transfer tags, 6869 kbps < 8000 floor — grandfathered, shipped); **flash FAIL — verdict CHANGED from Batch 14 (see §6)** |
| E.2 | E2E flash_check on E9's REAL master (571 s) | final tree | **FLASH FAIL — verdict CHANGED from Batch 14 (see §6)**: 62 flashes counted; non-exempt cluster of 4 within 0.233 s at ≈69.4–69.7 s |
| E.3 | E2E youtube_upload CLI refusal (real entry point, E10's real master, --captions without --state/--alignment) | final tree | Refuses rc=2 with the Class U message BEFORE any network call |
| E.4 | E2E deliverable_spec: the shipped spec (src/deliverable-spec.json) loads under the Class P closed schema | final tree | OK (version 1) |
| E.5 | E2E render_chunks / dispatch_runner | — | The suites' real-CLI drives (section A runs, R8) — the Batch 15 precedent |
| E.6 | E2E check_render on E10's real manifest + segments file | final tree | RAN on the real files: shipped spec loads (hash printed); pixel sections BLOCK by design on the segment videos (/home/boxes/e10run/out/Seg{A,B,C}.mp4 — box-resident, absent here); with the manifest substituted for the box-resident shotlist, the Class G landing leg stops on the shotlist-only field `duration_s` (CHECK ERROR, exit 1, fail-closed — the manifest is not the shotlist; the checker's proper real-shape drives are the suites' CLI runs) |
| E.7 | E2E episode_state | — | The corpus grid (C.1–C.3) is the real-shape run |

Run18's code defect (Class A, fixed in the round): the
final_gates block in render_chunks.main was guarded on
`(out / "final.mp4").exists()`. When assembly's bake
refuses (Class T), no final.mp4 exists and the block was
skipped ENTIRELY — a subset join recorded no NOT_RUN and
a full join recorded nothing about its deliverable gate.
The guard is now `args.audio_master` alone, with an
explicit ERROR entry ("assembly produced no final.mp4")
between the subset branch and the gate run. The seal
was never at risk (it requires an explicit PASS entry);
the defect was silence in the run record, which is what
the NOT_RUN design exists to prevent.

### Addendum (2026-11-27 ~18:36 EST, Hark re-attack of the 7d907f9 pack)

Hark's third pass (8 broken / 17 held, converging with the
synthesis on every overlap) adds four in-scope sharpenings,
folded into the classes named: (1) Class F — the counter-
phase DITHER construction (3 Hz red↔black, checkerboard
blocks at 12 px and 60 px inverting per phase) and its
sharper point: at the checker's 160×90 decode the 12 px
variant is byte-identical across phases, so the fix must
raise the DECODE RESOLUTION, not only the accounting —
flash first, it is the safety gate; (2) Class T — Hark's
exact 600 s / 230 s substitution pinned as fixture B16-T9;
(3) Class R — lineage becomes a dispatch-time record
written by the dispatch runner (authoritative), with
artifact-hash inference demoted to backstop (design
decision D-B16-R1, §2); (4) Class S — the forged-stamp
class is named in full (any self-written version/era
claim, incl. Hark's executed "2.6" shape) and gains his
cheap cross-check: a governed entry cannot have been
written by a pre-2.7 writer. Hark's LOW item (the spec
loader accepting media as list/string/null and extra
keys) is already closed by Class P's schema loader
(§6, fixtures B16-P5/P8) — it attacked the pre-Batch-16
tree.

### PM-B16-3 — the baseline-rest sweep died silently once (2026-11-27)

The first baseline-rest sweep stopped mid-batch5: the log
ends mid-test with no rc line and no live process (VM
churn). It was resumed by a second script
(run_baseline_rest2.sh, batch5→batch9 + youtube_upload +
negative suites + the py313 set) which completed: the
summary's last line reads "SWEEP baseline-rest DONE".
Lesson recorded for this round's own runs: a launch
receipt is not liveness — verify by process + log growth.

### PM-B16-4 — run17 died silently mid-section-A (2026-11-28)

Run b16-run17 (full batch16 suite, `python3 -B`, stdout
block-buffered into the run log) stopped after fixture
A2c: the log holds every line through A2c, no traceback,
no rc, and the process is gone. The killer is not proven
(the VM showed ~0.6 GB free at the next check; the run
was also a tracked child of an exec session). The retry
removes both suspects: `python3 -u` (unbuffered — the log
then IS the exact resume point) under `setsid` (detached
from the exec session's process group). No code or
fixture conclusion is drawn from run17 beyond the lines
it printed.

### PM-B16-5 — section A's gate fixtures were under-built (2026-11-28)

A1c/A1v/A1w/A2 failed with EMPTY final_gates entries.
Root cause chain, each step verified by a standalone
reproduction of the A1c harness run: (1) the fixture's
manifest was `{"shots": []}` — check_render crashed with
KeyError('env') and render_chunks aborted before the
gate; (2) with env/title added, the probe leg failed —
the harness's segments carry shots SegA-S1/SegB-S1 the
manifest and shotlist never named; (3) with the shots
named, section D failed — a DocPage shot without a band
needs the declared `props.band_none` (document-as-
evidence); (4) with band_none declared, assembly's bake
refused — the shared 3.03 s fixture master cannot cover
the harness's 6 s two-segment plan (the Class T bake
tolerance working as designed; the master is now built
with timeline_s=6.0). Batch 15 never drove a full
render_chunks run through the gated path, so no earlier
fixture had paid this contract; the fix is entirely in
the Batch 16 fixture (gate_args + the 6 s master), not
in any tool.

### PM-B16-2 — the ctts re-time: three measured failures before the mechanism landed

Class T's assembly re-time (B1) took four attempts, each
killed by measurement, recorded here so no future builder
re-walks them: (1) setts timestamp subtraction zeroed
the start but dropped a frame and corrupted the track
duration (avg_frame_rate 1800/59); (2) -output_ts_offset
and -itsoffset are nullified outright by -use_editlist 0
on the same command, and without it the mov muxer writes
a REAL presentation edit list (media_time 1024) which
then steers the final mux and inflates the baked audio's
first packet (the PM-B15-6 failure); (3) shifting the
audio by -itsoffset at the mux folded the offset into
the first audio packet's duration (0.088 s) instead of
its pts; (4) the first ctts surgery subtracted the
minimum OFFSET — wrong quantity: the presentation start
is min(DTS + offset) over samples. The landed mechanism:
box surgery subtracting min(DTS+offset) from every ctts
entry, the box rewritten as version 1 (signed offsets —
the run structure, hence the box size, cannot change),
verified on the real assembly (starts 0/0, packet
timestamps byte-identical in shape to the source
segment's, head frame hash unchanged).

### PM-B16-1 — baseline discipline slip (2026-11-27, builder)

The baseline sweep was launched on the untouched tree and
was still running (through test_v211_batch14, all rc=0)
when the first Class P edits landed in the same worktree —
the sweep reads its files live, so its later lines would
have measured partially-edited code while wearing the
baseline's name (the PM-B12-1 defect, repeated). Recovery,
executed immediately: a pristine worktree at 7d907f9
(kit-wt-v211-b16base) now runs the not-yet-reached suites
as baseline-rest (row 0.1b); the original sweep's lines
from test_v211_batch15 onward are DISCARDED as baseline
evidence (the sweep itself continues — its final summary
is a mid-build regression signal, nothing more). No
verdict in this ledger rests on a tainted line.

(Further rows appended per class as fixtures go RED, fixes
land, and acceptance runs complete. A silent stop leaves the
resume point here.)

## 1. Inventory survey (recorded BEFORE any code change)

All line numbers at 7d907f9, measured 2026-11-27 from the
verifier reports (each independently reproduced there) and
spot-checked against the tree while writing this section.

### 1.1 S — episode_state.py (4657 lines, TOOLCHAIN/SYSTEM/scripts/python/)

- A1: `load` (:529) checks only the unkeyed `state_sha256`
  (`_seal` :401). `record_stage`'s integrity scan
  (:4445-4453) filters out errors prefixed with the stage
  being recorded; first-seal preservation (:4492-4496)
  copies a planted `sealed_on` verbatim; the Batch-15 clock
  rule (:4498-4513) applies only to entries with no existing
  seal. A hand-written placeholder entry + recomputed hash
  seals a proof-dirty text_lock under a planted 2026-11-20
  date, and `verify_previous` honours it downstream.
- A2: re-derivation runs only `if _is_receipt_era(preflight)`
  (:2480); `_pre_receipt_evidenced` (:1695-1705) treats the
  record's own `version` stamp (< 2.7) as positive evidence
  of pre-receipt writing — forgeable. The Batch-15 era floor
  (:2621-2631) is bypassed by `"version": "2.2"` + stripped
  receipt content; the face leg (H13) falls with it
  (incl. the report-#4 `'2.9'` face-era variant).
- A3/C10: `FINAL_GATES_FROM = release_date('2.11') =
  '2026-11-28'` (:286-287/:310); `_final_gates_binding_
  errors` (:3133) is date-gated on the (plantable) seal
  date and otherwise only checks self-consistency of the
  author's own bound JSON: typed `{"verdict": "PASS",
  "file_sha256": sha256(b"the-final-film")}` seals with no
  final.mp4 anywhere; a document naming its deliverable
  only via top-level `file_sha256` binds vacuously
  (expected None == actual None).
- C3: `_backfill_errors` (:637) checks a register row
  exists + is unexpired; never reads the row's `rule` or
  `path` (scope). The D6 override (:2681-2722) may excuse
  BLOCKED keys; excusing `["receipt_stripped", "inputs"]`
  together erases the block that records nothing was
  verified → tampered content seals (never-flip-a-FAIL
  broken at the BLOCKED layer).
- D3: `_first_seal` (:571-591) + `_is_governed` (:623-625):
  a date-only `sealed_on` equal to GOVERNANCE_CUTOFF
  (2026-11-24) is grandfathered by construction; with
  declared date 2019 every date-bound rule keys to 2019.
- H9: a spec change never stales a receipt; the seal never
  compares `spec_sha256`; `deliverable_spec.py` is not in
  `receipt_tools`. overrides.json is itself unsealed.
- C2(a): a recording machine whose clock reads 2026-11-20
  seals all 7 stages on attestations (era rests on the
  local clock). Covered by the class rule: era derives
  from receipt CONTENT, never from version strings, bare
  dates, or the recording machine's clock.

### 1.2 T — final_gates.py (723) + render_chunks.py (2682)

- B1/N1: `sync_offset_check` (:214) cross-correlates the
  final's decoded AUDIO against the master only;
  `av_parity` (:576-590) compares stream DURATIONS;
  `media_check`'s ffprobe list (:344-352) has no
  `start_time`. The production mux's own output carries
  video start_time 0.066667 vs audio 0.000000 (over the
  0.05 s parity bound) and every leg passes.
- C1: exactly three 5 s correlation windows at fractions
  (0.05, 0.5, 0.9) (:266); a window under the RMS floor or
  the correlation floor is skipped silently (:272-273,
  :295-296); only zero surviving windows fails closed.
  A 1.5 s displacement at 10–20 s of a 60 s file is
  invisible; a silenced window vanishes from the detail.
- E2: `_decode_pcm` concatenates decoded samples; no
  stream timestamp enters the comparison. A +125 ms
  container-domain (stts) shift passes all windows at
  0.0000 while every player presents the content 125 ms
  late. (Sample-domain shifts ARE caught.)
- D4: `bake_master_audio` (render_chunks :1603) cuts or
  pads the decoded master to `want_samples` from the PLAN
  (:1624-1627); no leg compares the master's presented
  length against any expectation. A master ~3% short is
  delivered with its tail as digital silence; every gate
  passes. The interior-substitution construction (audio
  replaced between the three windows) and the
  segment-picture-under-another-segment's-audio shape are
  the same class: the proof samples, it does not cover.

### 1.3 G — face_overlap.py (1506), check_render.py (2034),
### pixel_oracle.py (347), measure_text_block.py (1163)

- B3/N5/N6: `classify_detections` unions every detection
  chaining at IoU ≥ 0.3 (ADJUDICATION_IOU); the judged
  face box is the cluster UNION. A spurious box at IoU
  0.333 dilutes a 20% plate to 0.1333 (no violation);
  a spanning detection merges two genuinely distinct
  faces (pairwise IoU 0.25) and the merged record keeps
  only the top scorer's landmarks — the other face's
  eyes are judged by no path. Report #4 reproduces the
  flip on the repo's own Nixon fixture (new PASS / old
  FAIL) and 13/60 sweep geometries merging distinct
  faces; a false_face row on the union's junk extension
  excuses the real face.
- E1/N7: `_evaluate_face` builds `view` once from the
  carrier's raw `bbox` (:1410-1420) and clips derived
  face boxes to it; the view never passes through
  `chain.cam_at`, though the same module applies the
  camera to occluders (:1079) and to the face itself.
  Push-in z=1.8: gate PASS at max_coverage 0.0; the
  camera-mapped view reads 0.8146 coverage.
- Xingchi item 2 (light-ink band): `measure_text_block`
  does not register a light continuation (fill 224 on
  246) as ink, so `derive_band` ends the band at the
  dark head (x=335 vs ink to x=728), and
  `pixel_oracle.band_verdict` — sharing the same ink
  definition — returns PASS. Derivation and its proof
  are one measurement, not two.
- C9: `redetection_outcome` (:696-708) calls
  `detect_faces` = single native-scale pass; the
  enumeration it adjudicates (`enumerate_backing`
  :362-419) searches native + 0.5 + 0.25 (+ tiles /
  upscale). A genuinely present profile face found only
  at downscale reads "not_found"; a false_face row on
  it stands and the violation is wiped.
- C8/Xingchi item 3: Section A permits band draws
  ≥ 0.589 s (floor 0.6 − 0.011, check_render :861);
  Section D's draw-on pixel proof is gated at
  `draw >= 1.0` (:1344). A fully-formed 0.7 s band
  passes A + D (executed). Both sections also inspect
  only the FIRST band element (:776, :855, :1159).
- Report #4 (ink/captions surface): Section D
  containment cannot tell which lines are spoken — a
  band over unspoken lines raises no FAIL (the E10_37
  class); three false-FAIL classes on honest work:
  credited shots (layout credit gap 44 px vs checker
  56 px), honest pull-outs (z=1 vs [1.15, 2.0]), pans
  (band wider than frame vs checker requiring it fully
  inside). Checker constants must reconcile with the
  layout's own constants.

### 1.4 P — deliverable_spec.py (116) + consumers

- A4: `_check_finite` (:68) inspects only
  `isinstance(node, float)`; string-typed values pass
  the walk and consumers `float()` them or test
  truthiness: `"nan"` parity/sync inert; `"inf"`
  loudness ceiling passes a −3 LUFS master; the REAL
  flash_check flips FAIL→ok on inv.mp4 with
  `luma_delta = "nan"`; `"false"` (truthy string)
  skips the elst leg.
- E7: no range/cross-field validation: detect_min_s=9
  with fail thresholds at 1.0/5.0 silences black +
  silence; `faststart: 0` disarms the moov leg;
  `integrated_max_lufs: true` coerces to 1.0;
  `version: true` loads (True == 1); `media: []` loads
  (MEDIA_KEYS checked only for dicts); flash
  min_separation_ms=0 / area_frac=1.01 pass a strobe.
- Sweep class-(d) holes: `probe_rules` group deletion →
  check_render falls back to the module PROBE_RULES
  literal (:604-611, :1074 `.get(kind, (5.0, None))`);
  `probe_rules.<kind>` deletion → the same permissive
  default; `small_speaker` group deletion →
  small_speaker_check falls back to code defaults
  (:230-243). Code copies that silently outlive the
  spec — the spec is not the only home.

### 1.5 F — flash_check.py (329)

- E3 (all legs CONFIRMED with controls): a transition
  needs a TILE whose MEAN swings ≥ luma_delta with
  per-direction pixel coverage ≥ area_frac
  (`pair_transitions` :172-182). (i) 60 px checkerboard
  inverting at 5 Hz: tile means never move → 0
  transitions, PASS (40 px bars FAIL as designed).
  (ii) Ramped strobe, 60 units in 20-unit steps: the
  consecutive-frame linearised step (~21) never
  reaches 25.5 → PASS (hard-step control FAILs).
  (iii) Two counter-phase 20% patches: each direction
  covers 0.20 < 0.25 → PASS (one 40% patch FAILs).
- Decode: the checker linearises with a hard-coded
  EOTF; Duck Q1 rules decode follows the file's own
  tags (BT.709 → BT.1886 / limited range), one pinned
  decode per content class recorded in the spec.
  Q2: the separation exemption uses exact integer
  maths (frames×1000×fps_den ≥ 334×fps_num),
  measuring points onset-to-onset; fixtures at 29.97
  and 25 fps + VFR.

### 1.6 A — render_chunks.py + final_gates.py binding surface

- D1 TOCTOU: the deliverable-gate invocation
  (:2612-2617) takes the verdict from the exit code
  (:2628); only `spec_sha256=` is parsed from stdout
  (:2630-2633); final_gates never hashes its input
  (its sole sha256 is over the spec bytes, :517); the
  recorded file hash is computed afterwards
  (:2634-2635) over whatever bytes are then present.
- D2: `--segments` filters the list before everything
  downstream (:1892-1895); `plan_frames = args.
  plan_frames or total_frames` over the FILTERED list
  (:2610-2611); the bake's want_samples derives from
  the same list (:1747). A 1-of-8-segment deliverable
  self-certifies (only frame_count at the TRUE plan
  fails it). C2-adjacent: `--spec` is never forwarded
  to final_gates (:2612-2617) or check_render
  (:2518-2523) — the gate judges and records the
  DEFAULT spec while the render side binds the
  caller's.
- E4: `write_chunk_evidence` compares dimensions only
  against the caller-supplied `dims` (:756), never
  the spec; the joined stream's DECLARED dims are
  what final_gates reads. SegA 1080p + SegB 720p join
  into a two-resolution file; all 8 final_gates legs
  PASS.
- A5: `load_chunk_evidence` checks `spec_sha256` only
  when present (:839) and input hashes only for
  format == chunk-evidence/2 (:887); `record_sha256`
  is the unkeyed self-hash (:350). Re-labelling a /2
  record /1 + deleting spec_sha256 + recomputing the
  self-hash is ACCEPTED with a stale input_hash.
- C4: `packet_hashes_normalised` (:487-504) removes
  SPS/PPS NALs before hashing; keyframe packets bind
  ONLY under the normalised hash (:1405-1410). A
  4-byte SPS flip passes the whole join proof set;
  a slice flip FAILs (control).
- Report #4: §H data.json/assembly checks exempt
  under `--join-only` (:1916, :1935); `verify_inputs`
  checks only when `data_sha256` is present (:268) —
  delete + rehash passes an edited data.json; H12:
  padded shotlist with no manifest, or padded
  `plan_shot_ids` (:2449), passes `--verify-inputs`.
  Renderer-tree hashing covers only
  `node_modules/@remotion` by content (:1061-1063) +
  lockfiles; unscoped `remotion`, `react`,
  chrome-headless-shell, `.pnpm` copies, `.env`,
  `REMOTION_*`, nested `src/charts/data.json` are
  unhashed or lockfile-only (B4 remainder).

### 1.7 R — run_rollup.py (428) + dispatch_runner.py (465)

- A6/H21: dispatch_runner (:271-295) resolves a missing
  `--rerun-cause` with a changed artifact to
  `cause = "superseded"` itself (:288); run_rollup
  counts an escape only for `rerun_cause == "defect"`
  (:338/:361). Escape rate 0.000 vs 1.000 on identical
  history — who names the cause decides the metric.
- A7: the §H-2 lineage block (:364-391) groups by
  attempt-1 `artifact_sha256` and credits a cross-task
  escape only when the defect record carries that same
  artifact — a renamed rerun's defect record carries
  the FIXED artifact, so the link never fires:
  escaped_defects 0 on the renamed construction.
- C5: a lone attempt-1 record with outcome INCOMPLETE
  exits 0 with metrics (a MISSING attempt-1 exits 3);
  attempts {1,3} exit 0 — no contiguity rule.
- A8 + report #4: `_norm_task` (:181) folds case +
  whitespace only; ZWSP, Cyrillic homoglyphs, `//`,
  `./`, NFD spellings split or dodge identity (the
  runner's local `_norm` closure :262-263 is the same
  expression). Lineage also invents escapes for
  unrelated tasks sharing bytes or null hashes, and
  one escape can hide a second; builds merge in the
  runner.
- Duck Q3 (decided): hybrid rerun cause — the DERIVED
  cause is authoritative when a gate failed; a declared
  cause is accepted only for no-failure reruns, from a
  closed value list; contradictions auto-flagged.
- Opus minors (adjacent): `_evidence_spec` double-read
  race (validate :139, hash :140); stage_of/episode_of
  literal vs casefolded grouping.

### 1.8 U — youtube_upload.py (1219, TOOLCHAIN/SYSTEM/scripts/python/)

- E5: `cmd_upload` (:1041) with `--captions` calls only
  `insert_captions` (:1063) + `verify_captions` (:1064).
  `verify_captions` (:935) compares the SERVED track's
  cue texts against the SAME local file (timing lines
  ignored) — storage integrity, not correctness.
  `validate_srt` lives in publication_step.py (:55),
  called only from its own flow (:426); no caller on
  the upload path. `verify_state_record` (:314) is
  called only by `cmd_set_visibility` (:1106) and
  binds the video, not the captions. The upload record
  carries `video_sha256` and no caption hash. Any SRT
  — wrong words, wrong timings — uploads and
  "verifies" clean.

### 1.9 Decided شورا inputs landing in this batch (council-duck.md)

- Q1 → Class F decode (above). Q2 → Class F integer
  separation maths + fps fixtures (above).
- Q3 → Class R hybrid cause (above).
- Q4: CONTROL-PLAN gains the two scope lines, LABELLED
  as house rules, each naming its enforcing check;
  missing-lineage behaviour defined.
- Q5: the spec STATES grandfathering is a human
  disposition, not a code path; a test/code-search
  check proves no exemption branch exists.
- Q6: encode pins gain bufsize ≤ 31.25M; VCL vs NAL
  stated; HRD verified by a standalone checker.

### 1.10 Partials / residuals in scope

- E6 XMP (PARTIAL): Pillow transposes on XMP-only
  orientation (via its XMP→EXIF fallback in getexif),
  cv2 does not; baked files are self-consistent, so
  the exposure is unbaked XMP-only assets measured by
  the gate. Fix per synthesis: ONE transpose authority
  before both chain derivation and detection, or
  refuse XMP-only-orientation assets at ingest;
  unit-level fixture suffices.
- B4 remainder → Class A whole-tree hashing.
- B2 duplicate moov (verify-b CONFIRMED; synthesis
  Class list does not name it — it is a final_gates
  media-leg hole of the same family as B5's extra
  streams, which report #4 lists under media): the
  box walk keeps the LAST moov while players honour
  the FIRST; an elst hides in the unexamined moov.
  B5: media_check counts only video/audio streams;
  the spec carries no stream-count rule. Both are
  recorded here as in-scope media-leg completeness
  under Class T's "one proof on the final file"
  umbrella — DEVIATION NOTE: the synthesis does not
  assign B2/B5 a class; they are fixed with the
  final-file proof because that is where they live,
  and the fix is class-shaped (the media leg judges
  the container the player will actually read).

## 2. Design (per class; directions from SYNTHESIS.md)

### S — the seal binds machine records; era from receipt content
- `_final_gates_binding_errors` stops reading the
  author's typed `final_gates` field. The binding
  requires the run record's MACHINE entry
  (`final_gates:final`, written by render_chunks from
  the gate process) naming verdict PASS + the
  deliverable's hash; the expected hash derives from
  the record's deliverable entry by the existing
  multi-shape rule, and a shape that yields NO hash
  is an error, never a vacuous pass. The binding is
  not date-gated on the seal: FINAL_GATES_FROM keys
  on the RECORD's era content (a full_render record
  carrying chunk-evidence/2 or a final_gates machine
  entry is in the gate's era), not on `sealed_on`.
- Era: `_pre_receipt_evidenced` is DELETED as positive
  evidence. A record's era derives from receipt
  CONTENT only (`_is_receipt_era` content markers);
  a governed entry whose bound record proves no era
  in either direction FAILS (the Batch-15 floor
  becomes unconditional — the version stamp can no
  longer manufacture the "either direction" proof).
  Genuine pre-receipt records (E9-era) carry no
  receipt content AND are bound by UNGOVERNED entries
  (their seals predate governance); the floor applies
  to governed entries, whose records must prove era
  by content. Corpus grid is the watch: zero diffs
  required.
- `record_stage` never preserves a `sealed_on` from a
  hand-written state file: a first seal is written
  only by record_stage itself, from the real clock,
  at record time; an existing entry whose seal was
  not written by a prior record_stage run (no prior
  state hash chain) is refused. Concretely: the
  integrity scan no longer filters the recorded
  stage's own errors when the entry is a PLACEHOLDER
  (no artifact binding); first-seal preservation
  applies only to entries that already carry a full
  artifact binding from a prior seal.
- Date-only seals: `_is_governed` treats a date-only
  seal ON the cutoff day as governed (the legacy
  grandfather survives only for date-only seals
  strictly BEFORE the cutoff — genuine legacy seals
  predate it; D3's construction sits exactly on it).
- Backfill register rows are scoped: `_backfill_
  errors` requires the row's `rule` to name the rule
  being excused and the row's `path` to name THIS
  episode's state file (episode slug match) and the
  entry's stage when the row names one.
- Overrides: an override may excuse only
  re-derivable categories; excusing a BLOCKED item
  is itself an error (the block records that nothing
  was verified — there is nothing to excuse TO).
  `receipt_stripped` combined with any BLOCKED item
  can never reach errors == [].
- H9: the seal compares `spec_sha256`: a governed
  full_render/scene_sample record whose receipt
  names a spec hash different from the spec the
  record's own tools bind (the run record's
  final_gates machine entry carries spec_sha256)
  errors; `deliverable_spec.py` joins `receipt_
  tools` so a spec edit stales the receipt like any
  tool edit.
- overrides.json gains a seal: the overrides file's
  sha256 is recorded in the state entry that relies
  on it (loud in the seal diff, as today) AND the
  override mechanism refuses rows whose bound record
  hash does not match — already true; the addition
  is that `check` re-verifies the overrides file
  hash against the entry, so a post-seal edit to
  overrides.json invalidates the seal.

### T — one presentation-timeline proof on the final file
- final_gates gains a `presentation` leg (in the
  media/sync family): ffprobe reads BOTH streams'
  start_time (and first-packet PTS); the A/V start
  offset |v_start − a_start| is asserted ≤ the
  av_parity bound (0.05 s). The assembly must EMIT
  zero-offset: assemble_final re-times the joined
  video so its first frame presents at 0 (the
  existing elst-strip rewrap gains `-output_ts_offset`
  / start-zeroing so video start_time == audio
  start_time == 0 within one frame).
- sync_offset_check is rebuilt as a TILED proof:
  windows tile the whole duration (window 5 s,
  hop ≤ 5 s, covering head..tail with the final
  partial window included); EVERY window must
  produce a measurement or the leg FAILS (a silent
  or uncorrelated window is a failure, not a skip —
  silence in the FINAL where the master has
  programme is itself measured by the silence leg;
  a window silent in BOTH is proven by correlating
  the surrounding windows + the silence leg's own
  event list; the implementation detail is: windows
  whose master-side RMS is under the floor are
  checked against the master's own silence events
  and must be silent in the final too).
  The correlation runs on PRESENTATION time: the
  decode honours container timing by decoding with
  timestamps (aresample/async + `-start_at_zero`
  off; concretely decode each file to PCM WITH its
  container start offset applied — pad/trim by the
  probed first-PTS so sample index == presentation
  time). The stts construction then shifts the
  measured onset by the planted 125 ms and FAILs.
- bake_master_audio gains a master-length
  expectation: assemble_final passes the master's
  EXPECTED presented length derived from the
  narration plan (the audio-master's own probed
  duration must match the plan's audio expectation
  within a small tolerance — the tolerance is the
  AAC priming/elst scale, 0.15 s); a master shorter
  or longer than the plan beyond tolerance REFUSES
  the assembly instead of cutting/padding. Residual
  cut/pad inside tolerance is reported in the bake
  detail, never silent.
- Media-leg completeness (B2/B5, §1.10): box_walk
  judges the FIRST moov (the one players honour)
  and a second moov is itself a media failure;
  the elst search runs on the first moov. The spec
  gains the stream contract (exactly one video +
  one audio stream; any other stream fails) —
  stated in DELIVERABLE-SPEC.md and asserted in
  media_check.

### G — independent measurement paths
- face_overlap clustering: NO chaining. Detections
  are assigned to faces by the SCORED detection:
  faces are seeded by detections ≥ ENUMERATION
  threshold in score order; a lower detection joins
  a face only if it overlaps the SEED box (IoU ≥
  0.3 with the seed, not with the growing union);
  each detection joins at most one face. The judged
  box is the SEED's box extended only by member
  boxes that are CONTAINED-ish duplicates of the
  same face (union with members whose IoU with the
  seed ≥ 0.3 AND whose centre lies inside the seed
  box expanded by 25%) — the Nixon fixture pins the
  rule: the forehead detection (centre outside)
  cannot stretch the box; the truncated/full pair
  (same face, centre inside) still unions (H10's
  held behaviour). Landmarks stay per-face: the
  judged face's landmarks are its seed's; a face
  with no landmarks uses its own eye-band.
  false_face adjudication matches rows against
  SEED boxes, not union extensions.
- View clip: `_evaluate_face` maps the view through
  `chain.cam_at(frame)` exactly as occluders and
  faces are mapped.
- redetection_outcome: computed with the SAME
  multi-scale search as enumerate_backing (native +
  0.5 + 0.25), over the face's box region at each
  scale; "not_found" only when no scale finds it.
- Band ink: measure_text_block's ink definition
  gains the light-ink regime — ink is measured
  against the page's local background with the
  measurer's contrast floor applied to a
  gamma-aware difference, so a 224-on-246
  continuation registers; AND pixel_oracle's
  band_verdict stops sharing the derivation's
  definition: containment is judged against ALL
  ink near the band (the oracle measures ink by
  its own page-relative threshold over the band's
  line rows extended to the page's text columns,
  independent of the derived line boxes). The
  fully-light line stays refused by measure (no
  ink at ANY threshold the page supports is a
  refusal, not a silent short band).
- check_render Section D: containment is asserted
  for the lines the band is SPOKEN over (the
  manifest's band→line binding from Batch 15 H7)
  AND any ink line the band's rectangle intersects
  must be either a spoken line or fully contained;
  a band sitting over unspoken lines FAILs.
  Draw-on proof applies at EVERY draw duration
  Section A permits (the `>= 1.0` gate is deleted;
  the early-frame proof runs for any draw ≥ the
  Section A floor). All band elements are
  inspected, not only the first (sections A + D
  loop).
- False-FAIL reconciliation: the checker's credit
  gap, pull-out z range and pan containment
  constants are read from the SAME source the
  layout uses (limits.json shared values, as
  Batch 15 F did for margins): credit bottom
  margin 44 px (the layout's), pull-out end-state
  z floor follows the layout's cam rules (a z=1
  end state is honest when the manifest declares
  a pull-out to 1), pan bands wider than the frame
  are judged on their VISIBLE portion.

### P — the spec is a schema
- deliverable_spec.load_spec validates, for every
  group: exact types (bool is not a number; a
  string is never a number; numbers are finite),
  ranges (fractions in (0, 1]; thresholds ordered:
  detect_min_s ≤ fail thresholds; min ≤ max on
  every band; fps > 0; separation ≥ 0), and group
  presence for ALL groups (CORE_GROUPS extended to
  every group the consumers read: probe_rules,
  small_speaker, music, word_sync, first_reveal,
  determinism, render_checks included) with every
  kind/key consumers read hard-required. version
  must be the integer 1 (type-strict). media must
  be a dict.
- The code fallbacks are DELETED: check_render's
  PROBE_RULES literal and `.get(kind, (5.0, None))`
  default (a missing kind is a load error, so the
  .get never misses); small_speaker_check's code
  defaults + try/except swallow (a spec load
  failure fails the run closed, as music already
  does). After deletion the spec is the only home:
  a group-deletion sweep fixture proves every
  consumer refuses.

### F — per-tile flash accounting
- flash_check's transition accounting is rebuilt
  per TILE: a tile transitions when ITS OWN mean
  (linearised) swings ≥ luma_delta between the
  frames it is compared across — no whole-frame or
  tile-mean-of-means pre-filter; a flash event is
  a set of tiles transitioning in the same
  direction at the same frame pair, and the AREA
  of an event is the transitioning tiles' pixel
  share (counted per event, not per direction
  across the frame). The checkerboard's tiles each
  invert fully → events at full area.
- Ramp detection: each tile is ALSO compared
  against a trailing baseline (the tile's mean
  over the previous W frames, W = the separation
  window in frames); a cumulative swing ≥
  luma_delta from the baseline within the window
  is a transition at the frame where the
  cumulative swing crosses. The 20-unit-step ramp
  crosses 25.5 cumulatively in two steps.
- Separation exemption in exact integer maths:
  exempt iff frames_apart × 1000 × fps_den ≥
  334 × fps_num (onset-to-onset: the frame index
  of the transition's first changed frame).
  fps comes from the stream's rational rate;
  VFR files are measured from packet timestamps
  (the checker already decodes frames; timestamps
  come from ffprobe packet PTS for the VFR path).
- Decode per Q1: the linearisation follows the
  file's colour tags — BT.709-tagged (or untagged
  HD) content decodes with the BT.1886 EOTF over
  the limited range; the spec records the decode
  per content class (`flash.decode`:
  {"deliverable": "bt1886"}); the dark-state and
  delta thresholds stay in linear space as
  ratified. E9/E10 masters are re-run and the
  verdicts + counts reported in §7 (any change is
  a headline, per the brief).

### A — bind what the gate saw; derive, never self-declare
- final_gates PRINTS `file_sha256=<hash of the
  input it gated>` on its summary line (hashed
  from the same bytes it opened, before judging).
  render_chunks records THAT hash in the run
  record's final_gates machine entry and REFUSES
  to record a verdict whose printed hash differs
  from the file's hash at record time.
- plan_frames ALWAYS derives from data.json's
  FULL segment list: a `--segments` join of a
  subset refuses to run the deliverable gate (it
  may join, but the final_gates machine entry is
  written as NOT_RUN with the reason, and the
  seal-side binding (Class S) treats a missing
  machine entry on a governed entry as an error).
  `--plan-frames` may only CONFIRM the derived
  plan (a mismatch refuses).
- `--spec` is forwarded to final_gates AND
  check_render; render_chunks refuses when the
  gate's printed spec_sha256 differs from the
  spec it bound the chunks to.
- Chunk dims asserted against the SPEC at
  evidence write AND at join (the joined stream's
  per-frame decoded dims are probed on a sample
  of frames across each segment boundary — the
  E4 two-resolution file fails because its frames
  genuinely decode at two sizes: verify_joined_
  segment gains a decoded-dims leg sampling the
  first/mid/last frame of each segment).
- Evidence format /1 is REFUSED at join (the
  generation rule becomes: /1 records are readable
  for audit, never joinable; genuinely pre-Batch-15
  chunks re-render). The spec_sha256 presence is
  required, not conditional.
- Join keyframe proofs compare parameter sets:
  the normalised hash stays for payload identity,
  and a SEPARATE parameter-set hash (SPS/PPS
  bytes, canonicalised for the muxer's known
  re-homing: SPS/PPS content compared as SETS per
  segment, order-free) must also match — an SPS
  content flip fails; the honest re-homing
  (identical sets, different placement) passes.
- §H under --join-only: the data.json binding
  checks run on the join path too (the exemptions
  at :1916/:1935 are deleted); `verify_inputs`
  treats a MISSING data_sha256 on a governed
  record as an error, and plan_shot_ids are
  verified against the shotlist's own hash chain
  (the shotlist record gains a self-hash at write
  time; padding either side breaks it).
- enumerate_inputs covers the whole installed
  renderer tree: node_modules in full (every
  package, incl. unscoped remotion/react, the
  .remotion chrome shell, and .pnpm store copies
  when present), the project's `.env*` files, and
  nested data files under src/ (src/charts/
  data.json class — ALL of src/ is already
  enumerated? measured at build time; the gap
  named is nested data.json, covered by walking
  src/ fully). REMOTION_* env vars are recorded
  into the run record's env fingerprint (hashed
  into the encoder category input set at render
  time; a changed value re-arms clean-compare).
  Clean-compare subset runs no longer consume
  the full-project quota: the counter increments
  only for runs whose compared set == the full
  current input set; a subset comparison records
  its own per-subset state (C7's shape: three
  SegA-only runs leave the full comparison due).

### R — canonical identity; derived cause authoritative
- ONE canonical task-id normalisation shared by
  run_rollup and dispatch_runner (a single helper
  in run_rollup, imported by the runner): NFKC
  normalise, strip zero-width/format characters
  (Unicode category Cf), fold case, collapse
  whitespace, and path-clean (`.`/`..`/duplicate
  separators resolved lexically). Applied at
  record WRITE (dispatch_runner refuses an id
  whose canonical form differs from its written
  form? no — it WRITES the canonical form) and at
  read (rollup groups by canonical form, so any
  spelling converges).
- Population honesty: a finished record with
  outcome INCOMPLETE makes the roll-up INCOMPLETE
  (exit 3, no metrics) exactly like a missing
  attempt-1; attempt numbers per task must be
  contiguous from 1 (a gap = INCOMPLETE).
- Rerun cause (Q3 hybrid): dispatch_runner NEVER
  invents a cause. When the previous attempt's
  outcome is a failure (FAIL/INCOMPLETE), the
  derived cause is `defect` — written by the
  runner AS DERIVED (marked derived, not
  declared). When the previous attempt passed,
  a rerun REQUIRES an explicit --rerun-cause
  from the closed list {superseded, infra,
  input_changed, spec_change, operator_retry};
  omitting it refuses the run. run_rollup counts
  escapes from the derived/defect rule and
  auto-flags a declared cause that contradicts
  the previous outcome (declared `defect` after a
  PASS = contradiction).
- Lineage: escapes attribute by artifact hash
  across canonical task ids: a defect-cause
  attempt whose PREDECESSOR artifact (the artifact
  of the latest PASS before it, across the whole
  population sharing the lineage) differs — the
  A7 construction links because the renamed task's
  defect attempt's lineage artifact is X (the
  original PASS's artifact, shared via the
  attempt-1 hash group) — concretely: lineage
  groups form over artifact hashes of PASS
  records; a defect rerun in ANY task whose
  attempt-1 artifact equals a group's artifact
  attributes its escape to that group. Null/empty
  artifact hashes never form groups (already
  refused at validation; kept). Multiple escapes
  in one lineage are EACH counted (one escape no
  longer hides a second: counting is per defect
  record, not per group). Builds merging in the
  runner: dispatch_runner writes build identity
  (tree hash) into every record and rollup never
  merges records across build identities into one
  task population silently — differing build ids
  under one canonical task = separate populations,
  reported as such.
- Minors: `_evidence_spec` reads the spec bytes
  ONCE (hash and parse the same bytes);
  stage_of/episode_of group on the canonical
  (casefolded) id like everything else.
- Q4: CONTROL-PLAN gains the two scope lines
  (cross-task attribution + grouping), LABELLED
  house rules, each naming run_rollup as the
  enforcing check; missing-lineage behaviour
  defined there: a defect record with no lineage
  group is counted as its own task's escape under
  the within-task rule, and if neither rule can
  attribute it, the roll-up reports it as an
  UNATTRIBUTED escape (counted, named) — never
  silently zero.

### U — the publish path enforces its own checks
- youtube_upload.cmd_upload: when --captions is
  given, the upload REFUSES unless (a)
  validate_srt passes on the file at the ratified
  ±100 ms construction bound against the sealed
  narration alignment (the publication package's
  bound alignment record), and (b) the caption
  file's sha256 equals the caption hash bound in
  the sealed final_package record. The upload
  record gains `captions_sha256`. verify_captions
  stays as the storage-integrity leg, renamed in
  output so the two checks are not confused.
  set-visibility re-verifies the caption hash
  alongside the video hash.

### Q5/Q6 (decided inputs, no class)
- Q5: DELIVERABLE-SPEC.md states grandfathering
  is a human disposition recorded in episode
  ledgers, with NO code path; a suite fixture
  greps the gate sources for exemption-shaped
  branches keyed on episode/date/record identity
  (a pinned allowlist of the legitimate era
  derivations in episode_state, each named) and
  fails on any new one.
- Q6: the library encode pin gains
  `-bufsize 31250k` beside maxrate; the spec's
  media group records `video_maxrate_kbps` (VCL
  cap 25,000) and the doc states VCL vs NAL
  (30 Mbit/s NAL ceiling at L4.0); HRD: a
  standalone checker (new small tool function in
  final_gates' media leg) parses the SPS VUI via
  ffmpeg's trace_headers bsf and asserts the
  signalled HRD bit rate ≤ 25 Mbit/s and CPB
  size ≤ 31.25 Mbit — the encoder's own settings
  are not the evidence.

### E6 (partial)
- face_overlap gains ONE transpose authority:
  `_read_image` applies the SAME orientation
  resolution still_preflight/bake use (Pillow
  getexif incl. the XMP fallback) and transposes
  the cv2 image to match before detection, so
  chain geometry and detection geometry share
  one space; a unit fixture pins the XMP-only
  asset.

## 3. Pre-registered changed expectations (CE list)

- CE-B16-S1: episode_state suite + batch2/10/15
  suites' fixtures that relied on version-stamp
  era evidence, typed final_gates fields, or
  date-gated binding move to the new shapes;
  every mover is adjudicated here with its
  measured reason before any expectation is
  rewritten. Corpus grid: ZERO diffs (shipped
  seals are the hard bound).
- CE-B16-T1: batch15 A1/A2 fixtures' sync
  expectations re-derive under the tiled proof;
  the assembled final's video start_time becomes
  0.000 (was 0.066667); batch11 assembly fixtures
  asserting bake cut/pad behaviour move to the
  refusal shape.
- CE-B16-G1: batch6 face fixtures + batch15 H10
  fixtures re-derive under no-chain clustering;
  the H10 union pair (full/truncated same face)
  must still union; shipped-episode face verdicts
  in the corpus are NOT re-opened (the gate runs
  on fixtures only).
- CE-B16-P1: specs in older suites carrying
  now-invalid shapes (string values, missing
  groups) fail at load — fixtures migrate to
  complete valid specs.
- CE-B16-F1: flash counts on synthetic stimuli
  change by construction (the three E3 legs flip
  to FAIL); E9/E10 master verdicts are REPORTED
  whatever they are — a verdict change is a
  headline result, not a CE to adjudicate away.
- CE-B16-A1: batch11/12/15 chunk fixtures on
  chunk-evidence/1 records move to /2 (join
  refusal of /1 is the new pinned behaviour);
  clean-compare fixtures re-derive under
  full-set-only quota counting.
- CE-B16-R1: batch13/14/15 rollup fixtures
  relying on the runner's auto-"superseded" or
  on declared causes after failures move to the
  hybrid shapes; escape counts on the suites'
  honest histories are unchanged.
- CE-B16-U1: test_youtube_upload fixtures gain
  the caption binding; uploads without captions
  are unchanged.

### §3 addenda — acceptance-sweep adjudications (as run)

Every rc mover in the A.1 sweep, mapped to its CE
or closed as a defect of this round:

- test_episode_state (1 failure + 4 errors),
  test_trust_model, test_v211_batch10 (B10-2 FAIL;
  B10-4/5/6 ERROR at record_stage: "the bound
  preflight record proves no era in either
  direction"), and the v27 consolidated suite
  (52/55 → 51/55: the same meta-case, now ALSO
  catching a trust-model mix by re-derivation —
  the new failure is the fix working) —
  **CE-B16-S1**. The old fixtures' bare
  version-stamp era evidence is exactly the shape
  Class S refuses.
- test_v211_batch13: B13-2/B13-5 fail on the
  media start-offset leg (|0.0667 − 0| > 0.050 —
  **CE-B16-T1**, the B1 shape named in §2) and on
  per-pixel flash counting over the fixtures'
  random-noise bases (**CE-B16-F1**: a full-field
  random-noise surface IS a strobing surface
  under the guideline legs; film grain sits far
  below the swing thresholds). B13-6 pins the
  literal "--buffer-size 25M"; Q6 renamed the pin
  to 31250k by design. B13-7's "valid set" carries
  rerun_cause 'operator' after a FAIL —
  **CE-B16-R1** (Q3 contradiction by design); its
  yield/rate/report failures cascade from exit 1.
- test_v211_batch14: B14-B2 — the population
  {INCOMPLETE, PASS/defect, PASS/defect} now
  exits 3 (the C5 hole's own shape; the escape
  count itself still derives 1 under the new
  walk) — **CE-B16-R1**. B14-D0 = B13-2's two
  lines. B14-A11: the counter-phase master now
  fails the media leg too (start offset), not
  flash only — same B1 explanation.
- test_v211_batch15: B15-A1 (assembled final
  fails final_gates: flashes + start shape),
  B15-A2 (control pair condemned by the
  start-offset leg) — **CE-B16-T1**. B15-A3
  control: the seal's reported error is the
  cold_review hash — the Class T ctts surgery
  rewrites the assembled file's bytes, so the
  fixture's pre-computed cold-review hash (taken
  over the pre-surgery assembly) no longer
  matches; in production the cold review runs on
  the assembled file after assembly and binds the
  post-surgery bytes — **CE-B16-T1 addendum**
  (hashes over an assembled final are taken after
  assembly, never before). B15-D2 — **CE-B16-R1**
  (auto-"superseded" derivation deleted; the
  runner refuses, rc=2).
- test_v211_batch15_h: only B15H-H8 (×2) — the
  loosened-spec mutation plants (faststart=false,
  flash.max_flashes_in_window=1000) are REFUSED
  AT LOAD (range ceiling 100) — **CE-B16-P1**, the
  fix working as designed.
- test_v211_batch12 B12-3 (font-file change:
  others_same=False) — NOT pre-registered;
  recorded here post-hoc under **CE-B16-A1**:
  the fixture's fonts live under
  node_modules/@fontsource, and the encoder
  category now binds the whole node_modules tree
  (§2 design), so a font change moves fonts AND
  encoder. Invalidation over-fires (8 → 12
  renders) — the safe direction.
- render_pipeline_negative_tests — NOT
  pre-registered; closed as a defect of this
  round by scoping the fix (§5 addendum), suite
  green again. Not adjudicated away.
- test_v211_batch7 D1/D2 — §5 addendum.
- Unchanged-but-checked: test_youtube_upload
  rc=1 with errors=22, identical to baseline (the
  pre-existing record_stage fixture errors);
  text_scan_negative_tests and
  v27_negative_tests rc=1 at baseline and after
  (v27's composition change is the CE-B16-S1
  line above); the plain-python3 rc=1 lines
  (batch6, fix3_face, asset_mix, preflight,
  window_gates) are the baseline's interpreter
  artifacts — every py313 line is rc=0.
- CE-B16-NONE: everything else — any other mover
  is a defect until adjudicated here.

## 4. Fixture plan (scripts/test_v211_batch16.py, + _h companion if needed)

Per class, the literal construction from its
verifier report PLUS its ±1-field variant:
S: A1 planted seal + variant (planted seal on a
CLEAN record — still refused: the seal was not
machine-written); A2 stamp downgrade + '2.9'
face variant; A3 typed verdict + vacuous-shape
variant; C3 scoped-row miss + override-on-BLOCKED
variant; D3 cutoff-day date-only + day-before
control (genuine legacy still seals); H9 spec
staleness.
T: B1 start-offset (production-shape assembly) +
variant (audio-side offset); C1 displaced block +
silenced-window variant; E2 stts shift + sample
shift control; D4 short master + long-master
variant.
G: B3 dilution + spanning-merge variant; E1 view
clip + drift-only (z=1.05) variant; light-ink
band + hairline control; C9 downscale-only face;
draw-on 0.7 s + 0.59 s boundary variant; spoken-
line blindness + honest-work controls (credit
44 px, pull-out z=1, wide pan band).
P: A4's four string poisons + bool variant;
E7's four legs + media-[] variant; group/kind
deletion matrix (every group, every consumer
refuses).
F: E3's three stimuli + their controls; ramp
variant (10-unit steps); 29.97 + 25 fps fixtures;
VFR fixture; the pinned 210↔255 + 50↔100 patch
exhibits re-run under the pinned decode.
A: D1 swap + same-bytes control; D2 subset join
+ full control; E4 mixed-res + honest control;
A5 /1 downgrade + genuine /2 control; C4 SPS
flip + PPS variant + honest re-home control;
C7 subset quota; C2 spec forwarding.
R: A6 auto-supersede (now refused/derived) +
declared-after-PASS contradiction variant;
A7 rename + two-hop rename variant; C5
INCOMPLETE + gap variants; A8 ZWSP/Cyrillic +
`//`/NFD variants.
U: unbound captions refuse + wrong-timing
variant + honest bound upload passes.
Q5/Q6/E6: exemption-branch search fixture;
bufsize/HRD fixture on a real encode; XMP-only
unit fixture.

## 5. Implementation log (as built; deviations from §2 named)

Commits on task/v211-build: Class P 5bf004f; Class F
6312ee0; Class T 2ac5954; Class F addendum f6ffdda;
Class S 821effb; Classes A+T (assembly binding)
6208af5; Class G 1440a5f; Class R 38fda0a; Class U
407e361; suite + ledger (this section's commit).

### S (as built)
- The planted-seal check runs TWICE: inside
  record_stage on the complete-seal shape, and on
  the RAW entry BEFORE load() — run16 showed the
  in-load order masked the plant behind load()'s
  generic "altered since it was sealed" (a planted
  file's chain digest is invalid by construction).
  The pre-load check is what names the plant.
  Verified against the shipped corpus first: every
  shipped entry (E1, E3–E10, LAB) carries all four
  complete-seal fields, so the requirement cannot
  condemn an honest legacy entry.
- Hark's cross-check ("a governed entry cannot
  have been written by a pre-2.7 writer") landed in
  workable form: his literal form would condemn
  E9's honest governed entry, which is bound to a
  genuine v2.2 preflight record. The check that
  fits is the full-characteristic-shape test on the
  pre-receipt record itself (19 keys, the exact
  v2.2 layer set, tool name, and NO receipt-era
  content). A full-shape forgery with a recomputed
  self-hash remains the named unkeyed-hash residual
  (the seal core is unkeyed by design; keying is a
  programme decision, not this batch's).
- Q6's disposition is recorded with Class T below;
  the A3/C10/D1 binding applies from
  FINAL_GATES_FROM = release_date('2.11') =
  2026-11-28 OR on era content, whichever first —
  a backdated seal cannot shed it (fixture S5v).

### A (as built; one design change from §2)
- E5 (dims) CHANGED during implementation: spec-
  dims assertions at evidence write/load were built
  then REVERTED — they would have broken the
  batch13/batch15_h toy-dims fixtures (320×180 /
  320×240 chunks under the shipped 1920×1080 spec;
  a CE-B16-A1 collision the §3 list did not foresee).
  What landed instead, in verify_joined_segment:
  every chunk's evidence probe dims must equal ITS
  SEGMENT's declared (w, h) — the mixed-resolution
  join dies there — while uniform-but-off-spec dims
  remain final_gates' jurisdiction (its media leg
  asserts the spec's width/height on the
  deliverable itself).
- The run18 fg-guard fix is recorded in §0 (the
  block now keys on args.audio_master, with an
  explicit assembly-ERROR entry).

### G (as built; one deviation from OQ-12's wording)
- classify_detections deviates from OQ-12's
  literal "UNION" wording, per the synthesis
  direction (which governs): seed-anchored
  extension — a detection extends the measured box
  only when its centre lies inside the seed box
  expanded 25%, and membership is judged against
  the SEED, never another member. Rationale: the
  re-check proved the transitive union dilutes the
  denominator (a 20% plate read 0.1333 and passed);
  the H10 same-face pair still unions (its centre
  is inside the expanded seed), so the ratified
  behaviour for genuine multi-detections of one
  face is preserved. If the owner wants the
  literal UNION restored, this is the paragraph to
  overrule — the fixtures (G1/G1v/G1c) pin the
  current semantics either way.
- Section D's containment replaces the PM-B15-11
  adjudication ("spoken = whatever the band
  touches", blind in both directions): the spoken
  set is derived from the record (the band
  element's own `lines`, mapped through the
  renderer's camera formula). Records without
  lines/zoom keep the legacy touched-set semantics
  as a fallback, named as such in the code.
- The honest-work constants: credit bottom gap is
  judged against the layout's own
  global.credit_bottom_frac (44.3 px at 1080p,
  tolerance 0.6) instead of the general text
  margin (56.2 px) — every honest credited shot
  false-failed before. Pan/pull-out landings are
  judged by the layout's own move rules
  (fitsSafeAt halves for pans, containsAt for
  pull-out, end z ≈ 1 for pull-out).

### R (as built; D-B16-R1 + Q3/Q4 as implemented)
- D-B16-R1 (design decision, Hark item 3): lineage
  is recorded by the DISPATCH RUNNER at dispatch
  time — the runner resolves --supersedes-task-id
  against the records beside the record path
  (an unmatched link refuses), continues the
  superseded task's attempt numbering, and derives
  the cause against ITS last verdict. The roll-up
  treats the declared link as authoritative for
  population identity. Artifact-hash inference is
  kept ONLY as the escape-attribution backstop
  (extended groups); it never merges populations
  (Batch 15's B15-D3 stands: two tasks sharing the
  default artifact stay two tasks).
- Q3 as implemented: FAILURE_OUTCOMES = FAIL,
  INCOMPLETE, ERROR, BLOCKED. After a failure, the
  only honest declared cause is "defect" (accepted,
  not derived); an undeclared rerun derives
  "defect" (recorded with rerun_cause_derived);
  any other declared cause REFUSES at dispatch and
  is a roll-up CONTRADICTION (exit 1) in records
  the runner did not write. After a non-failure, a
  declared cause from the closed vocabulary is
  REQUIRED; "defect" there is the escape
  declaration. Vocabulary additions from Duck's
  ruling: "input_changed", "spec_change".
- Q4 as implemented: CONTROL-PLAN.md's Metrics
  section carries the two labelled scope lines
  (lineage population; build population) with
  run_rollup.py named as the enforcing check, and
  the missing-lineage behaviour is defined in the
  sheet: unattributed escapes are counted and
  named, never silently zero. The exact scope-line
  wording is this ledger's + the sheet's own; the
  re-check reports carried Duck's ruling in
  substance, not a verbatim line to copy.
- Run18 finding (fixed in the round): the escape
  walk's elif let a PASS+defect record neither
  charge the pass it escaped nor become the next
  chargeable pass — PASS->defect(PASS) chains
  counted zero. The walk is now two independent
  steps per record (fixtures R5/R6 pin it).

### T (as built; Q6 disposition)
- Q6: plain x264 encodes signal NO HRD parameters
  (measured); with nal-hrd=vbr they signal exactly
  the pinned values (25,000,000 bit/s, CPB
  31,250,000 bits). The gate leg therefore asserts
  WHEN signalled and records absence otherwise.
  Remotion's render CLI exposes no x264-params
  pass-through, so the library's own encodes stay
  unsignalled — named residual R-B16-Q6 (§7):
  the bufsize pin binds every encode the library
  makes through render_chunks (ENCODE_BUFFER_SIZE)
  and the spec, but an external encoder's buffer
  model is only checked when it signals one.

### U (as built; seams named)
- The alignment record carries the narration text
  ({"narration", "word_times"}) because E10's
  text_lock artifact is a draft document with
  headers and [S1] markers, not a clean narration
  — the upload tool must not parse the packet.
  validate_srt is loaded from its one home
  (scripts/publication_step.py).
- Fixture seams, named: section U monkeypatches
  verify_state_record (the seal is episode_state's
  own tested surface; Class U's subject is the
  caption binding ON TOP of it) and the network
  functions. U4 drives cmd_set_visibility
  end-to-end under those seams.
- E10's shipped final-package record binds NO
  caption hash (its publication.captions is
  prose) — under Class U that shape refuses
  captions at upload. Intended: the rule is
  forward-looking; shipped episodes are not
  re-opened.

### Q (as built)
- Q5's fixture pins every exemption-shaped line
  in the four gate sources against a verbatim
  allowlist (flash_check's are the WCAG guideline's
  own "exempt flash" separation term; episode_
  state's are era-applicability prose and the
  _narration_verdict era label — each reviewed
  before pinning). Any NEW exemption-shaped line
  fails the suite until it is named here.
- E6: no XMP handling existed anywhere in the
  tools before this batch; _read_image now applies
  EXIF (the authority bake_grade/still_preflight
  already used) with an XMP tiff:Orientation
  fallback.

### Post-suite fixes and adjudications (after run S.5)

**PM-B16-6 (run deaths).** Run19 died at 28 PASS
lines when the runtime service restarted; the
first E9 flash attempt and the first two E10
final_gates E2E attempts died the same way, and
one batch16 re-run was starved into its timeout
by three concurrent CPU-heavy jobs. Standing
mitigation, applied throughout: suites and E2Es
run ONE at a time, unbuffered, under setsid, with
liveness judged by process + log growth, never
by launch receipt. Run19b (S.5) is the committed
tree's green run.

**The ink definition (Class G, three measured
steps).** (1) Two-sided against the FRAME median:
Batch 7's D2 replica (light paper, 40% of frame,
on a near-black surround) derived one page-sized
"line" — the surround was the median, so the
whole paper read as ink. (2) Two-sided against a
LOCAL background (24× box blur): inside dense
text the glyphs drag the blur — measured inter-
row paper coverage 0.78–0.93 — and all rows
merged into one page-sized line again. (3) As
shipped: two-sided against the median OF THE
PAGE REGION — check_render crops to the doc
bbox before masking; slicing crops to the page's
columns and the band's rows. D2 PASSes; both
polarities derive lines (G4/G4c/G5z). The lesson
is recorded in lessons-pending-batch16.json.

**Batch 7 D1 (adjudicated deviation, not a
failure of substance).** test_d1_no_analytic_
reconstruction greps check_render for
band_rect_at / band_zoom_rect and asserts the
Section D block contains no "zoom". Batch 16's
Section D reads the camera record ONLY to map
the record's own spoken-line rects (intent data)
through the renderer's zoom formula; the BAND is
still measured by the oracle (measure_band) —
the phantom-rect defect D1 was written against
(band geometry reconstructed from the camera
instead of measured) does not recur. The
re-check synthesis postdates D1 and overturns
the PM-B15-11 touched-set semantics D1 encodes;
the deviation is recorded here and in §7
(R-B16-G2) rather than contorting the design to
satisfy the grep. The landing helper formerly
named _band_rect_at was renamed _rect_at_state
(it maps record rects at a camera state; it is
not in Section D).

**§H scoping (render_pipeline_negative_tests).**
The C9 fix first removed the join-only exemption
from the §H binding block wholesale; the
negative suite's join cases then refused
wholesale too. Scoped as shipped: the bindings
run whenever a record is supplied in binding
shape (any of shotlist_sha256 / data_sha256
present) and a record is demanded whenever the
invocation can produce a deliverable (full
render, or a join carrying an audio master). A
record-less join-only invocation without an
audio master stays mechanics; a join whose
record carries NO binding keys is carrying the
determinism spot-check's probes record, whose
integrity the spot-check path judges itself.
The A5 hole (binding-shaped record, wrong data
binding, join proceeds) stays closed; the
negative suite is green again.

**youtube_upload CLI order.** The Class U
caption block first ran after verify_channel
(one read-only API call). It now runs before any
network call at all — the refusal is free and
the E.3 run shows no channel line before the
FAIL.

**Acceptance-sweep timing note.** The A.1 sweep
ran against the worktree while the ink fix (§5
addendum, step 3) landed mid-sweep; every suite
that reads the touched code was re-run on the
final tree (A.2) and those are the verdicts of
record.

## 6. Verification runs

See §0 for the run matrix. The headline results:

- **Batch 16 suite: 180 PASS, ALL PASS** on the
  committed tree (S.5: 179 at c8bb2d8; S.6: 180
  in a fresh copy at a different path, including
  B16-S5f).
- **Corpus grid: ZERO diffs** PRE vs POST over
  E1, E3–E10, LAB (C.3), after the one diff C.2
  found was fixed by class (era trigger counts a
  `final_gates` key only as a structured dict).
- **Acceptance sweep: every mover adjudicated**
  (§3 addenda); the two unregistered movers were
  closed by scoping this round's fixes, not by
  editing the old suites.
- **E9/E10 flash verdicts (CE-B16-F1 — reported,
  not adjudicated):** under Batch 14's checker
  both masters PASSed (16 and 20 flashes). Under
  the Batch 16 checker: **E10 FAILs** — 130
  flashes counted, with one non-exempt cluster
  (4 flashes within 0.467 s at ≈52.5–53.0 s,
  edges 52.5 / 52.833 / 52.9 / 52.967). **E9
  FAILs too** — 62 flashes counted (Batch 14:
  16, PASS), with a non-exempt cluster of 4
  within 0.233 s at ≈69.4–69.7 s (edges 69.433 /
  69.5 / 69.567 / 69.667 — three consecutive
  67 ms gaps, a ~7-frame rapid sequence). Both
  episodes are shipped and grandfathered;
  nothing re-opens. The verdict change is the
  per-pixel accounting seeing events the
  tile-mean decode averaged away — the same
  mechanism as the dither fixtures, on real
  masters.
- **Operational cost, recorded:** the flash leg
  on a 562 s master took 967 s on this VM
  (final_gates timing line, E.1) — the 960×540
  pinned decode is roughly an order of magnitude
  slower than the old 160×90 sampling. That is
  the honest price of the safety gate's
  resolution; noted for production planning.

## 7. Residuals

- R-B16-Q6: an external encoder's HRD buffer
  model is asserted only when the stream signals
  one (plain x264 signals none; Remotion's CLI
  cannot be made to signal one). The bufsize pin
  binds the spec and every encode render_chunks
  makes. Closing this fully needs an encoder-side
  change outside this batch's scope.
- R-B16-S1: a full-characteristic-shape forgery
  of a pre-receipt record with a recomputed
  self-hash is indistinguishable from the genuine
  article — the seal core is unkeyed by design.
  Keying the seal is a programme decision.
- R-B16-G1: classify_detections' seed-anchored
  extension deviates from OQ-12's literal UNION
  wording (§5, Class G). Recorded for the owner's
  ratification at merge; the synthesis direction
  governs until then. Owner ratified 2026-11-28;
  see DECISIONS.md.
- R-B16-G2: Batch 7's D1 grep assertions
  (no "zoom" in Section D) stand unmet by design
  (§5 addendum): Section D maps the record's own
  spoken-line rects through the camera record
  while the band itself is oracle-measured. For
  the owner's ratification at merge alongside
  R-B16-G1. Owner ratified 2026-11-28; see
  DECISIONS.md.
- R-B16-F1: the E9/E10 masters' flash FAILs
  under the new checker (§6) are shipped-episode
  verdicts; per the standing rule they do not
  re-open E9/E10. If a future episode's master
  produces the same cluster shape, the E10
  cluster at ≈52.9 s (two edges 67 ms apart) and
  the E9 cluster at ≈69.5 s (three consecutive
  67 ms gaps) are the references for judging
  whether it is a real strobe or a cut artefact.
