# v2.11 Batch 14 — the red-team fix batch (flash regions,
# roll-up integrity, spec/doc honesty, spec threading)

Branch `task/v211-build` (HEAD at batch start:
c3fd4ff, the Batch 13 acceptance). This batch closes
the CONFIRMED and PARTLY-confirmed findings of the
pre-merge bounded red-team (Gemini Neon + Xingchi
GPT-6.1 Sol), as executed-verified in
`runtime/v211-triage/redteam-verification.md`. The
verification report's boundaries are this batch's
spec: what execution refuted is NOT built (F-3.1's
as-written repro — the rerun_cause vocabulary IS
enforced; F-5.3(1)'s elst theory of the +106 ms bias;
F-4.2(3)'s largesize blind spot — box_walk handles
size==1/0). Scope is the coordinator's six items
A–F. Lessons append-ready in
`runtime/v211-triage/lessons-pending-batch14.json`
(standing deferral — append_lesson.py is NOT run;
the journal on this branch ends at L427 and the
rebind path after convergence owns the numbering).

House rules applied: recorded experience read first
(AGENTS.md, RULES.md, batch-13.md §§3.1/3.3/3.4/5/8,
PM-B12-1, PM-B13-1/3/4/5); baseline sweep BEFORE the
first edit, run to completion; every fixture RED
first at the pre-batch tree state; end-to-end CLI
runs for every touched tool; post-mortem before any
retry. Bootstrap note: `scripts/bootstrap_sandbox.py`
is not re-run — its failure in this VM (`/data`
missing) is recorded at batch-10.md §1.4 and the
worktrees are already prepared; suites run directly.

Reuse: the verifier's flash constructions and
roll-up record sets (`runtime/v211-redteam-verify/`)
are the fixture seeds; the Batch 13 suite's encode
recipe (PM-B13-1/PM-B13-3 constants) and record
builder are the fixture vehicles; the
preflight_negative_tests minimal packet is the
still_preflight vehicle. Nothing new is built where
an existing vehicle serves.

## 1. Inventory survey (recorded BEFORE any code change)

### 1.1 A — flash_check.py (as built, Batch 13 §3.3 amendment)

- ONE decoded-frame pass at 160×90 RGB. Luma leg:
  the WHOLE-FRAME mean Y′ must move ≥ `luma_delta`
  (25.5) with the darker frame's whole-frame mean
  < `dark_mean_max` (204) before the per-pixel area
  leg is consulted (flash_check.py:112–120); red
  leg: the FRAME-MEAN red ratio must cross
  `red_ratio` (0.8) before its area leg (123–137).
- Executed verdicts against this form
  (redteam-verification.md §F-2.1…F-2.4, all
  CONFIRMED with controls proving the harness):
  counter-phase halves (7.5 Hz, 50% area,
  full contrast) → PASS, 0 transitions; 60%-area
  saturated-red strobe → PASS, 0 transitions
  (frame-mean ratio peaks 0.733 < 0.80 — the leg
  cannot fire below ≈70% area over neutral grey);
  30%-area dilution (local Δ80 → mean Δ24.0) →
  PASS; bright-surround masking (25.6%-area inset
  70↔255, decoded darker-frame mean ≈206 ≥ 204)
  → PASS; dark-red 1-LSB flicker (10,1,1)↔(10,2,2)
  → FAIL (14 flashes — the ratio leg has no
  minimum-emission guard); dark-grey pulse
  (0,0,0)↔(30,30,30) → FAIL (14 flashes — the
  gamma-space delta inflates a 0.9% linear change
  to Δ30 ≥ 25.5).
- The pairing state machine, the edge merge
  (2 frame periods) and the violation scan
  (>3 flashes, consecutive gaps < 334 ms, span
  < 1 s) are NOT implicated by any finding; they
  carry over unchanged.

### 1.2 B — run_rollup.py (as built, Batch 13 §3.4)

- Validation enforces the rerun_cause vocabulary
  (RERUN_CAUSES) — Gemini's F-3.1 as written is
  REFUTED by execution (exit 1). The surviving
  F-3.1 core is the in-vocabulary mislabel
  (a defect rerun recorded as "superseded" /
  "operator" erases the escape) — an honour limit
  of a self-reported field, not code-fixable.
- CONFIRMED gaps: (F-3.2) a task with records but
  no attempt-1 record is silently skipped by the
  metrics loop (`if first is None: continue`) —
  exit 0, yield 1.000 over the remaining tasks;
  (F-3.3) the escape definition requires
  attempt-1 outcome == PASS exactly, so a PASS at
  attempt 2 indicted by an attempt-3 "defect"
  rerun never counts; (Xingchi-Medium) the same
  (task_id, attempt) under distinct run_ids with
  the same outcome validates as two records and
  inflates total_attempts (contradiction requires
  differing OUTCOMES today).

### 1.3 C — the spec bindings (as shipped, Batch 13)

- `deliverable-spec.json` carries a `captions`
  group (0.5 / 0.1) with ZERO machine consumers
  (grep across every consumer + the seal path —
  verification §F-1.1, CONFIRMED), violating
  §3.1's own rule (a consumer-less value lives
  ONLY in the written spec). The ±100 ms
  construction bound is enforced by nothing as a
  check; it holds by derivation
  (episode_build.build_cue_spans derives each
  span_start from the sealed alignment's first
  matched atom; SRT starts == span_starts ≤
  0.3 ms measured). The ±0.5 s acceptance bound
  has no standing gate; its only exercise is the
  E10 discharge.
- DELIVERABLE-SPEC.md's caption-acceptance cell
  (line 86) states "the 9 outliers re-measure
  inside the bound under focused-window ASR" —
  the ledger (§7.4(c)(2)) records the focused
  re-measurement at −1.12..+0.54 s, outside the
  bound on both ends (verification §F-5.2,
  CONFIRMED, exact quotes).
- The written flash row omits `dark_mean_max`
  (204) — enforced, in the JSON, absent from the
  sheet (verification §F-1.3(1), CONFIRMED).
- The intro's one-spec claim ("every gate that
  asserts a deliverable property reads them from
  there") overstates the verified truth
  (§F-1.2, PARTLY): the JSON is the single
  machine home of values asserted against the
  DELIVERED file (a spec mutation DOES flip
  final_gates' media verdict); the encode pin is
  a construction contract living with the
  producer (render_chunks.py constants), recorded
  in the written spec's Rate control row.
- CONTROL-PLAN mapping: `tool:text_scan` carries
  `spec:DELIVERABLE-SPEC.md — on-screen text
  fidelity`, but the sheet contains NO
  text-fidelity/OCR row (verification §F-1.3(4))
  — the disposition names a spec home that does
  not exist. `check_render:B`'s disposition
  ("pixel probe of rendered shots") is true but
  does not name the group its values live in
  (the spec's `render_checks` group).

### 1.4 D — final_gates.py (as built)

- media_check asserts codec/profile/level/pix_fmt/
  geometry/fps/colour trio/bitrate floors/
  container — but NOT field_order: the written
  spec claims "progressive" with enforcement
  "media check (ffprobe)", and the probe does not
  even request field_order (verification
  §F-1.3(2), CONFIRMED).
- final_gates accepts --spec and hashes nothing;
  render_chunks records only `final_gates:overall`
  from the exit code (verification §F-4.2(1),
  PARTLY — the orchestrated path never passes
  --spec today, so the exposure is a future/manual
  override being indistinguishable; the fix makes
  any override LOUD, per the brief).

### 1.5 E — spec threading (the PM-B13-4 class)

- still_preflight.py loads its --spec (line 607)
  and hard-reads the word_sync pair from it
  (821–822), but calls
  `window_gates.compute(shotlist_doc, manifest_doc,
  limits)` at line 926 WITHOUT the spec —
  compute(spec=None) loads the DEFAULT spec for
  its plate_max_lead_s and first_reveal reads
  (window_gates.py:765–781). CONFIRMED
  (verification §F-1.4).
- still_preflight makes NO pixel_oracle calls
  (grep: no import, no call — the oracle's
  consumers are check_render, which loads its own
  --spec and compares the delta itself, and the
  oracle's standalone CLI). The brief's "and to
  its pixel_oracle calls" therefore has no call
  site to thread in still_preflight; the oracle
  half of the gap is its standalone path:
  `_highlight_min_warmth_delta()` reads only the
  default sibling path and the `band` CLI has no
  --spec. This batch threads the oracle's own
  seam (optional spec_path through
  measure_band/band_verdict + a --spec on the
  band subcommand) and records the adjudication
  here, in §3.5.
- small_speaker_check.py has NO --spec argument;
  it loads the fixed sibling path (line 180 area).
  CONFIRMED (§F-1.4).

### 1.6 F — R-B13-1 (batch-13.md §8)

- av_parity compares stream DURATIONS only; no
  post-join gate anywhere measures sync OFFSET
  (grep cross_correl|xcorr|start_time|offset in
  final_gates.py + render_chunks.py → no hits;
  the join's audio proof is streamhash packet
  identity, not timeline placement). CONFIRMED
  (verification §F-4.1). The naive container fix
  (-use_editlist 0 +faststart, stream copy kept)
  would pass every gate while shifting audio by
  the trimmed head.

## 2. Baseline (recorded BEFORE any code change)

Full sweep via `runtime/v211-batch14-work/
run_suites.sh baseline` (Batch 13's harness,
output dir re-pointed) against the LIVE tree at
pristine c3fd4ff, launched before any edit and run
TO COMPLETION before the first code edit
(PM-B12-1).

**Baseline signature (COMPLETED 2026-11-27,
before the first live-tree edit):** 70 lines,
exactly the expected signature — the six known
py3.12 environment reds (test_v211_batch6,
asset_mix, fix3_face, preflight, v27,
window_gates, all rc=1) and every other line
rc=0, including all py3.13 lines and
text_scan_negative_tests rc=0 (tesseract
present on this VM instance). Receipt:
`runtime/v211-batch14-work/baseline/
summary.txt`. (The build itself was staged in
the detached RED-vehicle worktree while the
sweep ran, so the swept tree was never edited
mid-sweep; the finished diff was applied to
the live tree only after the sweep completed.)

## 3. Design

### 3.1 A — flash_check: region-based transitions

The legs are evaluated over REGIONS of the decoded
frame; every ratified VALUE is unchanged
(area_frac 0.25, luma_delta 25.5, dark_mean_max
204, max 3 in 1.0 s, ≥334 ms separation, red_ratio
0.8, window 1.0 s).

- **Grid.** The decoded frame (160×90, unchanged)
  is divided into a 16×9 grid of 10×10-pixel tiles
  (144 tiles). A tile is the region: large enough
  that per-tile aggregates average grain away
  (100 decoded pixels per tile, each itself an
  average of ~144 source pixels at 1080p), small
  enough that a 25%-area strobe covers ~36 tiles
  and partial tiles at its border move materially.
- **Luma leg.** Per pixel, Y′ (BT.601 on decoded
  RGB, as before) is linearised to the relative-
  luminance proxy L = (Y′/255)^2.2 × 255 — the
  space BT.1702-3/WCAG define the flash in ("≥10%
  of maximum luminance", "darker image below 0.80
  relative luminance"); the OQ-11 sheet already
  records that the luma proxy "approximates
  relative luminance". A tile TRANSITIONS in
  direction d when its mean L changes by ≥
  luma_delta (25.5 = 10% of range, in this space)
  AND its darker-state mean L is < dark_mean_max
  (204 = 0.80 of range, in this space — the value
  is untouched; see the referred question, §8).
  A frame-level luma transition in direction d
  fires when the tiles transitioning in direction
  d cover > area_frac of the frame. Counter-phase
  halves now fire in BOTH directions on the same
  frame pair (each half covers 50%); the pairing
  machine (unchanged) turns each swap into a
  flash edge. Surround dilution dies because the
  delta and the darker-state test are evaluated
  on the tile's OWN aggregate: a 30%-area box
  swinging Δ80 (linear ≈44) fires its ~43 tiles;
  a bright surround cannot lift an inset tile's
  darker mean.
  The dark-grey pulse (0↔30) now measures
  ΔL ≈ 3.0 < 25.5 → no transition → PASS, as the
  standard requires (its linear change is ~0.9%,
  not a flash); the full-frame strobe, the
  dilution box and the masking inset all fire.
  Recorded consequence (adjudication, §8): the
  full-frame 210↔255 construction (F-1.3(1)'s
  repro) now FAILS — in linear terms it is
  0.65↔1.0, ΔL ≈ 0.35 with the darker state at
  0.65 < 0.80: a general flash under the cited
  guideline, whose gamma-space PASS was itself
  one of the verified false negatives.
- **Red leg.** Per tile, the red ratio is the
  ratio of the tile's MEANS (R̄/(R̄+Ḡ+B̄)), and a
  tile transitions when that ratio crosses
  red_ratio (0.8) between frames AND the tile's
  mean red channel swings by ≥ luma_delta in the
  crossing direction. The swing requirement is
  the material-emission guard: WCAG's red flash
  is a transition involving SATURATED RED light;
  the (10,1,1)↔(10,2,2) flicker's ratio crosses
  only because its denominator is ~zero while
  its red channel never moves (swing 0) and its
  total emission is ~1 code value — it is not a
  red flash under any reading of the guideline,
  and it must not count. The 60%-area saturated-
  red construction (R̄ swings 76→255 at equal
  luma) counts in full. Frame-level coverage is
  as the luma leg: > area_frac of tiles.
- **Pairing / violation** unchanged (opposing
  transitions pair per leg into flashes; edges
  within two frame periods merge; > max flashes
  with consecutive gaps < separation spanning
  < window violates).
- **Grain.** The grain case that forced the
  area-mean form (batch-13 §3.3) is answered by
  aggregation at TWO levels (source→decode
  downscale, then 100-pixel tile means): random
  per-frame noise moves a tile's mean L by a few
  units, never 25.5, and a frame-level event
  needs >36 tiles moving the same way in the
  same pair. Proven by fixture (B14-A grain +
  the B13-5/B13-2 noise masters staying green).

### 3.2 B — run_rollup integrity

- **Population completeness:** after validation
  and contradiction detection, any task carrying
  records but NO attempt-1 record makes the
  roll-up INCOMPLETE: it prints
  `roll-up INCOMPLETE: task <id> has N record(s)
  but no attempt-1 record — metrics would
  silently exclude it` per task and exits 3
  (check_runner's INCOMPLETE code, already the
  no-records exit). Metrics are never computed
  over a partial population.
- **Escape redefinition:** a task is an escaped
  defect when ANY attempt with outcome PASS is
  followed by a later attempt on the same task
  with rerun_cause "defect" (the defect escaped
  that passing attempt's build). The denominator
  is unchanged (tasks with an attempt-1 record).
  B13-7's hand-computed set is invariant under
  the new definition (voice: attempt-1 PASS →
  defect rerun still escapes; music: no PASS
  precedes a defect rerun).
- **Duplicate attempts:** a second record for the
  same (task_id, attempt) under a DIFFERENT
  run_id is a contradiction, naming both files —
  regardless of outcome agreement. Fully
  identical duplicates (same run_id, same
  content) still dedupe to one record (B13-8's
  control stands).
- The docstring's definitions and CONTROL-PLAN's
  metrics paragraph are updated to match, and
  the paragraph gains the F-3.1 honour limit
  (see §3.3).

### 3.3 C — spec/doc honesty pack

- deliverable-spec.json loses its `captions`
  group (dead by §3.1's own rule). Every loader
  is checked for captions assumptions (final_gates
  load_spec requires av_parity/silence/black/
  loudness/media/flash — no captions; check_render
  and the other consumers never read it — grep
  evidence in §6).
- DELIVERABLE-SPEC.md: the intro's claim is
  narrowed to the verified truth (the JSON is the
  single machine home of every value asserted
  against the DELIVERED file; construction
  contracts — the encode pin — live with the
  producer and are recorded in this sheet); the
  flash row gains dark_mean_max (204: the darker
  state's mean must be below 204/255, enforced
  by flash_check from the spec's flash group);
  the caption construction row names its
  enforcement basis (derivation from the sealed
  alignment via episode_build.build_cue_spans,
  spot-verified by word_sync_audit against the
  sealed alignment); the caption acceptance cell
  is rewritten to the verified facts (§5 C-fixture
  quotes them): 78/87 within ±0.5 s on the
  independent raw ASR pass; the 9 outliers NOT
  resolved by that instrument (focused-window
  jitter ~1.1 s; focused re-measurement
  −1.12..+0.54 s); the discharge rests on the
  chain SRT start == span_start (≤0.3 ms) +
  span_start from the build alignment over the
  clean narration + stem↔master cross-correlation
  lag 0.0000–0.0003 s over 11 windows excluding a
  systematic shift. No sentence claims a
  re-measurement inside the bound.
- CONTROL-PLAN.md: the metrics paragraph is
  updated per §3.2 and gains the honour limit —
  rerun_cause is written mechanically by
  dispatch_runner, but a defect rerun RECORDED
  under another in-vocabulary cause is a process
  violation the metric cannot see; the metric
  measures recorded causes, stated as a known
  limit, not a code claim. The mapping's
  `tool:text_scan` disposition becomes its true
  one (no DELIVERABLE-SPEC section owns it:
  text_scan asserts on-screen text against the
  episode's locked narration — a fidelity check
  over production data, not a deliverable value;
  disposition recorded as such); `check_render:B`
  names its group (`render_checks`).

### 3.4 D — final_gates hardenings

- Spec media group gains `"field_order":
  "progressive"`; media_check requests
  field_order from ffprobe and asserts it via the
  existing chk() (a stream with no field_order
  reported fails closed as a mismatch, like every
  other media field).
- final_gates prints `spec_sha256=<hex>` (the
  SHA-256 of the spec file it loaded) in its
  output; render_chunks, where it invokes
  final_gates, extracts that line from the run's
  stdout and records the hash in the recorded
  gate entry's detail (the entry's shape is
  unchanged — the hash rides in the free-text
  detail, next to the exit code).

### 3.5 E — spec threading

- still_preflight passes its loaded spec doc to
  window_gates.compute (spec=_spec_ws — the same
  parsed doc its word-sync layer hard-reads).
- pixel_oracle: `_highlight_min_warmth_delta`
  gains an optional spec_path; measure_band and
  band_verdict thread it; the `band` CLI gains
  --spec (default: the sibling spec, as today).
  check_render's consumption is unchanged (it
  reads the spec itself and compares the delta;
  the oracle's internal read stays default there,
  now explicitly the default parameter).
- small_speaker_check gains --spec (default: the
  sibling path, as today) and loads the music
  pair from it, fail-closed on a bad schema.

### 3.6 F — R-B13-1 addendum

batch-14.md carries the addendum (§7); batch-13.md
§8 R-B13-1 gains a one-line pointer to it. The
addendum: the join-container fix is NOT accepted
without a post-join sync-OFFSET proof
(cross-correlation of the joined file's audio
against the audio master, or an equivalent
timeline-placement measurement) in the packaging
gate set — av_parity compares durations only and
no offset measurement exists anywhere today
(verified F-4.1), so a container fix that drops
the edit list can shift sync by the trimmed head
while every current gate passes.

## 4. Pre-registered changed expectations (CE list)

- **CE-B14-1 (flash verdicts on synthetic
  constructions):** the six verifier constructions
  flip to their standard-true verdicts (four
  must-refuse become FAIL; the two near-black
  must-pass become PASS). The B13-5 plants and
  the B13-2 conforming/noise masters must NOT
  move (their constructions are full-frame or
  sub-area in ways both forms agree on).
- **CE-B14-2 (f_bright210):** the full-frame
  210↔255 strobe moves PASS → FAIL (the linear-
  space adjudication, §3.1/§8). It is not a
  shipped-suite expectation today (it was a
  red-team repro clip); the batch14 suite pins
  the new verdict by name.
- **CE-B14-3 (roll-up exits):** a population
  containing a task without an attempt-1 record
  moves exit 0 → exit 3 (INCOMPLETE). No shipped
  fixture exercises that shape today (B13-7/8
  sets all carry attempt-1 records); the §7.7
  round-end records are unaffected.
- **CE-B14-4 (media):** an interlaced stream
  moves media PASS → FAIL (field_order asserted).
  Shipped-suite masters are progressive; no
  fixture encodes interlaced today.
- **CE-B14-5 (spec JSON shape):** the `captions`
  group leaves deliverable-spec.json. Any suite
  asserting the group's presence would move —
  the §1.3 grep says none does; the post sweep
  is the proof.
- No other verdict, metric or exit may move; any
  other mover is a defect in this batch until
  adjudicated here with evidence.

## 5. Fixture plan (`scripts/test_v211_batch14.py`)

Every fixture runs RED against pristine c3fd4ff
first (the RED vehicle is a pristine worktree
under `runtime/v211-batch14-work/red-tree` with
only the batch's test file copied in; receipt:
`fixtures-red-batch14.txt`), then GREEN after the
build (`fixtures-green-batch14.txt`).

A (flash — module seam + one final_gates E2E;
clips generated in-suite at 320×180, crf-0, the
verifier's exact constructions):
- **B14-A1** counter-phase halves → FAIL.
- **B14-A2** 60%-area saturated red → FAIL.
- **B14-A3** dilution (30% area, 40↔120) → FAIL.
- **B14-A4** bright-surround masking (white
  frame, 25.625%-area inset 70↔255 — the
  verifier's compensated c2b values) → FAIL.
- **B14-A5** dark-red 1-LSB flicker → PASS.
- **B14-A6** dark-grey pulse (0↔30) → PASS.
- **B14-A7** control: full-frame 7.5 Hz
  black↔white strobe → FAIL.
- **B14-A8** control: static grey → PASS.
- **B14-A9** grain: fixed textured scene + small
  per-frame noise → PASS.
- **B14-A10** bright strobe 210↔255 → FAIL
  (CE-B14-2, the adjudicated linear-space
  verdict).
- **B14-A11** final_gates CLI on a 1080p
  counter-phase master (Batch 13 encode recipe)
  → rc=1 with flash=FAIL and media=PASS in the
  checks line (the refusal is the flash leg's,
  not a side effect).

B (roll-up — the verifier's record sets, built
with the Batch 13 suite's record builder):
- **B14-B1** task with attempt-2/3 records and no
  attempt-1 → exit 3, INCOMPLETE, naming the task.
- **B14-B2** attempt-1 INCOMPLETE, attempt-2 PASS,
  attempt-3 (cause defect) → exit 0, the task
  counts as escaped (rate 1.000).
- **B14-B3** same (task, attempt), distinct
  run_ids, same outcome → exit 1, contradiction
  naming both files.
- **B14-B4** control: fully identical duplicates
  still validate (exit 0).

C (spec/doc):
- **B14-C1** the shipped JSON has no `captions`
  group, and final_gates' load_spec loads it
  (module seam).
- **B14-C2** DELIVERABLE-SPEC.md: the flash row
  names dark_mean_max/204; the caption acceptance
  cell carries 78/87 and does NOT contain
  "re-measure inside the bound"; the intro
  carries the narrowed claim (construction
  contracts named with the producer).
- **B14-C3** CONTROL-PLAN mapping: text_scan's
  disposition no longer names a DELIVERABLE-SPEC
  section; check_render:B's disposition names
  the render_checks group; B13-10's mapping
  check still passes (run via the batch13
  suite).

D (final_gates):
- **B14-D1** interlaced variant of the conforming
  master → rc=1, media=FAIL, a failure line
  naming field_order.
- **B14-D2** final_gates output carries
  spec_sha256=<the loaded file's SHA-256>, for
  the shipped spec and for a mutated --spec copy
  alike (the override is loud).
- **B14-D3** render_chunks records the hash:
  structural (the join path extracts spec_sha256
  from the final_gates stdout into the recorded
  gate entry) + the §7 E2E join run's record
  carries it.

E (threading):
- **B14-E1** still_preflight CLI (py3.13 vehicle,
  the preflight_negative_tests minimal packet):
  shipped spec → rc=0 and the record's
  window_gates.first_reveal.limit_s == 0.5;
  mutated spec (first_reveal.max_offset_s 0.1)
  → rc=1, FAIL at window-gates naming
  first_reveal. (The packet's EndCard first text
  lands at 0.3 s: inside the shipped bound,
  outside the mutated one — the discriminating
  repro the brief requires; the warmth repro is
  NOT used, per the verifier's refutation.)
- **B14-E2** small_speaker_check --spec: matched
  synthetic stems PASS under the shipped spec;
  a mutated spec (approved_gap_rel_db shifted
  +5 dB) FAILs and its report names the mutated
  approved value.
- **B14-E3** pixel_oracle band CLI --spec: a
  warm-band image pair whose delta clears the
  shipped 6.0 but not a mutated 90.0 → PASS
  under the shipped spec, FAIL under the mutated
  one.

Added with the §5A brief addition (RED probes
against the pre-batch tree in
`red-probes-hark.txt`, fixtures in the suite):
- **B14-A12** Hark H6 triplet bursts (6 flashes
  in 0.77 s) → FAIL.
- **B14-D4** spec with media.faststart deleted
  → final_gates rc=1, the load failure naming
  the key.
- **B14-E4** band_verdict on an invisible band
  → a FAIL verdict naming the spec's gate
  value, not a NameError.

**Exit checks:** the full regression sweep (§7)
against the §2 baseline; one full end-to-end run
of each touched CLI (final_gates, run_rollup,
still_preflight, small_speaker_check, flash via
final_gates, pixel_oracle band); the shipped-
master flash evidence re-run (E9 + E10 masters
through the new flash check: PASS, max 1 flash
per 1 s window at scene cuts — Batch 13 §7.4
(c)(4)'s evidence shape).

## 5A. Brief addition (2026-11-27, mid-build) — Hark's report

Hark's red-team report landed mid-build
(`runtime/v211-triage/redteam-hark-report.md`).
Three of its findings fall inside files this
batch already changes; the parent brief adds
exactly those three. Everything else in the
report (C1/C2/C3, H1/H2/H3, H7 beyond the F
addendum's existing scope, H9–H18, H20–H22 and
the remaining mediums) is **Batch 15 scope —
deliberately NOT addressed here**, recorded so
the boundary is explicit, not an oversight.

1. **H6 — the separation exemption excuses
   dense bursts (item A).** The Batch 13
   violation scan flags a run only when ALL
   its gaps are < 334 ms; triplets of one-frame
   flashes every 17 frames (6 flashes in
   0.77 s) PASS. **Counting rule implemented
   (amends §3.1):** a flash is EXEMPT only
   when it stands ≥ 334 ms from BOTH its
   predecessor and its successor in the merged
   edge list (a missing neighbour counts as
   infinitely far); a violation is any 1.0 s
   window holding more than 3 NON-EXEMPT
   flashes. The exemption belongs to an
   isolated flash, not to a gap inside a
   burst. Fixture **B14-A12** (flash frames
   {1,4,7,18,21,24} on grey 110: edges at
   0.033…0.800 s, span 0.767 s). RED probe
   against the pre-batch tree: ok=True,
   flashes=6, edges [0.033, 0.133, 0.233,
   0.6, 0.7, 0.8] — the hole, exactly as
   Hark states (`red-probes-hark.txt`).
2. **pixel_oracle NameError (item D/E
   surface).** `band_verdict`'s refusal line
   referenced the Batch 13-deleted constant
   `HIGHLIGHT_MIN_WARMTH_DELTA` — a second
   PM-B13-4-class miss, found independently
   during this build (§1.5 note) and
   confirmed by Hark. Fixed with the §3.5
   threading: the message formats the value
   read from the spec (fail-closed). Fixture
   **B14-E4** reaches the path (a band with a
   strong luma delta but the page's own R−B,
   so warmth delta ≈ 0 < 6.0). RED probe
   against the pre-batch tree: `NameError:
   name 'HIGHLIGHT_MIN_WARMTH_DELTA' is not
   defined` (`red-probes-hark.txt`). (First
   probe construction — a ±3-unit band —
   never reached the path: painted_bounds
   reported "no differential signal"; the
   construction was corrected to the
   equal-warmth/strong-luma form above and
   the probe re-run.)
3. **H8 — defaults survive on migrated keys
   (item D; also ML.ai GPT F6).**
   final_gates' container legs read
   `mspec.get("faststart")` /
   `.get("edit_list_allowed", False)`, and
   load_spec checked groups, not keys:
   deleting media.faststart silently dropped
   the leg. Fix: load_spec requires the full
   media key set media_check consumes
   (19 keys incl. the new field_order) — a
   missing key is a spec LOAD failure naming
   the key; the two container legs now
   hard-read. Fixture **B14-D4**. RED probe
   against the pre-batch tree: moov-at-end
   (otherwise conforming) master + spec with
   media.faststart deleted → final_gates
   rc=0; control (shipped spec, same master)
   → rc=1 (`red-probes-hark.txt`).

## 6. Implementation (as built)

Built in the RED vehicle tree first (the live
tree stays pristine until its baseline sweep
completes), then ported as one diff.

- **A (flash_check.py):** rewritten detection
  core per §3.1 — 16×9 tile grid over the
  160×90 decode; per-tile linearised-luma /
  red-channel / red-ratio aggregates;
  per-direction coverage; red material-swing
  guard; pairing/merge machinery unchanged;
  violation scan replaced by the §5A counting
  rule. Every value still from the spec's
  flash group; no literals beyond the grid
  geometry.
- **PM-B14-3 (post-mortem, post-sweep mover
  B13-5):** the first post sweep moved exactly
  one line — test_v211_batch13 rc 0 → 1, on
  B13-5's plant "20%-area strobe PASSes (area
  leg)". Root cause: whole-TILE coverage
  quantised the area leg — the plant's left
  20% band touches 4 of 16 tile columns, so
  tile coverage read 25% and the transition
  fired, although only 20% of PIXELS swing.
  The ratified leg is a pixel fraction; the
  region form had silently coarsened it.
  Fix (flash_check.py): tiles carry the
  region TESTS (darker state, red ratio,
  material swing); the AREA is counted in
  pixels — coverage = the fraction of the
  frame's pixels swinging ≥ the delta in the
  direction inside qualifying tiles.
  Re-verified before the re-sweep: all nine
  verifier clips keep their verdicts, the
  masking construction still lands exactly
  on the boundary and fires under the
  inclusive comparison, and a synthetic
  B13-5-shape 20% strobe PASSes with zero
  transitions. The shipped-master evidence
  was re-run under the weighted code (§7).
  (The intermediate post sweep was stopped
  at 19 lines once the mover was diagnosed;
  the recorded post signature is the full
  re-run on the settled tree.)
- **PM-B14-2 (post-mortem, first GREEN run —
  read the receipt before characterising it):**
  the first GREEN run did NOT complete: it
  recorded 14 PASS + 1 FAIL (B14-A4) and then
  crashed at B14-C1, whose module import of
  final_gates hit a SyntaxError in this
  build's own hash-print edit (a split
  f-string: `f"spec_sha256={hashlib.sha256("`
  continued on the next line — invalid in
  every Python version). The crash was
  misread at first as a completed
  one-failure run; the A4 finding itself was
  real (independently measured, PM-B14-1)
  but no D/E verdict existed until the
  re-run. Fix: the hash is computed into a
  variable first, then printed. Lesson
  shape: a suite receipt is its final line
  plus its exit, not a grep count.
- **PM-B14-1 (post-mortem, B14-A4):** in the
  partial first GREEN run the one recorded
  failure was **B14-A4 (masking)**. Root cause
  (measured on the verifier's own clip): the
  26%-wide inset quantises to 4 full tile
  columns + a sliver column; the sliver tile
  is excluded by the darker-state test (its
  darker mean, 210 linear, is surround-
  dominated — semantically correct), leaving
  coverage at exactly 36/144 = 0.2500, which
  the inherited strict `>` comparison missed.
  Fix: coverage compares `>=` area_frac — the
  ruling's "> ¼" honoured to within one tile
  quantum (1/144), the boundary firing in the
  conservative direction for a safety gate;
  recorded in the tool docstring and the
  spec's flash row. No value changed.
- **B (run_rollup.py):** §3.2 as designed —
  distinct-run_id (task, attempt) pairs
  contradict regardless of outcome; the
  no-attempt-1 population check returns
  INCOMPLETE exit 3 naming each such task
  before any metric; escape = a PASS at any
  attempt followed by a later defect-cause
  attempt. Docstring definitions updated to
  match.
- **C:** deliverable-spec.json — `captions`
  group removed, `media.field_order:
  "progressive"` added (diff: 5 lines).
  DELIVERABLE-SPEC.md — intro narrowed
  (delivered file + producer-held construction
  contracts), a Batch 14 amendments note,
  flash row rewritten (region form,
  dark_mean_max 204 named, §5A counting
  rule), caption construction row (derivation
  basis), caption acceptance cell (the
  verified-facts wording; no re-measurement
  claim). CONTROL-PLAN.md — new row **T1**
  (text_scan as triage instrument), mapping
  `tool:text_scan` → ["T1"], `check_render:B`
  disposition names the spec group
  (`spec:deliverable-spec.json render_checks
  …` — the `spec:` prefix kept because
  B13-10's checker treats non-`spec:` values
  as plan row ids), "(44 rows, as built)",
  metrics paragraph (escape redefinition,
  INCOMPLETE population, contradiction form,
  and the rerun_cause honour limit as a
  KNOWN LIMIT paragraph).
- **D (final_gates.py):** media_check probes
  and asserts field_order; main prints
  `spec_sha256=<hex>` of the loaded spec
  right after load; load_spec hard-requires
  the media key set (§5A item 3).
  render_chunks.py: the join path extracts
  spec_sha256 from the final_gates stdout
  into the recorded gate entry's detail
  ("; spec_sha256 NOT REPORTED by the gate
  run" when absent — loud, never silent).
- **E:** still_preflight passes its parsed
  spec doc to window_gates.compute (one-line
  thread; the tool makes no pixel_oracle
  calls — §1.5 adjudication stands).
  pixel_oracle: `_highlight_min_warmth_delta
  (spec_path=None)`, threaded through
  measure_band / band_verdict / the `band`
  CLI's new --spec; the NameError line fixed
  (§5A item 2). small_speaker_check gains
  --spec (default the sibling spec; load
  failure = FAIL closed, printed); its
  docstring's stale "src/limits.json"
  reference corrected to the spec.

## 7. Verification (close-out)

### 7.1 Fixtures — RED then GREEN

- RED (pre-batch tree, detached worktree at
  c3fd4ff + the suite file only): **24 FAIL /
  9 PASS** — every failure for the designed
  reason (the 9 passes are the controls:
  A7/A8/A9, B4, D0, and the three shipped-spec
  halves of E1/E2/E3). Receipt:
  `runtime/v211-batch14-work/
  fixtures-red-batch14.txt` (run 2; run 1's
  B14-A11 was non-discriminating through a
  fixture-encode uint8 overflow — 256/257
  wrapping to 0/1 — fixed and re-run in full;
  lessons-pending-batch14.json, lesson 4).
  The §5A fixtures' RED are the executed
  probes in `red-probes-hark.txt` (H6: PASS
  with 6 flashes; E4: NameError; H8: rc 0
  with the control at rc 1).
- GREEN (settled tree): `BATCH14 FIXTURES
  PASS` — **38/38 checks**, run in full on
  the red-tree build and again on the live
  tree after the port (receipt:
  `fixtures-green-batch14.txt`). The
  pixel-weighting iteration (PM-B14-3) was
  additionally verified against all nine
  verifier clips plus a synthetic B13-5-shape
  20%-area strobe before the final sweep.

### 7.2 CE outcomes

- CE-B14-1: HOLDS on the settled tree — the
  six constructions carry their standard-true
  verdicts and no B13-5 plant moved (the
  whole-tile iteration moved one; PM-B14-3
  records the root cause and the fix).
- CE-B14-2: as registered — f_bright210 FAILs
  (B14-A10), pinned by name for the council.
- CE-B14-3: as registered — B14-B1 exit 3;
  B13-7/B13-8 sets unaffected (batch13 suite
  green in the post sweep).
- CE-B14-4: as registered — B14-D1.
- CE-B14-5: as registered — B14-C1 (load_spec
  loads the caption-less spec); no other
  suite consumed the group (post sweep).

### 7.3 End-to-end CLI runs (real-shaped inputs)

- **final_gates** — the suite's D-section runs
  the real CLI on calibrated 1080p masters
  (conforming PASS; interlaced FAIL naming
  field_order; mutated spec FAIL with its own
  hash printed; faststart-deleted spec FAIL
  closed naming the key), and A11 refuses the
  counter-phase master on flash only.
- **flash via final_gates + standalone** —
  shipped-master evidence re-run under the
  settled (region, pixel-weighted) code:
  E9 master (`runtime/e9/full/e9-full-v2.mp4`)
  FLASH PASS, E10 master (`runtime/e10/
  full-render/e10-full.mp4`) FLASH PASS —
  full numbers in §7.4; every counted flash
  is an isolated scene-cut event, no 1 s
  window approaches the limit.
- **run_rollup** — the verifier's own record
  sets, real-shaped: f32_missing_a1 → exit 3
  INCOMPLETE naming the task (was silently
  skipped); f33_a1_incomplete → escaped-defect
  rate 1.000 (was 0.000); xingchi_dup → exit 1
  contradiction naming both files (was
  validated); f31_in_vocab → exit 0, rate
  0.000 (the documented honour limit, §3.2);
  f31_as_written / missing_hash / wrong_hash
  → exit 1 rejections, unchanged.
- **still_preflight** — the suite's E1 runs
  the real CLI (py3.13 vehicle) on the
  negative-tests packet: shipped spec rc=0
  with the record's window_gates.first_reveal
  limit bound at 0.5; mutated spec rc=1,
  FAIL at window-gates naming first_reveal.
- **small_speaker_check** — E2 runs the real
  CLI on synthetic stems at the approved
  ratio: PASS under the shipped spec; FAIL
  naming the mutated approved value under a
  mutated --spec.
- **pixel_oracle band** — E3 runs the real
  CLI: PASS under the shipped spec, FAIL
  under a mutated warmth --spec; E4 exercises
  band_verdict's refusal path in-process.
- **render_chunks join (D3)** — a real
  `--join-only` run over the Batch 11 replay
  inputs (SegA, 7 chunks with their evidence
  records, the replay audio master): join
  proofs PASS, final.mp4 assembled, and the
  recorded gate entry reads `final_gates /
  final_gates:overall / FAIL / "exit code 1;
  spec_sha256=efa17942…"` — the hash equals
  the shipped spec's SHA-256 exactly
  (sha256sum-verified). The FAIL outcome is
  the segment's own (a lone video segment is
  not a deliverable; its audio legs fail) —
  the D3 claim is the hash binding, and it is
  in the record. Receipt: `runtime/
  v211-batch14-work/e2e-join/` + `e2e-join.log`.

### 7.4 Shipped-master flash evidence

Re-run under the settled code (region form,
pixel-weighted area, §5A counting rule),
receipt `runtime/v211-batch14-work/
masters-flash-rerun.txt`:

- **E9 master** (`runtime/e9/full/
  e9-full-v2.mp4`): frames=17134,
  transitions=35, flashes=16 — **FLASH PASS**
  (rc=0).
- **E10 master** (`runtime/e10/full-render/
  e10-full.mp4`): frames=16873,
  transitions=48, flashes=20 — **FLASH PASS**
  (rc=0).

The counted flashes are isolated scene-cut
events (each stands seconds from its
neighbours, hence exempt and never more than
1 non-exempt flash in any 1 s window) — the
Batch 13 evidence shape ("max 1 flash per
1 s window, all at scene cuts") holds under
the new form. (An earlier re-run under the
intermediate whole-tile code also PASSed
both masters, at 17/27 flashes; the settled
numbers above supersede it.)

### 7.5 Sweep reconciliation

Final post sweep on the settled tree
(`runtime/v211-batch14-work/post/
summary.txt`, "SWEEP post DONE"): **71
lines**. Diffed against the §2 baseline
(70 lines), the ONLY difference is the
added line `test_v211_batch14 rc=0` — the
batch's own suite. Every other line is
identical, including the six known py3.12
environment reds (batch6, asset_mix,
fix3_face, preflight, v27, window_gates),
all py3.13 lines green, and text_scan
rc=0. **Zero unreconciled movers.** (The
one mover of the intermediate sweep —
batch13 via B13-5 — was root-caused and
fixed before this run, PM-B14-3; batch13
is rc=0 here.)

### 7.6 F — R-B13-1 addendum (full text)

**Addendum to R-B13-1 (Batch 14, 2026-11-27):**
the join-container fix named there — dropping
the edit list and moving moov forward while
re-timing the audio — is NOT accepted on the
strength of the current gate set. Verified
F-4.1: `final_gates`' av_parity compares the
audio and video DURATIONS only, and no
post-join sync-OFFSET measurement exists
anywhere in the toolchain, so a fix that
shifts the audio timeline by the trimmed
head (125 ms on the shipped masters' edit
lists) passes every current gate while the
film is out of sync. Acceptance of the
container fix therefore requires a post-join
sync-offset proof in the packaging gate set:
a cross-correlation of the joined file's
audio against the audio master (or an
equivalent timeline-placement measurement)
with a recorded bound, run on the joined
file, before the fix is treated as landed.
(batch-13.md §8 R-B13-1 carries the pointer
to this section.)

## 8. Referred questions + residuals

- **REFERRED (untouched value):** whether
  dark_mean_max 204 should be APPLIED in gamma
  space (Y′ 204 ≈ linear 0.61, Batch 13's shipped
  form) or in the linear space the adopted
  standard defines (204 = 0.80 relative
  luminance) is referred to the re-check council.
  This batch does NOT change the value; it
  applies both flash numbers in the linear space
  (§3.1) because the fixture contract is
  unsatisfiable in gamma space (the dark-grey
  pulse's Δ30 gamma / Δ≈3 linear cannot be both
  "≥ the delta" and "not a flash"), and records
  the one verdict that turns on the choice
  (CE-B14-2) by name for the council to reverse
  if it rules gamma.
- **R-B13-2 stands** (small_speaker_check
  stem-length guard): this batch touches the
  tool for --spec only; the guard remains a
  next-scheduled-touch item, as recorded.
- **Hark remainder = Batch 15 scope** (§5A):
  C1/C2/C3, H1/H2/H3, H7 (beyond §7.6's
  acceptance condition), H9–H18, H20–H22 and
  the remaining mediums are deliberately not
  addressed by this batch.
- No other residuals expected; any found are
  recorded here, not silently carried.

## 9. Self-review (two-stage)

### Stage 1 — spec compliance (brief items A–F
+ the §5A addition)

- **A.** Region flash check built to the
  brief's simultaneous requirements: per-region
  transitions; darker-state and red-ratio tests
  on the region's own aggregates; the red leg's
  material-swing guard (chosen mechanism,
  justified in §3.1 against the adopted
  guideline: a ratio crossing with no red
  emission is not a saturated-red flash);
  grain answered by aggregation, proven by
  fixture (A9) — and, after PM-B14-3, by the
  pixel-weighted area the ruling's leg
  actually specifies. Every ratified value
  unchanged (area_frac, luma_delta,
  dark_mean_max, max/window, separation,
  red_ratio — all still read from the spec).
  The 204 value untouched; the gamma question
  referred (§8). Fixture contract complete:
  six constructions + three controls + H6
  (A12) + masters re-run (§7.4).
- **B.** All three code items + the doc-only
  honour limit, exactly as briefed; fixtures
  B1–B4 RED first; the CONTROL-PLAN metrics
  paragraph carries the limit in words.
- **C.** Captions group removed; both written
  values kept with the enforcement basis in
  words (derivation for construction, the
  discharge procedure for acceptance); the
  acceptance cell corrected to the verified
  facts with no re-measurement claim;
  dark_mean_max added to the flash row; the
  intro narrowed to the delivered file with
  construction contracts named as the
  producer's; text_scan given its true
  disposition (plan row T1 — the one point
  where the build chose a mechanism the
  brief left open; the mapping's honesty is
  the brief's requirement and T1 is the
  plan-native way to carry it, §3.3);
  check_render:B names its group.
- **D.** field_order asserted (spec + probe +
  chk; interlaced fixture RED first);
  spec_sha256 printed and recorded by
  render_chunks (proven end-to-end, §7.3);
  H8 hard-read added by the §5A brief.
- **E.** still_preflight forwards its spec to
  window_gates.compute (the one consumer it
  has; the pixel_oracle half of the brief's
  sentence does not exist in this tool — §1.5
  adjudication, recorded); the oracle's own
  default-path read threaded instead, with
  the discriminating still_preflight fixture
  the brief required (E1) and no reuse of the
  refuted warmth repro. small_speaker_check
  gained --spec.
- **F.** Addendum carried here (§7.6) with
  the one-line pointer in batch-13.md §8 —
  the brief's "keep it simple" option.
- **§5A addition.** All three items built
  (H6 counting rule + A12; NameError + E4;
  H8 hard-read + D4), each RED-probed against
  the pre-batch tree before its fix. The rest
  of Hark's report is untouched, by name (§5A).

### Stage 2 — quality

- The flash design changed twice under
  evidence (PM-B14-1 boundary, PM-B14-3
  pixel weighting); both times the fix moved
  TOWARD the ruling's text (the leg is a
  pixel fraction; the exemption is a
  flash's), not toward the fixtures. The
  suite that caught the second change is a
  shipped suite, not the batch's own — the
  sweep discipline working as intended.
- No value in any spec changed; the only new
  machine value is media.field_order
  ("progressive"), which the written spec
  already claimed and nothing asserted.
- Known soft spots, stated: (1) the tile
  grid is a sampling geometry — a strobe
  engineered to straddle tile boundaries at
  just under the pixel threshold in every
  tile is indistinguishable from one just
  over it; the margin is one tile quantum
  of pixels (~0.7% of frame area), recorded
  in §3.1. (2) The D3 record binds the hash
  in the entry's free-text detail (the entry
  schema is shared with every other gate);
  a future schema revision could promote it
  to a field — not this batch's call.
  (3) The §7.3 join E2E reuses the Batch 11
  replay packet; a from-scratch production
  join at E11 will exercise the same path
  with current data.

## 10. Coordinator acceptance (2026-11-27)

Two-stage review of ccd8fdd, by the coordinator.

**Stage 1 — spec compliance.** The diff is
exactly the brief's surface: 13 files (the six
tools, the spec JSON, DELIVERABLE-SPEC.md,
CONTROL-PLAN.md, the batch-13 pointer line,
this ledger, the new suite) — nothing outside
scope. Every brief item A–F and all three §5A
addenda are built, each with its RED receipt
(fixtures-red-batch14.txt: 24 FAIL / 9 PASS,
the passes all controls; red-probes-hark.txt
for the addenda). The CE list was
pre-registered (§4) and every CE outcome is
recorded (§7.2). The three build
post-mortems are recorded with root causes,
including PM-B14-2 — a crashed first GREEN
run initially misread as complete; the
builder caught it from the receipt, not from
a green count, which is the discipline the
post-mortem exists to teach.

**Stage 2 — quality (coordinator's own runs
on ccd8fdd).** test_v211_batch14.py:
BATCH14 FIXTURES PASS, rc=0.
test_v211_batch13.py: BATCH13 FIXTURES PASS,
rc=0. test_episode_state.py: OK, rc=0. The
spec JSON was read directly: the captions
group is gone, media.field_order is
"progressive", the flash group carries
exactly the ratified values (0.25 / 204 /
25.5 / 3 / 334 / 0.8 / 1.0), and the file's
SHA-256 (efa17942…) equals the hash the §7.3
join record binds. DELIVERABLE-SPEC.md: the
false re-measurement sentence is absent, the
78/87 figure and the discharge chain are
present, dark_mean_max 204 is named with the
region rule and the §5A counting rule. The
one judgment call — applying the unchanged
flash values in the linearised space the
adopted standard defines — is accepted as
built: the fixture contract is unsatisfiable
in gamma space (the dark-grey conforming
pulse cannot both move Δ30 and not be a
flash), the value 204 is untouched, and the
single verdict that turns on the space
(CE-B14-2) stays pinned by name for the
re-check council to reverse. The H6 counting
rule (the exemption belongs to an isolated
flash) is the standard's own reading and is
accepted.

**Verdict: ACCEPTED.** Batch 15 (the Hark
remainder, §5A's named list) follows on this
commit; the merge still waits for Batch 15,
the targeted re-check and the lessons
append.
