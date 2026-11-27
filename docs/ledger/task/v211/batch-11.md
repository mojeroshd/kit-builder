# v2.11 Batch 11 — W1 (join decomposition)

Status: BUILT — implementation complete, fixtures
green, regression sweep reconciled against the §2
baseline, E10 replay attribution at §7. Pending
coordinator review (not pushed by the builder).
Branch `task/v211-build`, batch-start HEAD **0bf5dbc**
(Batches 0–10 accepted and pushed).
Spec: BUILD-BRIEF-v3 §1 row 19 (W1) and §2 Batch 11
section; the media contract is OQ11-RULING item 1
(ratified 2026-11-27). The brief supersedes this
ledger where they differ.

## 1. Inventory survey (recorded BEFORE any code change)

### 1.1 The measured baseline (E10, box run 2026-11-26)

Source: `runtime/e10/full-render/box-run-timings.md`,
`join.log`, `logs/driver2.log`, `run-record.json`.
Join invocation = `render_chunks.py --join-only`,
wall **8,260 s** (driver-measured, rc=0). Recorded
phases inside it: join:SegA 0.653 + join:SegB 0.610 +
join:SegC 0.526 (stream-copy concats) and
gates:check_render 4,431.486. Remainder ≈ **3,827 s**
outside every recorded phase.

### 1.2 What the join path actually is (HEAD 0bf5dbc)

- ONE driver: `TOOLCHAIN/FROZEN_FORMAT_V1/tools/
  render_chunks.py` (886 lines). Modes: full,
  `--plan`, `--chunk SEG:A-B` (the per-job mode the
  Actions matrix and the box drivers use), `--join-only`.
- The join ALREADY concatenates by ffmpeg stream copy
  (`-f concat -c copy`); W1's stream-copy question is
  therefore not "adopt copy vs re-encode" but "PROVE
  the copy, per segment, against the media contract,
  and stop re-deriving trust by whole-film decode".
- The workflow (`.github/workflows/render.yml`): chunk
  jobs run `--chunk` and upload `<chunk>.mp4` +
  `timing.json`; the join job copies chunk mp4s into
  `out/chunks/` and runs `--join-only` with the gate
  args. There is NO final mux in the workflow: the
  join produces per-segment files + segments.json,
  and final_gates runs (single-segment packets only)
  via `--plan-frames`. E10's final film was assembled
  and AAC-muxed by a local driver step outside the
  library ("Local mux + verification ~5 min" in the
  timings doc) — a second, unrecorded copy of the
  assembly contract, the same defect shape Batch 10
  retired for uploads.
- `final_gates.py` (the final-file gate) is fully
  phase-timed already (probe / silence / black /
  loudnorm) and stays untouched: it is the global
  audio + exact-frame-count gate on the FINAL file,
  and its values (loudness band, −0.9 dBTP) are
  Batch 13/W5 territory, not W1's.

### 1.3 Where the recorded join phases stop short

Reading the join loop at HEAD (identical in the
version the E10 box ran — diffed against
kit-wt-e10topic: the join/probe path is byte-identical;
differences are K2a byte-writes, M1 outcome handling
and the A1 samples derivation, none in this path):

1. `join:SegX` times ONLY the concat. The two calls
   after it — `probe_frames(dest)` (ffprobe
   `-count_frames`: a FULL DECODE of the joined
   segment) and `probe_dims(dest)` — run OUTSIDE the
   timer, and their results are folded into the same
   phase record. The one verification the join does
   per segment is the one thing its record does not
   time.
2. `render_one` (chunk jobs) verifies each chunk
   inline (freshness, decoded frame count, dims) —
   but emits NO evidence artifact. The verification
   dies with the process; the join cannot consume it
   and re-derives segment trust by decoding the
   joined file (item 1). The chunk job's only outputs
   are the mp4 and a timing record.
3. No step anywhere proves the concat was a copy:
   nothing compares the joined stream against the
   chunk streams. A silent re-encode (or a dropped /
   duplicated packet) inside the join would pass
   every current check that a correct copy passes,
   as long as frame count and dims survive.
4. No seam check exists: nothing examines the chunk
   boundaries inside a joined segment (PTS continuity
   across a seam is assumed, never measured).
5. `main()` has no wall clock and the record has no
   completeness check: phases can silently not cover
   the invocation (the E10 shape: 54% covered), and
   nothing fails.

### 1.4 What the ≈3,827 s is — and is not (measured)

- The ONLY untimed work of substance in the
  `--join-only` path is the three `probe_frames`
  full-decode counts (+ three header-only
  `probe_dims`). Everything else in the invocation
  is either timed (concat, check_render) or trivial
  (startup, segments.json, the NOT_APPLICABLE
  determinism branch — the box had no stills).
- Local rate measurement on the real E10 encode
  (this VM, 1.5 shared CPU): the exact probe command
  counts 5,629 frames in 54.1 s ≈ 104 fps → ≈162 s
  for all 16,873 frames. The box (4 vCPU) cannot be
  re-measured (asleep; its files are gone), so the
  split of the 3,827 s between "the untimed probes,
  at box decode speed" and "box CPU contention
  inside those same untimed calls" is NOT
  recoverable from the surviving records — and that
  unrecoverability is itself the finding: the
  remainder lived entirely inside calls the record
  did not time, so no finer attribution of the E10
  run exists. The replay (§7) attributes a join of
  the same shape with every call timed; the batch's
  acceptance rests on the instrumented structure
  (no untimed call remains), not on recovering
  E10's exact split. NO wall-clock speedup target
  is set (brief row 19; adjudication-2 item G).

### 1.5 Primitives verified before designing (probe dir)

Experiments in `runtime/v211-batch11-work/probe/`
(ffmpeg 8.1.2, synthetic 320×240 encodes):

- Stream-copy concat of independently encoded chunks
  (the render shape): decoded frame count exact
  (300/300); packet PTS in presentation order
  perfectly gapless across the seam (step = one
  frame duration throughout).
- Packet-hash (framemd5, `-c copy`) sequences:
  chunk1+chunk2 == joined EXCEPT exactly the first
  packet of each chunk after the first — the mp4
  muxer re-homes the parameter sets at a seam (the
  standalone chunk's first packet carries them
  in-band; the joined file splits them out). Every
  other packet hash is identical, in order. The one
  exempted packet per seam is the chunk's first
  frame's packet — coverable by a decoded-frame
  check at the seam (§3.3).
- A chunk cut from a longer file with `-ss` + copy
  (NOT the render shape) produces duration-1 packet
  garbage at the seam — recorded so the fixture
  corpus uses only independently encoded chunks,
  like the fake-remotion harness already does.
- The real E10 film's video packets: 16,873 packets,
  presentation-order PTS step CONSTANT (3,000 in a
  90 kHz timebase = 1/30 s) across all 16,872 steps,
  seams included — the gapless-seam property holds
  on the shipped corpus, not only on synthetics.
- Audio identity: an AAC encode of a WAV master,
  stream-copied through an mp4 mux, has the SAME
  streamhash as the direct encode — packet identity
  is a sound master-identity proof for audio.

### 1.6 Reuse (ladder)

- `now_phase` / run-record phases (the driver's own
  timing record, shared with bake_grade.py) — the
  instrumentation extends this format, no new one.
- `record_self_hash` (the codebase _seal pattern,
  already in this module) — the chunk evidence
  record's self-hash.
- `probe_frames` / `probe_dims` — reused; the chunk
  evidence carries their results instead of the join
  re-running them on the joined file.
- The fake-remotion harness of
  `render_pipeline_negative_tests.py` (fake CLI +
  real ffmpeg mp4s) — the fixture vehicle pattern.
- Batch 1's `check_runner.py` status vocabulary —
  the join's new verification outcomes are recorded
  as gate_outcomes entries in the existing six-state
  vocabulary via `record_gate_outcomes`.
- K2a canonical byte writes for every new file the
  driver writes (evidence records, hashes file).

## 2. Baseline (recorded BEFORE any code change)

Full sweep via `runtime/v211-batch11-work/
run_suites.sh baseline` (Batch 10's harness, output
dir re-pointed): every `scripts/test_*.py` + every
FROZEN `*_negative_tests.py`/`negative_tests.py`
under py3.12, plus the interpreter-sensitive set
under py3.13+kitdeps313. 67 runs at 0bf5dbc.
rc=1 lines, all pre-existing: under py3.12 —
`test_v211_batch6`, `asset_mix_negative_tests`,
`fix3_face_negative_tests`,
`preflight_negative_tests`,
`text_scan_negative_tests`,
`v27_negative_tests`,
`window_gates_negative_tests` (the known py3.12
environment-red family — the face/preflight suites
need py3.13+kitdeps313 — plus `text_scan` failing
on "OCR could not run", an environment red of the
same family). The py3.13 set (batch6, asset_mix,
fix3_face, preflight, window_gates) is ALL rc=0.
`render_pipeline_negative_tests` rc=0,
`negative_tests` rc=0, everything else rc=0.
Reconciliation against the post sweep is §7.2.

## 3. Design

The decomposition has three moving parts: chunk
evidence (produced where the verification already
happens), join proofs (global only), and total
instrumentation (no untimed call survives).

### 3.1 Per-chunk evidence (the chunk job verifies itself)

`render_one` already performs the chunk's
verification (freshness, decoded frame count, dims).
It now also measures the chunk's media contract and
packet identity, and the driver writes a bound
evidence record per chunk:

- Beside the chunk file in EVERY mode:
  `<chunk file>.evidence.json` + `<chunk file>.
  pkthashes` (in `--chunk` mode beside
  `--chunk-out`; in full and `--join-only` modes
  inside `out/chunks/`). The workflow uploads and
  copies them with the chunk (§3.5).

Record shape (`chunk-evidence/1`):

```
{kind: "chunk_evidence", format: "chunk-evidence/1",
 segment, start, end, frames (planned),
 file: {name, sha256, bytes},
 probe: {decoded_frames, width, height,
         codec_name, profile, pix_fmt,
         color_primaries, color_transfer, color_space,
         avg_frame_rate},
 packet_hashes_sha256: <sha256 of the chunk's
   framemd5 packet-hash list, one hash per line>,
 packet_count,
 record_sha256: <_seal self-hash over the above>}
```

The packet-hash list itself is written beside the
record (`<chunk>.pkthashes`, one MD5 per line, in
file order) and bound by `packet_hashes_sha256`;
a bare count or a whole-stream hash cannot support
the seam exemption in §3.3, so the list is carried.

Media contract asserted at the chunk (OQ11-RULING
item 1): codec h264, profile High, pix_fmt yuv420p,
frame rate == the segment fps. Colour tags are
RECORDED as measured, not asserted: the shipped
E10 film's stream carries primaries bt709 but
transfer iec61966-2-1 and matrix unknown, so
asserting the BT.709 trio here would fail every
real chunk the current render path produces; the
join instead proves the copy PRESERVED each
chunk's recorded values exactly (§3.3 item 4).
Pinning the encode itself is the render library's
change under the ruling (Batch 13/W5 territory);
the named residual is §8's. A chunk that fails its
own verification or the structural contract
produces NO evidence and the chunk job fails,
exactly as today. Evidence files live beside the
chunk file in every mode (`<chunk>.evidence.json`,
`<chunk>.pkthashes`) — one location, no second
directory for the workflow to mirror.

### 3.2 The join consumes evidence — and refuses without it

In the join loop, per segment, BEFORE any concat:

- For every planned chunk: the evidence record must
  exist, parse, carry a valid self-hash, name this
  segment/range, and its `file.sha256` must equal
  the chunk file's actual SHA-256; planned coverage
  must be exact (the plan's ranges, no gaps, no
  extras). ANY failure → the join REFUSES (controlled
  SystemExit, the driver's existing failure shape):
  a join on partial evidence is not a join.
- The per-segment decoded-frame probe of the joined
  file is DELETED. What replaces it is §3.3's proof
  set — all global, none a whole-film decode.

### 3.3 Post-join proof set (global only)

Per joined segment, all decode-free except the
seam-frame spot decode:

1. **Packet identity (stream-copy proof).** The
   joined file's packet-hash list must equal the
   concatenation of the chunks' lists, with ONE
   named exception per seam: the first packet of
   each chunk after the first may differ (muxer
   parameter-set handling, §1.5). Any other
   difference — a re-encoded stream changes
   essentially every packet — FAILS the join.
2. **Seam frames.** At each seam, the joined file's
   decoded frames at [seam−1, seam] (last frame of
   chunk k, first frame of chunk k+1) must hash
   equal (decoded framemd5) to the same frames
   decoded from the chunk files. This covers the
   §1 exception's bytes and catches a seam-local
   frame drop/swap the packet list alone would
   localise but not characterise.
3. **Seam / timeline continuity.** Packet PTS in
   presentation order must be gapless across the
   whole segment (each step == one frame duration,
   derived from the stream timebase and fps), with
   the seam indices named in the record. A planted
   PTS glitch at a boundary breaks the step at
   exactly that index.
4. **Container + counts.** The joined segment's
   packet count == the sum of the chunks' packet
   counts == the sum of planned frames (one packet
   per frame in this contract); stream probe matches
   the contract values the chunk evidence asserted;
   dims == the segment's declared dims (header
   probe, not a decode).
5. **Duration.** Segment duration == frames/fps
   (container timestamps), the exact-frame-count
   leg of the global checks; the final file's exact
   count remains final_gates' on the assembled film.

Verification outcomes are recorded per segment as
gate_outcomes entries (gate `join_proof`, check ids
`packet-identity` / `seams` / `container`) in the
existing vocabulary, and each proof is a timed
phase (`join-proof:<seg>`). A proof FAIL blocks
the join's exit like a blocking gate outcome; the
segments file is still written first (the standing
decoupling: gates report on segments, they do not
gate their existence) — except §3.2's refusal,
which happens before any segment exists.

### 3.4 The audio master: assembled once, by copy, in the open

New `--audio-master FILE` argument (join modes):
after the segments join, the driver assembles the
final film — segments concatenated in data.json
order, then the audio master muxed in — EVERYTHING
by stream copy (`-c copy`; the audio is encoded
ONCE, by whoever produced the master file, never
by the join). The proof: the final file's audio
packet streamhash must equal the master file's
audio packet streamhash (master identity, §1.5);
any re-encode breaks it and FAILS. The final
file's decoded frame count is NOT re-probed here:
it is the sum the segment proofs established, and
final_gates re-verifies it on the final file as
the independent backstop (its own phase record).
When `--audio-master` is absent the assembly step
does not run and the join's outputs are exactly
today's (segments + segments.json) — the E10-style
local mux remains possible during transition but
is no longer the only route, and the workflow can
adopt the flag without a second change.

### 3.5 Workflow (`.github/workflows/render.yml`)

- Chunk job: upload `out/<chunk>.mp4.evidence.json`
  and `out/<chunk>.mp4.pkthashes` beside the mp4 +
  timing (evidence lives beside the chunk file in
  every mode, §3.1).
- Join job: the existing chunk-copy loop also
  copies the evidence files into `out/chunks/`.
  No other workflow change; `--audio-master`
  adoption is a packaging decision left to the
  episode drivers (named follow-up, §8).

### 3.6 Instrumentation (the attribution bound)

- `main()` records a `join-wall` (invocation wall)
  phase and, at exit, an `attribution` summary in
  the record: every phase named, the sum, and the
  unattributed remainder = wall − sum of phases.
  The driver computes it; the fixture asserts it.
- Every previously untimed call in the join path is
  timed as its own phase: `probe:joined:<seg>` is
  deleted with the probe itself (§3.2); the segment
  probes that remain (container probe, packet-hash
  extraction, seam decode) are inside
  `join-proof:<seg>`; determinism / check_render /
  final_gates phases already exist and stay.
- Full mode: `render-wall` exists; bundle and chunk
  phases exist; the join phases above complete the
  coverage.
- Bound (brief row 19): after instrumentation any
  single unnamed bucket over 2% of wall fails the
  batch — enforced as a fixture over the replay's
  record (B11-5), with the record's own
  `attribution` block as the mechanism.

## 4. Pre-registered changed expectations (CE list)

Recorded BEFORE implementation. Any expectation
change beyond this list is a regression unless
added here with evidence before the batch closes.

- **CE-B11-1 (joined-segment frame probe)**: the
  join's per-segment decoded-frame probe
  (`probe_frames` on the joined file) is DELETED
  as a mechanism; the joined segment's frame count
  is proven by §3.3 (packet counts + identity +
  evidence). The property it protected (the joined
  file has exactly the planned frames) is preserved
  and re-pinned by B11-1/B11-2. `probe_frames`
  itself stays — chunk jobs use it, and it is the
  chunk evidence's decoded count.
- **CE-B11-2 (join phase record shape)**: the
  `join:<seg>` phase keeps its name and `frames`
  field; its `seconds` now covers concat + proofs
  (it previously covered concat only while the
  probes ran untimed under its name). Timing
  consumers (the workflow's timings table) read
  name+seconds only — no shape change for them.
- **CE-B11-3 (render_pipeline_negative_tests,
  "corrupt chunk at the join")**: a corrupt chunk
  file at the join previously failed at the joined
  probe; it now fails EARLIER, at evidence
  verification (no evidence exists for a planted
  corrupt chunk, or its sha256 mismatches). The
  asserted property (controlled exit 1, never a
  traceback, no certification) is preserved; the
  failure message changes to the evidence refusal.
  The suite's join fixtures that plant chunk files
  without evidence must plant evidence too (the
  harness gains an evidence-writing helper mirroring
  the driver's own writer — reuse, not a copy: the
  helper shells the driver's `--chunk` mode against
  the fake remotion, exactly as production chunk
  jobs produce evidence).
- **CE-B11-4 (check_render / final_gates)**: NOT
  changed. The gates stay invoked as today, with
  their own phases; W1 changes what the JOIN
  verifies, not what the gates check.

## 5. Fixture plan (`scripts/test_v211_batch11.py`)

Every fixture runs RED against pristine 0bf5dbc
first (receipt: `fixtures-red-batch11.txt`; the RED
vehicle is a pristine checkout of the batch-start
HEAD under `runtime/v211-batch11-work/red-tree`,
disk-backed per PM-B10-1, with only the batch's
test file copied in), then GREEN after the build
(`fixtures-green-batch11.txt`). Fixtures drive the
real CLI end-to-end (the Batch 8 acceptance rule)
against the fake-remotion harness pattern: a fake
project whose chunks are small REAL libx264 encodes
(320×240, contract-shaped), produced by the fake
remotion from pre-made files, so chunk evidence is
produced by the driver's own `--chunk` mode.

- **B11-1 (decomposed join must-build)**: two
  segments × two chunks each, produced via
  `--chunk` jobs; `--join-only` exits 0; segments
  carry `join_proof` PASS outcomes; the joined
  segments' decoded frame counts equal the plan
  (verified by the TEST, independently, with
  ffprobe -count_frames — the checker does not
  grade itself); the run record's attribution
  remainder ≤ 2% of wall.
- **B11-2 (seam/PTS glitch must-refuse)**: chunk 1
  is re-muxed by stream copy with its LAST packet's
  duration doubled (ffmpeg `-bsf:v setts=duration=
  'if(eq(N,last),2*D,DURATION)'` — probe-verified
  in §1.5's experiments: a uniform PTS offset on a
  chunk is erased by the concat demuxer's
  re-basing, while an in-file timeline defect
  propagates and lands as a wrong step at EXACTLY
  the seam index of the joined file), and its
  evidence is re-issued for the glitched file
  through the driver's own chunk-evidence writer
  (a module-level seam the test imports — the
  writer is a pure function of the file, so the
  evidence is honest for the glitched chunk) →
  evidence verification PASSES and the join's
  continuity proof FAILS at that seam; the join
  exits non-zero. (The plant is in the MEDIA, not
  in missing paperwork: the proof must catch the
  glitch itself.)
- **B11-3 (silent audio re-encode must-refuse)**:
  the brief's plant is a JOIN that re-encodes, so
  the sabotage belongs in the join's mux command,
  not in any input file. The fixture imports the
  driver module and monkeypatches the assembly's
  command builder so the mux re-encodes the audio
  (`-c:a aac` in place of `-c copy`) — the run
  otherwise proceeds identically, through the real
  assembly function and the real identity proof →
  the master-identity proof FAILS and the assembly
  reports refusal. The control (same harness, no
  patch) passes with the final file's audio
  streamhash identical to the master's, and the
  full-CLI assembly (B11-1's project +
  `--audio-master`) passes end-to-end. No
  production surface is added for the plant.
- **B11-4 (dropped chunk evidence must-refuse)**:
  B11-1's join with ONE chunk's evidence file
  deleted → the join REFUSES (controlled non-zero
  exit naming the missing evidence) and produces
  no joined segment for that segment. Pair:
  evidence present but chunk file's bytes altered
  after evidence was issued (sha256 mismatch) →
  same refusal.
- **B11-5 (attribution bound)**: B11-1's run record
  carries the `attribution` block; unattributed
  remainder ≤ 2% of the invocation wall; every
  phase in the record is named (no phase with an
  empty/absent name; the only aggregate entries
  are the named wall phases).
- **B11-6 (stream-copy contract)**: the joined
  segment's probe equals the values the chunk
  evidence recorded (codec / profile / pix_fmt /
  colour tags / fps — preservation, per §3.1's
  grounding), the structural contract values hold
  (h264 / High / yuv420p), and the packet-identity
  proof's record names the seam exception count
  (one per seam) — a join that quietly re-encoded
  fails here even before packet identity is
  consulted.

**Exit checks:** the full regression sweep (§7)
against the §2 baseline, plus one full-mode
end-to-end run of the driver (bundle + chunks +
join + stub gates) in the fixture (B11-1's harness
runs `--chunk` and `--join-only`; a full-mode run
is added as B11-1b reusing the same project).

## 6. Implementation (as built)

All in `TOOLCHAIN/FROZEN_FORMAT_V1/tools/
render_chunks.py` unless noted; `final_gates.py`
and `check_render.py` untouched (CE-B11-4).

- **Chunk evidence.** `render_one` (the chunk
  closure) calls `write_chunk_evidence(dest, item,
  got_dims, fps, got)` after every existing chunk
  check passes and before it returns, in EVERY
  mode (single `--chunk` job, full-mode pool,
  join-only's own renders if any). The writer
  refuses (SystemExit) when the chunk's packet
  list cannot be extracted, when the structural
  contract fails (h264 / High / yuv420p / declared
  dims / decoded count == packet count), or when
  the evidence cannot be written — a chunk without
  evidence is a failed chunk job. Record fields as
  §3.1 plus `probe.time_base`; the self-hash is
  the module's existing `record_self_hash` _seal.
  Helpers: `probe_stream` (one ffprobe call for
  the whole contract probe; `avg_frame_rate`
  reduced via `fractions.Fraction`), `packet_
  hashes` (framemd5 `-c copy`, packet order as
  stored), `sha256_file`.
- **Join.** Per segment, before any concat:
  `load_chunk_evidence(chunk_path, item)` returns
  (record, hashes) or a refusal string; ANY
  refusal → SystemExit before the segment exists
  (B11-4). `stream_copy_concat(files, dest,
  listfile)` is the extracted concat (same command
  as HEAD). The joined-segment decoded probe is
  DELETED (CE-B11-1); `verify_joined_segment(...)`
  runs the §3.3 proof set and returns
  `join_proof` outcome entries
  (`<seg>:packet-identity` — the entry carries
  `seam_exceptions` = seams and
  `keyframe_exceptions` = exempted keyframes;
  `<seg>:seams`; `<seg>:container`), recorded via
  `record_gate_outcomes` and timed as
  `join-proof:<seg>`; `join:<seg>` covers concat +
  proofs (CE-B11-2). A proof FAIL makes the join
  exit non-zero after the segments file is
  written (the standing decoupling); the §3.2
  refusal happens before any segment exists.
- **Assembly.** `--audio-master FILE` (refused
  with `--chunk`/`--plan`): after the join,
  `assemble_final(...)` concatenates the joined
  segments and muxes the master via
  `mux_command(video_in, audio_in, dest)` — one
  list, `-c copy` everywhere — into
  `out/final.mp4`, and proves: `assembly:mux`
  (the command IS a stream copy — asserted on the
  built command), `assembly:master-identity`
  (final audio streamhash == master audio
  streamhash, `audio_streamhash`), `assembly:
  container` (final video packet count == total
  planned frames). Timed as the `assembly` phase.
- **Instrumentation.** Every phase the join path
  runs is timed; phases that SPAN other phases are
  marked `"outer": True` (`join-span:<seg>` —
  measured once around evidence load + concat +
  proofs, ending before its own record write;
  `assembly`; `render-wall`; `bundle`;
  `gates:*`; `join-wall`), and the record's
  `attribution` block sums OUTER spans only:
  {wall_seconds, attributed_seconds,
  unattributed_seconds, unattributed_fraction}.
- **Workflow.** `.github/workflows/render.yml`:
  the chunk job also uploads
  `out/${PADDED}.mp4.evidence.json` and
  `out/${PADDED}.mp4.pkthashes`; the join job's
  copy loop also copies `*.mp4.evidence.json` /
  `*.mp4.pkthashes` into `out/chunks/`. The
  toolchain copy `TOOLCHAIN/FROZEN_FORMAT_V1/
  workflows/render.yml` is byte-identical (the
  A-6 gate in `test_v211_batch2.py` pins the two
  copies equal — see PM-B11-5).
- **CE-B11-3.** `render_pipeline_negative_tests.
  py`: the join fixtures (`join_run`, `det_join`)
  now produce their chunks by shelling the
  driver's own `--chunk` mode against the fake
  remotion (evidence produced exactly as in
  production); the corrupt-chunk case's expected
  failure is now the evidence refusal, as
  pre-registered. The suite is fully green on the
  new driver.

### Post-mortems (recorded before the retries they govern)

- **PM-B11-1 (packet-identity model).** §1.5's
  "first packet of each chunk" reading was WRONG:
  it compared framemd5 output in DECODE order on
  a B-frame pair, where the differing entries sit
  at decode positions that are not the stream's
  head packets. The measured model, verified on
  two independent production-shaped encode pairs
  and again on the E10 replay (§7.3): the muxer
  re-homes the parameter sets in EVERY keyframe
  packet — packet COUNT preserved exactly, every
  non-keyframe packet bit-identical, every
  keyframe packet differing by ONE uniform size
  delta (+41 B on the fixture encodes, +43 B on
  the replay encodes — a per-stream constant),
  and the keyframe FRAMES bit-exact when decoded.
  The proof therefore exempts keyframe packets
  from the hash comparison, requires their size
  deltas to be a single constant across the
  segment, requires keyframe flags to agree at
  every position, and covers the head and seam
  keyframes with decoded-frame checks (segment
  frame 0 + a 4-frame window [seam−2..seam+1] at
  every seam). The fixture corpus pins the model:
  one fixture chunk is encoded with `-g 15`
  (multiple keyframes) so the exemption path is
  exercised by the fixture, not only by the
  replay. The earlier seam-plant verification
  (§5 B11-2) used ffprobe presentation order and
  was not affected.
- **PM-B11-2 (ffmpeg option placement).** In this
  ffmpeg, `-frames:v` placed BEFORE `-i` is
  silently ignored (head-frame extraction returned
  the whole list). Seeks (`-ss`, `-sseof`) are
  input options; the frame limit is an OUTPUT
  option. `_framemd5_decoded(dest, input_args,
  output_args)` encodes the split; tail
  extraction (`-sseof -2`) and input-`-ss` window
  extraction were probe-verified frame-accurate
  before use.
- **PM-B11-3 (average frame rate is not a
  timeline proof).** The evidence writer's first
  version asserted `avg_frame_rate == segment
  fps` at the chunk. Removed: (a) ffprobe spells
  some honest CFR muxes unreduced (675/23 for
  exactly 30 fps) — fixed by Fraction
  normalisation in `probe_stream`; (b) the B11-2
  glitch plant (one packet's duration doubled)
  changes the chunk's average to 675/23 (45
  frames over 46 frame-times) — refusing
  evidence there would make the exact defect the
  join's timeline proof exists to catch
  unrepresentable. The rate is RECORDED
  (reduced-fraction normalised), never asserted
  at the producer; timeline conformance is
  proven once, at the join, by the gapless-step
  check (step derived from evidence `time_base`
  + segment fps).
- **PM-B11-4 (attribution must sum outer spans
  only).** The first attribution summed every
  phase's seconds; phases NEST (`join:X` contains
  `join-proof:X`; `render-wall` contains the
  `render:*` phases), so the sum double-counted
  and the E10 replay's first attribution read
  −71%. Fix: outer spans are marked and only
  they are summed; nested phases remain as
  detail. A second, subtler term: `now_phase()`
  re-reads and re-writes the whole run record
  per phase — on the replay's long record that
  bookkeeping cost ≈ the entire first
  "unattributed" remainder, which is why
  `join-span:<seg>` ends before its own write.
  Fixture B11-5 now runs on a join WITH assembly
  so every outer span of the join path is
  exercised. Final replay attribution: §7.3.
- **PM-B11-5 (the two render.yml copies).** The
  first post sweep showed `test_v211_batch2`
  rc=1: its A-6 fixture pins the repo-root
  workflow and `TOOLCHAIN/FROZEN_FORMAT_V1/
  workflows/render.yml` BYTE-IDENTICAL, and the
  batch had edited only the root copy. The
  toolchain copy now carries the same change;
  the suite is green again. (Found by the sweep,
  not by the batch's own fixtures — the batch's
  fixture plan did not cover the pinned-copy
  gate; recorded so the next workflow edit
  checks both copies first.)

## 7. Results

### 7.1 Fixtures (recorded RED first, then GREEN)

- RED (pristine 0bf5dbc + only the batch's test
  file, `runtime/v211-batch11-work/red-tree`):
  receipt `fixtures-red-batch11.txt` — 10
  failures, all for the right reasons (no
  evidence produced, no join_proof outcomes, no
  attribution, no assembly); one expected control
  PASS (the honest-join control inside B11-3's
  harness at baseline behaves as a plain join).
- GREEN (final tree): receipt
  `fixtures-green-batch11-v5.txt` — ALL PASS
  (11/11 expectations incl. B11-1b full-mode and
  the strengthened B11-5), rc=0. Earlier green
  receipts (v2–v4) record the PM-B11-4/B11-5
  iterations. `render_pipeline_negative_tests.
  py` also fully PASS on the new driver
  (CE-B11-3).

### 7.2 Regression sweep (post vs §2 baseline)

Same harness, post tree: 68 runs (the baseline's
67 + the new `test_v211_batch11 rc=0`). ZERO
movers: every rc=1 line is the baseline's
py3.12 environment-red family (batch6,
asset_mix, fix3_face, preflight, text_scan, v27,
window_gates — unchanged), the py3.13 set is all
rc=0, `render_pipeline_negative_tests` rc=0,
`negative_tests` rc=0. The one transient mover —
`test_v211_batch2` rc=1 on the first post pass —
is PM-B11-5, fixed and re-verified rc=0; the
final post summary is reconciled line-by-line
against the baseline in
`runtime/v211-batch11-work/post/` +
`post-tail/`.

### 7.3 The attribution table (REPLAYED join of the E10 film)

Vehicle: `runtime/v211-batch11-work/replay_e10.
py` — the shipped E10 master
(`runtime/e10/full-render/e10-full.mp4`, 16,873
frames, 1920×1080) cut into 3 segments (5,629 /
5,699 / 5,545 frames) × 7 chunks of 900 (tails
229/299/145) as INDEPENDENT libx264 encodes
(production shape; the film's own colour tags
carried, per §3.1's recorded-not-asserted
design), each chunk then produced by the
driver's real `--chunk` mode (evidence issued),
then ONE `--join-only --chunk-frames 900
--audio-master <the film's own audio track>`
invocation — the E10 join's shape, with the
assembly the E10 run did outside the library.
This is a REPLAYED join, not the E10 box run;
it ran on this VM concurrently with the post
sweep, so absolute seconds are load-inflated —
the FRACTIONS are the deliverable. The replay's
final.mp4 decodes to exactly 16,873 frames
(independent ffprobe count).

Join invocation: wall **145.222 s**, attribution
unattributed_fraction **0.0001** (0.01% — the
bound is 2%). All 11 join_proof/assembly
outcomes PASS (3 segments × packet-identity /
seams / container + assembly mux /
master-identity / container).

| phase (outer spans summed) | seconds |
|---|---|
| join-span:SegA (evidence + concat + proofs) | 49.614 |
| join-span:SegB | 31.964 |
| join-span:SegC | 26.665 |
| assembly (segment concat + master mux + proofs) | 36.971 |
| **attributed** | **145.201** |
| unattributed | 0.021 |
| **wall** | **145.222** |

Detail (nested, never summed): join:SegA 48.142
(concat+proofs) of which join-proof:SegA 45.902;
join:SegB 31.149 / 29.935; join:SegC 25.651 /
23.740 — i.e. on this machine the proofs, not
the concats, are the join's cost, and every
second of it is now inside a named phase. The
E10 run's ≈3,827 s remainder has no counterpart
here: the class of work it belonged to (the
untimed joined-segment decode probes) no longer
exists in the join path (§1.3 item 1, CE-B11-1);
per §1.4 its exact split inside the E10 run is
not recoverable, and none is claimed.

## 8. Named follow-ups (NOT done in this batch)

- **Encode pinning (OQ-11 item 1's other half).**
  The join proves the copy PRESERVED each chunk's
  recorded contract values; the render library
  does not yet PIN the encode to the ratified
  values (VBR target, BT.709 trio). E10's chunks
  are not uniformly BT.709-tagged (transfer
  iec61966-2-1, matrix unknown on the shipped
  master). Pinning belongs to Batch 13/W5 + the
  render-library change under the ruling.
- **`--audio-master` adoption.** The workflow
  change here only carries evidence; episode
  drivers/packaging adopting `--audio-master`
  (and retiring the E10-style local mux) is a
  follow-up decision for the packaging stage.
- **E10's exact 3,827 s split** is unrecoverable
  (§1.4) — recorded as a finding, not a task.
- **Scratch worktrees.** The RED/build vehicles
  under `runtime/v211-batch11-work/` (red-tree,
  build-tree) remain registered in the repo's
  worktree list; removing them is the
  coordinator's call at acceptance.
- **Lessons.** `lessons-pending-batch11.json`
  (3 entries: the packet-identity presentation-
  order rule, evidence-across-process-boundaries
  + timed-every-call, never assert a stream
  average as a timeline proxy) is written beside
  the other lessons-pending files and NOT
  appended — rebind after branch convergence,
  per the standing deferral.

## 9. Coordinator two-stage review — ACCEPTED (2026-11-27)

Stage 1 — spec compliance (brief row 19 + the dispatch brief).
Every deliverable is present and proven end-to-end through the real
CLI: (1) total instrumentation — the record's `attribution` block
sums outer spans only (PM-B11-4), and the E10-film replay attributes
145.201 of 145.222 s (unattributed 0.01% against the 2% bound);
E10's own ≈3,827 s split is recorded honestly as unrecoverable
(§1.4) — the remainder lived inside calls the old record did not
time, and acceptance rests on the instrumented structure, as the
brief allowed. (2) Per-chunk verification moved into the chunk jobs:
`chunk-evidence/1` records are written in every mode, and the join
consumes them and refuses without them (B11-4, both halves).
(3) Stream-copy concatenation is now PROVEN against the media
contract (packet identity under the corrected keyframe model,
PM-B11-1; contract preservation, B11-6) — the copy itself already
existed; the proof is the deliverable. Colour tags are recorded,
not asserted, grounded in the shipped master's measured tags
(§3.1); encode pinning is explicitly Batch 13/W5 scope (§8), which
matches the OQ-11 ruling's landing map. (4) Post-join checks are
global only; the whole-segment decode probe is deleted (CE-B11-1).
(5) The audio master is never re-encoded by the join:
`--audio-master` assembles by `-c copy` only and proves master
identity by streamhash; the monkeypatched re-encode plant fails
exactly there (B11-3). All three brief plants behave as specified.
No wall-clock speedup was targeted or claimed. Discipline: red run
recorded first (10 failures, right reasons, one control PASS), CEs
pre-registered, post-mortems written before the retries they
governed, lessons pending and not appended.

Stage 2 — quality. The batch's real substance is PM-B11-1: the
packet-identity model survived three measured corrections and the
final exemption is narrow — keyframe packets only, one uniform
per-stream size delta, keyframe-flag agreement at every position,
decoded-frame cover at the head and at every seam — so a silent
re-encode has no path through it. PM-B11-3 is the right judgment
call: a stream average is never asserted at the producer, so the
glitch class stays representable and the timeline is proven once,
at the join. PM-B11-5 (the two byte-identical render.yml copies)
was caught by the sweep, not by the batch's own fixtures, and is
recorded so the next workflow edit checks both copies first.
Residuals are named and correctly homed (§8).

Coordinator verification (own runs on e6b71d2): batch11 suite ALL
PASS (11/11); batch2 suite OK (the A-6 pinned-copy gate green);
render_pipeline_negative_tests PASS on the new driver;
test_episode_state OK. The builder's sweep reconciliation (68 runs,
zero movers beyond the new suite) is consistent with these runs.

The scratch RED/build worktrees under runtime/v211-batch11-work/
are removed at this acceptance (the receipts and the replay vehicle
stay on disk as files). Batch 11 is ACCEPTED.
