# v2.11 Batch 1 — M1 (runner) + K2a (byte-identity/paths) + Singleton 42

Branch: `task/v211-build` from v2.10 main `3303ae5`.
Spec: BUILD-BRIEF-v3 §1 rows 2, 15a, 17; §2 Status model + Batch 1;
§5 review gates. Inventory: Batch 0 report §1 (48 fail-open sites),
§2 (write/hash sites), §5.2, §6 (W4 schema).

## Baseline (recorded BEFORE any code change, 2026-11-26)

Interpreters: default `python3` = 3.12.3 (no cv2). Face-capable:
`runtime/python313/bin/python3.13` + `PYTHONPATH=runtime/kitdeps313`
(cv2 5.0.0, PIL). still_preflight-invoking suites are only
meaningful under the 3.13 combo.

- `scripts/test_*.py` — 14 suites, py3.12: **14 green.**
  Green-by-skip: `test_project_authority` (skipped=1);
  `test_stage_preflight` prints a workspace-resolution notice
  and its unittest part is OK.
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/*_negative_tests.py` — 34
  suites. Under py3.12: 28 green, 6 red. Under 3.13+kitdeps313
  the four cv2-gap suites (asset_mix, fix3_face, preflight,
  window_gates) go green — their 3.12 red was the face layer's
  environment gap, not a code failure (fix3_face's own text:
  "the face suite cannot run here and must not report PASS").
- Red at baseline under BOTH interpreters (pre-existing
  environment gaps, not Batch 1 scope):
  - `text_scan_negative_tests` — the `tesseract` binary is not
    installed; its two OCR cases raise FileNotFoundError. The
    fail-closed cases (SCAN EMPTY) pass.
  - `v27_negative_tests` — 54/55 under 3.13 (53/55 under 3.12);
    the failing case is the frozen-battery edge_grid sub-suite:
    its grid generation writes no `grid.json` in this
    environment (standalone edge_grid suite: green under 3.12,
    red under 3.13 — environment-sensitive harness, untouched
    by this batch).
- Canonical baseline: **47/48 suites green** under their proper
  interpreter; the 2 reds above are recorded environment gaps.
- Clean-corpus note: the suites above carry the shipped-episode
  shapes (E7–E10-derived packets in test_episode_state,
  trust-model and the negative suites); they are this batch's
  clean corpus. Goldens: no golden file is touched by this
  batch (verified at batch end by `git status`).

## Changed-expectations list (PRE-REGISTERED before the runner change)

Per adjudication-2 item J. Each entry names the behaviour that
changes and the inventory site that forces it. Anything red at
batch end that is NOT on this list and was green at baseline is
a regression, not an expectation change.

- CE-1 `scripts/test_episode_state.py`: cases that record/verify
  a governed (≥ PROOF_FROM, 2026-11-26) text_lock entry with NO
  bound quotes_plan and expect success → now refuse with an
  INCOMPLETE marker (F-28). Cases relying on silent [] from
  unreadable narration / stills pack / pack questions / D6
  receipt shotlist / evidence file (F-10, F-11, F-16, F-19,
  F-23, F-26, F-29), malformed overrides.json (F-14),
  unregistered evidence role (F-18), governed entry with
  unparseable declared/first-seal dates in the backfill check
  (F-04), governed voice entry with base=None (F-21), or a git
  subprocess failure mid-check (F-07) → INCOMPLETE refusal
  instead of a silent pass.
- CE-2 Validator suites (fix2/fix3 validator, validator_fuzz,
  and any suite invoking validate_shotlist): a run WITHOUT
  `--narration` that expects PASS (exit 0) now exits non-zero
  with an INCOMPLETE entry (F-31); the PASS line claims
  narration checking only when `--narration` was supplied.
- CE-3 Validator band-fit: a pool text_block with no recorded
  `region` now yields INCOMPLETE (F-33) instead of a clean pass.
- CE-4 still_preflight: an invocation WITHOUT `--narration`
  expecting a written record (e.g. preflight_negative_tests'
  GOOD case) now ends INCOMPLETE, exit 3, no record (F-39).
  A zero-shot packet ends INCOMPLETE (F-38).
- CE-5 Packager (fix3_packager_negative_tests): a lock whose
  dependency closure is incomplete (the 7-package presence
  shape) refuses as INCOMPLETE, exit 3 (F-41) instead of
  passing; presence failures (no @remotion/cli declared, no bin
  provider, no lock at all) stay hard refusals (exit 1).
- CE-6 window_gates suites: a gate over zero measurable
  elements reports status "incomplete", not "pass" (F-42);
  still_preflight treats an incomplete window gate as
  INCOMPLETE (exit 3), distinct from a gate FAIL (exit 1).
- CE-7 check_render outcome suites: a section that did not run
  (segments given, not blocked) reports outcome INCOMPLETE and
  the run exits 1 instead of overall PASS (F-43).
- CE-8 build_stills_pack: a still that cannot be opened makes
  the pack build INCOMPLETE (exit 3) instead of a silently
  shorter sheet (F-45).
- CE-9 unexpected_text_scan: a still whose OCR pass fails is
  reported scan-incomplete for its shot (F-44) instead of
  "0 words read".
- CE-10 `scripts/test_stage_preflight.py`: the no-draft
  diagnostic path prints a loud DIAGNOSTIC-ONLY notice
  (output-only change) (F-47).
- CE-11 `scripts/test_fix3_packet_csv.py`: the research/TOOLS
  exclusion matches on the POSIX form of the path (item 40b);
  Linux expectations unchanged.
- CE-12 Writers migrated by K2a (inventory §2): on Linux the
  written bytes are unchanged (LF already); any suite asserting
  record bytes keeps its expectation. A failure here is a
  regression.

## Fail-open site dispositions (Batch 0 inventory §1, 48 sites)

Migrated to INCOMPLETE in this batch (cannot-run / empty-input
now surfaces through the runner's status model):
F-04, F-07, F-10, F-11, F-14, F-16, F-18, F-19, F-21, F-23,
F-26 (unreadable half), F-28 (governed-era half), F-29
(unreadable half), F-31, F-32, F-33, F-35, F-36, F-38, F-39,
F-41, F-42, F-43, F-44, F-45, F-46, F-47.

Already fail-closed / already on the incomplete channel at
v2.10 (verified exemplars; behaviour NOT changed):
face_overlap FaceCheckUnavailable path, proof_narration
dictionary violation, golden_diff empty-frame refusal,
unexpected_text_scan empty-scan refusal, F-34 (validator
add_incomplete for unreadable ink probe), check_render CHECK
ERROR path, _bound_preflight BLOCKED, _load_register errors.

Applicability-by-data (the runner derives NOT_APPLICABLE from
stage data; sealing outcome unchanged in this batch — the era
basis itself is DATE/A1's, Batch 2): F-01, F-02 (caller's
existence check, not a verdict), F-03, F-05 (all seal paths
pass record_path), F-06 (record outside a git work tree — data
derived; the C-F5 design deliberately skips exported packets),
F-08, F-09, F-12, F-13, F-17 (stage half), F-20, F-25, F-27
(era half).

Owned by a later batch (recorded here so the migration is
complete on paper): F-15 (display surface, not a verdict path),
F-22 + F-24 + F-26/F-29 suffix halves + F-30 (Class C, Batch
7), F-37 (Class F, Batch 8), F-40 (Class B, Batch 6), F-48
(Class G measurer, Batch 4; its validator half is F-33, here).

## K2a write-site dispositions (inventory §2)

Repo Table A sites migrated to binary writes: W-01
(still_preflight record), W-02 (sync_library), W-03
(measure_fonts), W-09 (check_render git-show digest — read
side, now hashes the blob's raw bytes), W-10 (bake_grade
manifest), W-11 (render_chunks run record), W-12 + W-13
(scripts/episode_state.py CLI: overrides.json write,
override-ledger append).
Repo Table B sites migrated: W-14 (render_chunks segments +
concat list), W-15 (window_gates record), W-16 (check_render
outcomes), W-17 (asset_mix record), W-18 (publication_step),
W-19 (studio_status, bootstrap_sandbox), W-20 (bake_grade
record/stats), W-23 (run_edge_grid harness), W-24
(small_speaker_check, unexpected_text_scan report), W-25
(inventory/ledger tooling writers).
Runtime-only sites (per-episode copies, not repo files —
W-04..W-08, W-21, W-22): cannot be fixed in the library; they
are fixed when Batch 9 promotes the episode builders into the
library (inventory §8.2). Recorded as deferred, not done.
Digest sites: all already computed on bytes (inventory §2
fact 1) except W-09, fixed here.
Item 41: fix3_crossfade_negative_tests hardcoded
`/home/hatch/...` lab path → derived from the repo root.
Item 40b: test_fix3_packet_csv exclusion → POSIX-form match.

## Fixtures and red/green receipts

Fixture suite: `scripts/test_v211_batch1.py` (new). Every
fixture is run against the pre-fix code (baseline commit
3303ae5, via a pristine worktree) for its RED receipt before
the fix lands, then GREEN on this branch. Receipts are the
suite's own PASS/FAIL lines, recorded verbatim in
`fixtures-red.txt` / `fixtures-green.txt` beside this file.

(fixture list and receipts appended as the work lands)

## Timing records

Per the W4 schema (Batch 0 §6): `timing/*.json` in this
directory, one record per task.

## Post-mortems

(none yet)

## Two-stage review

(appended at batch end)
