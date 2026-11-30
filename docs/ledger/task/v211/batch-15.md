# v2.11 Batch 15 — the Hark fix batch (deliverable gate,
# seal era + receipt integrity, join/input-hash completeness,
# roll-up population honesty, face gate, check_render trust,
# spec + misc mediums)

Base: fe746c0 (Batch 14 acceptance). Source of the scope:
`runtime/v211-triage/redteam-hark-report.md` (Hark's full
report — its repro recipes are the fixture seeds), converged
by `redteam-mlai-persian-report.md` findings 1–2 and ML.ai
Opus F-3 / GPT F7 where they converge. Hark's ids are the
contract. Batch 14 §5A named this batch's boundary; Batch 14
§7.6 (the R-B13-1 addendum) is binding on item A. OUT OF
SCOPE (named in the brief): the 204-gamma referral and Duck's
referred questions (re-check council), R-B13-2, the re-check
itself, E11 pipeline follow-ups.

Discipline (identical to Batch 14): inventory recorded
BEFORE any code change; baseline sweep run TO COMPLETION
before the first edit (PM-B12-1); every fixture RED first at
the pre-batch tree for the designed reason, receipts kept;
pre-registered CE list — any verdict/metric/exit moving
outside it is a defect until adjudicated here with evidence;
one full END-TO-END CLI run per touched tool; post-mortem
in this ledger BEFORE any retry; a suite's receipt is its
final line + exit, never a grep count (PM-B14-2); lessons
append-ready to `runtime/v211-triage/lessons-pending-
batch15.json` only (append_lesson.py never run on this
branch). SKETCH-marked repros are executed first; a
non-reproducing sketch is refuted with evidence and its fix
is NOT built.

## 1. Inventory survey (recorded BEFORE any code change)

All line numbers at fe746c0, measured 2026-11-27.

### 1.1 A — render_chunks.py, assemble_final, render.yml

`TOOLCHAIN/FROZEN_FORMAT_V1/tools/render_chunks.py` (2122
lines):

- `mux_command` (:1249) is plain `-c copy` — no `+faststart`,
  no `-use_editlist 0`. `assemble_final` (:1258–1340)
  stream-copies the joined video + the audio master into
  `out/final.mp4`; its audio proof is packet streamhash
  identity against the master (Batch 11 W1) — a proof that
  cannot survive any re-encode and says nothing about
  timeline placement.
- The ONLY final_gates invocation (:2054–2088) runs
  `if args.plan_frames and len(segments) == 1`, on
  `joined[segments[0]]` — the lone SILENT segment, pre-mux.
  On the production path (multi-segment + `--audio-master`)
  final_gates never runs at all, and `out/final.mp4` is
  gated by nothing. Hark C1 confirmed in code; ML.ai
  Persian-report finding 1 converges independently.
- Media measurement (from `runtime/v211-batch14-work/
  e2e-join/`, probed 2026-11-27): the audio master
  `master.m4a` is AAC, 562.433 s, and itself carries an elst
  whose media_time = 1024 samples (standard AAC priming,
  21.3 ms @48 kHz). Its `out/final.mp4`: video start_time
  0.021, audio 0.000; box scan: mdat at offset 44, moov at
  ~349,852,892 (mdat-first, no faststart); first elst has 2
  entries (a 21-unit dwell with media_time −1, then
  media_time 6000). Batch-13 §8 records the shipped
  masters' elst entry as a real 125 ms audio head trim
  (media_time 6000 @48 kHz). So the delivered file's audio
  placement today rests entirely on an edit list the
  OQ-11 ruling forbids, and the container is mdat-first —
  R-B13-1's defect is manufactured by this mux, exactly as
  Hark's blast-radius analysis says.
- Batch 14's addition at the same site: spec_sha256 is
  extracted from final_gates stdout into the gate entry
  detail ("; spec_sha256 NOT REPORTED by the gate run"
  when absent) — the recording pattern the new final-file
  gate entry reuses.

`render.yml` — the two copies (`.github/workflows/render.yml`
and `TOOLCHAIN/FROZEN_FORMAT_V1/workflows/render.yml`)
verified BYTE-IDENTICAL at fe746c0:

- The join step (~:215–240) reads PLAN_FRAMES and FINAL_SEG
  from `inputs/plan.json` (:230–231); FINAL_SEG is never
  used again (dead — C1 confirmed). The workflow never
  passes `--audio-master`, so it never assembles
  final.mp4 at all.
- "Upload finished segments" (:261–277) carries
  `if: always()` with a recorded شورا synthesis-decision-2
  comment (segments are preserved even when a gate line
  blocks the run — the E8 join failure mode); it uploads
  `out/*.mp4`, `out/segments.json`, `out/run-record.json`,
  `out/timings.md` as artifact `rendered-segments`
  (retention 7 days). The preservation rationale covers
  SEGMENTS; nothing distinguishes the finished film.

### 1.2 B — episode_state.py (seal complex)

Core logic: `TOOLCHAIN/SYSTEM/scripts/python/
episode_state.py` (4434 lines; `scripts/episode_state.py`
is a 261-line CLI wrapper).

- C2 CONFIRMED: `record_stage` (:4204) — an existing
  entry's sealed_on is preserved; **elif an explicit
  `--date` is given, first_seal = entry_date +
  'T12:00:00+00:00'** (the caller CLAIMS the seal date);
  else real UTC now. `GOVERNANCE_CUTOFF = '2026-11-24'`
  (:224), `LEGACY_CUTOFF = '2026-11-20'` (:188).
  `_is_governed` (:604) keys on the first seal (timestamp
  at/after cutoff = governed; date-only at cutoff =
  legacy; no parseable seal/date = governed, fail-closed).
  `_applicability_date` (:589): governed → first-seal
  date; else declared date, falling back to seal date.
  `_backfill_errors` (:629) returns [] early for
  ungoverned entries (Hark:638) and otherwise compares
  declared date vs first seal — which can never fire when
  both came from the same `--date`. The dirty-lock repro
  is therefore mechanical: seal at --date 2026-11-24 →
  claimed seal is pre-governance → legacy rules → seals;
  the same record at --date 2026-11-25 is governed and
  refused.
- C3 CONFIRMED: `_d6_trust_errors` (~:2215) — its
  docstring states the شورا hard limit (a loud override
  excuses BLOCKED items only, can never flip a FAIL).
  A `receipt_stripped` BLOCKED already exists when era
  signals remain but the receipt is gone. The window-gate
  RE-DERIVATION sits inside `if isinstance(receipt, dict)`
  (~:2297): strip receipt + layers + all era signals and
  the record derives pre-receipt → binding-level checks
  only → a false text_hold PASS seals; strip only the
  receipt and override-excuse `receipt_stripped` and the
  FAIL the re-derivation would have produced never
  materialises — the override has erased a re-derived
  FAIL, breaking the :2221 hard limit.
- Batch-02 §3.1's recorded limit is the crux: "a record
  stripped of EVERY content signal is indistinguishable
  from a genuine pre-receipt record" — for UNGOVERNED
  entries. For a GOVERNED entry there is no genuine
  receipt-less preflight: governance began 2026-11-24 and
  every governed production ran the writer that always
  writes receipts. The era floor therefore keys on the
  ENTRY's governance, not on the record's self-presentation
  (see §3.2).
- H10 CONFIRMED: `stage_rule_errors` (:3004) — markerless
  records (no stage_rules marker) return [] except when a
  waiver is presented (then all entries must predate
  LEGACY_CUTOFF). Marker absence is a complete exemption
  regardless of the record's own dates.
- H11 CONFIRMED: `_preflight_kind` (:2850) trusts the
  declared kind for samples (`kind == 'samples-package'`
  → 'samples'); the structure fallback (window_gates dict
  OR shotlist_sha256 str → 'full') means a samples record
  with kind deleted derives 'full'.
  `_packet_file_by_self_hash` (:2868) scans the packet for
  a file whose DECLARED record_sha256 equals the want —
  the self-hash is never recomputed.
  `_full_render_preflight_errors` (:2894) resolution
  order: (1) the entry's `preflight` {artifact, sha256};
  (2) an artifact-internal `preflight_record`/`preflight`
  dict; (3) the artifact's `inputs.preflight_record_sha256`
  → packet file by self-hash (E10's shipped shape resolves
  via path 3 — corpus-critical, must not move).
- H12 CONFIRMED: `TOOLCHAIN/FROZEN_FORMAT_V1/tools/
  package_render_inputs.py` (726 lines) —
  `derive_package_kind` (:160): pkg ⊊ plan → SAMPLES;
  pkg == plan with all segments ≥1920×1080 → FULL; full
  shot count at proxy res → INCOMPLETE. `_data_envelope`
  (:199). The packaging --samples path (~:560) takes
  plan_ids from the author-supplied --shotlist file.
  `verify_inputs`' samples branch (~:293–308) requires
  record kind == 'samples-package', binds the packaged
  shotlist by hash, then derives plan_ids FROM THE
  PACKAGED gates/shotlist.json. The samples record
  (:688–704) is {kind, tool, derived_kind,
  shotlist_sha256, pool_sha256, cues_sha256,
  manifest_sha256, pack_sha256, preflight_record: bool} —
  NO plan/pkg id lists, NO self-hash. The envelope is the
  author-packaged shotlist at every point: packager,
  verify_inputs, and the join re-derivation in
  render_chunks (:1879–1940), which derives the plan from
  the caller-supplied args.shotlist after checking
  record.shotlist_sha256 == sha256 of that file. Padding
  the shotlist before packaging therefore pads the plan
  the envelope is checked against.
- H13 CONFIRMED (mechanism): `_is_face_era` (:1606) /
  `_is_receipt_era` (:1637) derive era from the RECORD's
  own fields (Batch 02 §3.1: receipt binds face_overlap.py
  OR manifest_540p_sha256 present OR layers carries
  face_overlap OR face_check present). Deleting the face
  fields and resealing the self-hash derives pre-face era
  → the face block is skipped → a stored face FAIL becomes
  errors=[]. Same disease as C3, same floor cures it.
- H14 CONFIRMED: `_quote_plan_errors` (:3787; X5 body
  ~:3670–3720) builds the quote corpus from sources/ +
  transcripts/ (rglob) PLUS packet-root files matched
  case-insensitively: source-map.md, any name containing
  'claim'+'ledger', any name containing
  'research'+'brief'. The comment records the R5-#7/#28
  fix (the real files are claim-ledger.csv /
  research-brief.md, which the old case-sensitive globs
  never matched — "the ledger and brief silently dropped
  out of the corpus"). The claim ledger is the episode's
  OWN claims register: a fabricated quote seals once a
  claim row repeats it — the verification is circular for
  that one file. The research brief is not named in the
  brief's fix and stays (see §3.2 for the tension, and the
  corpus grid for the shipped impact).
- H9 NOTICED, NOT ASSIGNED: the receipt's config_sha256
  (:2361–2369) covers limits.json only; a deliverable-spec
  change does not stale a preflight receipt, and word_sync
  is a trusted receipt layer. Hark marks it SKETCH.
  Batch-14 §5A named "H9–H18" as this batch's remainder,
  but the Batch 15 brief's item B enumerates C2, C3,
  H10–H14 and item G enumerates its own list; H9 is in
  neither. Recorded here as a boundary item for the
  coordinator (§8) — not built, per the brief-as-contract
  rule.

### 1.3 C — enumeration, join compare, clean-compare

render_chunks.py:

- `enumerate_inputs` (:795): `base.rglob("*")` +
  `p.is_file()` — Python 3.12 rglob does not descend into
  symlinked directories. H2 CONFIRMED (a pnpm-style
  symlinked @fontsource dir's contents drop out of the
  hash silently).
- `chunk_inputs` (:852ff): the data category = canonical
  sha of {segment record, fps} ONLY — the data.json the
  render actually reads (including episode-level/top-level
  keys any template may read) is unhashed. ML.ai Opus F-3
  / GPT F7 CONFIRMED. The encoder category = package.json
  + package-lock.json only — remotion.config.ts,
  tsconfig.json, pnpm-lock.yaml unhashed. The templates
  category carves data.json files out of src/** (they are
  hashed nowhere).
- H1 CONFIRMED: the join loop (~:1700) calls
  `load_chunk_evidence(f, item)` per chunk; in --join-only
  mode enumeration is SKIPPED (:1494–1502, comment: "The
  join derives nothing from inputs, so --join-only skips
  the enumeration") so plan items carry no input_hash and
  the join compares nothing. `carry_ok` (:1558ff, render
  path) DOES compare evidence input_hash vs the item's
  current hash — the comparison exists, the join never
  reaches it. Editing chart.mjs after a render therefore
  joins stale chunks silently.
- H3 CONFIRMED: `clean_compare` (:890):
  `cache_code = sha256_file(driver)` (render_chunks.py
  itself); due = force OR code_changed OR
  count < CLEAN_COMPARE_PUBLISHES (3). It re-arms only on
  driver bytes, and it is called only from main's
  --clean-compare mode, which refuses combination with
  --join-only. No production entry point invokes it.

### 1.4 D — dispatch_runner.py + run_rollup.py

`dispatch_runner.py` (362 lines, read in full):

- H20 CONFIRMED: the tal-run-record is built and written
  ONLY at the end of main() after the step loop
  (:335–361). A crash mid-loop (kill, host death) leaves
  NO record — the task vanishes from the roll-up
  population (Hark's escape arithmetic: 0.000 reported vs
  0.333 true).
- H21 CONFIRMED: --attempt defaults to 1 (:206–215);
  --rerun-cause is required only when --attempt > 1 is
  explicitly passed; the record's rerun_cause is None
  whenever attempt == 1 (:341–343). A rerun that omits
  --attempt silently mints a second attempt-1 record.
  (At fe746c0 the roll-up side now CONTRADICTS on a second
  attempt-1 under a different run_id — Batch 14 — but the
  runner still mints it; the brief assigns the runner-side
  fix.)
- run_id = sha256 of canonical {task_id, artifact_sha256,
  started_at}; record_sha256 via record_self_hash imported
  from render_chunks; RERUN_CAUSES = (defect, superseded,
  timeout, crash, environment, operator); exits 0 PASS /
  1 FAIL / 2 BLOCKED / 3 INCOMPLETE (check_runner codes);
  quota via quota_guard (Singleton 42), consumed as-is.

`run_rollup.py` (post-Batch-14 form, read in full):

- H22 CONFIRMED: discovery is `p.glob("*.json")` —
  non-recursive, case-sensitive suffix. The runner's own
  nested record layout is invisible to it (nested FAIL →
  FPY reads 1.000 vs true 0.500). Files the glob DOES find
  that fail to parse are already rejected BY NAME
  (validate() also rejects by name) — the silence is in
  the discovery, not the validation.
- Task identity: task_id is used verbatim as the grouping
  key everywhere (population, contradiction, metrics) —
  case/whitespace variants split one task into two
  (Hark medium), dodging both the contradiction check and
  the Batch-14 no-attempt-1 INCOMPLETE rule when the
  variant carries its own attempt-1.
- Rejected entries print `f.name` only — with recursive
  discovery, same-named files in different directories
  would be ambiguous; the population report already
  carries full paths.

### 1.5 E — face gate (face_overlap.py, still_preflight.py, bake_grade.py)

- H15 CONFIRMED (disagreement exists): still_preflight's
  sizing path (:449–451) reads `Image.open(path).size` —
  PIL's raw stored size, EXIF orientation ignored — and
  feeds iw/ih into the doc/backdrop/photo chains.
  bake_grade.bake() (:114) does
  `Image.open(src).convert("RGB")` and saves the result —
  no exif_transpose; the output drops the orientation tag,
  so a rotated source is baked sideways AND stripped of
  the tag that would have explained it. face_overlap's
  enumeration reads via cv2 (Hark: cv2 and Chrome apply
  EXIF orientation; PIL .size does not). Three readers,
  three different pictures of the same file. (cv2's exact
  behaviour is fixture-verified, §5.)
- H16 CONFIRMED: `_evaluate_face` (:1251ff) clips the
  derived box to the FRAME only:
  `vis = {x: max(box.x, 0), y: max(box.y, 0), w: min(box.x
  + box.w, width) − max(box.x, 0), ...}` and coverage =
  union_coverage(vis, occ) — for a DocPage carrier, the
  part of the derived box outside the DocPage's visible
  view (the overflow:hidden crop) is inside the frame but
  NOT visible; it inflates the denominator and dilutes
  coverage (Hark: true 25.9% reads 12.95%). The carrier
  dicts still_preflight builds DO carry the element's
  bbox ("bbox": el.get("bbox")) — the view rect is
  available at the call site and unused.
- resolution_limited medium CONFIRMED: the check
  (:1069–1080) fires only inside `if not faces:` — when a
  carrier enumerates NO faces and a floor-sized face would
  be below NATIVE_DETECT_MIN_PX at the carrier's
  magnification. Once any face is found on the carrier,
  the same uncertifiability for OTHER (hidden) faces is
  silently dropped (Hark: a 5 px native face under a plate
  passes once any other face is on the asset).

### 1.6 F — check_render.py sections A/F/G + templates.tsx

- The renderer (src/templates.tsx :436–520): `doc.zoom`
  is the LEGACY camera; when the layout recorded
  `doc.cam` (props.camera_move), the camera interpolates
  z AND centre from cam.from to cam.to over [0, cam.land_s]
  and HOLDS at cam.to; the legacy path runs only when
  there is no cam. `zoomDur = cam?.land_s ?? zoom?.land_s
  ?? shot.duration_s`. For push-in, cam endpoints equal
  the legacy endpoints (to = doc.zoom); for pull-out and
  pans they differ (Hark's golden: zoom.z 1.91 vs
  cam.to.z 1).
- H17 CONFIRMED: check_render section A (:726ff) reads
  `doc_el.get("zoom")` and reconstructs the end state with
  the legacy formula (screen(p) = C + z·(p − F), C =
  (zoom.cx, zoom.cy), z = zoom.z) — for banded shots the
  band's end rect, for band-less shots the centre test.
  It never reads doc.cam. A cam.to that lands the page
  fully off-frame passes whenever doc.zoom looks sane.
  The "DocPage carries no push-in zoom" failure also keys
  on zoom alone.
- Section F (credit end-state proof, :1281ff) has the
  same trust: applicability AND the end-state footprint
  (`foot = {cx − w·z/2, ...}`) come from `zoom`.
- H18 CONFIRMED: section G (DocPage content floor,
  :1346ff) computes the landed page rect from `zoom`
  (centre ± bbox·z/2) and land_s from `zoom.land_s`;
  ink = fraction of the region with luma < 110. The matte
  is `#0e0d0b` (templates.tsx AbsoluteFill background,
  :290/:312/:337/:523 — RGB 14,13,11, luma ≈ 13) — dark
  enough to count as "ink". On golden pull-out geometry
  the zoom rect (z=1.91) is far larger than the rendered
  page (cam.to.z=1), so the region is mostly matte and a
  blank page reads ink 0.528 ≥ the floor. Two defects
  compound: the wrong region (H17's disease) and an ink
  definition that cannot tell matte from print.

### 1.7 G — final_gates.py, spec loading, limits, cues

- final_gates.load_spec (:66) is final_gates' OWN copy
  (schema check + group presence + Batch-14 media key
  hard-read). Ten tools reference tal-deliverable-spec
  (check_render, determinism_check, final_gates,
  flash_check, pixel_oracle, small_speaker_check,
  still_preflight, validate_shotlist, window_gates,
  word_sync_audit) — each loads the spec its own way.
  NONE validates VALUES: Python's json accepts NaN /
  Infinity / -Infinity literals by default and duplicate
  keys silently (last wins) — a spec carrying either loads
  everywhere (Hark medium CONFIRMED by code reading; the
  fixture proves it per consumer).
- box_walk (:99) returns top-level order + moov bytes
  CAPPED at 64 MiB; media_check (:250) tests
  `b"elst" in moov` — a substring scan: a title containing
  "elst" ("Kelston Road") trips it (false positive), an
  elst beyond the cap is missed (false negative). The
  walk itself: a top-level box size in 1..7 (and ≠ the
  size==1 largesize / size==0 sentinels) makes
  `fh.seek(size − hdr, 1)` seek BACKWARD — an infinite
  loop on a crafted file (GPT F11 converges). GPT F2's
  framing (the gate refuses every real master) is NOT
  adopted: refusal of non-conforming masters is the
  design (grandfathering is a human disposition, Batch 13
  §8); its parity-via-elst structural point is item A.
- media_check (:132) takes the FIRST video and FIRST
  audio stream (`next(...)`); extra streams pass
  silently. fps comes from avg_frame_rate (Hark medium:
  a remux reads 29.788 — recorded, not in the brief's
  item G list; the fps leg's ±0.01 tolerance already
  fails such a file, so no separate fix is built).
- Planted-defect coverage gap CONFIRMED by suite census:
  the spec keys no suite mutates today — black, silence,
  audio bitrate floor, loudness band, true-peak ceiling —
  have no plant proving the key is wired to its gate.
- limits.json `ratchets.music_rel_db` (:283): recorded
  −13.83 with `tolerance_db: 1.5`; its own source note
  says the values "are enforced on the pilot branch as
  gates.music_approved_gap_rel_db /
  gates.music_ratio_tolerance_db" — historical. NO code
  reads `ratchets` (grep over tools/, src/*.mjs,
  scripts/: only the limits.mjs mirror carries it).
  small_speaker_check enforces the SPEC's music pair
  (−13.83 ± 1.0, OQ-10). The limits copy is dead AND
  disagrees (1.5 vs 1.0) — Hark low CONFIRMED.
- Cues: `episode_build.build_cue_spans` (:80) derives
  spans; the flush loop sets each span's end to the next
  span's start; `spans[0].span_start = 0.0` is FORCED
  (:146–153 area); the last span's end = total_end when
  the last sentence was emitted. `make_cues_main` (:258)
  writes captions.srt DIRECTLY from span_start/span_end —
  so the SRT inherits all three defects (Hark medium
  CONFIRMED): cue 1 starts at 0.0 against the sealed
  alignment, a cue holds through a long silence (its end
  is the next cue's start), and disordered atoms can
  produce zero/negative cues, with make_cues exiting OK.
  BUT `test_v211_batch9.py` (:136–156) PINS the span
  semantics deliberately: S1 span_start == 0.0, S1
  span_end == S2 span_start == 2.5, S5 span_end ==
  PROBE_TOTAL — the SPANS are a tiling record (Batch 9,
  Class J), a different contract from the SRT's cue times.
  The defect is that make_cues conflates them.
  `publication_step.validate_srt` (:41) with word_times
  expects each cue's [start, end] within
  TIMING_TOLERANCE_MS = 333 of the spoken span [first word
  start, last word end] — a contract the flush-built SRT
  violates after any pause > 333 ms. Two contracts, both
  enforced somewhere, mutually unsatisfiable: that is the
  reconciliation the brief orders.


### 1.8 §H addendum inventory (opencode report, coordinator
triage 2026-11-27; read BEFORE any §H code change)

Source: `runtime/v211-triage/redteam-opencode-triage.md`
(the coordinator verified each item against fe746c0; the
verdicts below are my own reads at the current tree,
which carries the §A–G work in progress — none of it
touches the §H surfaces except the shared spec loader).

- **H1 (F1) CONFIRMED.** render_chunks.py renders
  `project/src/data.json` (:1543) but the preflight gate
  (:1568–1603) compares ONLY `record["shotlist_sha256"]`
  against the shotlist file; `args.manifest` is never
  compared to `record["manifest_sha256"]` anywhere in the
  gate. package_render_inputs.py's samples record
  (:696–700) binds shotlist/pool/cues/manifest/pack —
  data.json is not among them. check_render compares
  manifest/shotlist shot-id SETS only. data.json is born
  in the project (prepped by the episode build), NOT
  derived by a named builder step from the shotlist —
  so the binding home is: still_preflight (which already
  lays out and packs THIS data) records the data.json
  hash in its record; the packager carries it; the
  render gate compares the project's actual data.json.
- **H2 (F15) CONFIRMED.** The preflight gate fires only
  `if args.shotlist and not (chunk or join_only or
  plan)` (:1568); the check_render runs at :2102 are
  gated `if args.shotlist and args.manifest`. A full
  invocation with --audio-master and no --shotlist
  renders + assembles with NO preflight and NO
  check_render.
- **H3 (F3) CONFIRMED.** Join packet-identity
  (:1199–1281): non-keyframe packets hash-compared;
  keyframe packets exempted on a UNIFORM SIZE DELTA
  only — payload bytes never compared. Ordering bug
  also present: `packet_hashes` returns framemd5 in
  packet storage (dts) order while `packet_layout`
  sorts by pts — with B-frame reorder the flags/sizes
  zipped against the hashes are not the same packets.
- **H4 (F4) CONFIRMED by code.** face_overlap
  occluders_for (:1001–1013) maps a doc-camera occluder
  bbox through `occ["chain"]` = the doc chain, whose
  at() maps RAW PAGE coords → screen (crop-fit ∘
  camera). But the band element's bbox lives in VIEW
  coordinates: templates.tsx:532–546 positions the band
  INSIDE the doc div by ((band.bbox − doc.bbox) /
  doc.bbox) — the band rides the camera transform from
  the view's base space; layout.mjs:2148 says the same
  ("band coordinates are read in the cropped view's
  coordinates"). The correct map is camera-only:
  screen = C + z·(b − O). Numeric repro executed in
  the fixture phase (§5H, receipt kept).
- **H5 (F7.1/F7.3) CONFIRMED.** run_rollup.py:160
  `if rec.get("record_sha256"):` — null/empty skips the
  self-hash check entirely. stage_of (:172–175) derives
  the stage from task_id ONLY when kind == "stage"; an
  `episode/stage`-shaped task_id under kind "batch"
  groups under "batch" and leaves its stage line.
  F7.2 is REFUTED on the current tree (Batch 14 item B;
  the coordinator's triage records it; not rebuilt).
- **H6 (F8/F9/F14) CONFIRMED.** Sections F (:1280) and
  G (:1345) read doc.zoom — item F's effective-camera
  helper covers A, F AND G (one fix). Section A's
  safe-margin literals (:683–688: 20·s side/top, 44·s /
  40·s bottom) are weaker than limits.json `global`
  (safe_margin_x_frac 0.033 → 63.4 px @1920,
  top 0.044 → 47.5 px @1080, bottom 0.052 → 56.2 px) —
  and section A ALREADY reads those shared values for
  doc elements at :762–764; only the text-element
  literals are stale. Section C (:1068–1087) carries
  the 2026-11-23 recalibration (dark midpoint accepted
  for a text-only shot when every element passed its
  section-B probe) while DELIVERABLE-SPEC.md states the
  unconditional FAIL — spec text is the stale side.
- **H7 (F11) CONFIRMED.** pixel_oracle.band_verdict
  (:236) has NO production consumer (grep: definition
  only); check_render section D (:1181) calls
  measure_band only — the painted band's containment
  of the spoken lines' ink is derived at construction
  (Batch 8) but never asserted on the rendered pixels.
- **H8 (F12/F13) CONFIRMED.** publication_step
  validate_srt TIMING_TOLERANCE_MS = 333 vs the
  ratified ±100 ms construction bound (OQ-11).
  deliverable_spec.load_spec asserts the schema marker
  + core groups but never the spec `version`. The
  shipped spec's mutation coverage (Batch 13/14/15-G2)
  never mutates media.faststart / edit_list_allowed,
  flash.*, music.*, word_sync, first_reveal or
  determinism keys. PROBE_RULES (check_render.py:178)
  and small_speaker_check's secondary criteria
  (:230–238: band_loss ≥ −6, mono ≥ −3, corr > 0.3,
  recovery ≥ 0.90) are verdict values living in code.
  final_gates media_check never probes
  sample_aspect_ratio.
- **H9 (A2) CONFIRMED.** layout.mjs
  buildTimeBreakdown (:1893–1899): each rect's x and w
  are round2'd INDEPENDENTLY off an unrounded running
  x — neighbours can gap/overlap by up to 0.01 px and
  the CLEARANCE_DUST (0.01, :894) guard then treats
  valid splits as violations (Hark: 24 of 4,851 valid
  3-way splits throw). Fix per the brief: derive
  x_{k+1} = round2(x_k + w_k) from the ROUNDED
  predecessor, so neighbours share one edge exactly.

## 2. Baseline (recorded BEFORE any code change)

COMPLETE (2026-11-27 ~16:2x EST; the sweep's own
post-mortem is PM-B15-1 in §6 — the VM reboot at 15:17
killed the first launch at 23 lines, the resumed harness
finished the rest; the 23 pre-reboot lines stand as
recorded). Signature, `runtime/v211-batch15-work/
baseline/summary.txt` + one log per suite beside it:

- **71 suite lines: 65 rc=0, 6 rc=1.**
- The six reds are EXACTLY the known py3.12 environment
  reds, identical to the Batch 14 post-sweep signature:
  `test_v211_batch6`, `asset_mix_negative_tests`,
  `fix3_face_negative_tests`, `preflight_negative_tests`,
  `v27_negative_tests`, `window_gates_negative_tests`
  (cv2/environment class; `py313-test_v211_batch6` is
  rc=0 — the same suite green under its proper
  interpreter, confirming the class).
- `text_scan_negative_tests` rc=0 — the platform's
  os-intent replay restored tesseract after the reboot,
  so NO environment adjudication is needed for it.
- Corpus pre-run (§5 method): the check grid and the
  verify grid reproduce the pre-merge replay EXACTLY
  (E1, E3–E8 check OK; E9 text_lock FAIL; E10 text_lock +
  scene_sample + final_package FAIL; LAB text_lock +
  scene_sample FAIL, final_package missing; verify
  refusals exactly: E1 final_package; E6 full_render +
  final_package; E9 voice; E10 voice + full_render; LAB
  voice + full_render). Receipts in
  `runtime/v211-batch15-work/corpus-pre/`.

No deviation from the expected signature — nothing to
adjudicate. The first code change happens only after
this section was written (PM-B12-1 honoured across the
reboot via PM-B15-1's resume remedy).

## 3. Design

### 3.1 A — the deliverable gate + R-B13-1 as a blocker

Three moves, one per layer of the defect (the mux
manufactures it, no gate reads the product, no consumer
binds the verdict):

(a) **The join PRODUCES the ruling's container.**
`assemble_final`'s mux gains `+faststart`. The audio head
trim is baked into the samples: the master is decoded to
PCM honouring its own edit list (sample 0 of the decode =
timeline 0 — the 6000-sample trim is applied by the
decode, not carried as an elst), the PCM is cut/padded to
the exact sample count the video timeline implies, and it
is encoded ONCE to AAC-LC 48 kHz mono (256k setting —
PM-B13-3 measured the 192k setting under-spending at
~189 kbps on programme-like material; the spec floor is
192 kbps on the delivered file). This replaces Batch 11's
streamhash-identity audio proof for the ASSEMBLED file:
a re-encode cannot be streamhash-identical, so the
assembly's audio proof becomes the offset proof in (b)
plus the media leg's bitrate/profile checks. Recorded as
CE-B15-A1: the Batch 11 "join must never re-encode the
continuous audio master" speed-round note is deliberately
revisited for the DELIVERABLE mux only, under the brief's
explicit instruction — chunk rendering and the join's
video path still never re-encode; the one AAC generation
is the price of a container with no edit list, and the
offset proof is the replacement guarantee. Whether ffmpeg
writes a priming elst on the encode, and the exact
residual offset of each candidate recipe, is MEASURED at
fixture time (recipes R1–R3 in the build notes; the
chosen recipe and its measured numbers are recorded in
§6). If the encode carries a priming edit list, the
recipe compensates at the PCM stage (pre-roll feed) —
the delivered file must box-parse with NO elst (§3.7's
parser is the judge), not merely pass a substring scan.

(b) **The offset proof (Batch 14 §7.6, binding).**
final_gates gains a `sync_offset` leg, run when
`--audio-master` is supplied: decode the delivered file's
audio and the master's audio to PCM (mono 48 kHz, edit
lists honoured on both), cross-correlate (FFT) over
windows (head, middle, tail), report the lag in samples
and ms. Bound: the spec's existing av_parity tolerance
(0.050 s) — the offset IS a component of A/V parity,
measured directly instead of inferred from durations; no
new spec key is minted (a new key would ripple through
Batch 13/14's exact-key-set fixtures for no added
discrimination: the plant is 125 ms, the tolerance is
50 ms, a conforming encode measures ≈0). av_parity
(duration comparison) stays as-is; the offset leg is
strictly stronger where it runs and the fixture proves
the separation (the plant passes av_parity, fails
sync_offset).

(c) **The gate runs on the product, and the verdict is
bound.** In render_chunks main, whenever assembly ran
(`--audio-master` given), final_gates runs on
`out/final.mp4` with --plan-frames = the plan's total
frames and --audio-master = the master; the gate entry
("final_gates:final") records the verdict, the
spec_sha256 (Batch 14 pattern) AND final.mp4's SHA-256.
A FAIL verdict fails the join (nonzero exit). The legacy
single-segment branch is kept only for the no-assembly
mode (the D3 harness shape) and never double-runs when
assembly occurred. render.yml: the dead FINAL_SEG read is
removed; a verdict step runs after the join — when
out/final.mp4 exists, the run record must carry a PASS
final_gates:final entry bound to that file, else the job
fails; the finished film uploads in its own step WITHOUT
`if: always()` and only after the verdict step, while the
segments/records upload keeps `if: always()` (شورا
synthesis-decision-2 preservation is about segments, the
E8 failure mode — the film is not a segment). Seal side:
the full_render binding in episode_state refuses to seal
(or verify) a full_render entry whose bound run record
carries no PASS final_gates verdict for the exact
final.mp4 hash the entry binds — inside Batch 10's
two-act contract (upload stays viewing-only;
set-visibility keeps trusting the seal, and the seal now
has something to trust). The exact binding field is read
from E10's sealed full_render record shape at fixture
time and recorded in §6; shipped records predate the
verdict field and are adjudicated by the corpus grid
(§3.2's floor applies ONLY where the brief names it —
if binding the verdict would re-open a shipped seal, it
is a BLOCKER for the coordinator, not a silent delta).

### 3.2 B — seal era + receipt integrity

One principle, applied four times: **on a governed entry,
era is a fact about the entry's governance, not a claim
the bound record makes about itself.**

- **C2 (the seal date is the clock's, not the caller's).**
  `record_stage`: sealed_on at first seal is ALWAYS the
  real UTC now; `--date` remains the declared production
  date (entry['date']) and nothing else. The branch that
  mints sealed_on from --date is deleted. Stored seals on
  existing records are untouched (record_stage preserves
  an existing entry's sealed_on), so shipped records
  cannot move; the backfill register then polices
  declared-vs-seal gaps as designed. The dirty-lock repro
  refuses at BOTH --dates because the entry is governed
  either way (its real seal is ≥ cutoff).
- **C3 + H13 (the era floor).** In `_d6_trust_errors`:
  (1) the window-gate RE-DERIVATION no longer sits inside
  `if isinstance(receipt, dict)` — gate verdicts are
  re-derived from the record's bound inputs whenever the
  record derives receipt-era by ANY signal (receipt,
  layers, narration key); the receipt dict remains
  required only for the tool/config staleness legs that
  genuinely read it. (2) The floor: when the ENTRY is
  governed and the bound preflight record derives NEITHER
  receipt-era NOR face-era, that is a FAIL (a new
  era-evidence failure class), not a BLOCKED — a FAIL is
  structurally outside override reach, which is what
  enforces the :2221 hard limit: an override can excuse
  `receipt_stripped` BLOCKEDs, but on a governed entry the
  stripped record no longer reaches the BLOCKED layer at
  all. The same floor covers the face era (H13): a
  governed entry's bound record that derives no face era
  FAILs rather than skipping the face block. Ungoverned
  entries keep Batch 02's recorded behaviour exactly
  (Batch-02 §3.1's indistinguishability limit is honoured
  where it actually holds).
- **H10 (markerless ≠ exempt).** `stage_rule_errors`: a
  record without the stage_rules marker is judged by the
  current rules whenever its own content/date evidence
  (declared date, seal date) places it at/after
  LEGACY_CUTOFF; the [] return survives only for records
  whose evidence genuinely predates the cutoff. Marker
  presence becomes one signal among the record's dates,
  never the whole test.
- **H11 (verify, don't trust).** `_packet_file_by_self_hash`
  recomputes each candidate's self-hash and requires
  recomputed == declared == want (a candidate whose
  declared record_sha256 does not recompute is not a
  match, and the mismatch is reported, not skipped
  silently). `_preflight_kind` derives kind from verified
  content first (the samples envelope structure of Batch
  02 §3.5 / the full-record structure); the declared
  `kind` field is used only when it agrees with the
  derivation — a kind-deleted samples record still
  derives 'samples' from its envelope, and a forged
  record whose content is a samples envelope cannot
  derive 'full' by declaring it.
- **H12 (the envelope binds the rendered shotlist).**
  The samples record gains `plan_shot_ids` +
  `pkg_shot_ids` as derivation evidence, written by the
  packager from its own derive_package_kind inputs.
  verify_inputs' samples branch takes plan_ids from the
  RECORD (cross-checked: packaged shotlist ids == pkg
  ids, pkg ⊊ plan) instead of deriving the plan from the
  packaged shotlist; where a preflight record is bound,
  the packaged shotlist's hash must equal the preflight
  record's bound shotlist_sha256 (the preflight ran over
  the rendered shotlist — that hash is the anchor the
  author cannot pad without forging the preflight record
  too). render_chunks' join re-derivation applies the
  same binding. Recorded residual (§8): a fully
  self-consistent forged packet (forged preflight +
  forged samples record) remains outside the mechanical
  net, as Batch 02 recorded for sibling chains — the fix
  removes the ONE-file pad, it does not claim forgery
  immunity.
- **H14 (the claim ledger is not a source).** X5's corpus
  excludes packet-root files matching the claim-ledger
  pattern; sources/, transcripts/, source-map.md and the
  research brief stay. The R5-#7/#28 tension is recorded:
  that fix cured an EMPTY corpus (case-sensitive globs
  matched nothing); it was never a ruling that the
  episode's own claims register verifies its own quotes.
  The ledger stays in the packet and stays hash-bound —
  it is simply not a quote source. Corpus grid adjudicates
  the shipped impact before this is accepted (§4,
  CE-B15-B5).

Corpus discipline: the Batch 02 / pre-merge-replay grid
(check per recorded stage + verify per supported
transition, packets E1, E3–E10, LAB) runs pre- and
post-change against this worktree; the pre-run is the
baseline and the post-run diff must be EMPTY outside
pre-registered CEs. Any shipped-seal re-opening stops the
item and is reported as a blocker (§8), per the brief.

### 3.3 C — join + input-hash completeness

- **H1 (the join compares).** --join-only no longer skips
  enumeration: it enumerates and computes each plan item's
  current input hash, and for every chunk whose evidence
  carries an input_hash (post-W2 records), compares —
  mismatch refuses the join, naming the chunk. Pre-W2
  evidence (no input_hash) stays join-valid and never
  cache-valid, exactly as Batch 12 recorded (inventory
  found no reason to move it). The "join derives nothing"
  comment is replaced by the true statement: the join
  derives the input hash for comparison only and renders
  nothing.
- **H2 (symlinks are content).** enumerate_inputs walks
  with os.walk(followlinks=True) and a visited
  (st_dev, st_ino) directory set (a cyclic symlink cannot
  loop the walk; a genuinely duplicated directory is
  hashed once, at its first path — recorded in the walk's
  contract). A change inside a symlinked dir changes the
  category hash.
- **Enumeration gaps (hash what the render reads).**
  (i) The data category becomes: canonical sha of
  {segment record, fps, sha256 of EVERY data.json file
  enumeration carves out of src/**}. Hashing the whole
  file into every chunk is the conservative superset of
  the true dependency set (any template may read any
  episode-level key; a mechanical proof of a narrower set
  would have to track per-template reads through the
  bundle — the narrowing is not provable today, so the
  superset stands and is recorded as such). Any data.json
  change invalidates all chunks: correct, if coarse.
  (ii) The encoder/config category gains
  remotion.config.ts, tsconfig.json, pnpm-lock.yaml
  (whichever exist at the base).
  (iii) node_modules: MECHANISM = the lockfile hashes
  (package-lock.json + pnpm-lock.yaml now in the encoder
  category); installs in the render paths come from the
  lock (render.yml's install step and the box setup are
  lockfile installs — the evidence is recorded in §6).
  Hashing node_modules itself would hash the package
  manager's layout, not the render's inputs.
  (iv) .env + TZ/clock: MECHANISM = the child render
  process is spawned with a scrubbed, pinned environment
  (an explicit passthrough list + TZ=UTC), so neither a
  stray .env nor the host clock/locale is an input; the
  grep evidence on template clock reads is recorded in
  §6 either way. If the scrub proves incompatible with a
  suite's renderer stub, the fallback is a RECORDED
  exclusion with the env-key fingerprint (names only —
  values may be secrets) folded into the encoder
  category; the decision and its evidence land in §6.
- **H3 (clean-compare: wire the re-arm, name the caller).**
  Decision: WIRE, not retire — Batch 12 adopted
  clean-compare as W2's determinism control with a trimmed
  schedule and named its production adoption as a
  follow-up; deleting an adopted control in a fix batch
  because its caller is a later batch's work would
  contradict the recorded plan. The defect Hark proved is
  narrower than "wired into nothing": the re-arm trigger
  reads ONLY driver bytes, so a templates/limits/data
  change — exactly the changes determinism cares about —
  never re-arms it. Fix: the schedule state records the
  last clean-compare INPUT HASH SET (all six categories);
  due = forced OR any category hash differs from the
  recorded set OR count < CLEAN_COMPARE_PUBLISHES. The
  mode stays a distinct invocation (a clean rebuild of
  every chunk per render is not a packaging step), and
  CONTROL-PLAN's row is corrected to name the actual
  invocation contract (the render path's schedule check
  reports DUE in the run record — a due-but-not-run
  clean-compare is VISIBLE, not silent). If implementation
  shows the run-record reporting to be a new state machine
  in disguise, the fallback is formal retirement with the
  reason here + CONTROL-PLAN; §6 records which branch was
  taken and why.

### 3.4 D — roll-up population honesty

- **H20 (a started record).** dispatch_runner writes the
  tal-run-record to its final path BEFORE the step loop:
  run_id and started_at are fixed at attempt start; the
  started record carries outcome INCOMPLETE, no steps, and
  wall_s 0 with finished_at == started_at (it validates
  under run_rollup's rules as-is). The final write at
  outcome REPLACES the same file with the same run_id.
  A killed runner leaves the INCOMPLETE attempt-1 record:
  the roll-up counts the task (Batch 14's population rule
  does the rest — denominator yes, PASS no). The started
  record is a transient state of ONE file, never a second
  record; if a snapshot of it is ever filed beside the
  final record, E-6's same-run_id-different-content
  contradiction fires — that is the designed behaviour,
  recorded here so it is not later misread as a defect.
- **H21 (no silent attempt-1).** When --attempt is
  explicitly passed, today's rules stand (cause required
  > 1). When it is OMITTED, the runner derives: scan the
  record file's directory for existing records of the
  same task_id; none → attempt 1; some → attempt =
  max + 1, and the cause is the explicit --rerun-cause if
  given, else "superseded" when the artifact hash differs
  from the latest prior record's, else REFUSAL (exit 2,
  no record minted — a rerun of an unchanged artifact
  needs a named cause; deriving one would be inventing
  evidence). A refused derivation is not an attempt and
  leaves no record.
- **H22 (discovery is recursive and loud).**
  run_rollup discovers records with a recursive walk
  (case-insensitive .json suffix). Unparseable files were
  already rejected by name; with recursion they now
  SURFACE. Rejection/population naming uses the full path
  (same-named files in different directories are
  distinguishable).
- **Task identity.** Grouping, contradiction and
  population keys use a NORMALISED task_id (strip +
  collapse internal whitespace + casefold); the recorded
  literal is kept for display. Merging is the conservative
  direction for metric honesty: a merged pair can only
  create a contradiction or an INCOMPLETE, never hide an
  escape (a defect rerun merged into its task counts
  against that task's attempt-1). dispatch_runner refuses
  a task_id that is empty or differs from its stripped
  form (writers normalise at the source; the roll-up
  normalises at consumption because it reads many
  writers).

### 3.5 E — face gate

- **H15 (one orientation rule: transpose at ingest).**
  PIL readers transpose: still_preflight's sizing path
  uses ImageOps.exif_transpose before reading .size;
  bake_grade transposes the opened image before
  processing (its output then carries no orientation tag
  because the pixels ARE upright — verified by fixture).
  face_overlap's cv2 read is fixture-verified: if cv2
  applies orientation (Hark's claim), no change is needed
  and the verification is recorded; if it does not, the
  backing is transposed at the same ingest point. The
  rule everywhere: the pixels a reader reasons about are
  the pixels the renderer shows (Chrome applies EXIF
  orientation; the gate must judge the same image).
  Refusing Orientation≠1 was the brief's alternative;
  transposing is chosen because archival scans
  legitimately carry orientation tags and refusal would
  block real assets for a reader-side defect.
- **H16 (the denominator is the visible view).**
  `_evaluate_face` clips `vis` to the carrier's view rect
  — carrier bbox ∩ frame — whenever the carrier carries a
  bbox (DocPage's overflow:hidden view; a photo element's
  box is its view likewise); frame-only clipping remains
  the fallback for bbox-less carriers (older test
  harnesses). Both directions are fixtured: the
  25.9%-reads-as-12.95% pass must refuse, and a face whose
  box extends past the view with TRUE visible coverage
  under the limit must not false-FAIL.
- **resolution_limited (per-carrier, occluder-aware).**
  The check leaves the `if not faces:` branch: a carrier
  whose floor_native < NATIVE_DETECT_MIN_PX earns a
  resolution_limited INCOMPLETE reason whenever absence
  cannot be certified — no faces found (today's case,
  unchanged) OR any occluder overlaps the carrier's screen
  bbox in any of its frames (a sub-resolution face could
  hide under it, found faces elsewhere notwithstanding).
  DELIVERABLE-SPEC.md's face text is updated in the same
  commit so spec and code agree.

### 3.6 F — check_render record trust

One helper, three sections: the EFFECTIVE camera end
state of a doc element is cam.to when the element carries
cam, else zoom — with land_s = cam.land_s ?? zoom.land_s
?? duration (the renderer's own precedence in
templates.tsx). Section A asserts against the effective
end state (banded landing reconstruction and the
band-less centre test use (cam.to.cx, cam.to.cy,
cam.to.z) when cam drives; the "no push-in zoom" failure
becomes "no camera record (neither cam nor zoom)").
Section F's applicability and footprint use the same end
state. Section G's landed rect and land frame use it
too, and G's ink definition excludes the matte: ink =
pixels with luma < 110 that are NOT within Chebyshev
distance 8 of the matte colour (14,13,11) — print black
on a scan sits measurably off that warm-black point, and
the region (now the true landed page) should contain no
matte at all; the exclusion is the belt to the camera
fix's braces, and both are fixtured (blank cream page on
golden pull-out geometry refuses; a matte-filled region
reads ink 0; a real text page still passes).

### 3.7 G — spec + misc mediums

- **One shared spec loader.** NEW
  `tools/deliverable_spec.py`: load_spec(path) — strict
  JSON (object_pairs_hook rejects duplicate keys at any
  depth; parse_constant rejects NaN/±Infinity), a
  finite-number walk over every numeric leaf, the schema
  check, required-group presence, and the media key-set
  hard-read (the superset of final_gates' current loader).
  Every consumer that loads the spec FROM A FILE migrates
  to it (final_gates, flash_check, small_speaker_check,
  determinism_check, still_preflight, check_render,
  word_sync_audit, validate_shotlist, pixel_oracle — the
  exact per-tool surface is recorded in §6); consumers
  that receive a parsed doc keep that path. Per-tool
  re-exports survive where suites import them
  (final_gates.load_spec becomes an alias). A spec that
  loaded before and carries a duplicate key or a
  non-finite leaf now fails closed EVERYWHERE — the
  shipped spec is clean, so no production verdict moves.
- **Planted-defect fixtures for the unmutated keys**
  (black, silence, audio bitrate floor, loudness band,
  true-peak ceiling): for each, a defective synthetic
  master (Batch 13 PM-B13-1/3 recipes) FAILS its leg
  under the shipped spec and PASSES that leg under a
  spec copy with only that key loosened — proving the key
  is wired, in both directions. These plants are the
  re-check's per-field sweep seeds.
- **limits ratchet.** `ratchets.music_rel_db` is removed
  from limits.json (and limits.mjs regenerated by the
  sync tool): the music REL value's one home is the
  deliverable spec (OQ-10, Batch 13). The ratchets _note
  is amended to record the move, so the mechanism's
  history survives the dead copy.
- **Cues: spans tile, cues speak.** build_cue_spans keeps
  its Batch-9 span semantics byte-identical (the tiling
  contract other machinery binds) and additionally
  records each span's SPOKEN bounds (cue_start = first
  matched atom's start, cue_end = last matched atom's
  end). make_cues writes the SRT from the spoken bounds:
  cue 1 starts at its first atom, no cue holds through
  silence, and a span whose spoken bounds are degenerate
  (cue_end ≤ cue_start — disordered/degenerate atoms)
  joins the INCOMPLETE list with its reason and is not
  emitted as a cue (make_cues exits INCOMPLETE, never OK
  over a zero/negative cue). validate_srt's contract is
  then the same contract: a cue's times ARE its
  sentence's spoken span, checked at ±333 ms against the
  timing record. Both files' docstrings record the one
  contract; DELIVERABLE-SPEC.md's caption construction
  row is checked and corrected if it says otherwise.
- **final_gates box parsing.** box_walk gains size sanity
  (a size in 1..7 that is not a sentinel fails the walk
  closed — no backward seek, no loop) and media_check's
  elst leg is replaced by a recursive box PARSE of the
  moov: children are walked by their headers to bounded
  depth; an `elst` BOX (a header at a box boundary inside
  an edts) is the only trigger — text containing "elst"
  is not a box. The moov is read in full; a moov too large
  to read fails closed ("too large to verify") instead of
  scanning a prefix. The "Kelston Road" title plant and a
  large-moov plant are the fixtures.
- **Extra streams.** media_check counts streams by type:
  anything other than exactly one video + one audio
  stream fails, naming the extras; the total stream count
  is recorded in the measurements.

### 3.8 Refinements settled during fixture construction

Recorded before the RED run; each was forced by a
concrete read or measurement during §§1–5 work.

- **A3's cutoff mechanism.** `LIBRARY_RELEASES` gains the
  row `'2.11': '2026-11-28'` (this build's landing date)
  and the seal binding keys on
  `FINAL_GATES_FROM = release_date('2.11')` — the
  PROOF_FROM house pattern. Entries first-sealed before
  2026-11-28 (E10's shape, 2026-11-26) carry no verdict
  and are untouched; the fixture seals at 2026-12-01
  (bound) and 2026-11-26 (exempt), robust to any landing
  date inside that window.
- **B floors (C3/B2/B7), final form.** Two FAIL-level
  floors inside `_d6_trust_errors` (FAILs are outside
  override reach by construction): (i) **era-evidence
  floor** — on a governed entry (the only kind
  `_d6_machine_errors` serves), a bound record that
  proves NO era in either direction FAILs: not
  receipt-era by content, and no positive pre-receipt
  evidence either (a `version` stamp parsing below 2.7 —
  E9's v2.2 record carries exactly that; the current
  writer always emits receipt-era content, so a
  content-free record under a governed seal is a strip,
  not a legacy artifact). (ii) **face floor** — a
  receipt-era record that is not face-era FAILs when its
  writer is a face-era writer: `version` ≥ 2.10, or no
  version at all (the current writer stamps none and
  always emits face content); a 2.7 ≤ version < 2.10
  writer (the LAB's exact shape) is exempt. The
  restamp-to-2.9 escape is the forged-legacy-identity
  residual, recorded in §8 — the same recorded limit as
  Batch 02 §3.1, not a new hole. The re-derivation
  itself is HOISTED out of the receipt-dict branch: it
  runs whenever the record is receipt-era and its inputs
  are bound, receipt or no receipt (C3's structural
  core). Corpus inertness is proven by the §2 pre-run
  shapes: E9 pre-receipt-evidenced, LAB 2.7-exempt, E10
  face-complete.
- **H10's line is GOVERNANCE_CUTOFF, not LEGACY_CUTOFF.**
  The markerless corpus records are E3 (seals
  2026-11-19), E4 (≤ 2026-11-20) and E5 (2026-11-20) —
  a LEGACY_CUTOFF (2026-11-20) line with the waiver
  clause's ≥ semantics would judge E5 (and parts of E4)
  by current rules and re-open shipped seals: the
  brief's corpus stop rule outranks its parenthetical.
  The operative sentence — "a record created under the
  current library is judged by current rules" — is
  fully served by the governance line: a markerless
  record carrying any entry dated/sealed on/after
  2026-11-24 cannot be a pre-marker artifact (the marker
  predates governance; E1's 2026-11-20 record already
  carries it). Markerless + all entries pre-governance
  keeps the legacy path, waiver clause included.
- **H12's anchor is the packaged manifest.** The
  package already carries `gates/manifest.json` — the
  render pipeline's own plan document, built from the
  same spans as the shotlist. The samples plan envelope
  derives from the MANIFEST's shot ids wherever a
  manifest is bound (packager: `--shotlist` ids must
  equal the `--manifest` ids or packaging refuses;
  verify/join/episode_state derivations prefer the
  manifest bound by hash), and the samples record gains
  `plan_shot_ids` + `pkg_shot_ids` so every downstream
  re-derivation cross-checks the record against both
  files. Where no manifest is bound, today's
  shotlist-based derivation stands (the Batch-2 lab
  shape) — the residual is a fully self-consistent
  forged packet, §8.
- **C1's evidence generation marker.** Chunk evidence
  written by this build carries `evidence_version: 2`.
  The join compares recomputed input hashes against
  version-2 evidence; pre-Batch-15 evidence (version 1 /
  unmarked) stays join-valid without the input compare —
  the Batch-12 pre-W2 pattern extended one generation,
  exactly as CE-B15-C1 anticipated. It is never
  cache-valid (carry always required version-current
  hashes, unchanged).
- **A1's assembly recipe (measured, §1).** Decode the
  master honouring its elst → PCM (length L, the
  timeline); encode the PCM to raw ADTS (AAC-LC 256k);
  drop ADTS frame 0 (the priming frame — what remains
  presents exactly L samples when L is frame-aligned,
  ≤ 1023 samples of tail pad otherwise, inside the
  parity bound); mux video (stream copy,
  `-output_ts_offset` = −(the joined video's measured
  start_time), proven framemd5-identical) + baked audio
  by copy with `-use_editlist 0 -movflags +faststart`.
  The delivered file therefore carries no edts on either
  track; the assembly's streamhash-identity entry is
  replaced by a bake entry (sample counts) and the
  final_gates run on the product (which carries the
  sync_offset proof, §3.1b).


### 3.9 §H design

- **H1:** one home for the data.json binding —
  still_preflight's record gains `data_sha256` (the
  project data.json it laid out and packed; the record
  already binds the shotlist the same way). The render
  gate (render_chunks, full-render branch) refuses
  when the record's data_sha256 does not equal the
  project's actual src/data.json hash, and when
  --manifest is given its hash must equal the record's
  manifest_sha256 when the record carries one. The
  packager's samples record also gains data_sha256
  (carried from the project it packages) so the sealed
  packet names it. Legacy records without data_sha256:
  the gate keeps today's behaviour (the Batch-12
  pre-W2 pattern — a missing binding on an old record
  is tolerated, a PRESENT binding that mismatches
  refuses); current still_preflight always writes it.
- **H2:** an ASSEMBLY invocation (--audio-master —
  the only invocation that produces a deliverable;
  not --chunk / --join-only / --plan / --clean-
  compare) REQUIRES --shotlist, --manifest and
  --preflight-record; missing any refuses before
  enumeration. Scope refinement, recorded: the brief's
  fixture is exactly the assembly shape
  (`--audio-master m.wav` rendering a deliverable),
  and the no-assembly full path is the library's own
  recorded test/repair vehicle (render_chunks' own
  comment at the gate: mechanics modes stay usable
  "for repairs and for the library's own
  fake-remotion tests"; Batches 12/15's suites drive
  it so) — a segments-only run produces no
  deliverable and nothing publishable. The
  check_render invocations lose their silent-skip
  shape on the assembly path: shotlist + manifest
  are guaranteed present there, so they always run.
- **H3:** keyframe payloads bind by NORMALISED hash:
  packet hashes are computed over a stream copy passed
  through ffmpeg's filter_units bitstream filter
  dropping SPS/PPS NAL units (types 7, 8) — the
  re-homed parameter sets are exactly those units, so
  the honest join's keyframes hash EQUAL after
  normalisation while a payload flip anywhere in the
  packet changes the hash. Ordering aligned:
  packet_hashes reorders its framemd5 list into PTS
  order using the ffprobe packet table (storage order
  = framemd5 order; both read the same file), so
  hashes, sizes and keyframe flags index the same
  packet. The uniform-delta model is retired; the
  entry text names the normalised-payload proof.
  Fallback if filter_units is unavailable on this
  ffmpeg: fail closed (proof FAILs naming the filter),
  never silently back to the size-delta exemption.
- **H4:** the doc chain gains a camera-only map
  (cam_at: (z, z, cx − z·ox, cy − z·oy)); occluders_for
  maps doc-camera bboxes through cam_at, NOT the full
  raw→screen chain. A doc-camera occluder whose chain
  offers no camera map is a FaceDataError (fail
  closed). The carrier (face) derivation is untouched
  — faces ARE in raw page coords.
- **H5:** run_rollup validation: a record whose
  record_sha256 is missing/null/empty is REJECTED by
  name (the writer always writes one). stage_of
  derives the stage from an `episode/stage`-shaped
  task_id regardless of kind; a kind that contradicts
  the derived stage shape is not itself an error — the
  stage line follows the task_id (the record's own
  claim about its identity outranks its filing kind).
- **H6:** (1) item F's helper covers F and G too
  (already the §3.6 shape). (2) Section A's text
  safe-margins read limits.json `global`
  (safe_margin_x_frac / top / bottom) — the same
  values the doc branch already uses; the credit
  bottom exception keeps its designed shape: the
  credit's floor is the shared bottom margin MINUS
  the recorded credit-zone allowance is NOT invented —
  the credit tests against the shared bottom value
  like every other text (the old 40·s literal was
  weaker, never a designed exemption from the shared
  geometry; the credit-zone reservation is section
  A's separate rect test, untouched). (3)
  DELIVERABLE-SPEC.md's section-C row is corrected to
  the recalibrated rule (dark midpoint FAILs UNLESS
  the shot is text-only AND every element passed its
  section-B probe in the same run); code unchanged
  unless a fixture shows the exception wider than
  that statement.
- **H7:** section D wires band_verdict: for each
  banded DocPage shot, the painted band (frame WITH
  the band minus the no-band reference, as
  measure_band already extracts) must CONTAIN the
  spoken lines' ink bounds (pixel_oracle.ink_lines on
  the reference page region) expanded by the spec's
  highlight margin — a containment failure is a
  section-D FAIL naming the shot and the shortfall.
  Where the reference still or the ink measurement is
  unavailable the section records INCOMPLETE, never a
  silent pass.
- **H8:** (1) validate_srt's tolerance becomes
  100 ms (TIMING_TOLERANCE_MS = 100, the OQ-11
  construction bound); item G4's one-contract fixture
  is re-pinned at 100 ms. (2) load_spec asserts
  doc["version"] == 1 (the current schema version);
  a missing or different version is a load failure in
  every consumer through the one loader. (3) The
  mutation-plant list extends to media.faststart,
  media.edit_list_allowed, flash.*, music.*,
  word_sync, first_reveal and determinism keys — each
  planted in the §5H fixtures against its owning gate.
  (4) PROBE_RULES and small_speaker_check's secondary
  criteria MOVE into the spec (new groups
  `probe_rules` and `small_speaker` in
  deliverable-spec.json + DELIVERABLE-SPEC.md rows);
  consumers read them through the shared loader with
  the shipped values identical to today's literals —
  they are verdict values (they decide PASS/FAIL on
  rendered pixels/audio), not construction constants.
  (5) media_check probes sample_aspect_ratio and
  asserts "1:1" (an absent/N/A SAR on a video stream
  FAILs named — the deliverable is authored square-
  pixel; every honest encode in the corpus writes
  1:1).
- **H9:** buildTimeBreakdown derives each rect's x
  from the previous rect's ROUNDED x + w
  (x_{k+1} = round2(x_k + w_k)); the last rect's right
  edge is NOT forced (the totals invariant already
  binds the sum). The dust guard is untouched — with
  shared edges, valid splits produce zero dust and
  the guard fires only on real overlaps.

## 4. Pre-registered changed expectations (CE list)

Any verdict/metric/exit moving outside this list is a
defect until adjudicated here with evidence.

- **CE-B15-A1** (deliberate contract change): the
  assembled final.mp4's audio is ONE AAC re-encode of the
  edit-list-honoured decode, not a stream copy; Batch 11's
  streamhash-identity assembly proof is replaced by the
  sync_offset leg + media legs on the assembled file.
  Batch 11/14 suite expectations that assert stream-copy
  assembly or the lone-segment D3 gate outcome (verdict
  FAIL on the segment's audio legs) move ONLY as recorded
  in §7.2 with the new expected values.
- **CE-B15-A2**: render_chunks run records on the assembly
  path gain a "final_gates:final" gate entry (verdict +
  spec_sha256 + final.mp4 SHA-256); a FAIL entry fails the
  join exit. Records on non-assembly paths are unchanged.
- **CE-B15-A3**: render.yml — FINAL_SEG read removed; a
  verdict step + a non-always() final-film upload step
  added; the segments upload is byte-identical in
  behaviour. Both render.yml copies stay byte-identical
  to each other.
- **CE-B15-B1**: record_stage on a NEW entry writes
  sealed_on = real UTC now regardless of --date. No
  existing record's stored seal changes; the corpus grid
  (§3.2) must diff EMPTY outside CE-B15-B5.
- **CE-B15-B2**: on a GOVERNED entry, a bound preflight
  record deriving neither receipt-era nor face-era now
  FAILs (was: silent binding-level pass / override-
  excusable BLOCKED). Ungoverned entries: no movement.
- **CE-B15-B3**: markerless records with content/date
  evidence ≥ LEGACY_CUTOFF are judged by current stage
  rules (was: []). Records genuinely predating the cutoff:
  no movement.
- **CE-B15-B4**: a packet candidate whose declared
  record_sha256 does not recompute is no longer a
  self-hash match (was: declared value trusted). E10's
  path-3 resolution must still resolve (its declared hash
  recomputes — corpus grid is the judge).
- **CE-B15-B5** (corpus-watched): X5's corpus excludes the
  claim ledger. If any shipped/lab text_lock verdict moves
  because a quote's ONLY corpus occurrence was the claim
  ledger, that is a BLOCKER (§8), not an accepted delta —
  pre-registered here so the grid's verdict is mechanical.
- **CE-B15-B6**: samples records gain plan_shot_ids +
  pkg_shot_ids; verify/join bind the plan from the record
  (+ preflight shotlist hash where bound). Pre-Batch-15
  samples records (no id lists) verify by the legacy
  derivation ONLY for ungoverned/legacy packets as the
  corpus grid shows; a governed packet's record without
  the lists is refused (named in §6 if the code takes this
  branch — decided at implementation against the corpus).
- **CE-B15-C1**: chunk input hashes CHANGE VALUES (data
  category widened; encoder category widened). Every
  pre-Batch-15 chunk evidence record's input_hash
  therefore mismatches the recomputed hash: such chunks
  are cache-invalid (re-render) and, on the join path,
  would refuse — the join comparison applies the Batch 12
  rule by ANALOGY: an evidence record written by a
  pre-Batch-15 library version is join-valid (its
  chunk-content proofs still verify) but never
  cache-valid; the input-hash comparison binds only
  evidence whose recorded hash was computed by the
  CURRENT enumeration. The version marker that
  distinguishes them is recorded in §6. (This is the
  H1/pre-W2 rule extended one generation, not a new
  exemption shape.)
- **CE-B15-C2**: clean-compare's due test reads the
  six-category input hash set (was: driver bytes + count).
  Its schedule/count semantics otherwise unchanged.
- **CE-B15-D1**: dispatch_runner writes its record file
  twice (started, then final) with one run_id; a
  mid-loop kill leaves an INCOMPLETE attempt-1 record
  where NO record existed before. Roll-up populations
  containing such a record count the task (denominator),
  where the task was previously invisible.
- **CE-B15-D2**: dispatch_runner with --attempt omitted
  and prior same-task records present derives attempt =
  max + 1 (was: silently 1) and may REFUSE (exit 2, no
  record) where it previously minted an attempt-1.
- **CE-B15-D3**: run_rollup discovers records recursively;
  populations grow to include nested records (the filed
  round-end figures were computed on flat sets and are
  NOT recomputed by this batch — the change is to
  discovery, recorded so a future nested population is not
  misread as a regression). Rejection/population naming
  uses full paths.
- **CE-B15-D4**: roll-up grouping keys are normalised
  task_ids; two records whose ids differ only by
  case/whitespace now group (and, at the same attempt,
  contradict) where they previously formed two tasks.
- **CE-B15-E1**: still_preflight sizing and bake_grade
  outputs change for EXIF Orientation≠1 assets ONLY
  (transposed pixels/dims). Orientation=1 assets:
  byte-identical behaviour.
- **CE-B15-E2**: face coverage denominators shrink to the
  visible view where a carrier bbox exists; a face
  verdict can move PASS → FAIL (the H16 direction) on
  DocPage carriers whose derived box extends past the
  view. No shipped episode re-opens (Batch 6 rule); the
  movement is fixtured synthetically.
- **CE-B15-E3**: a carrier with floor_native below the
  detectability floor AND occluder overlap now yields a
  resolution_limited INCOMPLETE where it previously
  passed silently when other faces were found.
- **CE-B15-F1**: check_render sections A/F/G assert
  against cam.to on cam-bearing doc elements (was:
  doc.zoom). Golden manifests whose cam and zoom agree
  (push-in) must not move; pull-out/pan manifests may
  move in EITHER direction (a false PASS becomes a FAIL —
  H17; a false FAIL on the zoom geometry becomes a PASS).
- **CE-B15-F2**: section G ink fractions drop by the
  matte-coloured share of the region (matte excluded);
  real text pages keep a wide margin over the floor
  (calibration 0.10–0.28 vs floor in §6).
- **CE-B15-G1**: spec files carrying duplicate keys or
  non-finite numeric leaves fail to load in EVERY consumer
  (was: loaded silently). The shipped spec is clean; no
  production verdict moves.
- **CE-B15-G2**: limits.json loses ratchets.music_rel_db;
  limits.mjs regenerated. Suites asserting the limits
  gates block are unaffected (the ratchets block is not
  the gates block); any suite asserting the ratchet's
  presence moves ONLY as recorded in §7.2.
- **CE-B15-G3**: make_cues' SRT cue times change from
  tiling spans to spoken bounds (cue 1 start = first atom,
  cue ends = last atom ends; gaps of silence carry no
  caption). cues.json spans are byte-identical; spans gain
  cue_start/cue_end fields. Batch 9's span fixtures must
  NOT move.
- **CE-B15-G4**: final_gates media leg — an elst SUBSTRING
  inside a title no longer fails a file (was: false
  positive); a real elst box anywhere under moov still
  fails, including beyond 64 MiB into the moov (was:
  missed). A file with extra video/audio streams now
  FAILs media (was: passed).
- **CE-B15-NONE**: flash_check is NOT touched; the E9/E10
  shipped-master flash evidence (Batch 14 §7.4: E9 17134
  frames / 16 flashes FLASH PASS; E10 16873 / 20 FLASH
  PASS) must reproduce unchanged. Any movement is a
  defect, full stop.

- **CE-B15-H1**: still_preflight records gain
  data_sha256; samples package records gain
  data_sha256; a full render whose project data.json
  differs from the bound record's data_sha256 refuses
  (was: renders). Records predating the field keep
  today's behaviour.
- **CE-B15-H2**: an assembly invocation
  (--audio-master) without --shotlist / --manifest /
  --preflight-record refuses (was: renders + assembles
  ungated). Segments-only mechanics runs are unchanged.
- **CE-B15-H3**: join packet-identity entry text and
  mechanism change (normalised payload hashes, PTS
  order); the honest join (incl. the E10 replay
  packet) still PASSes; a keyframe payload flip now
  FAILs (was: PASS).
- **CE-B15-H4**: doc-camera occluder boxes move to
  their true painted positions; face verdicts on
  banded DocPages with kx ≠ 1 can move in EITHER
  direction (a false PASS becomes a FAIL — the
  report's repro; a false FAIL becomes a PASS).
  Synthetic fixtures only; no shipped episode
  re-opens.
- **CE-B15-H5**: run_rollup rejects null/empty
  record_sha256 records by name (was: accepted
  unverified); stage lines follow episode/stage
  task_id shape under any kind.
- **CE-B15-H6**: section A text safe-margins rise to
  the shared limits.json global values (63.4 / 47.5 /
  56.2 px at 1080p scale vs 20 / 20 / 44 literals);
  manifests with text inside the old literal band but
  outside the shared margin now FAIL section A.
  DELIVERABLE-SPEC.md's section-C text changes (doc
  only); section C verdicts do not move.
- **CE-B15-H7**: section D gains the containment
  assertion; a banded shot whose painted band does
  not contain the spoken ink now FAILs section D
  (was: PASS when the band merely existed).
- **CE-B15-H8**: validate_srt tolerance 333 → 100 ms
  (a cue 300 ms off now FAILs; the Batch 15 G4
  contract fixture re-pins); spec gains probe_rules +
  small_speaker groups with today's literal values
  (no verdict moves on honest inputs); load_spec
  refuses a spec whose version ≠ 1; media_check
  FAILs a non-1:1 SAR.
- **CE-B15-H9**: TimeBreakdown rect x/w values change
  by ≤ 0.01 px (shared edges); valid splits stop
  tripping the dust guard; planted overlaps still
  fail.

## 5. Fixture plan (`scripts/test_v211_batch15.py`)

Built RED first in a detached worktree at fe746c0
(Batch 14's red-tree pattern, `runtime/v211-batch15-work/
red-tree`), receipts kept in `runtime/v211-batch15-work/`.
Every fixture names its Hark repro. Suite style follows
test_v211_batch14.py (check() helper, per-section
receipts, final line + exit are the verdict).

A. Deliverable gate:
- A1 (C1 inverted): a conforming segment + master in →
  the production assembly path out: final.mp4 exists,
  box-parses faststart with NO elst, final_gates ran on
  IT (run record carries final_gates:final PASS bound to
  its sha256).
- A2 (offset plant): the same assembly with the audio
  shifted by the trim amount (125 ms): av_parity PASSES,
  sync_offset FAILS, the join exit is nonzero.
- A3 (verdict binding): a run record whose final_gates
  entry is missing / FAIL / bound to a different hash
  refuses the full_render seal path (episode_state side,
  synthetic packet).
- A4 (render.yml, static): no FINAL_SEG token; a verdict
  step exists; the film upload step has no `if: always()`;
  the two copies are byte-identical.

B. Seal era + receipt integrity (synthetic packets in the
Batch 02 harness style):
- B1 (C2): the dirty lock refused at --date 2026-11-25
  is refused at --date 2026-11-24 too, once record_stage
  writes the real seal; a genuinely pre-governance record
  keeps its recorded behaviour.
- B2 (C3 shape 1): receipt + layers + era signals
  stripped from a false text_hold PASS on a governed
  entry → FAIL (era floor), not errors=[].
- B3 (C3 shape 2): receipt only stripped + an override
  excusing receipt_stripped → the re-derived FAIL stands;
  the seal refuses. The override still excuses a genuine
  BLOCKED on an ungoverned entry (control).
- B4 (H10): a markerless record dated under the current
  library is judged by current rules (a planted stage-rule
  violation errors); a genuinely pre-cutoff markerless
  record keeps [] (control).
- B5 (H11a): a samples record with kind deleted derives
  'samples' from its envelope and binds.
- B6 (H11b): a forged packet record whose declared
  record_sha256 does not recompute is not matched by
  _packet_file_by_self_hash; the honest record (control)
  still matches.
- B7 (H12): the pad-the-shotlist repro — package a subset
  against a padded plan → verify_inputs refuses (plan
  from the record / preflight hash anchor).
- B8 (H13): face fields deleted + self-hash resealed on a
  governed entry → the face FAIL does not become
  errors=[] (era floor FAIL).
- B9 (H14): a fabricated quote whose only corpus
  occurrence is the claim ledger → X5 error; the same
  quote present in sources/ passes (control).

C. Join + input hash:
- C1 (H1): render chunks, edit chart.mjs, --join-only →
  refusal naming the chunk (evidence current-version);
  unedited control joins.
- C2 (H2): a symlinked @fontsource-style dir inside the
  tree; editing a file inside it changes the fonts
  category hash.
- C3 (gaps): editing a top-level data.json key changes
  every chunk's data hash; editing remotion.config.ts /
  tsconfig.json / pnpm-lock.yaml changes the encoder
  category hash.
- C4 (H3): a templates-category-only change re-arms
  clean-compare (due reads the category set).

D. Roll-up population:
- D1 (H20): dispatch_runner killed mid-step (a step that
  sleeps; SIGKILL the runner) → the record file exists,
  outcome INCOMPLETE, attempt 1; run_rollup counts the
  task.
- D2 (H21): the real-tool repro — run a task to PASS,
  run it again omitting --attempt and --rerun-cause with
  the same artifact → refusal, no second attempt-1; with
  a changed artifact → attempt 2, cause "superseded".
- D3 (H22a): the nested-FAIL record set → FPY reads
  0.500 (was 1.000 on the flat glob).
- D4 (H22b): a corrupt .json inside the tree is NAMED in
  the roll-up output (rejected), not skipped.
- D5 (task identity): "ep/j1" PASS attempt-1 + "EP/J1 "
  defect rerun → one task, the escape counts (or the
  contradiction fires) — never two tasks.

E. Face gate (py3.13 + kitdeps, the face-suite runtime):
- E1 (H15): an Orientation=6 JPEG with known content:
  still_preflight sizing reports the transposed dims;
  bake_grade's output is upright with no orientation tag;
  the face verdict on the rotated file EQUALS the verdict
  on the upright file.
- E2 (H16 refuse direction): a DocPage carrier whose
  derived face box extends past the view, true visible
  coverage 25.9% (frame-clipped reading 12.95%) → area
  violation fires.
- E3 (H16 pass direction): the mirror construction —
  visible coverage under 15%, frame-clipped reading over
  it → no area violation.
- E4 (resolution_limited): a carrier with one found face
  + an occluder overlapping it at sub-floor magnification
  → INCOMPLETE with a resolution_limited reason (was:
  silent).

F. check_render:
- F1 (H17): Hark's golden manifest (cam.to landing the
  page off-frame, zoom sane, land_s=duration) → section A
  FAILS (was PASS). Control: cam.to == zoom values → PASS.
- F2 (H18): golden pull-out geometry + a blank cream page
  segment → section G FAILS (was ink 0.528 PASS); a
  matte-filled region reads ink 0; a real text page
  segment passes (control).

G. Spec + misc:
- G1 (shared loader): the shipped spec loads; a copy with
  a NaN leaf, a copy with an Infinity leaf, and a copy
  with a duplicate key each FAIL the load — via the shared
  loader directly and via the final_gates CLI.
- G2 (plants): black / silence / audio-bitrate /
  loudness / true-peak defective masters (Batch 13
  recipes): each FAILS its leg under the shipped spec and
  PASSES that leg under a single-key-loosened spec copy.
- G3 (ratchet): limits.json carries no music_rel_db under
  ratchets; small_speaker_check still enforces −13.83 ±
  1.0 from the spec (its own suite is the control).
- G4 (cues): atoms with a 12 s silence gap → cue ends at
  its last atom (no hold through the silence); cue 1
  starts at its first atom, not 0.0; degenerate atoms
  (end ≤ start) → INCOMPLETE, no zero/negative cue in the
  SRT; validate_srt accepts the produced SRT against the
  same atoms as word_times (the one contract, end to end).
- G5 (elst parse): a conforming file whose title contains
  "Kelston Road" (elst substring) PASSES the elst leg; a
  file with a real elst box placed beyond 64 MiB of moov
  FAILS it; a crafted size-in-1..7 box does not hang the
  walk (timeout-guarded) and fails closed.
- G6 (extra streams): a file with a second audio stream
  FAILS media, naming the extra stream.

Corpus grid (item B): the pre-merge-replay driver pattern
(check per stage + verify per transition over E1, E3–E10,
LAB packets in this worktree) run pre-change (baseline)
and post-change; diff adjudicated against CE-B15-B1..B6.

End-to-end CLI runs (one per touched tool, real-shaped
inputs): render_chunks (assembly + join), final_gates,
episode_state record/check/verify, package_render_inputs,
dispatch_runner, run_rollup, still_preflight, bake_grade,
check_render, make_cues, small_speaker_check (control),
flash_check (control — §7.4 evidence only).


§H fixtures (`scripts/test_v211_batch15_h.py`, RED
first at fe746c0 in the same red-tree):

- H1: a preflighted project (fake-Remotion harness);
  edit ONLY data.json (repoint one shot.asset.file;
  change one crop) → render gate refuses before any
  chunk renders; unedited control renders. Manifest
  mismatch against the record refuses the same way.
- H2: full invocation --audio-master without
  --shotlist → refusal, no final.mp4; mechanics modes
  (--plan) still work without it (control).
- H3: honest join PASSes (control, the Batch 11/15
  harness); flip 200 bytes inside a mid-chunk keyframe
  packet of the joined file (size unchanged) → the
  packet-identity proof FAILs (was PASS); the
  pts/dts alignment is asserted by construction (a
  B-frame chunk whose storage order ≠ pts order joins
  and verifies).
- H4: the report's numeric repro executed against
  face_overlap's own chain code (scan 1600×2000, crop
  x 0.25–0.75 / y 0.20–0.65, view (560,90,400,450),
  face raw (800,600,100,100), band (750,190,70,50)):
  gate-mapped coverage must read 1.00 after the fix
  (0.00 before); plus an end-to-end face fixture with
  kx = ky = 0.5 where the band truly covers the face
  → violation fires (was: silent PASS).
- H5: roll-up sets — (1) a record with record_sha256
  nulled and outcome flipped FAIL→PASS is REJECTED by
  name; (2) task_id `e11/voice` under kind "batch"
  files under the voice stage line.
- H6: (2) a manifest text element 30 px from the side
  edge FAILs section A (was PASS); control at 70 px
  PASSes. (3) section C both directions: dark
  midpoint + all section-B probes PASS → section C
  PASS; dark midpoint + one probe FAIL → section C
  FAIL.
- H7: a banded DocPage whose painted band is shifted
  off the spoken lines' ink → section D FAILs on
  containment; the aligned control PASSes.
- H8: (1) validate_srt with a cue 300 ms off FAILs
  (was PASS); 50 ms off PASSes (control). (2) a spec
  copy with version 999 fails the shared loader.
  (3) mutation plants: media.faststart=false on a
  faststart file flips media; media.edit_list_allowed
  =true on an elst file flips media; flash threshold
  loosened flips flash_check on the Batch 14 strobe;
  music tolerance loosened flips small_speaker_check;
  word_sync bound loosened flips word_sync_audit;
  first_reveal / determinism keys — owning gates
  named in §6 as built. (4) spec-carried probe_rules /
  small_speaker values: mutating one in a spec copy
  flips its consumer's verdict. (5) an anamorphic
  (SAR 2:1) file FAILs media naming SAR; the 1:1
  control PASSes.
- H9: node-driven layout fixture — a TimeBreakdown
  shot whose segment widths land on the dust boundary:
  neighbours share edges exactly (x_{k+1} == x_k + w_k
  on the rounded values) and no guard throws; a
  planted overlap still throws.

## 6. Implementation (as built)

### PM-B15-1 — the baseline sweep died with the VM (post-mortem BEFORE retry)

Evidence: the baseline sweep launched 15:03 EST
2026-11-27 (pid 134934) recorded 23 lines, all rc=0
(including test_v211_batch13 and test_v211_batch14), then
stopped mid-suite inside test_v211_batch5
(`test_cli_default` open in the log, no rc line). The
process is gone; `uptime` shows the VM BOOTED at 15:17
EST — the machine restarted under the sweep (the same
environment event class as PM-B12-2's runtime restart and
the 05:46 boot that ate the tesseract install). Root
cause: host reboot, not a suite or harness defect. The 23
recorded lines stand (each has its log + rc on disk). The
reboot also removed the system tesseract install again
(`which tesseract` empty post-boot) — reinstalled before
the resumed sweep so text_scan measures the tree, not the
boot (adjudicated ENVIRONMENT in §7.5, per the pre-merge
replay's precedent). Fix applied to the retry: the sweep
resumes with a harness-mirror script that skips suites
already recorded in summary.txt (PM-B12-2's remedy),
launched detached (setsid, stdin </dev/null) so a session
cleanup cannot take it with it. No code edit was made
before the sweep completed — the only tree writes in the
interim are this ledger's §§1–5 (documentation).

### 6.0 Item A recipe measurements (fixture-phase, pre-implementation)

Measured on Batch 14's e2e-join master
(`runtime/v211-batch14-work/e2e-join/master.m4a`, AAC
48 kHz mono, 562.433 s, own elst media_time = 1024) in
`runtime/v211-batch15-work/measure/`:

- Decode honouring the elst → 26,997,760 PCM samples
  (the timeline). A plain AAC re-encode of that PCM
  (256k) writes an edts/elst [(562453, 1024)] — the
  encoder's priming skip. Decoded back honouring the
  elst, its lag vs the timeline PCM is **0 samples** at
  head/middle/tail windows (FFT xcorr, 5 s windows).
- The same encode with the mov muxer's `-use_editlist 0`:
  NO edts box — but the decoded lag is **+1024 samples =
  +21.33 ms** at all three windows: the priming is now
  content, shifting the whole track by one AAC frame.
  Inside the ±50 ms parity bound, but a systematic
  constant consuming 43% of it.
- Stream copy does NOT normalise: copying the plain
  encode with `+faststart` preserves the elst verbatim.
- ADTS route: encode to raw ADTS (26,366 frames incl. the
  priming frame), drop frame 0 (ADTS header walk, ~15
  lines, no box tables), mux the remainder with the video
  by stream copy + `+faststart`. Result: the audio track
  carries a single no-op elst [(562454, 0)] (media_time 0
  — ffmpeg writes it for the raw-stream ingest) — still
  an elst BOX, so the ruling is not met by the mux alone;
  and the VIDEO track inherited the source's elst (next
  point). The dropped-frame audio itself measures
  correctly (duration 26,997,760 samples = the timeline
  length).
- THE VIDEO TRACK CARRIES AN EDIT LIST TOO (wider than
  Hark's audio-only framing): a rendered segment
  (SegA.mp4) has video elst [(21, −1), (187634, 6000)]
  (movie timescale 1000: a 21 ms dwell; media timescale
  90000: media_time 6000 = 66.7 ms) and a no-op audio elst
  [(187638, 0)]. Packet facts (video, 90 kHz): first
  packet pts=1890 (= 21 ms — the dwell), dts=−4110,
  duration 3000; B-frame reorder throughout. The dwell +
  offset come from the encode's initial DTS/CTS
  arrangement (first presented frame at 21 ms, decode
  starting −45.7 ms), and stream copy propagates them
  into the assembled file verbatim — Batch 11's replay
  final.mp4 and Batch 14's e2e final.mp4 both carry both
  tracks' edit lists. Item A's "no edit list in the
  delivered file" therefore binds the VIDEO track as
  well; §3.1(a) is extended accordingly (the mux recipe
  normalises both tracks; the box parser in §3.7 is the
  judge on every trak).
- Video timestamp normalisation tests (on SegA's video):
  `-avoid_negative_ts make_zero` shifts by the DTS
  (−4110 → −60) and the muxer writes a WORSE elst (dwell
  66) — rejected. `-output_ts_offset −0.021` rebases
  presentation to pts 0 / dts −6000 and the elst collapses
  to the single media_time=6000 entry (the B-frame decode
  delay, which MP4 cannot express in stts alone) —
  combined with `-use_editlist 0` it is the candidate
  whose box output + decoded-frame identity are verified
  in the fixture phase (framemd5 of the result vs the
  source segment: same frames, same order).


### 6.H §H addendum — inventory, repro, RED (2026-11-27)

The §H brief addition (opencode report, coordinator
triage) landed mid-build. Inventory §1.8, design §3.9,
CE-B15-H1..H9 and the §5H fixture plan were written
BEFORE any §H code change, per the standing discipline.

H4's numeric repro was EXECUTED at the pre-batch tree
against face_overlap's own chain code, and reproduces
EXACTLY: doc_chain for the report's geometry returns
(0.5, 0.5, 360.0, −110.0); the face at raw
(800,600,100,100) derives to (760,190,50,50); the band
(750,190,70,50) mapped through the full chain lands at
(735,−15,35,25) — coverage of the derived face 0.00,
against the true painted coverage 1.00 (the band bbox
lives in view coordinates: templates.tsx:532–546
positions it inside the doc div by relative percent;
layout.mjs:2148 says the same). The fix is built (cam_at,
§3.9), not refuted.

H9's repro also executed at RED: across 16 synthetic
TimeBreakdown configs the max rounded-edge mismatch is
0.00999… px, and 6 configs throw the clearance guard on
VALID splits ("chart-bar overlaps chart-bar by 0.01x58
px with no legal relation") — Hark's dust-guard misfire,
reproduced with the guard's own message.

§H fixture suite: `scripts/test_v211_batch15_h.py`
(RED runs: `runtime/v211-batch15-work/red-run-h*.log`).
Designed RED failures confirmed for H1 (data.json edit
re-renders instead of refusing; manifest mismatch
ignored), H2 (assembly without gate inputs produces
final.mp4, rc 0), H3 (the honest join PASSes; a 200-byte
flip inside a mid keyframe packet PASSes packet-identity
with "uniform size delta 41 B" — the report's repro
verbatim), H4 (no cam_at; the kx=ky=0.5 end-to-end case
yields no violation), H5 (null-hash flipped record
accepted; e11/voice under kind "batch" files under
"batch"), H6(2) (30 px text PASSes section A), H7
(shifted band PASSes section D), H8 (300 ms cue
accepted; probe_rules/small_speaker groups absent),
H9 (above). Controls holding at RED: H6(3) both
directions (the recalibration is real in code — only
the SPEC text is stale), the flash/music/word_sync/
first_reveal/determinism plants (those gates already
read the spec; the plants pin them for the re-check's
per-field sweep).

### 6.1 Implementation record (A–G + §H, as built)

All §3/§3.8/§3.9 design points are implemented in the
worktree. The load-bearing shapes, for the reviewer:

- **Shared spec loader** — NEW
  `tools/deliverable_spec.py` (duplicate keys rejected
  at any depth, NaN/±Infinity rejected, finite-number
  walk, schema + `version == 1` asserted (H8(2)), core
  groups + media key set hard-read). Consumers rewired:
  final_gates (`load_spec` is now an alias),
  check_render, determinism_check, flash_check,
  pixel_oracle, small_speaker_check, window_gates,
  word_sync_audit, still_preflight, validate_shotlist.
- **Item A** — `render_chunks.assemble_final` produces
  the ruling's container per the §6.0 recipe (video
  rewrap at −start_time, audio baked from the decoded
  master, ADTS priming frame dropped, mux `-c copy
  -use_editlist 0 -movflags +faststart`); entries
  `assembly:bake` + `assembly:container` replace the
  retired streamhash identity (CE-B15-A1). final_gates
  runs on `out/final.mp4` whenever an assembly ran and
  records `final_gates:final` bound to the file's
  SHA-256. `final_gates --audio-master` adds the
  `sync_offset` leg (bound = spec av_parity 0.050 s).
  render.yml (both copies): FINAL_SEG removed, verdict
  step added, the film uploads in its own step with no
  `if: always()`; segments keep theirs. Seal side:
  episode_state `_final_gates_binding_errors` +
  `FINAL_GATES_FROM = release_date('2.11')` =
  2026-11-28 (LIBRARY_RELEASES gains '2.11').
- **Item B** — record_stage: a NEW entry's sealed_on
  is always real UTC now (C2). `_d6_trust_errors`:
  re-derivation HOISTED out of the receipt-dict branch
  (runs for every receipt-era record with bound
  inputs); two FAIL-level era floors (era-evidence,
  face) per §3.8, corpus-inertness proven against the
  measured E8/E9/LAB/E10 record shapes before building.
  `_preflight_kind` derives samples structurally;
  `_packet_file_by_self_hash` recomputes via
  `_preflight_self_hash_ok`. `_markerless_governed`
  (entry dates incl. the entry being judged vs
  GOVERNANCE_CUTOFF) gates the H10 fall-through. X5:
  claim-ledger pattern removed from the corpus AND
  `_quote_errors` moved into `stage_rule_errors` (one
  home; `_stage_check_quotes` now returns [] to avoid
  double-reporting on the transition path).
- **Item C** — join enumerates and compares (/2
  evidence); os.walk(followlinks=True) with a visited
  inode set; data category binds every carved
  data.json; encoder category += remotion.config.ts,
  tsconfig.json, pnpm-lock.yaml; clean-compare re-arms
  on ANY input-category change (state carries
  inputs_sha256).
- **Item D** — dispatch_runner writes the started
  record (INCOMPLETE, same run_id/file) before the
  step loop; --attempt derives from siblings when
  omitted (artifact moved → "superseded"; otherwise
  refuse, exit 2); padded/empty --task-id refused.
  run_rollup: recursive case-insensitive discovery,
  full-path rejection naming, normalised task grouping
  (literal kept for display), null/empty record_sha256
  rejected by name (H5(1)), stage_of follows the
  task_id shape regardless of kind (H5(2)).
- **Item E** — exif_transpose at PIL ingest
  (still_preflight sizing, bake_grade); cv2 verified
  to apply orientation itself (no change there).
  `_evaluate_face` clips the visible box to the
  carrier's view as well as the frame, and the eye
  test only counts presented eyes; resolution_limited
  is per-carrier when a sub-floor carrier carries an
  overlapping occluder. Doc chain gains `cam_at`;
  doc-camera occluders map through it (H4).
- **Item F + §H check_render** — `_eff_zoom` (cam.to
  wins) in sections A, F, G; section A text margins
  read limits.json `global`; section G ink excludes
  matte-coloured pixels (Chebyshev ≤ 8 of #0e0d0b)
  from numerator and denominator; section D wires
  `band_verdict` with pixel-derived ink lines
  (containment semantics in pixel_oracle: painted
  bounds must contain the ink union + 5 px margin —
  bounds-agreement retired, see §3.9); PROBE_RULES
  read from the spec's new `probe_rules` group.
- **Item G + H8** — spec gains `probe_rules` +
  `small_speaker` groups (shipped values = the former
  literals); small_speaker_check reads its criteria
  from the spec; media_check: exactly-one-stream rule,
  parsed elst (recursive box parse, full moov), box
  sizes 2..7 refused BY RULE, SAR asserted (see
  PM-B15-4 for the undeclared-SAR refinement);
  limits.json `ratchets.music_rel_db` REMOVED (the
  _note amended; limits.mjs regenerated);
  episode_build spans gain cue_start/cue_end (spoken
  bounds; degenerate bounds → INCOMPLETE, no span;
  tiling untouched), make_cues writes the SRT from
  the spoken bounds; publication_step's span check
  asserts at CONSTRUCTION_TOLERANCE_MS = 100 (the
  owner's 333 ms tolerance still governs overlap /
  duration / floor notes).
- **§H render side** — still_preflight record gains
  `data_sha256` (new `--data` argument); the
  samples record gains `plan_shot_ids`, `pkg_shot_ids`,
  `data_sha256`; packaging refuses when --shotlist ids
  ≠ --manifest ids; verify/join prefer the record's
  plan list and the packaged manifest; the render gate
  refuses data.json/manifest mismatches (H1) and
  assembly invocations without shotlist + manifest +
  preflight record (H2). Join packet identity: PTS-
  ordered framemd5 hashes; keyframe payloads compared
  by NORMALISED hash (filter_units strips types 7|8);
  the uniform-delta exemption is retired (H3).
- **H9** — layout.mjs buildTimeBreakdown derives each
  rect's x from the previous rect's ROUNDED x + w.

### PM-B15-2 — the sync_offset estimator measured a phantom offset (post-mortem BEFORE retry)

GREEN run 1 (73 PASS / 12 FAIL): the A1 cluster failed
with "0.4615 s off the audio master's timeline" on an
assembly whose bake, measured directly, sits at lag 0
against the master (normalised full-window xcorr peak
0.9998 at lag 0). Root cause: the ESTIMATOR, not the
bake — windows anchored on the longer file with the
tail window running off the final's end, scored by
UNNORMALISED correlation; pink noise's broad
autocorrelation let a spurious −0.4615 s peak win.
Fix: windows taken from the FINAL, searched in the
master over ±1 s, local-energy-normalised correlation,
near-zero tie-break among peaks within 0.002 of the
best (periodic content aliases at its period). After
the fix the same files read +0.0000 s on all three
windows. The bake recipe itself (§6.0) is unchanged.

### PM-B15-3 — two face fixtures were designed from assumed, not measured, geometry

GREEN run 1: E2 dir2 (plate over only the off-view
part) produced a landmark-eye violation, and E3's
floor read ~8 px where the fixture text claimed ~1.7.
Root cause (the Batch 6 kx=1 post-mortem's shape):
the fixtures were designed from the ASSUMED derived
box (700,890,200,200). The measured YuNet detection
on the pasted scan is 204.44×292.62 at raw
(533.83,989.83) → derived (693.83,879.83,204.44,
292.62), eyes at screen y ≈ 985: a plate at y 1000
clips the eye disk (bottom ≈ 1005) — a TRUE violation
under the ratified eye rule, not an H16 case. Fix
(fixture only): the plate moves to y 1040..1120 —
still entirely off-view (view bottom 990), clear of
the disk + the 24 px dilation. E3's text corrected to
the measured floor (cover scale 4.8 → 8.0 px). E3 also
exposed a helper defect: the driver's verdict()
read incomplete_reasons at the face_check TOP level,
where the record carries them PER SHOT (violations
are aggregated, reasons are not) — the helper now
unions the shots' reasons. The gate code was right in
both cases; the area leg of H16 read coverage 0.0 on
dir2 exactly as designed.

### PM-B15-4 — three G plants: the gate was right twice, the walk's reach once

GREEN run 1, G cluster: (a) Kelston — the remux in
the fixture omitted `-use_editlist 0`, so the copy
mux wrote a REAL elst; the parsed leg correctly
refused. Fixture gains the suppression (PM-B13-1's
recipe). (b) The crafted-size plant: final_gates'
main() early-returns when the video probe finds no
stream, so media_check — and the box walk — never ran
on a stream-less file (media read PASS). Fix (code):
the container leg is computed FIRST inside
media_check, before any stream-shape return, and
main's early return now runs media_check so the walk
judges stream-less files by rule; the crafted file
now fails with "box walk failed (box … declares size
5 … refusing the size by rule)". (c) SAR: ffprobe
OMITS sample_aspect_ratio on plain encodes (the
fixture chunks), while E10's shipped master declares
1:1. The §3.9 design (absent fails) would fail every
undeclared-SAR encode the pipeline itself produces
whenever the encoder doesn't write the field; the
leg's target is a declared anamorphic SAR. Refined:
declared ≠ 1:1 FAILs by name; undeclared
(absent/0:1/N/A) is recorded as square-by-definition.
CE-B15-H8's SAR clause is amended accordingly (§7).

## §H-2 addendum (coordinator brief, 2026-11-27 — report #3 triage)

Source: `runtime/v211-triage/redteam-premerge-triage.md`
(the same snapshot attacker's third report; the
coordinator verified each item against fe746c0). Same
discipline: RED first, CE pre-registered, fixtures +
E2E per item. The report's F9a (orphan attempt-2) and
F9c (same-slot different-artifact duplicates) are
answered by Batch 14 — they are pinned below as
REGRESSION fixtures, not rebuilt.

### §H-2 design

- **H10 (F7) — face dedupe discards the true box.**
  `classify_detections` clusters detections by the
  IoU ≥ 0.3 rule (merging clusters until no cross-pair
  reaches the threshold) and derives ONE face per
  cluster from the cluster's UNION geometry: score =
  the cluster's maximum, landmarks from the
  highest-scoring member (landmarks are absolute raw
  coordinates — they stay valid under the union box),
  review/marginal flags from the maximum score. The
  review band gets the same union treatment. Distinct
  faces (no cross-pair ≥ 0.3) stay distinct.
- **H11 (F9b) — roll-up lineage across a rename.**
  Escapes are attributed over LINEAGES: tasks whose
  attempt-1 records share an artifact_sha256 form one
  lineage. A lineage is escaped when a PASS record and
  a defect-cause record bound to the lineage artifact
  coexist with the defect record in a different task
  than the PASS, or after it in the same task.
  IMPLEMENTATION NOTE (corrected before landing):
  the fix as built is ADDITIVE — the within-task rule
  keeps its exact Batch 14 semantics (it does not
  condition on the artifact), and the lineage block
  adds one escape for a cross-task lineage no member
  already counted. An earlier draft replaced the rule
  and narrowed it; that draft never landed. Task
  counts and stage FPY are untouched. Schema check:
  `artifact_sha256` is in run_rollup's REQUIRED set
  for every kind (batch/stage/chunk/join/check/
  dispatch) — no kind lacks artifact identity, so the
  rule needs no narrowing (recorded per the brief).
- **H12 (F10) — the chunk media contract's one home.**
  render_chunks' CONTRACT_* constants retire as
  literals: `write_chunk_evidence` asserts the media
  values read from the deliverable spec (shared
  loader) — codec, profile, pix_fmt and the colour
  trio from the spec's `media` group. The spec path
  is a parameter (CLI `--spec`, default the sibling
  `src/deliverable-spec.json`); the evidence record
  gains `spec_sha256` so the binding is visible in
  the record itself. ENCODE_* construction pins are
  untouched (they are how chunks are MADE, not what
  is asserted).
- **H13 (F4 strong form) — the installed renderer is
  hashed.** The encoder category additionally hashes
  the installed `node_modules/@remotion/*` package
  trees' BYTES (every file, via the same symlink-
  following walk). The lockfile hashes stay (they pin
  everything else in node_modules; that mechanism is
  now scoped to non-@remotion packages and recorded
  as such). Clean-compare's re-arm reads the category
  set (item C), so a renderer-byte change re-arms it
  with no further wiring.

### CE-B15-H10..H13 (pre-registered)

- CE-B15-H10: face records on multi-detection faces
  change geometry (union boxes); single-detection
  faces are byte-identical. Batch 6 suite verdicts
  may move ONLY where a planted case relied on the
  truncated box — adjudicated in §7 if so.
- CE-B15-H11: episode escaped_defects counts
  lineages; a rename set that read 0 escapes now
  reads 1. Within-task figures are unchanged.
- CE-B15-H12: chunk evidence records gain
  `spec_sha256`; evidence written under a mutated
  spec is refused under the shipped spec and vice
  versa. Shipped-spec verdicts do not move.
- CE-B15-H13: the encoder category HASH VALUE changes
  (the @remotion trees join it) — chunk evidence
  written before this change is cache-invalid under
  the new enumeration (the standing W2 rule), and
  clean-compare arms once on the new category set.

### PM-B15-5 — GREEN run 2: the A-section sync_offset failure does not reproduce isolated

Run 2 (full A–G suite, launched ~17:00 EST, finished
~20:05 under heavy parallel load — the §H and §H-2
fixture work ran concurrently on the same 1.5-CPU /
6 GiB VM) recorded FAILURES: 4 — B15-A1 ×3 and the
B15-A2 unshifted control, all on the sync_offset leg.
The identical section run isolated (B15_ONLY=A, quiet
machine) is ALL PASS, twice over (the section run and
the estimator's debug verification), with identical
loudness on the same seeded fixture inputs
(LUFS −15.11 in both runs — the inputs did not move).
Neither final_gates nor render_chunks sets a subprocess
timeout, so a decode cannot truncate by timeout; the
estimator fails closed on unmeasurable windows, which
is the honest direction. Root cause NOT PROVEN;
leading hypothesis is infrastructure under contention
(a decode process killed under memory pressure yields
a short array the estimator reads as unmeasurable /
misaligned). Disposition: one quiet full-suite re-run
decides — if A passes quiet, the mover is recorded as
environment with this evidence; if it fails quiet, it
is a defect and the estimator gets a decode-integrity
leg (decoded length vs probed duration) before any
further verdict is trusted.

### PM-B15-6 — PM-B15-5's contention disposition is REFUTED by the receipts; the A1 failure is a deterministic mux defect (continuation post-mortem, recorded BEFORE the fix)

The continuation builder re-read the receipts instead
of the narrative. GREEN run 2's own log (its lines
1–13) shows the A1 failure is **av_parity 0.075 s
(a = 3.07, v = 3.00)** — not the sync_offset leg —
and the isolated A run (debug-a2.log) fails on the
identical final.mp4 (sha256 dc832bf45b45…, the same
hash in both runs) with the same parity number. A
contention flake does not reproduce byte-identically;
PM-B15-5's "isolated ALL PASS, twice over" is not
supported by any receipt on disk. Root cause,
measured box-by-box in
`runtime/v211-batch15-work/cont-a1/`:

- The joined video's media timeline carries a
  constant +6000-tick (66.7 ms at 90 kHz) ctts offset;
  its elst [(dur, 6000)] mapped that to presentation
  0. The §6.0 "re-time" recipe never rebased
  anything: `_stream_start_time` reads the
  elst-honoured start_time (0.0 on the concat), so
  `-output_ts_offset −0.0` was a no-op, and the step's
  output is the same media timestamps minus the elst
  box. §6.0 verified decoded-frame identity
  (framemd5) — it never measured the output's
  timestamps. The recipe's premise was wrong, not
  its arithmetic.
- In the final mux, the ffmpeg CLI's start-time
  correction shifted the ADTS audio to align with
  the video's 66.7 ms start, and the mov muxer
  folded the shift into the first audio packet's
  duration: stts first entry (1, 4224) instead of
  (1, 1024) — 3200 samples = exactly the video's
  head offset at 48 kHz. The audio stream duration
  became 147584 samples (3.0747 s) against the
  video's 3.00 s: the parity failure, deterministically.

Fix (mechanism, not symptom): `mux_command` gains
`-copyts` — the CLI correction is disabled, the
audio keeps its parser timestamps (measured on the
same inputs: first packet (0, 1024), audio duration
3.008 s = 141 × 1024 samples, parity 0.008 s,
faststart, no elst). The re-time step's OFFSET was
the no-op; its rewrap is load-bearing and stays in
minimal form (a plain stream copy with
`-use_editlist 0` — an elst-CARRYING video input
steers the mux's timestamp alignment even under
`-copyts` and the stretch returns: measured
3.0747 s vs 3.008 s on the identical bake, in the
continuation scratch; the first continuation build
removed the step wholesale and the suite reproduced
the identical failing final.mp4, sha256 dc832bf4…,
before this correction landed). The step's
head-frame identity check is retained.
`_stream_start_time` loses its only caller and is
removed. assembly:container remains the proof
(packet count, box order, no elst anywhere). The
§3.1(a) design intent (container shape + proofs) is
unchanged; its recipe is corrected here. The
estimator decode-integrity leg PM-B15-5 proposed is
NOT built: the failure it was meant to diagnose
does not exist.

### PM-B15-7 — the A2 control: an estimator window-geometry defect + a fixture that was never level-set (continuation post-mortem, recorded BEFORE the fix)

Measured on the A2 pair built by the suite's own
helpers (`cont-a1/measure_a2.py`): the control
decodes to 142336 samples, the master to 141312.
`sync_offset_check` sets win = min(5 s, shorter) =
the whole 141312-sample master, and a window that
spans the shorter file can never satisfy
`len(bseg) > len(aseg)` — every window is skipped
and the leg reports "no measurable audio window" on
a pair whose true offset is 0. Production-length
files never hit this (the 5 s cap dominates); any
short pair does. Fix: when shorter > search, cap
win at shorter − search so a ±1 s search
neighbourhood exists; the fail-closed direction is
unchanged (sub-second pairs still refuse). Second,
independent defect: the A2 timeline was never
level-set — pink × 0.4 measures −21.77 LUFS, outside
the spec band, while the fixture asserts a full-gate
PASS for the control; even a perfect sync leg could
not pass. Fix (fixture only): calibrate the A2
timeline to −15.0 LUFS by the same probe-encode
method make_master_m4a uses for A1. The assertion
(full-gate PASS) is NOT weakened.

### PM-B15-8 — the §H suite's first full run: three fixture defects, no code defects (continuation, 2026-11-27)

The §H suite had never been run end-to-end when the
first builder stopped (only per-section RED receipts
existed). Its first full run (continuation receipt
cont-h-run1.log: 46 PASS / 4 FAIL) exposed three
fixture defects and one already-passing core:

(a) H3 — the fixture rebuilt the join's plan with a
bare `plan_chunks()` call, whose items carry no
input hash, then asserted `load_chunk_evidence`
accepts them against records the DRIVER wrote (which
bind the enumerated hash). The refusal it hit is
item C working as designed; the fixture must mirror
the join: enumerate via `enumerate_inputs(project)`
+ `chunk_inputs(categories, data, seg_id)` and stamp
the plan items, exactly as the driver's main does.
(b) H4 — the section's py3.13 driver read
`fc["shots"]` as a dict; `run_face_layer` returns it
as a LIST of per-shot records (Batch 6's own
consumers index `[0]` / `next(...)`). The driver
crashed on `.get` (AttributeError in the receipt's
stderr) before judging anything. The section's
numeric half — the actual H4 fix, `Chain.cam_at`
coverage 1.00 vs the report's 0.00 — PASSED in the
same run. Fix is driver-side only: select the record
by shot_id from the list.
(c) H8 media plants — `_noise_mp4` wrote THE SAME
random frame for every frame and a 440 Hz sine for
audio: inter prediction crushed the video to
4.8–7.3 Mbps (spec floor 8) and the sine's entropy
starved the AAC encoder to 147 kbps (floor 192), so
both container plants (faststart, edit-list) failed
the media leg on BITRATE grounds no spec-flag flip
could clear — the plants could never have passed as
written. Measured repair (scratch, /tmp/h8probe):
fresh noise per frame + pink-noise audio at the
recipe's own rates leaves the planted property as
the media leg's ONLY failure. The helper now writes
fresh frames and pink noise; the two plants run at
90 frames so the rate-control average settles.

None of the three touches production code; all three
are recorded here BEFORE the fixture edits, and the
sections re-run scoped before the suite's full green
run.

### PM-B15-9 — the regression sweep's movers: CE collateral in four older suites (continuation, 2026-11-27)

The first builder's verification never reached the
regression sweep (its last receipts are the batch
suite's own green run), so the sweep's first POST run
(continuation, `post/summary.txt`) is the first time
the batch's CE changes met the older suites. Four
suites moved; every movement traces to a
pre-registered CE, and each is adjudicated in §7.2
with its fixture migration recorded there:

(a) test_episode_state rc 0→1 (59 of 153): the
suite's fixtures seal historical chains (declared
dates 2026-11-19…22) through record_stage. Under
CE-B15-B1 the seal is the real clock, so the
pre-existing anti-backfill rule (شورا, 2026-11-24)
refuses every setup that names no register row —
the designed policing, meeting fixtures written
before it could fire. Migration (the mechanism the
design names): fixture registers gain a BACKFILL
row and setup records name it; subjects that ARE
the backfill/register rules are untouched. Three
failures are expectation updates, not setups:
test_record_seals_chain_and_sealed_on asserts the
old seal-from---date contract CE-B15-B1 replaced;
the X5 lowercase-corpus test asserts the corpus
CE-B15-B5 deliberately narrowed (claim ledger
excluded); D6Machine's governed-pass record is
era-less and meets CE-B15-B2's floor — it gains
the era content of the writer era it models
(a 2.9 stamp + narration binding, below the face
floor's 2.10 line by the floor's own terms).
(b) test_v211_batch10 rc 0→1 (3 errors): the same
B1 mechanism in its build_state setups (declared
2026-11-19 vs the real seal). Same migration.
(c) test_v211_batch11 rc 0→1 (4): CE-B15-A1's
assembly contract. B11-3's streamhash-identity
proof is the proof A1 replaced — its control now
asserts the replacement proofs (bake + container +
sync_offset on the assembled file); its re-encode
plant is caught by the container proof and the
final gate, the discriminating entry on toy media
being assembly:container. B11-2's evidence
re-issue must bind the enumerated inputs
(CE-B15-C1, the PM-B15-8a pattern). B11-5's
attribution assertions move to the run record
(the toy assembly's exit is now governed by the
deliverable gate, CE-B15-A1/A2; the attribution
data itself is complete and inside its bound).
(d) test_v211_batch2 rc 0→1 (5): four are the (a)
mechanism in its _record_base setups (declared
2026-11-22). The fifth is an expectation update:
test_a1_restamp_moves_no_verdict asserted a version
restamp moves NO verdict (the Batch 2 contract);
the §3.2 face floor (H13) deliberately makes the
stamp decisive in exactly one place — a receipt-era
record with no face content FAILs when its writer
stamp is ≥ 2.10 or absent, and is excused below
2.10. The test's partition is updated to the
measured one; its core subject (the stale-receipt
BLOCK under every stamp, and no other verdict
moving) is unchanged.
(e) Everything else in the sweep is at its baseline
value, including the six standing py3.12
environment rc=1s, each with its py3.13 counterpart
at rc=0 where one exists. Both Batch 15 suites run
rc=0 in this same sweep (their fresh full runs).

No production code changes follow from this PM;
the migrations are fixture-side and are verified by
scoped re-runs of the moved suites plus a final
full sweep before the commit.

### PM-B15-10 — PM-B15-9's mover list was incomplete; two more CE-B15-H6 movers, and the governed-chain migration pattern (continuation, 2026-11-27)

PM-B15-9(e) claimed "everything else in the sweep is
at its baseline value". That was written while the
POST sweep was still running (its summary had 67 of
72 lines, no DONE marker); when the sweep's tail was
read in full, TWO more movers stood in it. The claim
is corrected here — a sweep is adjudicated from its
final summary, never from a partial one.

(a) check_render_outcome_negative_tests rc 0->1 and
gate_negative_tests rc 0->1: one root, pre-registered
as CE-B15-H6. Section A now tests credit text against
the shared limits.json bottom margin (56.2 px at
1080p); the suites' credit fixtures sat in the old
literal band (E8_09 credit bottom gap 44 px; G4/G5
credits 22 px at 540p scale, floor 28.1). In
check_render_outcome the shared E8_09 manifest
polluted four cases whose subjects are plate-lead,
adjudication and BLOCKED routing. Migration is
fixture-side: the credits are raised to clear the
shared margin (E8_09 y 983.79->970, gap 58 px; G4/G5
y 491.9->484, gap 30 px), with the E8_09 fixture's
"verbatim" docstring amended to name the deviation.
No assertion was weakened: the corrected-geometry
controls still require rc=0, and the plate-covers /
plate-lead plants still fire. Both suites re-run
rc=0 (receipts: continuation session, 2026-11-27).

(b) The five PM-B15-9 movers are now all migrated
and re-run green individually: test_episode_state
OK (154 tests), test_v211_batch10 OK (7),
test_v211_batch11 ALL PASS, test_v211_batch2 OK
(35). The migration pattern that recurred, recorded
once for the next batch: post-B1 every newly sealed
entry is GOVERNED, so a fixture that records stages
must carry the full governed chain — clean-prose
lock artifact (A4 proofs the artifact's own text),
role-checked text_lock evidence (claim ledger with a
claim column, review sheet with verdicts, quotes
plan), a real TTS journal + sealed narration
alignment for voice, cold/stills/preflight records
for the render stages, and a named BACKFILL register
row for any historical declared date. Two catches
worth the record: the register validator rejects a
row with an empty path (a fixture row needs a
non-empty path even though the backfill check itself
reads only existence + expiry), and verify_stage's
byte_source boundary defers only the integrity
question — governed content checks (proof,
quotes_plan) BLOCK as INCOMPLETE on absent bytes,
which is the module's documented contract, asserted
as such in the migrated status test. The Batch 2
restamp partition was measured by probe before its
assertion was rewritten (PM-B15-9d): {2.10, deleted}
carry the one face-floor error, {2.9, numeric 2.1}
are excused (2.1 parses to (2,1) < (2,10)), and the
stale-receipt BLOCK is identical under every stamp.

### PM-B15-11 — two more movers in the resumed sweep: batch7c (CE-B15-B1 collateral) and batch7 section D (an H7 code defect + a fixture modelling gap) (continuation, 2026-11-27)

The final sweep (label `final`, resumed after a
service restart killed the first attempt at line 27;
the 27 completed lines stand) produced two movers
beyond PM-B15-9/10. Both were rc=0 at baseline.

(a) test_v211_batch7c rc 0->1 (2 errors): the same
CE-B15-B1 collateral as PM-B15-9 — its record_base
records topic/comparison at 2026-11-19 with no
backfill row, so the C1 test's setup refused before
its subject (the quotes_plan refusal) could run.
Migrated with the PM-B15-10 pattern (fixture
register + W-BF row + backfill_register on the three
record calls); re-run OK (18 tests). No assertion
changed.

(b) test_v211_batch7 rc 0->1 (3 failures:
test_d2_phantom_replica, test_d3_pan_v,
test_d5_pop_in_caught_by_oracle_zones — every
section-D CONTROL now FAILs). Root cause is in the
H7 implementation, not the fixtures' subjects:
check_render's new containment leg unions EVERY ink
line-group inside the doc's bbox and demands the
band contain the union. A highlight band covers the
passage it marks, not the whole page — D3's union is
1571x930 px, effectively the entire page, so no
honest band can ever pass; the §H H7 fixture passed
only because its synthetic page carries nothing but
the two spoken lines. The design's own words are
"the SPOKEN lines' ink bounds", and the owner's
standing ruling is that the band must contain "the
text it marks" with any clipping a defect.
Adjudicated semantics: the spoken lines at the pixel
gate are the ink lines the painted band INTERSECTS;
each intersected line must be contained in full
(expanded by the margin); a band intersecting no
line FAILs (it highlights nothing — this keeps the
§H shifted-band plant failing). band_verdict itself
is unchanged (its contract takes the caller's lines).
Fixture side, the batch7 D cases model their page as
glyph-texture rows spanning the full doc width —
rows wider than the band they pass under — so the
rows inside the band's span are now drawn as the
band's passage: clipped to the band's horizontal
span, as the real derived band's lines are (Batch 8
derives the band FROM those lines' ink, padded).
Both halves are required; neither alone is honest.
Re-runs owed after the fix: batch7, batch15_h (H7),
batch15, and the two check_render negative suites.

### PM-B15-12 — the final sweep's last movers: test_youtube_upload (CE-B15-B1 collateral) and py313 test_v211_batch6 (CE-B15-H10, as pre-registered) (continuation, 2026-11-27)

The completed final sweep (74 lines + DONE) diffed
against the §2 baseline leaves exactly two movers
beyond PM-B15-9/10/11 (the batch15 suites are the
only additions, both rc=0; the six standing py3.12
environment rc=1s and v27 are unchanged):

(a) test_youtube_upload rc 0->1 (22 errors): its
build_record records every stage at 2026-11-19 with
no backfill row — CE-B15-B1 collateral, same
governed-chain migration as batch10's build_state
(PM-B15-10 pattern).

(b) py313-test_v211_batch6 rc 0->1 (2 failures:
test_b14_union_of_occluders,
test_b06b_glance_band_logged_not_protected).
CE-B15-H10 pre-registered exactly this: "Batch 6
suite verdicts may move ONLY where a planted case
relied on the truncated box". Both did. Measured:
b14 places its two 10% plates over native_face() x3
(the winner-take-all box, 748/258/483x690) while the
gate now derives the union box (715/-7/532x956), so
the plates cover less than the 15% area rule needs;
b06b's glance face, sized from the truncated crop
box for a 1.875% derived max, measures max_frac
0.023 under the union geometry — over the 2%
protection floor, so its eye/area violations are
the gate working as designed. Migrations are
fixture-side: b14 places its plates from the gate's
own reported derived box (its subject is the
coverage arithmetic, not the derivation, which
other fixtures pin); b06b rescales the pasted face
so the union-derived max returns to the glance
band. No assertion is weakened.

PM-B15-11 addendum (same adjudication, second leg):
wiring band_verdict in also wired in its slicing
leg for the first time, and slicing read ink over
the band's whole frame x-range — a band extending
past the page onto the dark surround read the
surround as ink straddling its boundary (batch7 D2:
band x 0..1586, page x 186..1734). Slicing is now
confined to the page's columns (pixel_oracle
x_range, supplied from the doc element's bbox);
glyph ink lives on the page. The batch7 D2 fixture
additionally drew grazer rows at the band's edges;
its passage is now drawn as whole lines inset
inside the band, and grid rows the band would
graze are skipped.

## 7. Verification (continuation close-out, 2026-11-27)

### 7.0 Provenance — read this first

This batch was built by TWO builders. The first
builder implemented items A–G, H1–H9 and H10+H11,
ran the §5/§5H fixtures to green-run-2 and the §H
suite partway, and STOPPED SILENTLY during
verification: no commit, no final report, ledger
§§7–9 unwritten, H12+H13 unimplemented. The
continuation builder (this close-out) established
ground truth from the receipts
(runtime/v211-batch15-work/continuation-ground-
truth.md), finished H12+H13, corrected three
implementation defects the first builder's
verification had not reached (PM-B15-6/7: the A1
mux timeline and the A2 window geometry), adjudicated
every regression mover (PM-B15-9..12), and ran the
full verification below. Nothing in §§1–6 was
rewritten; the PM entries are the continuation's
record and are labelled as such.

### 7.1 The batch's own suites — fresh full runs

- scripts/test_v211_batch15.py: ALL PASS (final
  fresh run post-dating every code change,
  /tmp/b15-final2.log in the continuation session;
  also rc=0 inside the final sweep).
- scripts/test_v211_batch15_h.py: ALL PASS (fresh
  run after the PM-B15-11 slicing change,
  /tmp/b15h-final3.log; H1–H13 all green, incl.
  H10's four fixtures, H11 + REG pins, H12's spec
  binding pair, H13's @remotion hashing).

### 7.2 Regression sweep — adjudicated diff

Final sweep (label `final`, 74 lines + DONE;
resumed once after a service restart killed the
first attempt at line 27 — the completed lines
stand, PM-B15-10's rule applied to ourselves).
Diff vs the §2 baseline (72 lines): the ONLY
additions are test_v211_batch15 rc=0 and
test_v211_batch15_h rc=0. The ONLY movers, each
adjudicated with its CE and each re-run green
individually after migration:

- test_episode_state rc 0 in sweep (migration
  inside the suite itself, PM-B15-9a/PM-B15-10b):
  154 tests OK. CE-B15-B1/B2/B5 + H10 markerless.
- test_v211_batch2 rc 0 in sweep: 35 tests OK
  (PM-B15-9d: backfill rows + the measured restamp
  partition {2.10, deleted} vs {2.9, 2.1}).
- test_v211_batch10 rc 0 in sweep: 7 tests OK
  (PM-B15-9b: governed-chain build_state).
- test_v211_batch11 rc 0 in sweep: ALL PASS
  (PM-B15-9c: A1/C1 fixture adjudications —
  streamhash identity retired per CE-B15-A1, the
  container gate is the re-encode detector, B11-5's
  rc is the closing gate's verdict).
- check_render_outcome_negative_tests +
  gate_negative_tests rc 0 in sweep (PM-B15-10a:
  CE-B15-H6 credit geometry, credits raised to the
  shared margin; re-run rc=0 again after
  PM-B15-11's check_render changes).
- test_v211_batch7c: sweep rc=1 -> scoped re-run
  OK, 18 tests (PM-B15-11a, CE-B15-B1).
- test_youtube_upload: sweep rc=1 -> scoped re-run
  OK, 64 tests (PM-B15-12a, CE-B15-B1).
- py313-test_v211_batch6: sweep rc=1 -> scoped
  re-run OK, 34 tests (PM-B15-12b, CE-B15-H10 —
  the CE pre-registered this movement verbatim).
- test_v211_batch7: sweep rc=1 -> scoped re-run
  OK, 16 tests (PM-B15-11b: one H7 CODE defect —
  union-of-all-page-lines containment — fixed in
  check_render + pixel_oracle slicing page
  confinement, plus the fixture's passage rows).

Everything else is at its baseline value, including
the six standing py3.12-environment rc=1s (each
with its py3.13 counterpart at rc=0 where one
exists) and v27_negative_tests rc=1 (no py313
counterpart; unchanged).

### 7.3 Corpus grid (item B's standing watch)

corpus_replay_post.py over corpus-tree-post (the
PRE tree + the batch's changed files overlaid;
packets byte-identical): results.json diff vs
corpus-pre/results.json = ZERO diffs across all
10 packets (E1, E3–E10, LAB), every check and every
verify. No shipped seal re-opened; the standing
PRE FAILs (E1 final_package; E6 full_render +
final_package; E9 text_lock + voice; E10 text_lock
+ scene_sample + final_package checks, voice +
full_render verifies; LAB text_lock + scene_sample
checks, voice + full_render verifies) are
unchanged, as CE-B15-B5 requires.

### 7.4 Shipped-master flash (CE-B15-NONE)

flash_check.py logic untouched by this batch.
Re-run on the shipped masters in the continuation:
E9 (runtime/e9/full/e9-full-v2.mp4): FLASH PASS,
17,134 frames, 16 flashes. E10
(runtime/e10/full-render/e10-full.mp4): FLASH
PASS, 16,873 frames, 20 flashes. Both counts are
identical to Batch 14's recorded evidence.

CORRECTION (2026-11-30, red-team finding F-1 + شورا
decision): both PASS verdicts above are UNVERIFIED.
The frozen flash checker is proven blind to
phase-offset strobing (a 5 Hz two-band strobe passes
with 0 transitions when one band lags 1 frame; the
coordinator reproduced this by execution). These
verdicts stand in the record as UNVERIFIED until the
E9/E10 re-judgement with the coordinator's
independent scan (flash_scan.py, sha256
f89affb1c1195360a2ebbb2b4b74aca3cc3c4635c59951392334dc7671887438)
lands in the Batch 17 Segment B acceptance note.
شورا (6 voices, 2026-11-30) decided B with a
tripwire: no freeze exception unless the
re-judgement shows the pattern in a shipped
episode; if it does, the reset fix + standing test
follow at once under the freeze rule's own terms.

### 7.5 End-to-end CLI runs (one per touched tool)

- render_chunks.py: the B15 A1 repro driver run
  (join + assembly + final_gates PASS, final.mp4
  sha256 115951fd… from the repro) + batch11's CLI
  chunk/join runs.
- final_gates.py: independent CLI runs in the A1/A2
  fixtures and B11-3's control (sync_offset=PASS on
  the assembled final).
- episode_state.py (CLI): the corpus grid — 10
  packets x check per stage + verify per
  transition, from the copied tree.
- check_render.py: driven as a CLI by batch7's
  section-D cases, the §H H7 cases, and both
  negative suites (all green above).
- flash_check.py: §7.4 (the shipped masters).
- deliverable_spec.py: direct run on the shipped
  spec, rc=0; consumed via the shared loader by
  render_chunks / final_gates / check_render /
  pixel_oracle in every run above.
- publication_step.py: test_publication_step rc=0
  in the sweep (its CLI is exercised end-to-end by
  that suite + test_youtube_upload's boundary
  tests).
- episode_build.py, still_preflight.py,
  face_overlap.py, bake_grade.py, run_rollup.py,
  dispatch_runner.py, package_render_inputs.py,
  pixel_oracle.py, small_speaker_check.py,
  determinism_check.py, validate_shotlist.py,
  window_gates.py, word_sync_audit.py: exercised
  end-to-end as CLIs/modules by their batch suites
  (3, 5, 6, 8, 12, 13, 14) and the negative suites
  in the final sweep, all at baseline-or-better
  values per §7.2; face_overlap additionally by
  the batch6 scoped re-run (§7.2).
- render.yml (both copies): the A4 fixture asserts
  the workflow consumes final_gates and the two
  copies stay byte-identical (suite green).
- layout.mjs / limits.json / limits.mjs /
  deliverable-spec.json / DELIVERABLE-SPEC.md:
  data + doc sides of items F/G/H6; consumed in
  the check_render and spec runs above; the two
  render.yml copies and the spec/doc pair are
  asserted consistent by the suites.

## 8. Residuals (named, with owners)

- R-B15-1: the targeted re-check (parent-level,
  already planned) still owes the per-field
  spec-mutation sweep and the referred شورا
  questions (flash 204 gamma point; the 50↔100
  patch stimulus). Owner: main agent, post-merge
  gate. This batch does not close it.
- R-B15-2: PM-B15-5's original contention-flake
  theory stands REFUTED in the record (PM-B15-6);
  no action — kept so the refutation is not lost.
- R-B15-3: the §H H7 fixture's shifted-band plant
  now fails via the "covers no ink line" refusal
  rather than a containment shortfall message; the
  assertion (section D FAIL) is unchanged and the
  semantics are recorded in PM-B15-11. No action.
- R-B15-4: lessons append stays deferred:
  runtime/v211-triage/lessons-pending-batch15.json
  (5 entries) is written; append_lesson.py is NOT
  run by this batch (rebind after branch
  convergence, per the programme plan). Owner:
  main agent at merge time.
- R-B15-5: five older suites carry five tests that
  only work with this machine's folder layout
  (queued for Batch 13 in the programme plan,
  pre-dating this batch); untouched here.

## 9. Self-review (continuation builder)

Spec compliance: items A–G, H1–H9, H10–H13 are all
implemented and fixtured; every pre-registered CE
is accounted for in §7.2/§7.3/§7.4 (A1, A2, B1–B6,
C1, H6, H10, NONE explicitly; the remaining CEs
moved nothing outside their suites, which the
sweep diff proves). Two implementation defects in
the first builder's work were found and fixed by
the continuation (PM-B15-6/7), and one in the
continuation's own first H7 reading (PM-B15-11:
the union-all containment was the first builder's
implementation; the defect was confirmed and fixed
rather than fixtured around — the batch7 fixtures
took only the modelling half). Three expectation
rewrites in migrated suites change what is
asserted, each measured before it was written and
each recorded at its PM: the Batch 2 restamp
partition (PM-B15-9d), the episode_state in-release
verify (INCOMPLETE per verify_stage's documented
contract, PM-B15-10b), and B11-3/B11-5's
assembly-era assertions (PM-B15-9c). No assertion
was deleted without a named replacement.

Quality: the fixes are root-level (mux timeline,
window geometry, containment semantics, slicing
region) rather than per-case patches; the
governed-chain kit is one pattern reused across
five suites instead of five improvisations. The
honest blemish: PM-B15-9(e)'s premature
"everything else is at baseline" claim, corrected
by PM-B15-10 and now part of the batch's own
lessons file. Verification was read from final
receipt lines and exit codes throughout; the one
suite killed mid-run (the first final sweep) was
resumed, not re-claimed.

## 10. Coordinator acceptance (two-stage review, 2026-11-27)

ACCEPTED. Stage 1 (spec compliance): items A–G,
H1–H9, H10–H13 all present and fixtured; the
continuation's account of the takeover state
(H12+H13 unimplemented, §§7–9 unwritten) matches
the disk state the coordinator inspected at the
first builder's silent stop. Stage 2 (quality):
the three continuation fixes are root-level (mux
timeline, estimator window geometry, containment
semantics), and every regression-suite migration
the coordinator spot-checked in the diff carries
its measured adjudication (PM-B15-9d restamp
partition probed before rewrite; PM-B15-10a credit
geometry — controls made honestly clean under the
STRICTER shared margin; PM-B15-11b code fixed, not
fixtured around; PM-B15-12b movement exactly as
CE-B15-H10 pre-registered). flash_check's only
change is the shared spec loader; verdicts
identical to Batch 14 (§7.4).

Coordinator's own fresh runs on eea31a9
(2026-11-27, this review): test_v211_batch15
ALL PASS rc=0; test_v211_batch15_h ALL PASS rc=0;
test_episode_state 154 tests OK rc=0. Corpus grid
zero-diff and the adjudicated sweep stand as
recorded in §7.2/§7.3.

Standing residuals carried forward, unchanged:
R-B15-1 (targeted re-check + the referred شورا
questions, post-merge), R-B15-4 (lessons append at
branch convergence). The batch is accepted for
push; merge waits on the targeted re-check per
the programme plan.
