# v2.11 Batch 12 — W2 (dependency-aware invalidation)
+ W3-lite (the synchronous dispatch runner)

Status: IN PROGRESS — inventory, design, CE list and
fixture plan recorded BEFORE any code change (§§1–5);
implementation follows.
Branch `task/v211-build`, batch-start HEAD **f047c57**
(Batches 0–11 accepted and pushed).
Spec: BUILD-BRIEF-v3 §1 row 20 (W2), §1 row 21
(W3-lite), §2 Batch 12 section (W2 first — its
hash-carried per-chunk evidence format is the
prerequisite for the runner's hash-bound jobs — then
W3-lite, which consumes both W2's format and
Singleton 42's reservation store); ERRATA-1 item E-5
(W2 transitive mutation) is this batch's erratum.
The brief supersedes this ledger where they differ.

## 1. Inventory survey (recorded BEFORE any code change)

### 1.1 W2's surface: the full-render path today (HEAD f047c57)

- ONE driver: `TOOLCHAIN/FROZEN_FORMAT_V1/tools/
  render_chunks.py` (1,623 lines after Batch 11).
  Modes: full, `--plan`, `--chunk SEG:A-B`,
  `--join-only`, and (Batch 11) `--audio-master`
  assembly at the join.
- **There is no invalidation at all.** Full mode
  bundles once, then renders EVERY planned chunk:
  `render_one` unlinks any pre-existing chunk file
  (`clear_stale`, the audit-round-2 freshness rule)
  and re-renders unconditionally. A second full run
  over an unchanged project re-renders every chunk
  from scratch. The only reuse in the path is the
  Actions `--join-only` mode consuming chunk files
  produced by separate `--chunk` jobs — transport,
  not caching: nothing anywhere compares a chunk's
  inputs against a previous run.
- Batch 11's chunk evidence (`chunk-evidence/1`,
  written by `write_chunk_evidence`, verified by
  `load_chunk_evidence`) is the format W2 extends:
  it binds the chunk file's SHA-256, the plan
  item (segment/range/frames), the media-contract
  probe and the packet-hash list — but carries NO
  input hash. The module's own comment at the
  evidence section already names this batch:
  "Batch 12's W2 consumes this format for its
  hash-bound jobs."
- The workflow (`.github/workflows/render.yml` +
  its byte-identical FROZEN twin — the pair Batch
  2's A-6 gate pins equal, PM-B11-5): plan job runs
  `--plan` and builds the matrix from `.chunks[]`;
  each render job runs ONE `--chunk` into a FRESH
  out dir on a fresh runner and uploads chunk +
  evidence + pkthashes (Batch 11); the join job
  copies them into `out/chunks/` and runs
  `--join-only`. There is no cross-run artifact
  download: on the Actions route no persistent
  cache exists to carry forward FROM. The
  carry-forward therefore lives where a persistent
  out dir exists — the driver's full mode (the
  boxes/local route, singleton 42's default) and
  repeated `--chunk` jobs into the same out dir.
  The workflow's W2 leg is the plan: `--plan`
  output gains each chunk's input hash, so the
  hash is computed and visible at dispatch time
  (the matrix extraction reads `.chunks[] |
  {segment, start, end}` and is unaffected by the
  added field). Recorded as the honest scope of
  "render_chunks.py + render workflow" (brief
  row 20's file line): the mechanism is the
  driver's; the workflow carries the hash.

### 1.2 The build graph of one chunk (enumerated from the project)

A host project at render time (per `sync_library.py`
and the prep path), and what a chunk render actually
consumes:

- `src/data.json` — the episode data. Per chunk,
  the consumed slice is its SEGMENT's record
  (shots, dims, frames) plus the global `fps`.
- `src/**` minus data.json — the host entry
  (`src/index.ts(x)`) and the vendored library
  tree `src/frozen/**` (`templates.tsx`,
  `layout.mjs`, `chart.mjs`, `camera.mjs`,
  `format.mjs`, `theme.ts`, `contracts.*`,
  `font-metrics.*`, `limits.*`, `fonts.json`).
  `sync_library.py` copies the library there and
  records every file's SHA-256 in SYNC.json.
  The bundle (`remotion bundle`) is a pure
  function of this tree + the dependency set, so
  the tree — not the bundle output — is the input
  of record. `chart.mjs` sits TWO hops from the
  chunk (chunk render → bundle → `templates.tsx`
  → its import of `chart.mjs`): E-5's transitive
  case (§5, B12-5).
- Fonts — the render loads the @fontsource woff2
  files from the project's `node_modules/
  @fontsource/**`; `src/frozen/fonts.json` is the
  pin manifest (package versions + the sha256 of
  every production font file, verified by
  `measure_fonts.py` against the library's
  vendored bank). Brief row 20 names "a font
  file" as a planted change, so the enumeration
  hashes the actual font FILES (under
  `node_modules/@fontsource/**` and any font
  files under `public/`), plus the manifest.
- `public/**` — the render's static asset tree
  (episode images land in `public/img/`; the
  quote-backdrop bank is copied there by
  sync_library). A shot's asset is two hops from
  the chunk (chunk → shot data → asset file);
  the tree is hashed wholesale (per-shot asset
  attribution would need the data schema's asset
  fields — see §8's named residual).
- `package.json` + `package-lock.json` — the
  dependency set: the Remotion version (the chunk
  encoder IS Remotion's renderer, versioned by
  the lockfile) and the @fontsource versions.
  The system ffmpeg only copies/probes chunks
  (Batch 11's proofs verify the copy), so its
  version cannot change chunk pixels and is NOT
  an input — recorded as a design decision (§3.1),
  not an oversight.

### 1.3 W3-lite's surface: what exists to consume

- **No runner exists** (Batch 0 inventory §5.2,
  still true): `TOOLCHAIN/run.py` is the
  front-toolchain CLI and `front_test_runner.py`
  is a front-pipeline test runner — neither runs
  this pipeline's review/audit/fix steps. W3-lite
  is a NEW module beside its two dependencies.
- **Singleton 42's store EXISTS** (Batch 1):
  `TOOLCHAIN/FROZEN_FORMAT_V1/tools/quota_guard.py`
  — `QuotaStore` with `decide_route(estimate,
  allow_actions=False)` (boxes default, Actions
  only as the named exception, None when no
  allowed pool fits), atomic `reserve()` under
  flock, `release()`, `commit(pool, reserved,
  actual)`. Built and race-tested standalone in
  Batch 1 exactly so this batch consumes it
  (adjudication-2 item F); no second store, no
  throwaway dispatch path.
- **The status vocabulary EXISTS** (Batch 1):
  `check_runner.py` — PASS / FAIL / INCOMPLETE /
  NOT_APPLICABLE + exit codes 0/1/3. The runner
  imports it (import identity, adjudication-2
  item E); it does not copy the constants.
- **The run-record schema EXISTS** (Batch 0 §6,
  W4): `tal-run-record` — `artifact_sha256` ("W3's
  pre-commit hash check and W2's hash-carried
  evidence read this"), `inputs_sha256` (named
  input hashes), `attempt` / `rerun_cause`
  (`superseded` = "input hash changed mid-run";
  `timeout`), timestamps, `outcome`, self-hash
  via the codebase `_seal` pattern
  (`record_self_hash` in render_chunks.py). The
  runner's records are written in this shape so
  Batch 13's W4 roll-up can consume them; W2's
  chunk evidence gains the schema's
  `inputs_sha256` object by name.

### 1.4 Reuse (ladder)

- `load_chunk_evidence` — the join's verifier is
  the carry-forward verifier: it already binds
  record self-hash, plan item, chunk-file SHA-256
  and the packet list. Carry-forward adds ONE
  comparison (input hash) on top of it; no second
  evidence reader is built.
- `record_self_hash` — chunk evidence self-hash
  (unchanged) and the runner record's self-hash.
- `sha256_file` — artifact and input hashing.
- `QuotaStore` — consumed as-is (§1.3).
- `check_runner` — status constants + exit codes,
  imported.
- The Batch 11 fake-remotion harness (fake CLI +
  real libx264 encodes, chunks produced by the
  driver's own `--chunk` mode) — the W2 fixture
  vehicle, extended (§5).
- K2a canonical byte writes for every new file
  (evidence records, runner records, compare
  state).

## 2. Baseline (recorded BEFORE any code change)

Full sweep via `runtime/v211-batch12-work/
run_suites.sh baseline` (Batch 11's harness,
output dir re-pointed): every `scripts/test_*.py`
+ every FROZEN `*_negative_tests.py`/
`negative_tests.py` under py3.12, plus the
interpreter-sensitive set under
py3.13+kitdeps313.

**PM-B12-1 — the baseline sweep raced the build;
the baseline below is a documented composite.**
The sweep was launched on the live worktree at
batch start and was still running (this VM: 1.5
shared CPUs; the full sweep takes the better part
of an hour) when the fixture suite and then the
implementation were written against the same tree.
Any suite the sweep reached AFTER the first code
edit would no longer be a baseline run. The sweep
was stopped with 20 lines completed; every one of
the 20 pre-dates the first code edit (the edits
began after the RED run; the sweep's last line had
completed before it). Root cause: sweep and build
shared one tree and one CPU pool — Batches 10/11
ran the sweep to completion BEFORE editing,
serially; this batch tried to overlap them and
the overlap is what failed. The composite:
(i) The 20 measured lines, pristine f047c57, this
environment, ALL rc=0: test_agent_transcript_route,
test_append_lesson_rebind, test_chart_sweep,
test_classify_suite_inventory,
test_classify_test_inventory, test_cli_friction,
test_episode_state, test_fix3_packet_csv,
test_gemini_qc, test_project_authority,
test_publication_step, test_stage_preflight,
test_thumbnail_contract, test_trust_model,
test_v211_batch1, test_v211_batch10,
test_v211_batch11, test_v211_batch2,
test_v211_batch3, test_v211_batch4.
(ii) For every suite the sweep did not reach,
Batch 11's post-change sweep signature (runtime/
v211-batch11-work/post + post-tail) stands as the
baseline: it is code-identical to f047c57 —
verified, `git diff e6b71d2..f047c57` touches ONLY
this file's sibling docs/ledger/task/v211/
batch-11.md (+53 lines, the coordinator's §9
review); no code differs.
(iii) ONE superseded line in leg (ii): Batch 11's
post sweep recorded test_v211_batch2 rc=1 — its
A-6 case ("the two render.yml copies must stay
byte-identical"). That failure was an
environment-state artefact, not tree state: A-6
also compares the STUDIO checkout's render.yml,
which at that moment still carried the pre-W1
copy (the sync is an operational step, run at
Batch 11's acceptance). Leg (i) measures batch2
directly at pristine f047c57: rc=0, 35 tests OK.
The baseline value for batch2 is rc=0.
Composite signature at f047c57: rc=1 ONLY in the
py3.12 environment-red family (batch6, asset_mix,
fix3_face, preflight, text_scan, v27,
window_gates); the py3.13 set all rc=0.
Reconciliation against the post sweep is §7.2.

## 3. Design

Order inside the batch (brief §2 Batch 12): W2
first (its evidence format is the runner's
prerequisite), then W3-lite consuming W2's format
+ 42's store.

### 3.1 W2 — chunk input enumeration (the build graph, recorded)

`chunk_inputs(project, data, segment)` computes
the chunk's input set ONCE per invocation for the
global categories and per segment for the data
slice. Categories (the enumeration — every file
in every category is listed, with its SHA-256,
in the run record's `build_graph` block, so the
enumeration itself is auditable data, not code
comment):

- `data` — SHA-256 of the canonical encoding of
  `{segment: <the segment's data.json record>,
  fps: <fps>}`. Per segment: a change to SegB's
  data invalidates SegB's chunks only.
- `templates` — every file under
  `<project>/src/` except `data.json`,
  `frozen/limits.json`, `frozen/limits.mjs` and
  `frozen/fonts.json` (carved out below so a
  change attributes to its own category). Covers
  the host entry, `templates.tsx`, `layout.mjs`,
  `chart.mjs` (E-5's two-hop file), `camera.mjs`,
  contracts and font-metrics.
- `fonts` — `src/frozen/fonts.json` (the pin
  manifest) + every font file (`.woff2`, `.woff`,
  `.ttf`, `.otf`) under
  `<project>/node_modules/@fontsource/` and
  `<project>/public/`.
- `limits` — `src/frozen/limits.json` +
  `src/frozen/limits.mjs` (the JSON and its
  generated twin; sync_library verifies them
  byte-consistent at sync time, and hashing both
  makes a post-sync hand-edit of either fire).
- `assets` — every file under `<project>/public/`
  except the font files counted in `fonts`.
- `encoder` — `<project>/package.json` +
  `<project>/package-lock.json` (when present):
  the dependency set that versions the encoder
  (Remotion) and the font packages. The system
  ffmpeg is excluded by the §1.2 reasoning.

Each category hash is the SHA-256 of the
canonical encoding of its sorted
`{relative_path: file_sha256}` map (an empty
category hashes the empty map — recorded, never
absent). A chunk's `inputs_sha256` is the
six-category dict (the W4 schema's shape); its
`input_hash` is the SHA-256 of the dict's
canonical encoding. Enumeration failures (an
unreadable input file) fail the invocation
closed: an input that cannot be hashed cannot
be invalidated against, so it cannot be
rendered under a hash either.

The DRIVER's own code is deliberately NOT an
input: the render argv is fixed (segment,
frame range, concurrency — scheduling only),
the encode parameters come from Remotion +
the data, and the bundle is a pure function of
the enumerated tree. A change to the W2 cache
code itself is policed by the §3.3 comparison's
re-arm rule instead (its cache-code hash IS
this file's SHA-256).

### 3.2 W2 — evidence extension + carry-forward

- `write_chunk_evidence` gains the chunk's
  `inputs_sha256` + `input_hash`. The format
  string stays `chunk-evidence/1`: the join's
  verification (self-hash, plan item, file hash,
  packet list) is unchanged, and a pre-W2 record
  (no input fields) remains join-valid — it is
  simply never cache-valid. The self-hash covers
  the new fields, so a hand-edited input hash
  fails the record's own seal.
- Carry-forward lives in `render_one` (shared by
  full mode and `--chunk` mode), BEFORE the
  freshness unlink: when the destination chunk
  file exists, `load_chunk_evidence` verifies it
  (any refusal → fall through to a fresh render)
  AND the record's `input_hash` equals the
  chunk's CURRENT input hash → the render is
  SKIPPED: the chunk is carried, its evidence
  accepted by hash, and its phase records
  `carried: true` with ~0 s. Any mismatch —
  missing evidence, stale evidence (inputs
  changed, hash not updated: the brief's planted
  case, caught by construction because the
  current hash is recomputed from the files,
  never read from the record), altered chunk
  bytes (the loader's file-hash binding) — falls
  through to today's path: unlink, render,
  verify, fresh evidence. The freshness rule's
  property is preserved: a file is certified
  only by its bound evidence + the current
  input hash, never by presence or mtime.
- The bundle becomes lazy: input hashes are
  computed from source files, not bundle output,
  so carry status is decidable before bundling;
  `bundle()` runs only when at least one chunk
  in the invocation actually renders (in
  `--chunk` mode, only when that chunk renders).
- `--plan` output gains `input_hash` per chunk
  (and the plan job's matrix extraction is
  unaffected). The run record gains the
  `build_graph` enumeration block (§3.1).

### 3.3 W2 — the clean-vs-incremental comparison (trimmed schedule)

New driver mode `--clean-compare` (with
`--project`, `--out`, `--record`, optional
`--compare-state PATH`, `--force`):

- **Schedule.** State file (default
  `<out>/clean-compare-state.json`; the caller
  passes a persistent path across publishes):
  `{cache_code_sha256, comparisons_since_change,
  history: [...]}`. The cache code is
  `render_chunks.py` itself, hashed. The
  comparison is DUE when the cache code changed
  since the last recorded comparison, or
  `comparisons_since_change < 3` (the first 3
  publishes after the round / after a cache-code
  change — brief row 20's trimmed schedule), or
  `--force` is given (operator override, recorded
  as such). Not due → the mode records a
  `clean_compare:schedule` NOT_APPLICABLE outcome
  in the run record and exits 0 without building.
  The cost is stated plainly, per the brief: a
  due comparison costs ONE extra clean full
  build. A MISMATCH does not advance the schedule
  (the count and the cache-code hash update only
  on a matching comparison): a cache bug stays
  due — and keeps blocking — until a clean
  comparison passes under the current code; it
  cannot age out by being re-run three times.
- **Clean build.** A subprocess invocation of
  the same driver (full mode, same
  `--chunk-frames`/`--segments`) into a scratch
  out dir under `<out>/.clean-build/` — empty at
  start, so no chunk can carry: the build is
  clean by construction.
- **Comparison.** Per segment, the DECODED frame
  hash lists (framemd5 over decode — frame
  identity, not packet identity: a re-rendered
  chunk may legitimately differ in packet bytes
  under the muxer's re-homing while its frames
  are bit-exact) of the incremental segment and
  the clean segment must be EQUAL, frame for
  frame. First differing frame index is
  recorded. Outcomes ride the run record as
  gate outcomes (gate `clean_compare`, check ids
  `schedule` / `frames:<seg>`), the Batch 11
  pattern.
- **Verdict.** Any mismatch BLOCKS: exit 1, the
  comparison recorded as a CACHE BUG (the
  history entry says so), and the scratch build
  is KEPT for triage with its path recorded. A
  match updates the state (count +1, cache-code
  hash, history entry with both builds' frame-
  list digests) and the scratch build is removed
  (the record is the evidence; the media is
  re-derivable). Wiring this mode into the
  publication step is a packaging follow-up
  (§8), exactly as Batch 11's `--audio-master`
  adoption was: this batch builds the mechanism
  and the schedule; no seal changes.

### 3.4 W3-lite — the synchronous dispatch runner

New module `TOOLCHAIN/FROZEN_FORMAT_V1/tools/
dispatch_runner.py`. NO event listener, NO
automatic firing: it runs when invoked, executes
its steps sequentially in registered order, and
exits.

CLI: `dispatch_runner.py --artifact FILE
--steps STEPS.json --record RECORD.json
[--quota-store PATH] [--allow-actions]`.
The steps file is a JSON list of step objects:
`{name, command: [argv...], timeout_s,
estimate_minutes (optional)}`.

- **Hash binding.** At start the runner hashes
  the artifact (`sha256_file`) — the job's bound
  hash, recorded as the record's
  `artifact_sha256`. After EVERY step, and again
  at the end, the artifact is re-hashed
  (the pre-commit hash check): if the hash no
  longer equals the bound hash, the step's
  result is DISCARDED (recorded `discarded:
  true`, never committed), the job records
  outcome BLOCKED with the supersede named, no
  further steps run, and the runner exits 2.
  A successor attempt's record carries
  `rerun_cause: "superseded"` (the W4 schema's
  vocabulary for exactly this event).
- **Timeouts.** Every step REQUIRES a
  `timeout_s` (a step without one is a
  registration error — refused before anything
  runs: "every check carries a timeout" is a
  registration invariant, not a default). Steps
  run via `subprocess` in their own process
  group (`start_new_session`); on timeout the
  WHOLE group is killed (SIGKILL after a brief
  SIGTERM grace), so no child the step spawned
  leaks. A timed-out step records outcome
  INCOMPLETE (check_runner's vocabulary) and
  the runner exits 3 (check_runner's
  EXIT_INCOMPLETE); later steps do not run.
- **Step outcomes.** Exit 0 → PASS; any other
  exit → FAIL (code recorded); the runner exits
  1 when a committed step FAILs. A step's result
  is committed only when the post-step hash
  check passes (§ above) — commit = the step's
  entry in the record without `discarded`.
- **Quota consumption (42).** A step carrying
  `estimate_minutes` is a dispatch: with
  `--quota-store`, the runner calls
  `decide_route(estimate, allow_actions)` —
  boxes by default, Actions only when
  `--allow-actions` asks by name. No pool fits
  → the step does NOT run; outcome BLOCKED,
  exit 2. A fitting route is RESERVED before
  the step runs; on completion `commit(pool,
  estimate, actual_minutes)` settles it (actual
  = measured wall, rounded up); on timeout /
  failure / discard the reservation is RELEASED
  (the minutes were not spent on a committed
  result). A step with an estimate but NO
  `--quota-store` is refused at registration:
  dispatch without the guard re-opens 42
  (addendum-sol #7), so the runner never
  dispatches unguarded.
- **Record.** One `tal-run-record` per run
  (Batch 0 §6 shape): schema + version, run_id,
  task_id (the steps file's stem + artifact
  name), kind `dispatch`, `artifact_sha256`,
  `inputs_sha256` (the steps file's hash + each
  step's command hash), attempt (1; `--attempt`
  / `--rerun-cause` let a successor record its
  lineage), ready/started/finished stamps,
  wall_s, outcome, one phase per step (name,
  stamps, wall, outcome, discarded flag, pool),
  host route (the pool actually used, or
  `local`), and `record_sha256` (the `_seal`
  self-hash). Written with K2a canonical bytes.
  Validation failures of the registration (bad
  steps file, missing timeout, unguarded
  dispatch) refuse BEFORE the artifact is
  touched and write no record — a malformed
  registration is a caller error, not a run.

## 4. Pre-registered changed expectations (CE list)

Recorded BEFORE implementation. Any expectation
change beyond this list is a regression unless
added here with evidence before the batch closes.

- **CE-B12-1 (chunk evidence shape)**:
  `chunk-evidence/1` records gain `inputs_sha256`
  + `input_hash` (self-hash covers them). The
  format string does NOT change; the join's
  verification and refusal behaviour are
  unchanged; pre-W2 records stay join-valid.
  Batch 11's suite asserts evidence existence +
  the probe block, not an exact key set — it
  stays green unmodified.
- **CE-B12-2 (render_one freshness)**:
  `render_one` no longer unlinks unconditionally:
  a chunk whose bound evidence verifies AND
  whose recorded input hash equals the current
  input hash is carried, not re-rendered (the
  freshness rule's property — never certify a
  stale file — is preserved by the evidence +
  hash binding, §3.2). A chunk failing either
  check follows today's path exactly.
  `render_pipeline_negative_tests` and Batch
  11's suite drive fresh out dirs (no prior
  evidence), so their behaviour is unchanged.
- **CE-B12-3 (bundle timing)**: the bundle phase
  runs only when at least one chunk renders;
  a fully-carried invocation records NO bundle
  phase. Timing consumers read name+seconds —
  an absent phase is not a shape change.
- **CE-B12-4 (--plan output)**: each chunk entry
  gains `input_hash`. The workflow's matrix
  extraction (`{segment, start, end}`) is
  unaffected. Both render.yml copies change
  identically ONLY if the plan step itself must
  change — it does not (the field rides the
  existing plan JSON); the workflow files are
  therefore NOT touched by this batch.
- **CE-B12-5 (check_render / final_gates /
  episode_state)**: NOT changed. The comparison
  is a driver mode; no seal or gate consumes it
  in this batch (§3.3's named follow-up).

## 5. Fixture plan (`scripts/test_v211_batch12.py`)

Every fixture runs RED against pristine f047c57
first (receipt: `fixtures-red-batch12.txt`; the
RED vehicle is the pristine checkout under
`runtime/v211-batch12-work/red-tree` with only
the batch's test file copied in), then GREEN
after the build (`fixtures-green-batch12.txt`).
Fixtures drive the real CLIs end-to-end (the
Batch 8 acceptance rule). The W2 vehicle extends
Batch 11's fake-remotion harness: the fake
project gains `src/frozen/` (templates.tsx
importing chart.mjs, layout.mjs, limits.json,
limits.mjs, fonts.json), `package.json` +
`package-lock.json`, `public/` assets and
`node_modules/@fontsource/` font files; the fake
remotion APPENDS every invocation to a log file
(the fixture counts bundle/render calls — the
checker does not grade itself: carry-forward is
proven by the renderer's own invocation log and
by independently decoded frame counts).

W2:
- **B12-1 (carry-forward must-build)**: full run
  renders every chunk (invocation log: N
  renders); evidence records carry
  `input_hash`. A second identical full run:
  ZERO new render invocations, exit 0, join
  proofs PASS, joined segments decode to the
  planned frames (verified independently). Pair
  (must-refuse side): none — carry is not a
  refusal branch; the refusal side is B12-6.
- **B12-2 (template change fires)**: edit
  `src/frozen/templates.tsx` → re-run: chunks
  render again (invocations > 0) and the new
  evidence's `input_hash` differs from the old.
- **B12-3 (font change fires)**: edit one
  @fontsource woff2 file's bytes → re-run:
  invalidation fires (renders > 0).
- **B12-4 (limits change fires)**: edit
  `src/frozen/limits.json` → re-run:
  invalidation fires.
- **B12-5 (E-5 transitive change fires)**: edit
  `src/frozen/chart.mjs` — two hops from the
  chunk (bundle → templates.tsx → chart.mjs),
  named in the recorded `build_graph`
  enumeration under `templates` → re-run:
  invalidation fires.
- **B12-6 (stale evidence caught — must-refuse
  pair)**: after a green run, change SegB's
  segment data in data.json WITHOUT touching
  its evidence → re-run: SegB's chunks are NOT
  carried (they re-render; their evidence is
  re-issued against the new data) while SegA's
  chunks ARE carried (zero renders for SegA).
  Second plant: delete one chunk's evidence
  file, chunk file intact → that chunk
  re-renders (no evidence = no carry). Third
  plant: alter a chunk file's bytes under
  intact evidence → the loader's file-hash
  binding refuses the carry; the chunk
  re-renders.
- **B12-7 (clean-vs-incremental comparison)**:
  (a) due + honest: an incremental out (built
  by two runs, the second fully carried) and a
  fresh compare state → `--clean-compare`
  runs the clean build, frame comparison
  PASSes per segment, exit 0, state records
  the comparison (count 1, cache-code hash =
  the driver's). (b) 1-frame plant: one frame
  of the incremental SegA is replaced (the
  segment re-encoded with a different frame at
  a known index, evidence untouched — the
  comparison reads media, not evidence) → the
  comparison FAILs naming that frame index,
  exit non-zero, state records a CACHE BUG,
  scratch build kept. (c) not due: a state
  with 3 comparisons under the current cache
  code → the mode records NOT_APPLICABLE,
  exits 0, and performs NO build (the clean
  scratch dir is not created; the remotion
  invocation log does not grow).

W3-lite (the runner's CLI, small shell/python
step commands against a temp artifact):
- **B12-8 (sequential order + committed
  results)**: three steps append their names to
  a log → the log's order equals the registered
  order; all steps PASS and committed; the
  record is a valid `tal-run-record`
  (self-hash verifies; `artifact_sha256` equals
  the artifact's SHA-256); exit 0.
- **B12-9 (superseded hash discards)**: step 1's
  command REWRITES the artifact mid-run → its
  result is discarded (recorded discarded, not
  committed), the job outcome is BLOCKED with
  the supersede named, step 2 never runs, exit
  2. Control: the same steps over an artifact
  no step touches commit normally (B12-8).
- **B12-10 (timeout plant)**: a step sleeping
  30 s with `timeout_s: 1`, which first spawns
  a detached child writing a heartbeat file →
  the runner kills it at ~1 s (wall < 10 s),
  records the step INCOMPLETE, exits 3, and
  the heartbeat stops advancing (no leaked
  child: after a grace wait the heartbeat
  file's mtime no longer changes).
- **B12-11 (quota guard consumption)**: a
  store with small pools; a step whose
  `estimate_minutes` exceeds every pool →
  BLOCKED, the step's side-effect file absent,
  exit 2. A fitting step → runs, route =
  boxes (the default, named in the record),
  and the store shows the reservation settled
  into `used`. A step with an estimate but no
  `--quota-store` → registration refused
  before anything runs.

**Exit checks:** the full regression sweep (§7)
against the §2 baseline, plus the Batch 11 suite
and `render_pipeline_negative_tests` re-run on
the new driver (CE-B12-2's blast radius).

## 6. Implementation (as built)

All in `TOOLCHAIN/FROZEN_FORMAT_V1/tools/` unless
noted. No workflow file was touched (CE-B12-4);
`sync_library.py` needed no change — the render
workflow's W2 leg is the driver's `--plan` output,
whose per-chunk entries now carry `input_hash`
(the workflow's matrix extraction reads segment/
start/end only and is unaffected).

**W2 — `render_chunks.py`:**
- `enumerate_inputs(project)` (§3.1): the five
  global categories — templates (all of `src/**`
  except `data.json` and the carved-out frozen
  files), fonts (the `fonts.json` pin manifest +
  font-extension files under
  `node_modules/@fontsource/**` and `public/**`),
  limits (`limits.json` + `limits.mjs`), assets
  (`public/**` minus font files), encoder
  (`package.json` + `package-lock.json` when
  present). Each category records its full
  {relative path: SHA-256} map and the canonical
  hash of that map; a missing tree hashes as the
  EMPTY map (recorded, never absent); an existing
  but unreadable input file fails the invocation
  (SystemExit) — an input that cannot be hashed
  cannot be invalidated against.
- `chunk_inputs(categories, data, segment_id)`:
  adds the per-segment `data` category (canonical
  hash of {segment record, fps}) and returns
  (`inputs_sha256` — the six named category
  hashes, the W4 input-hash object — and
  `input_hash`, the canonical hash of that
  object). `main()` enumerates ONCE per
  invocation and binds every plan item before any
  mode runs (skipped for `--join-only`, which
  derives nothing from inputs, and for
  `--clean-compare`, whose clean build enumerates
  in its own subprocess). `--plan` prints each
  chunk WITH `input_hash` (the bulky per-category
  object stays out of the print).
- `record_build_graph(record_path, categories)`
  merges the enumeration into the run record's
  top-level `build_graph` block (full and
  `--chunk` modes, before rendering).
- Evidence: `write_chunk_evidence` gained
  optional `inputs_sha256`/`input_hash`
  parameters, included in the record (under its
  self-hash) only when supplied. The format
  string stays `chunk-evidence/1` (CE-B12-1):
  pre-W2 records remain join-valid, never
  cache-valid. The signature stays
  backward-compatible for Batch 11's positional
  callers.
- Carry-forward: `carry_ok(item, dest)` returns
  the verified record only when the chunk file
  exists, `load_chunk_evidence` verifies it (the
  join's own loader — self-hash, plan item,
  chunk-file SHA-256, packet list) AND the
  record's `input_hash` equals the item's CURRENT
  input hash, recomputed from the files at
  invocation time, never read from the record.
  `render_one` checks carry BEFORE `clear_stale`:
  a carried chunk returns phase seconds 0.0 with
  `"carried": true` and is not unlinked, not
  re-rendered, not re-probed; the fresh path is
  byte-for-byte the pre-W2 path plus
  `"carried": false` and the inputs passed to
  the evidence writer.
- Lazy bundle: full mode bundles only when at
  least one chunk needs rendering; `--chunk`
  mode likewise. A fully carried invocation runs
  no bundle and no renders.
- `--clean-compare` (§3.3 as amended): new mode
  (`--clean-compare`, `--compare-state`,
  `--force`; refuses combination with `--chunk`,
  `--plan`, `--join-only`; handled before the
  remotion existence check; no enumeration in
  the comparing process). State (default
  `<out>/clean-compare-state.json`):
  {cache_code_sha256 = SHA-256 of
  render_chunks.py itself, comparisons_since_
  change, history}. DUE = `--force` OR the cache
  code changed OR count <
  CLEAN_COMPARE_PUBLISHES (3). Not due → gate
  outcome `clean_compare:schedule`
  NOT_APPLICABLE via `record_gate_outcomes`,
  exit 0, no build. Due → a subprocess full-mode
  run of the same driver into
  `<out>/.clean-build/` (always emptied first,
  so no chunk inside it can carry); a clean-build
  failure records `clean-build` FAIL, exit 1,
  state untouched, scratch kept. Comparison is
  per segment over DECODED framemd5 lists
  (`_framemd5_decoded` — frame identity, not
  packet identity). Equal → `frames:<seg>` PASS.
  A mismatch records FAIL with `first_diff_
  frame`, exit 1, a history entry "MISMATCH —
  CACHE BUG", the scratch build KEPT — and the
  schedule does NOT advance: the state file is
  written with the history entry only; the count
  and the cache-code hash update only on a
  match. A match advances the schedule (count+1,
  code hash, history with both builds'
  frame-list digests) and removes the scratch.

**W3-lite — `dispatch_runner.py` (NEW):** the
synchronous runner of §3.4, built entirely on
the reuse ladder: outcomes + exit codes from
`check_runner` (PASS/FAIL/INCOMPLETE; BLOCKED
from the run-record vocabulary), the quota
guard consumed as-is from `quota_guard`
(`decide_route` boxes-default / Actions only
via `--allow-actions`; `reserve` before the
run; `commit` on a committed PASS with actual
= measured wall rounded up to whole minutes;
`release` on fail/timeout/discard), and
`record_self_hash` + `sha256_file` imported
from `render_chunks` (the _seal pattern, not a
third copy). Registration is validated totally
before the artifact is touched (steps file
shape, per-step name/argv, the timeout
invariant — `timeout_s` REQUIRED positive,
estimate shape, `--attempt > 1` requires a
W4-vocabulary `--rerun-cause`, an estimate
without `--quota-store` refused): a refusal
prints to stderr, exits 2 and writes NO record.
The job binds the artifact's SHA-256 before
the first step and re-hashes after EVERY step:
a moved hash discards the step's result
(recorded, `discarded: true`, never committed),
records the job BLOCKED, exits 2, and later
steps never run. A step runs in its own
process group (`start_new_session`); on
timeout the group gets SIGTERM, a 2 s grace,
then SIGKILL — the step records INCOMPLETE,
exit 3. The record is a W4 `tal-run-record`
v1 (kind `dispatch`), canonical bytes,
self-hashed, `inputs_sha256` = {steps_file},
`host.route` = the pool used or "local" —
Batch 13's W4 roll-up can consume it
unchanged.

**E-5 disposition:** CLOSED by construction +
B12-5. The mutation case (a file two hops from
the chunk, named in the build-graph
enumeration, changes) is `src/frozen/chart.mjs`
— imported by `templates.tsx`, reached by no
direct reference from the chunk. Because the
enumeration hashes the whole template tree by
content, the transitive change fires
invalidation exactly like a direct one; the
fixture proves the category isolation (only
`templates` moves) and the run record's
`build_graph` names the file.

## 7. Results

### 7.1 Fixtures (`scripts/test_v211_batch12.py`)

RED at pristine f047c57 (pristine checkout
`runtime/v211-batch12-work/red-tree`, the final
suite copied in; receipt `runtime/
v211-batch12-work/fixtures-red-batch12.txt`):
rc=1 — the B12-1 control PASSES (the pre-W2
driver builds and joins), the other 18
expectations FAIL, each for its registered
reason: evidence carries no `inputs_sha256`/
`input_hash`; the second run re-renders all 4
chunks and re-bundles; no `build_graph` in the
run record; `--clean-compare` unrecognized
(argparse rc=2); `dispatch_runner.py` does not
exist. (The RED re-run was executed with the
final suite — including its two harness
robustness fixes found during the first RED
pass, `state.unlink(missing_ok=True)` and the
`side.exists()` guard — after an earlier saved
receipt had carried a traceback from the
suite's own unguarded read; the receipt on
disk is the clean full run.)

GREEN on the built tree (receipt `runtime/
v211-batch12-work/fixtures-green-batch12.txt`):
**ALL PASS — 19/19 expectations, rc=0**, on
the first implementation run. Named proofs:
the planted 1-frame defect is caught at
exactly `first_diff_frame == 10`; the timeout
plant's heartbeat grandchild is dead after
the kill (mtime frozen across a 1.6 s wait,
runner wall < 10 s against a 30 s sleep); the
superseded-artifact plant discards step 1's
PASS and step 2's side-effect never happens;
the quota plants settle exactly (boxes used
== 1 minute for a sub-minute step, reserved
back to 0).

Directly-affected suites re-run on the built
tree (CE-B12-2's blast radius), all rc=0:
test_v211_batch11, test_v211_batch1,
test_v211_batch2, test_episode_state,
render_pipeline_negative_tests.

### 7.2 Post sweep reconciliation

**PM-B12-2 — the post sweep was killed by a
service restart and resumed.** The sweep
(process and all children) died with a runtime
service restart at 21 completed lines (through
test_v211_batch4; every one of the 21 ran
against the finished built tree — no code
changed after the build, only this ledger and
the pending-lessons file). It was resumed with
`runtime/v211-batch12-work/resume_post.sh`, a
mirror of the harness (same per-suite logs,
same summary, same DONE marker) covering only
the remaining 48 runs. The combined post
summary is one coherent post-change sweep:
69 rc= lines + "SWEEP post DONE".

Line-by-line against the §2 composite baseline
(Batch 11's post-change signature, 69 lines,
code-identical to f047c57 per §2 leg (ii)):

- **+ test_v211_batch12 rc=0** — the one
  expected new line (the batch's own suite,
  also green standalone, §7.1).
- **test_v211_batch2: rc=1 → rc=0** — the
  §2 leg (iii) artefact, adjudicated BEFORE
  the post sweep ran: A-6 compares the STUDIO
  checkout's render.yml, unsynced at Batch
  11's sweep time and synced at acceptance;
  the direct measurement at pristine f047c57
  is rc=0 (35 tests OK). Not a mover.
- **text_scan_negative_tests: rc=1 → rc=0** —
  an environment mover in the improving
  direction, adjudicated from the logs: Batch
  11's run failed with "SCAN INCOMPLETE: OCR
  could not run for 1 shot(s)" (the suite's
  own report that its OCR dependency could
  not execute); this run's OCR executed and
  every case passes (tesseract 5.3.4 present).
  The suite imports only stdlib + PIL and has
  no code path in common with this batch
  (verified by grep: no render_chunks /
  dispatch_runner dependency). Not a code
  mover.
- **Every other line identical (66/66)**,
  including the rest of the py3.12
  environment-red family still red (batch6,
  asset_mix, fix3_face, preflight, v27,
  window_gates) and the full py3.13 set rc=0.

**Verdict: zero code movers.** The batch
changes no existing suite's outcome; the two
rc flips are environment-state artefacts,
each adjudicated from primary evidence
above.

## 8. Named residuals

1. **Actions-route chunk jobs are cache-less
   by construction.** A GitHub Actions runner
   starts empty: no chunk files, no evidence —
   every chunk renders. W2's win lands where
   the out dir persists (boxes, this VM, any
   re-invocation after a partial failure). No
   cache-action wiring was built; the brief
   asks for invalidation correctness, and a
   cache restore that resurrected chunks
   WITHOUT their evidence would be refused by
   the carry check anyway (evidence is bound
   to the chunk file's SHA-256 and travels
   beside it).
2. **Per-shot asset attribution is not
   built.** `public/**` is hashed wholesale:
   an asset change re-renders every chunk of
   the episode even if only one shot uses it.
   Correct (never stale), coarser than the
   theoretical optimum; attributing assets to
   shots needs a data.json contract change,
   which is a brief-level decision, not a
   batch-local one.
3. **`--clean-compare` is not wired into the
   publication step.** Like Batch 11's
   `--audio-master` adoption, the mode ships
   driver-complete and fixture-proven; calling
   it at Gate 5 with a persistent
   `--compare-state` across publishes is a
   packaging follow-up for the first v2.11
   episode (E11).
4. **The dispatch registry is data, and no
   production steps are registered yet.**
   W3-lite ships the runner + its contract;
   which review/audit/fix steps E11 registers
   (and their timeouts/estimates) is an
   operational decision for first use, not
   part of this batch's scope.
5. **The driver's own code is deliberately
   not a chunk input** (§3.1): render argv is
   fixed and the bundle is a pure function of
   the enumerated tree, so a driver change
   that altered output would have to act
   through an enumerated file — with one
   exception class, a change to the driver's
   own measurement/verification code. That
   class is policed by the §3.3 re-arm: any
   change to render_chunks.py's bytes resets
   the clean-compare schedule.

## 9. Coordinator two-stage review — ACCEPTED (2026-11-27)

Stage 1 — spec compliance (brief rows 20/21, §2 Batch 12,
ERRATA E-5). W2 is built as specified: the build graph is
enumerated into six categories with the full {path: sha256}
maps recorded in the run record's `build_graph` block (the
enumeration is auditable data, not commentary); chunk evidence
gains `inputs_sha256` + `input_hash` under its self-hash with
the format string unchanged (CE-B12-1), so pre-W2 records stay
join-valid and never cache-valid; the carry check recomputes
the current input hash from the files, so stale evidence is
caught by construction (B12-6, all three plants); the bundle
is lazy; `--plan` carries the hash; no workflow file was
touched, with the reason recorded (CE-B12-4). The
clean-vs-incremental comparison runs the brief's trimmed
schedule with one amendment recorded in §3.3 before the batch
closed — a mismatch does not advance the schedule, so a cache
bug cannot age out — and compares DECODED frames (the Batch
11 re-homing lesson applied); the planted 1-frame defect is
caught at exactly `first_diff_frame == 10`. W3-lite is the
synchronous runner on the reuse ladder (check_runner
vocabulary imported, quota_guard consumed as-is, the _seal
pattern imported not copied): the artifact hash is re-checked
after every step and a moved hash discards the step's result
with the job BLOCKED; timeouts are a registration invariant
and kill the whole process group (the heartbeat grandchild is
proven dead); quota settles reserve→commit on committed PASS
with measured actuals and releases otherwise; an unguarded
estimate is refused at registration with no record written.
Records are W4 `tal-run-record` v1 — Batch 13's roll-up input,
as designed. ERRATA E-5 is CLOSED: `chart.mjs`, two hops from
the chunk, fires invalidation with category isolation proven
and the file named in the enumeration. Discipline: RED
recorded first (18 failures, right reasons, control PASS),
CEs pre-registered, fixtures end-to-end through the real
CLIs, lessons pending and not appended.

Stage 2 — quality. PM-B12-1 is the batch's blemish, handled
the right way: the baseline sweep raced the build on one
tree, and the composite baseline's validity rests on a claim
the coordinator verified directly — `git diff e6b71d2..
f047c57` touches only batch-11.md — plus 20 directly measured
pristine lines; the lesson (sweep to completion before the
first edit, or sweep a pristine checkout) is recorded in the
pending lessons. PM-B12-2 (a service restart killed the post
sweep; resumed by a harness mirror over the remaining runs)
is documented the same way. The two rc flips are adjudicated
from primary evidence and both confirmed independently by the
coordinator: batch2 was green in the coordinator's own Batch
11 acceptance run (its Batch 11 sweep red was the unsynced
Studio checkout's render.yml, an environment artefact), and
text_scan passes on the coordinator's own run now (its OCR
dependency executes; tesseract is present). Judgment calls
accepted: the driver's own code is deliberately not a chunk
input, policed instead by the clean-compare re-arm on any
byte change to render_chunks.py (§3.1, residual 5); the
system ffmpeg is excluded from the encoder category (it only
copies/probes, and Batch 11's proofs verify the copy);
per-shot asset attribution is deferred as a brief-level call
(residual 2). Residuals are named and correctly homed
(Actions-route cache-less by construction; `--clean-compare`
Gate-5 adoption and the production dispatch registry are E11
first-use follow-ups).

Coordinator verification (own runs on 7a2d3d4): batch12 suite
ALL PASS (19/19); batch11 suite ALL PASS; test_episode_state
OK; render_pipeline_negative_tests PASS;
text_scan_negative_tests PASS.

The scratch RED/build worktrees under
runtime/v211-batch12-work/ are removed at this acceptance
(receipts and harness files stay on disk). Batch 12 is
ACCEPTED.
