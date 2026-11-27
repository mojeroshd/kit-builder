# v2.11 Batch 13 — W4 roll-up + W5 (one deliverable spec)
+ W6 (control plan), ERRATA E-6, PM-B9-3 decoupling,
encode pinning, and the OQ-11 verification debts

Status: BUILT AND VERIFIED — implementation
complete (§6); close-out verification complete
(§7: fixtures ALL PASS on GREEN run 3; post
sweep reconciled line-by-line with every mover
adjudicated; all nine touched CLIs run
end-to-end; the four OQ-11 debts discharged;
pin proof and fresh-copy proof PASS; the W4
roll-up run filed). Residuals in §8. Closed by
the continuation run (PM-B13-2) after the first
builder run ended mid-close-out (PM-B13-1's
retry was its last completed step).
Branch `task/v211-build`, batch-start HEAD **bc28145**
(Batches 0–12 accepted and pushed).
Spec: BUILD-BRIEF-v3 §1 rows 22 (W4), 23 (W5), 24 (W6)
and §2 Batch 13 section; ERRATA-1 item E-6; OQ11-RULING
(the W5 values + the Batch-13 debts); OQ12-RULING (the
face basis W5 folds in); owner-decisions.md (OQ-9,
OQ-10). The brief supersedes this ledger where they
differ.

## 1. Inventory survey (recorded BEFORE any code change)

### 1.1 W5's surface: where the deliverable values live today

- `final_gates.py` (161 lines, FROZEN tools) — the
  final-file backstop. EVERY value it enforces is a
  literal in its own source: A/V parity `0.5`, silence
  (noise −50 dB, d=4.9, run ≥ 5.0), blackdetect
  (d=0.9, pix_th=0.10, event ≥ 1.0 s), loudness band
  `−15.5..−12.5`, true peak `−0.9`. It has NO media
  contract check (no codec/profile/bitrate/colour
  assertion) and NO flash check. Invoked by
  render_chunks as `final_gates.py <file>
  --plan-frames N` (no limits/spec argument).
- `check_render.py` (1,844 lines) — sections A–J. It
  loads `src/limits.json` via `--limits` (default:
  library-relative) and reads the `gates`/`global`
  blocks through `.get(key, DEFAULT)` — 41 call
  sites; the DEFAULTs are shadow copies of the values
  (e.g. safe margins default 0.05/0.055/0.055 in code
  vs 0.033/0.044/0.052 in limits.json's global block:
  the shadows are already stale).
- `src/limits.json` + its generated twin
  `src/limits.mjs` (regenerated from the JSON by
  sync_library.py) — the `gates` block holds the
  check-family thresholds; `global`/`templates`/
  `complexity`/`grade`/`ratchets` are construction
  data. JS construction (layout.mjs) consumes
  `gates.docpage_*` etc. — construction values and
  verdict values share one block today.
- The warmth value exists in THREE places:
  limits.json `highlight_min_warmth_delta` = 6.0,
  check_render's `.get(..., 6.0)` default, and
  `pixel_oracle.py`'s module constant
  `HIGHLIGHT_MIN_WARMTH_DELTA = 6.0` ("rehomed" in
  Batch 5, with a comment leaving the gate value "a
  limits concern"). The spec migration must close
  all three.
- Consumer map for every candidate spec key (grep
  over TOOLCHAIN + scripts, tests excluded):
  blackscreen pair, photo pair, credit pair,
  docpage_min_ink_frac, text_completeness,
  plate pads → check_render only. Music pair →
  small_speaker_check.py only (hard `limits[...]`
  reads at :180–181). Word-sync pair →
  word_sync_audit.py + still_preflight.py.
  first_reveal_max_offset_s → validate_shotlist.py
  + window_gates.py. count_min_window_s →
  layout.mjs (construction) + validators — a
  construction value, NOT moved (§3.1). All
  check-family tools locate limits.json the same
  way: `--limits` argument defaulting to
  `parent.parent / "src" / "limits.json"` — the
  spec file parallels this exactly.
- `face_overlap.py` — Batch 6's constants ARE the
  OQ-12 values (floor 2% derived width, YuNet ≥ 0.5,
  eye disk radius 10% of derived width, area ≥ 15%,
  glance band 1.5–2%). W5 folds the basis into the
  written spec with face_overlap named as the
  enforcement; the values are NOT duplicated into
  the machine spec (no second copy — §3.1).
- NO flash check exists in the library. The only
  flash code is the OQ-11 evidence script
  (`oq11-evidence/scripts/flash_scan.py`): a
  full-frame mean-luma proxy at 64×36 with NO area
  leg and NO chroma leg — an evidence instrument,
  not the ruling's operational check.
- `determinism_check.py` — its two values (channel
  delta > 8, threshold 0.5%) are CLI defaults in
  its own source; the draft spec carries them as a
  property row. Consumer: render_chunks' join
  determinism phase.

### 1.2 The encode path (item (b))

- `render_chunks.py` `render_one` invokes the
  Remotion CLI (4.0.534, verified in the Studio
  install) as `remotion render <serve> <comp>
  <dest> --frames=A-B --concurrency=N` — NO codec,
  bitrate, pixel-format or colour flags: the encode
  is the renderer's unpinned default, exactly the
  defect OQ-11 item 1 names. E10's shipped master
  measures 6.87 Mbps average, primaries bt709 /
  transfer iec61966-2-1 / matrix unknown (Batch 11
  §3.1).
- The 4.0.534 CLI supports every pin the ruling
  requires (verified against `remotion render
  --help` in the Studio install): `--codec`,
  `--video-bitrate`, `--max-rate` (ffmpeg
  -maxrate), `--buffer-size`, `--pixel-format`,
  `--color-space` (bt709), `--x264-preset`.
- Chunk evidence (Batch 11) records the contract
  probe per chunk and asserts codec/profile/
  pix_fmt/fps; colour tags are recorded, not
  asserted (§3.2 extends the assertion to the
  pinned trio — see CE-B13-2).

### 1.3 W4's surface: the records that exist

- The Batch 0 §6 schema (`tal-run-record` v1) has
  exactly ONE producer in the tree:
  `dispatch_runner.py` (Batch 12), whose records
  land wherever `--record` points. The render
  run-record (`run-record.json`) is the OLD format
  ({phases, gate_outcomes} + Batch 11's
  `attribution` block) — no schema envelope.
- No standing population of tal-run-record files
  exists in the repo; the round's batches were
  recorded in their ledgers, not as run records.
  The roll-up's honest population is therefore:
  the records produced by the round's own tools
  during this batch's acceptance runs (dispatch
  runs + fixture runs, written under
  `runtime/v211-batch13-work/records/`) — the
  roll-up report states its population explicitly
  (§3.4). Retro-fabricating records for Batches
  1–12 from ledger prose would be attestation,
  not measurement; not done.
- E-6 (the batch's erratum): the roll-up states
  each metric's DEFINITION (denominator per stage,
  how reruns count, what identifies an escaped
  defect), and a contradictory-record plant (two
  records disagreeing on one stage's outcome) must
  fail the roll-up's validation.

### 1.4 W6's surface: the gate universe

- The draft plan (`CONTROL-PLAN-DRAFT.md`, triage)
  carries 43 rows: A1a–A1d, M1, M2, M3, DATE,
  B1–B7, C1–C2, N1–N4, F1–F3, G1–G3, H1–H3, I1,
  J1–J2, K1, K2a, K2b, S31, S42, S43, R1–R4.
- Enumerable gate sources in the tree: the seal's
  STAGE_CHECKS tuple (5 adapters: rules, evidence,
  quotes, proof, quote_plan — SYSTEM
  episode_state.py :3963); check_render's sections
  (sections_run: A initial + add() calls B–J);
  final_gates' checks (free-text fails today — this
  batch gives them named ids, §3.3); still_preflight's
  layers (`run_band_layer`, `run_face_layer`, plus
  the orchestrated window/word-sync/text-scan
  layers); the standalone gate tools
  (validate_shotlist, word_sync_audit, face_overlap,
  determinism_check, small_speaker_check,
  pixel_oracle, window_gates, text_scan,
  youtube_upload's caption verify).
- Docs precedent: `docs/` holds STAGE_RULES.md and
  exceptions-register.json — the finalized spec and
  plan land at `docs/DELIVERABLE-SPEC.md` and
  `docs/CONTROL-PLAN.md` (Batch 0's inventory
  named docs/ as the natural home).

### 1.5 PM-B9-3's surface (item (a)): the five suites

- `scripts/test_v211_batch1.py:713` — asserts the
  lab path at `ROOT.parent / "runtime" / "lab-v29"`.
- `scripts/test_v211_batch5.py:30-32` — `ROOT =
  Path(__file__).parent.parent; STUDIO =
  ROOT.parent`; the E10 corpus resolves as
  `STUDIO/kit-wt-e10topic/...`.
- `scripts/test_v211_batch6.py:32-34` — same
  STUDIO derivation; face deps found "near" it.
- `scripts/test_v211_batch7.py:41` — ROOT via
  dirname; inherits batch5's coupling by executing
  its E-2 coverage test.
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/
  fix3_crossfade_negative_tests.py:54` — `LAB =
  HERE.parents[3] / "runtime" / "lab-v29" / ...`
  (parents[3] = the studio-work tree only when the
  repo sits directly inside it).
- Root family (batch-09.md PM-B9-3, control-proven
  at pristine 3a73057): every derivation assumes
  the repo's parent IS the studio-work tree. The
  standing location of the corpus/deps on this
  machine is `~/workspace/studio-work` itself
  (parent of kit-wt-e10topic, runtime/lab-v29,
  runtime/python313, runtime/kitdeps313).

### 1.6 The OQ-11 debts' raw material (item (c))

- (c)(1) Masters on disk: E8
  `runtime/e8/frozen/audio-full/e8-full.mp4`; E9
  `runtime/e9/full/e9-full-v2.mp4`; E10 box master
  `runtime/e10/full-render/e10-full.mp4` +
  the published sample-spliced file
  `runtime/e10/scenes/render-fix3/e10-sample.mp4`.
  The pack measured E10: audio 562.433000 s vs
  video 562.433333 s → −0.333 ms = −16 samples at
  48 kHz (AAC priming/container rounding scale).
- (c)(2) E10's captions: `runtime/e10/scenes/
  captions.srt` (87 cues). No local Whisper exists
  in this VM (no whisper/faster-whisper import, no
  CLI); production ASR is Groq whisper-large-v3
  and the key file exists (`~/workspace/user/
  files/API-Groq.txt`, value never recorded). The
  build alignment was computed over the clean
  voice pieces; a FRESH ASR run over the final
  master's mixed audio (narration over the
  −13.83 dB bed) + a fresh alignment of the cue
  texts to those atoms is independent of it in
  exactly the ruling's sense.
- (c)(3) The ruling's ±0.5 s is attributed to
  "DCMP prior art" — re-verified against the
  primary sources at spec-writing time (§7.4).
- (c)(4) §1.1: no flash check exists; it is built
  in this batch (§3.3).

### 1.7 Reuse (ladder)

- The `--limits` file-location pattern (arg +
  library-relative default) for the spec file —
  no new resolution mechanism.
- sync_library.py's limits.mjs regeneration for
  the limits pair after key removal.
- check_runner's status vocabulary + exit codes
  (roll-up, flash verdicts ride existing outcome
  channels).
- narration_alignment.py's token replay (Batch
  3's ONE normalizer) for the (c)(2) alignment —
  the cue texts are aligned to the fresh atoms by
  the same machinery, not a second aligner.
- The Batch 11 replay vehicle pattern
  (real-shape host project + the real driver) for
  the encode-pin's end-to-end proof.
- Batch 12's run_suites.sh harness (re-pointed)
  for the baseline/post sweeps.

## 2. Baseline (recorded BEFORE any code change)

Full sweep via `runtime/v211-batch13-work/
run_suites.sh baseline` (Batch 12's harness, output
dir re-pointed) against the LIVE tree at pristine
bc28145, launched before any edit and run TO
COMPLETION before the first code edit (PM-B12-1's
lesson: no racing the build on the swept tree;
this ledger is a docs file no suite reads).

**Baseline signature (SWEEP baseline DONE,
2026-11-27):** every `scripts/test_*.py` rc=0
EXCEPT `test_v211_batch6 rc=1` (py3.12
environment-red family; its py3.13 line
`py313-test_v211_batch6 rc=0`). FROZEN negative
tests rc=0 EXCEPT the same family under py3.12:
`asset_mix_negative_tests rc=1`,
`fix3_face_negative_tests rc=1`,
`preflight_negative_tests rc=1`,
`v27_negative_tests rc=1`,
`window_gates_negative_tests rc=1` — and every
py3.13 line green (`py313-asset_mix`,
`py313-fix3_face`, `py313-preflight`,
`py313-window_gates` all rc=0; v27 carries no
py3.13 line in the harness). `text_scan_negative_
tests rc=0` (OCR executes in this environment).
61 suite lines total, 6 red — all six in the
known pre-existing family, zero others. The post
sweep must reproduce this signature line-for-line
except adjudicated CE movers (§4).

## 3. Design

### 3.1 W5 — the one spec, in two bindings of one truth

- **The written spec**: `docs/DELIVERABLE-SPEC.md`
  — the draft consolidated: every property carries
  ONE value with its source/decision named; the 2
  conflicts resolved (OQ-9: −14.5 LUFS, band
  −15.5..−14.5; OQ-10: −13.83 dB ± 1.0); the 5
  MISSING properties landed per OQ-11 (codec/
  bitrate decided; duration FROZEN OUT with the
  dormant ±1 frame fallback written in; flash
  adopted by reference + the operational check;
  cap height 24 px; caption timing two-layer);
  B's face basis re-stated per OQ-12 and H's
  highlight proof re-stated as the pixel-oracle
  proof; the item-6 design fix list recorded as a
  post-merge template task; shipped masters
  grandfathered (values bind future builds only).
- **The machine spec**: `TOOLCHAIN/FROZEN_FORMAT_V1/
  src/deliverable-spec.json` — the ONE machine home
  of every verdict value the check family asserts
  against rendered/delivered output. Consumers
  load it via a `--spec` argument defaulting to
  the library-relative path (the `--limits`
  pattern). A value with a consumer lives ONLY
  here; a value with no machine consumer (face
  basis, cap height) lives ONLY in the written
  spec with its enforcement named — never in both
  (no second copy in either direction).
- **The boundary** (recorded so the line is
  auditable): a value belongs to the spec iff a
  CHECK asserts it against rendered or delivered
  output. Construction values (consumed by
  layout/renderer to BUILD: the docpage zoom
  family, count_min_window_s, min_hold_s, plate
  construction data, templates/complexity/grade)
  stay in limits.json; the written spec cites
  their home where a property touches them.
  Migrated keys (each loses its limits.json home
  and its inline code defaults in the same
  change): final_gates' five groups (parity,
  silence, black, loudness, true peak — literals
  today) + the new media/flash groups;
  check_render's blackscreen pair, highlight
  warmth, photo pair, credit pair, docpage ink
  floor, text completeness, plate pads, safe
  margins; the music pair (small_speaker_check);
  the word-sync pair (word_sync_audit,
  still_preflight); first_reveal offset
  (validate_shotlist, window_gates); the
  determinism pair (determinism_check);
  pixel_oracle's warmth constant (deleted — the
  oracle reads the spec).
  **Amendment (recorded at baseline completion,
  before implementation):** the same boundary
  rule covers check_render's centre-content
  values (`centre_content_mean_max`,
  `centre_content_std_max`,
  `centre_content_chart_mean_max`,
  `centre_content_chart_std_max`) and map values
  (`map_registration_max_drift_px_at_1080`,
  `map_line_min_on_line_frac`,
  `map_line_min_warmth_delta`) — all asserted by
  check_render sections against rendered output,
  so they migrate too; leaving them would keep a
  second verdict home inside the same gate.
  `probe_start_offset_s` is the checker's own
  sampling parameter (it configures WHERE the
  checker probes, not a property of the
  deliverable) — it stays in limits.json, and
  the written spec records that decision.
  **Amendment 2 (recorded during implementation,
  before the affected edits):** the safe margins
  (`safe_margin_x/y/top/bottom`) are RECLASSIFIED
  as shared coordinate geometry (construction),
  NOT migrated. The fuller consumer map — found
  when the limits edit was verified against the
  JS tree — shows layout.mjs computing the safe
  rect from them (`G = LIMITS.global`),
  geometry_check.mjs and docpage_readability.py
  reading the same home, and negative_tests.py
  indexing them from limits global: they define
  the geometry the renderer and the checkers
  share (like the frame size), they are not a
  pass/fail threshold on a measured property.
  They stay in limits.json `global`; check_render
  keeps reading them there, but its stale shadow
  defaults (0.05/0.055/0.055) are DELETED (hard
  read, fail-closed) — the no-second-copy rule
  still binds. The spec JSON carries no margin
  copy. Same amendment: `plate_max_lead_s` has a
  second consumer the §1.1 map missed —
  window_gates.py:268 — so window_gates joins
  the spec consumers for that key (and for
  first_reveal, which it also reads).
- **Fail-closed loading** (M1 discipline): a
  consumer that cannot load the spec, or finds a
  required key missing, FAILS/INCOMPLETEs — never
  falls back to a built-in default. The `.get(key,
  DEFAULT)` pattern for migrated keys is deleted,
  not re-pointed.

### 3.2 Encode pinning (item (b))

- `render_chunks.py` gains a named encode contract
  (constants at the driver's head, beside the
  Batch 11 media-contract constants): encoder
  libx264 via Remotion `h264`; rate control VBR —
  `--video-bitrate 8M` (target 8,000 kbps),
  `--max-rate 25M` (inside H.264 L4.0's High
  profile MaxBR of 25,000 kbps), `--buffer-size`
  per the same VBV; `--pixel-format yuv420p`;
  `--color-space bt709`; `--x264-preset medium`
  (Remotion's current default — named so the
  encoder's behaviour is written, not inherited).
  The render argv builder is extracted
  (`render_command(...)`) so the pin is assertable
  without a browser render.
- The chunk-evidence contract assertion extends
  to the pinned colour trio (primaries/transfer/
  matrix all bt709): a pre-pin chunk (srgb
  transfer, unknown matrix) can no longer verify
  — and therefore can no longer CARRY under W2 —
  after the pin lands. Level is NOT asserted at
  the chunk (it is resolution-dependent); the
  final gate asserts High@L4.0 on the 1080p
  deliverable (§3.3).
- Proof: a real chunk rendered through the real
  Remotion (Studio install, 4.0.534) + the real
  driver from a minimal 1080p host project probes
  h264 / High / level 40 / yuv420p / bt709 trio.

### 3.3 final_gates: spec loading, media contract, flash

- final_gates loads the spec (`--spec`, library-
  relative default) and takes EVERY enforced
  value from it. Its fails gain named check ids
  (frame_count, av_parity, silence, black,
  loudness, media, flash) — the printed summary
  line names them; render_chunks' outcome
  recording (final_gates:overall) is unchanged.
- **Media check** (new): ffprobe asserts codec
  h264 / profile High / level 40 / yuv420p /
  1920×1080 / 30 fps / the bt709 trio; whole-file
  average video bitrate (video stream bits over
  video duration) ≥ 8,000 kbps; audio aac / LC /
  48 kHz / mono / ≥ 192 kbps; container: a small
  top-level box walk asserts ftyp first, moov
  before mdat (faststart), and no `elst` atom in
  moov (no edit lists).
- **Flash check** (new; the ruling's operational
  check, both legs in ONE decoded-frame pass —
  new module `flash_check.py`, consumed by
  final_gates): decode at 160×90 RGB; per frame
  pair, a pixel's luma proxy is Y′ (BT.601
  coefficients on the decoded RGB, recorded as
  the ruling's stated proxy for relative
  luminance). A general-flash transition: pixels
  changing by ≥ 25.5 (10% of range) in one
  direction cover > ¼ of the frame AND the darker
  side's mean over the changed set is < 204
  (0.80 × 255). A red transition: pixels whose
  R/(R+G+B) crosses 0.8 in one direction cover
  > ¼ of the frame. A flash is a pair of opposing
  transitions (the evidence script's pairing
  state machine, per leg). Violation: a run of
  ≥ 4 flashes whose consecutive leading edges are
  < 334 ms apart and whose first→fourth leading
  edges span < 1 s — i.e. more than 3 flashes in
  any 1 s, with the ≥ 334 ms separation exemption
  applied exactly as the ruling states it.
  Values (3, 0.25, 25.5, 204, 334, 0.8) come from
  the spec's flash group — no literals in the
  gate. Guideline 2 stays OUT OF GATE (named in
  the spec).
  **Amendment (recorded before implementation,
  at fixture design):** the transition test is
  evaluated on the AREA-MEAN luma (the frame's
  mean Y′), with the area leg measured as the
  fraction of pixels changing in the mean's
  direction by ≥ the delta threshold — NOT on
  per-pixel sign counts alone. Reason, proven by
  construction of the B13-2 fixture: under
  per-pixel sign counting, ordinary high-frequency
  texture (film grain / noise) puts ~half its
  pixels across the delta in each direction on
  every frame pair and reads as a continuous
  flash storm — the conforming noise master
  would fail its own gate. The area-mean form is
  also what the OQ-11 evidence script measured
  (full-frame mean luma) and what BT.1702-3
  means by a luminance change over an area. The
  chroma leg is the same shape: the frame-mean
  red ratio crosses the spec's ratio line, with
  the > ¼ area fraction of pixels crossing in
  the same direction. The darker-side condition
  uses the darker frame's area mean. All other
  §3.3 mechanics (pairing, ≥ 4-in-1 s violation,
  334 ms exemption, spec-sourced values) stand.

### 3.4 W4 — the roll-up (`run_rollup.py`, new)

New tool `TOOLCHAIN/FROZEN_FORMAT_V1/tools/
run_rollup.py`: consumes tal-run-record v1 files
(named on the command line or found in named
directories), and:

- **Validates** every record against Batch 0 §6.1:
  required fields present; `schema` ==
  "tal-run-record"; `schema_version` == 1 (an
  unknown version is rejected, never parsed as
  valid); attempt > 1 requires a non-null
  rerun_cause; wall_s agrees with the stamps
  within 1.5 s (stamps are second-precision;
  wall_s is 3 dp — the tolerance is recorded
  here, not hidden); `record_sha256` verifies
  when present. A rejected record is reported
  by name with its reason and fails the roll-up
  (exit 1) — never silently skipped, never
  silently parsed.
- **Detects contradictions** (E-6): two records
  carrying the same (task_id, attempt) with
  different outcomes, or the same run_id with
  different content, fail the roll-up's
  validation, naming both records.
- **Computes the metrics — definitions (E-6)**:
  a record's STAGE is the component of its
  task_id after the final "/" for kind=stage
  records (`e11/voice` → voice); records of other
  kinds group under their kind. A TASK is one
  task_id. **First-pass yield (per stage)** =
  tasks whose attempt-1 record's outcome is PASS
  ÷ tasks with an attempt-1 record; reruns count
  as attempts OF their task (the denominator
  counts tasks, never records; total attempts
  are reported beside the yield). **Escaped
  defect**: a task whose attempt-1 outcome is
  PASS and which carries a later record with
  rerun_cause "defect" — the defect escaped the
  first pass by definition (the work passed,
  then had to be redone for a defect).
  **Escaped-defect rate (per episode)** = tasks
  meeting that definition ÷ tasks with an
  attempt-1 record, grouped by the episode
  component of the task_id (before the "/");
  kinds without an episode component group
  under their kind and are reported as such.
- **Reports**: a JSON report (schema
  "tal-rollup/1") naming its population (every
  record file consumed, with its run_id) +
  the metrics + validation outcome; printed
  summary; exits 0 (valid, metrics computed),
  1 (validation failure / contradiction),
  3 (no records — INCOMPLETE, check_runner's
  vocabulary).
- The round-end run: over the records this
  batch's own acceptance produces (dispatch
  runs driven through dispatch_runner.py with
  records written under
  `runtime/v211-batch13-work/records/`, incl.
  one deliberate attempt-2/defect pair so the
  escape metric is exercised on real records,
  not only on fixture synthetics) — the report
  is filed in the batch work dir and its
  population stated in §7.

### 3.5 W6 — the finalized control plan

- `docs/CONTROL-PLAN.md`: the draft's 43 rows,
  each row's disposition updated to the AS-BUILT
  state (the batch that landed it, the mechanism
  as built, the fixture that proves it); every
  check retired during the round names its
  closing construction + the fixture that now
  fails earlier (the draft's retirement rule);
  R1–R4 stand as the named residuals they are.
- A machine-readable mapping block (fenced JSON)
  in the plan: gate id → row ids (or, for the
  W5 spec-enforcement gates with no failure-mode
  row — final_gates.media, final_gates.flash —
  the spec section that owns them, recorded as
  their disposition). The batch13 fixture's
  mapping check enumerates gates from the §1.4
  sources and verifies: every enumerated gate is
  in the mapping; every row id in the mapping
  exists in the plan; every one of the 43 rows
  is named by at least one gate or carries its
  gate in its row's owning-gate column.

### 3.6 PM-B9-3 decoupling (item (a))

- One resolution rule, implemented identically
  in each of the five suites (they are standalone
  scripts in two trees; a shared import would be
  a new mechanism — the RULE is the class fix):
  the corpus/deps root is `TAL_CORPUS_ROOT` when
  the environment sets it, else the standing
  location `Path.home() / "workspace" /
  "studio-work"`. Corpus paths (kit-wt-e10topic,
  runtime/lab-v29) and deps paths
  (runtime/python313, runtime/kitdeps313)
  resolve under it. ROOT.parent derivations for
  these paths are deleted in the five suites.
- Behaviour preserved on this machine (the
  standing default IS today's ROOT.parent for
  the real tree); a suite whose inputs are
  genuinely absent still fails loudly / records
  INCOMPLETE per K2b — never a green skip.
- Proof: the built tree copied to a fresh
  sibling-less path; the five suites run there
  (batch6 under py3.13 as in the sweep, and its
  py3.12 line observed) and in the live tree.

## 4. Pre-registered changed expectations (CE list)

Recorded BEFORE implementation. Any expectation
change beyond this list is a regression unless
added here with evidence before the batch closes.

- **CE-B13-1 (final_gates values)**: final_gates'
  enforced values change to the ratified ones:
  loudness band −15.5..−12.5 → **−15.5..−14.5**
  (OQ-9); true peak −0.9 → **−1.0** (OQ-11 item
  2); A/V parity 0.5 s → **0.050 s** (OQ-11 item
  3). Shipped masters are grandfathered — E10's
  master (−14.88 LUFS, TP −1.57, parity 0.333 ms)
  passes the new values; a master inside the OLD
  band but outside the new one (e.g. −13 LUFS)
  now FAILS, by decision, not by drift.
- **CE-B13-2 (chunk-evidence contract)**: the
  chunk contract assertion gains the bt709 trio.
  Batch 11/12 fixture encodes (fake-remotion
  chunks) and render_pipeline_negative_tests'
  encodes must tag bt709 to stay contract-shaped;
  their fixture files are updated to match (the
  asserted property — chunks are contract-shaped
  real encodes — is preserved and strengthened).
- **CE-B13-3 (limits.json content)**: the
  migrated keys (§3.1) leave limits.json (and the
  regenerated limits.mjs). Suites that read those
  keys from limits.json directly, or plant
  changes in them (Batch 12's limits-invalidation
  fixture edits a PROJECT's limits.json — the
  library file is not its subject), are
  reconciled in §7; any suite whose expectation
  was the key's presence in limits.json is a
  mover to adjudicate, not to silence.
- **CE-B13-4 (music tolerance value)**: the
  tolerance in force changes 1.5 → **1.0** (OQ-10)
  as the value lands in the spec. E10's measured
  REL −13.61 dB passes both; a stem at ±1.2 dB
  that passed under 1.5 now FAILS, by decision.
- **CE-B13-5 (check_render defaults)**: for
  migrated keys, check_render's `.get(key,
  DEFAULT)` fallbacks are DELETED: a spec that
  lacks a required key fails the run closed
  instead of silently using the (already stale)
  shadow. Suites that invoke check_render with a
  partial limits/spec fixture may move; each is
  adjudicated in §7.
- **CE-B13-6 (final_gates output)**: the summary
  line gains named check ids and the media/flash
  measurements. render_chunks records
  final_gates:overall from the exit code
  (unchanged); any suite parsing the old summary
  text verbatim is a mover to adjudicate.

## 5. Fixture plan (`scripts/test_v211_batch13.py`)

Every fixture runs RED against pristine bc28145
first (receipt: `fixtures-red-batch13.txt`; the
RED vehicle is the pristine checkout under
`runtime/v211-batch13-work/red-tree` with only
the batch's test file copied in), then GREEN
after the build (`fixtures-green-batch13.txt`).
Fixtures drive the real CLIs end-to-end (the
Batch 8 acceptance rule).

W5 + spec mutation (item (d)):
- **B13-1 (spec is the gates' only source)**:
  structural — final_gates.py and check_render.py
  contain no enforcement literals for spec values
  (the old band/parity/peak literals and the
  migrated `.get` defaults are absent); both
  gates load deliverable-spec.json by default.
- **B13-2 (mutation moves final_gates)**: a
  conforming synthetic master (1080p30, pinned
  encode parameters, calibrated tone: LUFS in
  band, TP clear, parity 0) PASSes final_gates
  under the shipped spec. Against a mutated spec
  copy, each probe flips the verdict to FAIL:
  loudness band narrowed past the master's
  LUFS; true-peak ceiling lowered past its TP;
  parity bound tightened below its (planted
  30 ms) offset — the parity probe uses a second
  master whose audio is 30 ms short (PASS at
  50 ms, FAIL at 10 ms); bitrate floor raised
  above the master's average.
- **B13-3 (mutation moves check_render)**: a
  minimal manifest + segment whose matte-only
  shot's midpoint mean (30) passes at the spec's
  blackscreen_mean_max (26.0); the mutated spec
  (40.0) flips section C to FAIL.
- **B13-4 (media contract must-refuse pair)**:
  the B13-2 master with ONE contract property
  broken per variant — sRGB transfer tag,
  average bitrate below floor (a low-motion
  encode at a low target), moov at end (no
  faststart), stereo audio — each FAILS the
  media check naming the property; the
  conforming master PASSes (the must-build
  half).
- **B13-5 (flash plants)**: synthetic encodes —
  (i) 6 Hz full-frame black↔white strobe →
  flash FAIL (luma leg); (ii) two flashes in
  1 s, otherwise static → PASS; (iii) 6 Hz
  saturated-red ↔ equal-luma dark grey (luma
  delta ≈ 0, red-ratio crossing full-area) →
  flash FAIL (chroma leg — the luma leg alone
  passes it); (iv) flashes every 400 ms for
  3 s → PASS (separation exemption); (v) 6 Hz
  strobe confined to 20% of the frame → PASS
  (area leg).

Encode pinning (item (b)):
- **B13-6 (pin in the argv + chunk contract)**:
  the extracted render-command builder carries
  every pinned flag with the contract values;
  a chunk evidence record for a chunk tagged
  with the srgb transfer (pre-pin shape) is
  REFUSED by the evidence writer's contract
  assertion, and a bt709-tagged chunk's
  evidence verifies (must-build/must-refuse
  pair at the contract seam). The real-render
  proof is an acceptance run (§7), not a
  fixture (it needs the Studio Remotion
  install).

W4 + E-6:
- **B13-7 (roll-up computes + validates)**: a
  record set with known tasks/attempts yields
  the hand-computed first-pass yield and
  escape rate; a record missing a required
  field is rejected by name (format-break
  plant); a record with schema_version 99 is
  rejected; an attempt-2 record with null
  rerun_cause is rejected.
- **B13-8 (contradictory-record plant, E-6)**:
  two records with the same (task_id, attempt)
  and different outcomes → the roll-up FAILS
  validation naming both. Control: the same
  set with agreeing duplicates (identical
  records) validates.

PM-B9-3 (item (a)):
- **B13-9 (root resolution)**: each of the five
  suites' corpus/deps paths resolve under
  TAL_CORPUS_ROOT when set (the fixture points
  it at the standing location from a copied
  tree) and under the standing default when
  unset; no `ROOT.parent` corpus derivation
  remains in the five files (structural). The
  fresh-copy proof is an acceptance run (§7).

W6:
- **B13-10 (gate↔row mapping check)**: the
  mapping in docs/CONTROL-PLAN.md covers every
  enumerated gate (§3.5 sources); every mapped
  row id exists; every row is covered. Plants:
  an injected unmapped gate id fails the
  check; a mapping copy with one gate removed
  fails; a mapping copy naming a nonexistent
  row fails.

**Exit checks:** the full regression sweep (§7)
against the §2 baseline; one full end-to-end
run of each touched CLI (final_gates,
check_render, small_speaker_check,
word_sync_audit, still_preflight,
validate_shotlist, window_gates,
determinism_check, dispatch_runner unchanged,
run_rollup, render_chunks via the replay
vehicle); the encode-pin real-render proof;
the five-suite fresh-copy proof; the (c)(1)/
(c)(2) measured debt discharges (§7).

## 6. Implementation (as built)

All edits on the live tree, after the §2 baseline
completed. Amended designs are recorded in §3
(Amendments 1–3); what shipped:

- **Machine spec** `src/deliverable-spec.json`
  (schema `tal-deliverable-spec` v1) created with
  the §3.1 groups and the ratified values;
  `src/limits.json` lost the 27 migrated keys
  (gates block 42→16) and `src/limits.mjs` was
  regenerated via `sync_library.regenerate()`.
  Safe margins were RESTORED to limits.json
  `global` per Amendment 2 (shared construction
  geometry); check_render's stale shadow defaults
  (0.05/0.055/0.055) were deleted — hard reads,
  fail-closed.
- **final_gates.py** rewritten: `--spec` (default
  library-relative), fail-closed spec load,
  CHECK_IDS = frame_count, av_parity, silence,
  black, loudness, media, flash; the new **media**
  check (ffprobe stream assertions, whole-file
  average video bitrate by packet sum, box walk:
  ftyp first, moov before mdat, no `elst`) and the
  **flash** check via the new `flash_check.py`
  (ONE decoded-frame pass at 160×90, luma leg +
  saturated-red chroma leg R/(R+G+B) ≥ 0.8,
  area-mean semantics per §3.3 Amendment).
- **Spec consumers migrated** (hard reads, `.get`
  defaults deleted): check_render (19 sites),
  pixel_oracle (warmth constant deleted → lazy
  spec read, verified live: 6.0), small_speaker_
  check (music pair), word_sync_audit (early/late),
  still_preflight (word-sync tolerances; `--spec`
  added), validate_shotlist (first_reveal),
  window_gates (plate lead + first reveal;
  `compute()` gained an optional 4th `spec`
  parameter so FROZEN 3-arg callers stay valid),
  determinism_check (channel_delta parameter;
  `--threshold-pct` default None → spec value).
- **Encode pin (item (b))**: `render_chunks.py`
  gained the named ENCODE_* constants and the
  extracted `render_command()` builder carrying
  `--codec h264 --video-bitrate 8M --max-rate 25M
  --buffer-size 25M --pixel-format yuv420p
  --color-space bt709 --x264-preset medium`;
  `render_one` calls the builder. The chunk-
  evidence contract gained the bt709 trio
  assertions (CE-B13-2): a pre-pin chunk can no
  longer verify, hence cannot CARRY under W2.
- **CE-B13-2 fixture updates**: Batch 11/12 suite
  encodes already tagged the trio;
  `render_pipeline_negative_tests.make_mp4` now
  tags it (its chunks flow into chunk evidence).
- **run_rollup.py** (W4) created per §3.4:
  Batch 0 §6.1 validation (required fields,
  schema/version, rerun-cause rule, wall_s vs
  stamps within 1.5 s, record_sha256 verified via
  `render_chunks.record_self_hash`), E-6
  contradiction detection (same task+attempt
  different outcomes; same run_id different
  content — identical duplicates validate),
  E-6 metrics, `tal-rollup/1` report naming its
  population; exits 0/1/3.
- **PM-B9-3 (item (a))**: the §3.6 corpus-root
  rule (`TAL_CORPUS_ROOT` override, standing
  `~/workspace/studio-work` default) written into
  all five suites (batch1 incl. its item-41
  expectation, batch5, batch6, batch7 in its
  os.path idiom, fix3_crossfade); every
  ROOT.parent / parents[3] derivation deleted.
- **Docs**: `docs/DELIVERABLE-SPEC.md` (the
  draft consolidated; both CONFLICTS resolved to
  the ratified values; all 5 MISSING properties
  landed from OQ-11; OQ-12 face basis; the
  corrected DCMP/BBC citation per debt (c)(3);
  grandfathering) and `docs/CONTROL-PLAN.md`
  (43 rows as-built + the fenced gate→row mapping
  block).

### Fixture receipts

- **RED** (pristine bc28145, red-tree copy of the
  fixture): **11 PASS / 45 FAIL**
  (`fixtures-red-batch13.txt`). Every PASS is a
  must-build half or a non-discriminating
  direction: B13-6's bt709 chunk verifies under
  the old recorded-only contract; B13-2/B13-3/
  B13-5 shipped-spec PASS directions pass under
  the old hard-coded values (the mutation halves
  all FAIL, as designed); B13-9's nonsense-root
  refusal passes trivially (the pristine suite
  fails for other reasons). One B13-1 literal
  check (`noise=-50dB:d=4.9`) is weak — at
  pristine the literal is an f-string
  interpolation, so the contiguous string never
  existed; the remaining literals discriminate.
  Recorded honestly; the set as a whole
  discriminates (45 failures).
- **GREEN run 1** (live tree): **61 PASS / 6
  FAIL** — see PM-B13-1. All B13-4 media
  refusals, both B13-5 flash FAIL-direction
  plants (6 Hz strobe; saturated-red chroma
  leg), all B13-7/B13-8 roll-up checks, B13-9
  and B13-10 pass.

### PM-B13-1 — GREEN run 1's six failures are fixture-encode defects, not gate defects (post-mortem BEFORE retry)

Evidence: final_gates' own failure lines on the
conforming master (`media: color_primaries None
!= spec 'bt709'`, `color_transfer None`,
`audio bitrate 145.4 kbps below floor 192`,
`edit list (elst) present in moov`), reproduced
with minimal encodes outside the fixture.

Root causes (all in the fixture's
`encode_master` / B13-6 chunk encode):
1. **Colour tags**: the encodes passed
   `-color_primaries/-color_trc/-colorspace` as
   output options, but the raw input frames carry
   unknown colour metadata that overrides
   primaries/transfer at the encoder; only the
   matrix stuck. Proven fix: the `setparams`
   filter (minimal encode: all three tags probe
   as bt709).
2. **Edit list**: ffmpeg's mp4 muxer writes an
   elst for the AAC track (encoder priming).
   Proven fix for a from-zero fixture:
   `-use_editlist 0` (elst absent, tags intact).
3. **Audio bitrate**: a pure 1 kHz sine is too
   compressible — AAC spends 145 kbps against a
   192k setting. Fix: broadband (pink-noise)
   content so the encoder spends the rate; the
   loudness calibration loop measures the actual
   encode, so the band landing is preserved.
4. B13-6's "good" chunk encode set only the
   matrix tag — same class as (1); the trio
   assertion (CE-B13-2) correctly refused it.

The gate behaved correctly in all six cases: it
refused non-conforming files. The must-refuse
direction was exercised by the fixture's own
conforming candidates — the strongest form of
the B13-4 evidence.

**Real-path findings recorded while diagnosing**
(not fixture matters): E10's shipped master
carries an elst whose single entry is a 125 ms
head trim (media_time 6000 @48 kHz, full-segment
duration) and is mdat-first; the Batch 11 join's
replay output (`replay/out/final.mp4`) is also
mdat-first with an elst in moov. The media gate
asserts the ruling's container (faststart, no
edit lists) as written; shipped masters are
grandfathered. Making the JOIN emit a conforming
container is forward work — and NOT a naive flag
flip: the elst carries a real 125 ms audio head
trim, so dropping it without re-timing the audio
media would shift sync by 125 ms, outside the
±50 ms parity bound. Named as residual R-B13-1
in §8.

**Fixture correction (noted)**: B13-10's row
extraction regex could not capture the plan's
`DATE` row (no digit); the row exists — the
extractor was wrong. Regex widened to accept
`DATE` explicitly. The B13-10 RED receipt was
"plan absent", so no RED/GREEN discrimination is
lost by the correction.

Retry = GREEN run 2 with the fixture encodes
fixed per above (setparams trio, `-use_editlist
0` with a new B13-4 elst plant that omits it,
pink-noise audio). No implementation file
changes.

### PM-B13-3 — GREEN run 2's five failures and the batch11/12 sweep movers are fixture-recipe defects of two families (post-mortem BEFORE the retry)

GREEN run 2 (the PM-B13-1 fixes applied by the
first builder before its run ended; receipt
`fixtures-green-batch13.txt`, run 1 preserved as
`fixtures-green-batch13-run1.txt`): **63 PASS /
5 FAIL**. B13-6 and all five B13-4 media plants
now pass — the colour trio and the elst plant
are proven. The five failures (B13-2 conforming
master, B13-2 30 ms parity, B13-5 two-flash /
400 ms / 20%-area PASS directions) are all
PASS-direction cases whose masters fail a
DIFFERENT measured property than the one under
test. The gate behaved correctly in every case;
the defects are in the fixture's `encode_master`
recipe:

1. **A/V parity +0.0667 s.** The recipe's audio
   track measures exactly 0.0667 s longer than
   the generated noise at EVERY length tested
   (generated 2.90 / 2.97 / 3.00 / 4.00 s →
   measured excess +0.0667 s each, isolated
   experiments): a deterministic constant of
   the lavfi→native-AAC→mp4 recipe with the
   edit list suppressed (the encoder's
   priming/delay — 3,200 samples at 48 kHz —
   lands in the track duration instead of an
   elst). `atrim`, `-shortest`, `-t` and WAV
   input do not move it. Production masters do
   not carry it (the WAV-stem path measures
   −0.333 ms, debt (c)(1)). Fix: `encode_master`
   generates the noise short by exactly the
   constant (generation length = intended −
   0.0667 s), so the MEASURED audio duration is
   the planted one; the parity plant's measured
   offset is then exactly the 30 ms §5
   specifies (PASS at 50 ms, FAIL at 10 ms,
   20 ms of margin each way).
2. **Audio bitrate 188.5–189.6 kbps < 192.**
   PM-B13-1's broadband fix closed 145 → ~189
   kbps but a 192k SETTING still under-spends
   on pink noise. Fix: the fixture's encode
   setting becomes 256k (measured spend
   215 kbps in isolation). The gate measures
   the spend; the setting is the fixture's
   knob, exactly as a production master is
   encoded at a setting whose spend clears
   the floor.
3. **True peak −0.96 > −1.0 (one B13-5
   encode).** Pink-noise crest factor varies
   per encode (12.9–14.0 dB observed across
   the run's masters); at the calibrated
   −15.0 LUFS the two-flash encode's peak
   crossed the ceiling by 0.04 dB. Fix: an
   `alimiter` at 0.75 (−2.5 dBFS) in the
   fixture's audio chain caps the peak with
   ~1.2 dB of margin; the B13-2 calibration
   loop measures the limited encode, so the
   band landing is preserved, and the
   limiter's integrated-loudness cost is
   ≲0.2 dB (measured in isolation).

**The batch11/batch12 movers (CE-B13-2's blast
radius, found by the post sweep):** both suites
went rc=0 → rc=1. Their `make_chunk_file`
encodes DO pass `-color_primaries/-color_trc/
-colorspace bt709` — but from a lavfi `testsrc`
input those output options lose for primaries
and transfer (PM-B13-1 root cause #1, the same
class), so the chunks probe `None / None` and
the new trio assertion refuses their evidence;
every chunk job fails (`media contract
violated (color_primaries None != bt709;
color_transfer None != bt709)` in the sweep
logs). §6's claim that the Batch 11/12 suite
encodes "already tagged the trio" was wrong
for these paths: the options were present,
the tags were not. Fix, per CE-B13-2's own
registered remedy (fixture files updated to
match; the asserted property preserved and
strengthened): the two suites' chunk encodes
switch to the `setparams` filter (batch11
`make_chunk_file` + its `-g 15` re-encode;
batch12 `make_chunk_file`). No implementation
change — the trio assertion stands.

Retry = GREEN run 3 (fixture fixes 1–3) +
standalone re-runs of `test_v211_batch11.py`
and `test_v211_batch12.py` on the fixed tree.
The post sweep's lines for these three suites
ran the pre-fix fixtures and are superseded
by the re-runs; §7 adjudicates them as CE-B13-2
movers, not as regressions of the
implementation.

**Addendum (same post-mortem, third instance,
found by the post sweep):**
`render_pipeline_negative_tests` moved rc=0 →
rc=1 on ONE case ("driver replaces a stale
chunk with the fresh render"). Its `make_mp4`
carries a Batch 13 comment claiming the trio
is tagged — but the code still passes the
`-color_*` output options, which lose against
its lavfi `testsrc` input exactly as above, so
the fake remotion's fresh chunk probes
`None / None` and the evidence writer refuses
it. The comment asserted a fix the code did
not make. Same remedy: `make_mp4` switches to
`setparams`; the suite joins the standalone
re-run list.

### PM-B13-4 — determinism_check's spec migration was declared, not wired (post-sweep mover outside the CE list)

The post sweep moved `determinism_negative_
tests` rc=0 → rc=1 (3 FAILs, all
`AttributeError: 'Namespace' object has no
attribute 'spec'` at `determinism_check.py`
line 158). Root cause, read from the code:
the W5 migration inserted the spec-read block
into `main()` but (1) never added the `--spec`
argument to the parser, so EVERY invocation
of the tool crashed at that line; (2) left
`--threshold-pct` at its old default 0.5,
making the spec-binding branch
(`if a.threshold_pct is None`) dead code; and
(3) loaded `det_delta` from the spec
(`channel_delta` = 8) and never used it —
`changed_pct` still compares against its
literal 8. The values coincide today (0.5 and
8 ARE the migrated values), so no verdict was
ever wrong; but the tool was unrunnable
end-to-end and the spec was not the binding
source §6 claimed — §6's line
("determinism_check (channel delta;
--threshold-pct default None → spec)")
described intent, not code. The batch's own
fixtures never ran this CLI end-to-end (B13-8
probes the spec and the mapping, not the
tool); the net that caught it is the standing
PM-B8-4 rule — a full end-to-end run of every
touched CLI — applied here by the sweep and
by this close-out's step-3 runs, which cover
all nine CLIs before the commit.

Sibling audit (grep over every migrated
consumer for the same pattern): final_gates,
check_render, word_sync_audit,
still_preflight and validate_shotlist all
define `--spec` with the house default;
small_speaker_check reads the spec from its
fixed sibling path and fails closed on the
schema (no override was claimed for it);
window_gates takes the spec as an optional
parameter. determinism_check was the only
half-applied migration.

Fix (implementation, minimal, mirroring the
house pattern): add `--spec` with the
sibling-`src` default spelled as
check_render/validate_shotlist spell it;
`--threshold-pct` default None, so the spec
binds unless explicitly overridden;
`changed_pct` takes the channel delta as a
parameter and `main()` passes `det_delta`.

Retry = `determinism_negative_tests` and
`render_pipeline_negative_tests` (which runs
the real determinism_check against a real
still) re-run standalone on the fixed tree,
plus the step-3 end-to-end run of
determinism_check against the lab packet.

### PM-B13-5 — two suite harnesses still read migrated keys from their old home (post-sweep movers, CE-B13-3 family)

Two more post-sweep movers, one root-cause
family: the migration moved the PRODUCTION
readers of the 27 keys, but two test
harnesses read the keys directly from their
old home.

1. `py313-window_gates_negative_tests` rc=0 →
   rc=1 (`KeyError: 'word_sync_early_
   tolerance_s'` at line 262): the suite
   passes the word-sync tolerance pair to
   `wsa.audit(...)` from `limits["gates"]`,
   where the pair no longer lives. (The
   py3.12 line of the same suite was already
   red at baseline for the environment
   family and never reaches this line here;
   under py3.13 the suite runs far enough to
   hit it.) Fix: the suite loads the pair
   from `deliverable-spec.json`
   (`word_sync.early/late_tolerance_s`) —
   its expectation source follows the keys.
2. `fix2_pinning_negative_tests` rc=0 → rc=1
   (`FileNotFoundError: /tmp/src/
   deliverable-spec.json`): the harness runs
   a mutated COPY of validate_shotlist
   in-process from a /tmp staging dir,
   passing `--limits <real limits.json>` in
   argv — the pattern the old single data
   dependency needed. The migration added a
   second sibling data file; the copy's
   `--spec` default resolves relative to the
   copy and misses. Fix: both argv
   constructions gain `--spec <real
   deliverable-spec.json>`, mirroring the
   `--limits` they already pass.

Tree-wide audit for siblings (grep over
tools/ + scripts/ for every migrated flat
key name, production consumers excluded):
no other suite reads a migrated key from
limits. (`fix2_window_negative_tests` writes
plate/first-reveal values into its OWN
synthetic limits dict — inert content for
gates that still read limits, and
`window_gates.compute` binds those two
values from the spec it loads fail-closed
when none is passed; `test_v211_batch12`
writes a music-tolerance key into synthetic
limits CONTENT for a hash-change
invalidation case — the name is arbitrary
there. Neither is a reader of the old home.)

Retry = both suites re-run standalone on the
fixed tree (window_gates under py3.13, its
only runnable interpreter here).

**Addendum (third instance, found on the
re-run):** with both argv sites fixed,
`fix2_pinning` advanced to its F17/F21 cases
— mutated copies of `window_gates` whose
`compute(shotlist, manifest, LIMITS)` calls
pass no spec, so the copy's fail-closed
default load resolves relative to the /tmp
staging dir and misses the same way. Same
remedy in the caller: the harness loads the
shipped spec once and passes it as the
fourth argument, as production callers do.

### PM-B13-2 — the first builder run ended mid-close-out; this continuation finishes the recorded plan (post-mortem BEFORE the continuation's first step)

Evidence: the first Batch 13 builder run
terminated after PM-B13-1 was written and before
GREEN run 2: no final report, no commit. The
coordinator recovered the state from disk and
verified it before dispatching this continuation:
HEAD still bc28145 on `task/v211-build`; the
complete implementation present as 25 uncommitted
paths (7 new files: deliverable-spec.json,
flash_check.py, run_rollup.py, DELIVERABLE-SPEC.md,
CONTROL-PLAN.md, batch-13.md, test_v211_batch13.py;
18 modified files matching §6's list exactly);
the §2 baseline sweep completed before the edits;
the RED receipt (11 PASS / 45 FAIL) and the GREEN
run 1 receipt (61 PASS / 6 FAIL) both on disk in
`runtime/v211-batch13-work/`; the (c)(1)/(c)(2)
debt evidence files on disk. Nothing was lost and
no step is re-done: the implementation stands as
built (§6), and the continuation executes only
the remaining recorded steps — GREEN run 2 per
PM-B13-1's retry line, the post sweep, the §5
exit checks, the §7 debt discharges, the pin and
fresh-copy proofs, the §3.4 round-end roll-up
run, §8, the lessons file, the triage copy and
the single closing commit. Root cause of the
interruption is not determinable from the
surviving record and is not speculated here; the
durable lesson is procedural and is carried into
the batch's lessons file: a long batch's close-out
steps are individually recoverable only because
every intermediate artifact (receipts, evidence
files, the ledger itself) was written to disk as
it was produced — the run's state never lived
only in the builder's context.

## 7. Verification (close-out)

All receipts live in `runtime/v211-batch13-work/`
unless a repo path is named.

### 7.1 Fixtures — RED, GREEN runs 1–3

- RED at pristine bc28145: 11 PASS / 45 FAIL
  (§6 receipts; the set discriminates).
- GREEN run 1: 61 PASS / 6 FAIL → PM-B13-1:
  six fixture-encode defects (colour options
  losing to raw-frame metadata; the muxer's
  own elst on the "conforming" master; a sine
  too compressible for the audio floor). The
  gate behaved correctly in all six.
- GREEN run 2 (PM-B13-1's fixes): **63 PASS /
  5 FAIL** → PM-B13-3: three more measured
  recipe constants (the +0.0667 s audio-track
  constant of the elst-suppressed recipe; a
  192k setting under-spending at ~189 kbps;
  pink-noise crest variance crossing the
  true-peak ceiling once in five encodes).
  Receipts: `fixtures-green-batch13-run1.txt`,
  `fixtures-green-batch13-run2.txt`.
- GREEN run 3 (PM-B13-3's fixes): **ALL PASS
  — 68 PASS / 0 FAIL, rc=0** (receipt
  `fixtures-green-batch13.txt`). The check
  count grew 67 → 68 across the runs:
  PM-B13-1's new B13-4 elst plant. One run-3
  attempt was killed mid-run by a service
  restart (SIGTERM at 142 s; the receipt was
  left empty) and re-run detached to
  completion — an environment interruption,
  not a verdict (PM-B12-2's precedent).

### 7.2 Post sweep — reconciliation against §2

Post sweep (`run_suites.sh post`, SWEEP post
DONE): 70 suite lines — the 69 of the baseline
file plus this batch's own new suite. ( §2's
prose says "61 suite lines total": the prose
undercounted; the summary FILES govern — 69
baseline lines + DONE marker — and §2's red
signature itself is exact.)

- The six baseline reds reproduce with
  identical signatures: batch6, asset_mix,
  fix3_face, preflight, v27, window_gates
  (py3.12). Preflight's FAIL lines are
  byte-identical to baseline; FAIL counts are
  identical for the other four; window_gates'
  py3.12 FAIL lines after the PM-B13-5 fix
  are identical to baseline's (its post-sweep
  run had died earlier, at the PM-B13-5
  KeyError, before reaching them).
- Seven mover lines, every one adjudicated
  to a pre-registered CE or a post-mortem,
  none silenced:
  - `test_v211_batch11`, `test_v211_batch12`,
    `render_pipeline_negative_tests` rc=0→1 —
    CE-B13-2 / PM-B13-3: the suites' chunk
    encodes carried the `-color_*` OPTIONS but
    not the trio TAGS (lavfi inputs); §6's
    claim that they "already tagged the trio"
    was wrong for these paths, and
    render_pipeline's in-file comment claimed
    a fix its code did not make. Remedy per
    CE-B13-2: setparams in the fixture
    encodes; the contract assertion stands.
  - `determinism_negative_tests` rc=0→1 —
    PM-B13-4: the one IMPLEMENTATION defect
    of the close-out (the spec migration was
    declared, not wired). Fixed minimally;
    sibling audit of all nine consumers
    recorded in the PM.
  - `fix2_pinning_negative_tests`,
    `py313-window_gates_negative_tests`
    rc=0→1 — PM-B13-5: suite harnesses
    reading migrated keys from their old
    home (limits / an unstaged sibling
    file); the harnesses now source the
    spec. Tree-wide sibling grep recorded
    in the PM.
  - `test_v211_batch13` rc=1 in the sweep —
    the sweep ran it between GREEN runs 2
    and 3 (the run-2 fixture state, 63/68);
    superseded by run 3.
- Standalone re-runs of every affected suite
  on the final tree (`rerun-*.log`):
  batch11 rc=0, batch12 rc=0, determinism
  rc=0, render_pipeline rc=0, fix2_pinning
  rc=0, window_gates py3.13 rc=0. The only
  implementation change after §6 is
  PM-B13-4's wiring completion; everything
  else is fixture/harness-side, per the CE
  list's own remedies.

### 7.3 End-to-end CLI runs (§5 exit checks)

One full run of each touched CLI on real
inputs (the lab-v29 packet; a fresh conforming
master; matched synthetic stems). Logs in
`e2e/`; verdicts recorded as they came out:

- **final_gates** — PASS (rc=0) on a fresh
  conforming master built by the fixture
  recipe, `--plan-frames 90`. (First attempt
  rc=2: the invocation omitted the required
  `--plan-frames` — the runner's error, not
  the tool's.)
- **check_render** — full CLI run on the lab
  packet: manifest checks ran (134 elements
  across 23 shots); the pixel sections were
  BLOCKED because the packet's segments.json
  carries CI-runner paths whose files do not
  exist in this environment — the tool
  refused cleanly for missing evidence, as
  designed. Its PASS-direction section runs
  are B13-3's fixtures (green, §7.1).
- **small_speaker_check** — PASS (rc=0) on
  matched synthetic stems (gapped pink-noise
  narration, continuous bed at −13.83 dB);
  the report binds the spec pair (approved
  −13.83 ± 1.0 dB, CE-B13-4). A first
  attempt with mismatched stem lengths
  (5 s vs 23 s) crashed inside the tool —
  see R-B13-2.
- **word_sync_audit** — rc=1 on the lab
  packet, with named violations (e.g. S2
  spoken forms not shown on screen): the
  packet's ASR/statement pairs predate the
  sealed-alignment discipline; the audit ran
  end-to-end on the spec pair.
- **validate_shotlist** — rc=1 + INCOMPLETE
  on the lab packet: the v2.9 packet violates
  v2.11 format rules (Class I deleted fields
  present; `band_none` undeclared), named
  per shot; narration fidelity did not run
  (no `--narration` supplied in that run).
- **window_gates** — PASS (rc=0) on the lab
  packet.
- **still_preflight** — rc=1, FAIL at the
  validator on the same Class I grounds,
  the full layer stack executed; a first
  pass without `--narration` returned
  INCOMPLETE (rc=3, no record written) —
  the M1 F-39 binding refusing exactly as
  designed.
- **determinism_check** — rc=1 on the lab
  packet: the tool ran end-to-end (spec
  loaded, records parsed) and reported
  per-shot frame-extraction failures,
  because the lab segments.json references
  CI-runner segment paths. Its GOOD-direction
  full runs are the determinism negative
  suite's cases (green, §7.2).
- **run_rollup** — §7.7. **render_chunks** —
  exercised end-to-end by the batch11/12
  suites' full runs (§7.2) and by the pin
  proof (§7.5).

### 7.4 The OQ-11 verification debts (item (c))

Evidence in `runtime/v211-batch13-work/`
(`debt-c1-av-parity.txt`, `debt-c2-*.txt/json`).

**(c)(1) A/V parity — DISCHARGED, with a
correction to the ruling's basis.** Measured
on the shipped pipeline's masters (audio vs
video stream durations, all start_times 0.0):
E8 `runtime/e8/frozen/audio-full/e8-full.mp4`
= **−6.667 ms** (−320 samples @48 kHz);
E9 `runtime/e9/full/e9-full-v2.mp4` =
−0.333 ms; E10's box master and the published
sample-spliced file both −0.333 ms
(−16 samples). **The 0.333 ms shortfall is
therefore NOT constant across masters**, as
the ruling's evidence had it — E8's is twenty
times larger, same sign and family. The ±50 ms
parity value nevertheless stands, and the
ruling item does NOT reopen: its acceptance
criterion was the bound, and the measured
worst case (6.667 ms) sits 7.5× inside it —
every shipped master is far inside the bound
the شورا ratified. `docs/DELIVERABLE-SPEC.md`'s
parity row already carries this corrected
basis.

**(c)(2) Caption acceptance on the E10 master
— DISCHARGED, on the three-part evidence.**
(1) The prescribed independent run — fresh
Groq whisper-large-v3 over the final master
MIX (narration + bed), aligned against the 87
SRT cue texts (`runtime/e10/scenes/
captions.srt`) with the library's
narration_alignment: **87/87 cues aligned;
78/87 within ±0.5 s on the raw stamps; mean
offset +0.106 s; no growth over time; max
|offset| 0.969 s (cue 67)**. (2) Instrument
calibration — focused-window ASR on the 9
outliers + 3 controls: the outliers re-measure
at −1.12..+0.54 s and the CONTROLS move up to
0.4 s between passes; Whisper word stamps over
the music bed carry ~±0.5 s per-word noise,
and two passes disagree up to ~1.1 s on one
word. **No cue shows a deviation beyond the
instrument's own noise envelope.** (3) The
ASR-free signal proof — FFT cross-correlation
of the joined narration stem against the
master mix, 11 windows: lag **0.0000..0.0003
s**, peak sharpness 151–181×; SRT starts equal
the build's span_starts to ≤0.3 ms, so the
assembly mapping is exact, and cue placement
inherits the sealed construction bound
(±100 ms). **All 87 cues PASS the ±0.5 s
acceptance bound on the master.** (What was
NOT measured: 87/87 within ±0.5 s on raw ASR
stamps — the raw-stamp figure is 78/87, and
the discharge rests on parts (2) and (3), as
recorded.) The first alignment run's large
offsets were the measurer's own word-count
walk bug ("U.S." yields two canonical tokens,
'u','s'), fixed to a token-space walk before
the figures above were taken.

**(c)(3) The corrected citation — VERIFIED
against the primary sources** (continuation
run, 2026-11-27). `docs/DELIVERABLE-SPEC.md`'s
caption-timing acceptance row now cites: the
DCMP Captioning Key (dcmp.org), whose
presentation-rate guidance gives the
"borrowing" allowance of **15 frames before or
after the audio** (15 frames at 30 fps =
500 ms) and states synchronisation only
qualitatively ("as closely synchronized to the
original audio as possible"); and the BBC
Subtitle Guidelines **v1.2.3 (June 2024)**,
which contain **no ±0.5 s figure** — §5.2
allows anticipation/hangover up to **1.5 s**,
and §5.4 says subtitles should **never appear
more than 2 s after** the words were spoken.
Both citations as printed in the spec match
the sources. The ±0.5 s acceptance bound
stands on the شورا ratification (OQ-11 item 4)
and is stricter than the BBC's outer limit.

**(c)(4) Flash check — DISCHARGED.**
Implemented as designed (`flash_check.py`:
one decoded-frame pass at 160×90, area-mean
semantics per the §3.3 amendment; luma leg +
saturated-red chroma leg, R/(R+G+B) ≥ 0.8;
violation = >3 flashes in any 1 s, ≥334 ms
separation exemption; every value read from
the spec). The B13-5 plants pass in the green
run: 6 Hz strobe FAILs (luma leg); saturated-
red strobe FAILs (chroma leg); two flashes in
1 s PASS; 400 ms-separated flashes PASS
(exemption); a 20%-area strobe PASSes (the
area leg).

### 7.5 Encode-pin real-render proof

`pin_proof.py` (real Remotion 4.0.534 from the
Studio install; minimal 1080p30 host project;
the library's own `render_command()` argv):
render rc=0; the chunk verifies under the
chunk-evidence contract (evidence record
written, self-hash present); an independent
ffprobe reads codec h264, profile **High**,
**level 40**, **yuv420p**, **1920×1080**, and
the full **bt709 trio**. PIN PROOF PASS
(`pin-proof.log`). One script-side correction
precedes the passing run: the proof's plan
item lacked the `frames` key the evidence
contract requires — the library refused
nothing; the script's shape was stale and was
fixed (the render before the fix already
carried the pinned argv and probed correctly).

### 7.6 Fresh-copy proof (PM-B9-3, item (a))

`fresh_copy_proof.sh`: the built tree copied
to a fresh sibling-less path
(`runtime/v211-batch13-work/fresh-tree`, no
`.git`, no neighbouring checkouts), the five
decoupled suites run there with
**TAL_CORPUS_ROOT UNSET** (the standing
corpus-root default must carry them), then
the same suites in the live tree. Paired
results, identical:

| suite | fresh | live |
|---|---|---|
| test_v211_batch1 | rc=0 | rc=0 |
| test_v211_batch5 | rc=0 | rc=0 |
| test_v211_batch7 | rc=0 | rc=0 |
| fix3_crossfade | rc=0 | rc=0 |
| test_v211_batch6 (py3.13) | rc=0 | rc=0 |
| test_v211_batch6 (py3.12) | rc=1 | — |

The py3.12 batch6 line is the standing
environment signature (its py3.13 line is the
operative one), observed in the fresh tree
exactly as in every other tree. **The
PM-B9-3 decoupling is proven**: no suite in
the five derives the corpus from the
checkout's sibling layout any more (B13-9's
fixtures, including the nonsense-root
fail-loud case, are green in §7.1). Logs:
`fresh-*.log` / `live-*.log`.

### 7.7 W4 round-end roll-up run (§3.4)

`rollup_run.py` drove `dispatch_runner.py` to
produce five REAL `tal-run-record` v1 files
under `records/` — the honest population of
§1.3: this batch's own acceptance runs only
(retro-fabricating Batches 1–12 records from
ledger prose would be attestation, not data).
Tasks, all under stage `dispatch`, episode
component `v211-batch13`:

- `v211-batch13/final_gates` attempt 1 — PASS
- `v211-batch13/check_render` attempt 1 — PASS
- `v211-batch13/spec_migration` attempt 1 —
  PASS; attempt 2 with `rerun_cause` "defect"
  — PASS (the deliberate escape pair)
- `v211-batch13/flash_check` attempt 1 — FAIL
  (a genuinely failing step)

`run_rollup.py` over the population: rc=0,
**5 records, 4 tasks — validation ok** (schema
and version pins, attempt>1 cause rule,
wall-clock consistency, record self-hashes,
no E-6 contradictions); **first-pass yield
0.750 (3/4 tasks)**; **escaped-defect rate
0.250 (1/4)** for episode `v211-batch13` —
the escape metric exercised on real records,
as §3.4 required. Report filed:
`rollup-report.json` (`tal-rollup/1`, naming
its population).

## 8. Residuals

- **R-B13-1 — the join does not yet emit the
  ruling's container** (named in PM-B13-1).
  E10's shipped master and the Batch 11 replay
  output (`replay/out/final.mp4`) are
  mdat-first (no faststart) with an `elst` in
  moov whose single entry is a real **125 ms
  audio head trim** (media_time 6000 @48 kHz,
  full-segment duration). Dropping the elst
  without re-timing the audio media would
  shift sync by 125 ms — outside the ±50 ms
  parity bound — so this is NOT a naive flag
  flip: the packaging/join path must re-time
  the audio (or trim the media) as it drops
  the edit list and moves moov forward.
  Shipped masters are grandfathered (OQ-11);
  the media check binds future builds. Forward
  work for the packaging/join path, to be
  scheduled with the E11 first-use adoptions.
  **Batch 14 addendum (2026-11-27):** the fix
  is not accepted without a post-join
  sync-OFFSET proof in the packaging gate set
  — see batch-14.md §7.
- **R-B13-2 — small_speaker_check has no
  stem-length guard.** The step-3 end-to-end
  run with mismatched synthetic stems
  (narration 23 s, bed 5 s) crashed with an
  IndexError inside the pooled-window
  computation instead of refusing the inputs
  by name. Production stems are same-length
  by construction (one mix, two exports), so
  no production run is exposed; the guard is
  a small robustness fix for the tool's next
  scheduled touch, recorded here so it is not
  rediscovered.
- No other residuals. The W4 roll-up's
  population limit (this batch's own records
  only) is a stated design rule (§1.3/§3.4),
  not a gap: the population grows as real
  episode runs produce records.

## 9. Coordinator two-stage review — ACCEPTED (2026-11-27)

Stage 1 — spec compliance. Everything the frozen
brief assigns to Batch 13 is present and proven:
W4 (run_rollup.py: Batch 0 §6.1 validation, E-6
contradiction detection, E-6 metric definitions;
the round-end run over this batch's own real
records, yield 0.750 / escape rate 0.250, §7.7);
W5 (the one deliverable spec in its two bindings —
docs/DELIVERABLE-SPEC.md + src/deliverable-
spec.json; 27 keys out of limits.json; shadow
defaults deleted; fail-closed loading); W6
(docs/CONTROL-PLAN.md, 43 rows as-built + the
gate→row mapping, B13-10-verified); the encode
pin in the render argv with the chunk contract
extended to the bt709 trio (CE-B13-2) and the
real-render pin proof PASS (§7.5); the PM-B9-3
decoupling of the five suites with the fresh
sibling-less copy proof PASS, paired identical
(§7.6); and the four OQ-11 debts discharged
(§7.4). RED was recorded unconditionally
(11 PASS / 45 FAIL at pristine bc28145, the set
discriminating); every retry is preceded by its
post-mortem (PM-B13-1, -3, -4, -5) and the first
builder's silent stop is recorded as PM-B13-2
with the state recovered from disk. The
continuation's final report corrected its own
mid-run "ALL PASS" claim before the coordinator
relied on it — the recorded sequence (run 2 =
63/68, run 3 = 68/68) is the true one.

Stage 2 — quality. The one implementation defect
of the batch, PM-B13-4 (determinism_check's spec
migration declared but not wired — the tool
crashed on every invocation), was caught by the
batch's own nets (the post sweep + the standing
end-to-end CLI rule), fixed minimally in the
house pattern, and closed with a sibling audit
of all nine migrated consumers; no verdict was
ever wrong (the unwired values coincided with
the spec's). Every other mover is fixture- or
harness-side under a pre-registered CE remedy
(PM-B13-3's setparams family, PM-B13-5's
old-home readers) — the gates refused
non-conforming inputs in each case, which is
the must-refuse direction exercising itself.
Amendment 2 (safe margins reclassified as shared
construction geometry) is accepted: the consumer
map proves layout computes from them, and the
no-second-copy rule still binds — the stale
shadow defaults were deleted and the reads are
hard. §2's "61 suite lines" prose undercount is
corrected in §7.2 (the files hold 69; the red
signature was exact). The (c)(2) discharge is
accepted exactly as stated — 78/87 within
±0.5 s on raw stamps, the pass resting on the
instrument calibration and the ASR-free
cross-correlation, never on a claim that was
not measured. Residuals R-B13-1 (join container
conformance — forward work, correctly analysed
as not-a-flag-flip) and R-B13-2 (stem-length
guard) are named and correctly homed with the
E11 first-use adoptions.

Coordinator verification (own runs on 8628e9b):
batch13 suite BATCH13 FIXTURES PASS (rc=0);
test_episode_state OK; batch11 suite ALL PASS;
batch12 suite ALL PASS. The machine spec was
read directly: loudness −15.5..−14.5 LUFS with
true peak −1.0 dBTP, A/V parity 0.050 s, music
−13.83 ± 1.0 dB, the media contract (h264 /
High / level 40 / yuv420p / 1080p30 / bt709
trio / 8,000 kbps floor / AAC-LC 48 kHz mono
≥192 / faststart / no edit list), the flash
group and the two-layer caption bounds are
exactly the ratified OQ-9/OQ-10/OQ-11 values.
lessons-pending-batch13.json carries 5 entries
under the standing deferral (append after
branch convergence).

Batch 13 is ACCEPTED. The v2.11 build is
complete — Batches 0–13 all accepted. Remaining
before the merge: the pre-merge replay of the
E1–E10 corpus from a fresh sibling-less
checkout (this batch's decoupling is what
makes the full sweep runnable there), the
bounded red-team pass (one full + one targeted
re-check), and the lessons append via the
rebind path after convergence.
