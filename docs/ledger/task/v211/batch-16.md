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
| 0.1b | Baseline-rest (batch15, batch15_h, batch2–9, youtube_upload, negative suites, py313 set) on the PRISTINE worktree kit-wt-v211-b16base | 7d907f9 | RUNNING |
| 0.2 | Corpus grid PRE (corpus_replay on a fresh copy of 7d907f9) | 7d907f9 | PENDING |
| P.1 | test_v211_batch16 section P (30 fixtures) | working tree (Class P edits) | ALL PASS |
| F.1 | test_v211_batch16 section F (13 fixtures) + exhibit re-runs (inv 21 FAIL / redphase 39 FAIL / patch PASS — pinned counts preserved) | 6312ee0 | ALL PASS |
| T.1 | test_v211_batch16 sections P+F+T (64 fixtures) | working tree (Class T edits) | ALL PASS (run b16-run11) |
| T.2 | Hark addendum fixture B16-T9 (600 s, 230 s substituted between the old windows) + honest 600 s control | working tree | RUNNING (run b16-run13) |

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
