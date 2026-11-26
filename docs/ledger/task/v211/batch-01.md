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

Fixture suite: `scripts/test_v211_batch1.py` — 34 tests
(33 at first green; +1 addendum fixture from post-mortem 6).
RED receipt: `fixtures-red.txt` (27 red for the target
reasons, 4 pass-by-design controls, 1 env skip) +
`fixtures-red-addendum.txt` (the final file re-run against
3303ae5 after the F-42 applicability refinement reworked the
WindowGatesMigration pair: 28 red, 4 controls, 1 skip).
GREEN receipt: `fixtures-green.txt` — 3.12: OK (skipped=1,
the cv2 control); 3.13+kitdeps313: OK with zero skips (the
full-preflight control ran for real).

Coverage by brief item: runner status model (declared-N/A
overridden to INCOMPLETE; CannotRun; empty item list;
seal_verdict accepts PASS + derived N/A only; exactly one
check_runner.py in the repo — import identity); seal-core
markers (F-04/07/10/11/14/16/18/19/21/23/26/28/29, F-42
re-derived INCOMPLETE and derived-N/A-vs-recorded-PASS
agreement); validator (F-31/32/33/35); word-sync terminal
carry (F-36); window gates (F-42: empty input → all gates
not_applicable and none "pass"; subject-present-but-
unmeasured → incomplete); still_preflight consumption
(F-38/39 + layer propagation); stills pack (F-45); OCR scan
(F-44); packager closure (F-41: unresolved lock closure →
INCOMPLETE exit 3; presence refusals stay exit 1);
render_chunks outcomes (F-46); check_render outcomes
(F-43: section-not-run → INCOMPLETE, overall exit 1);
K2a (forced-CRLF byte identity, POSIX exclusion match,
item-41 derived lab path, write-site byte scan: zero
`.write_text(` remain in FROZEN tools + scripts non-test);
Singleton 42 (quota guard: boxes default, Actions only as
explicit exception when it fits, refusal when neither pool
fits; reservation race — two concurrent processes cannot
both reserve past capacity).

## Suite results on the branch (final)

- `scripts/test_*.py` — 15 suites (14 baseline + the new
  batch fixture suite), py3.12: **15 green**
  (test_project_authority green-by-skip, as at baseline).
- FROZEN negative suites — 34 by the `*_negative_tests.py`
  glob + `negative_tests.py` (35th file, exercised via
  v27's battery): **all green under their proper
  interpreter** (the four cv2-gap suites under
  3.13+kitdeps313), except the two pre-existing
  environment gaps recorded at baseline:
  - `text_scan_negative_tests` — tesseract binary absent.
    Note: its failure MODE improved under F-44 — the two
    OCR cases now report "SCAN INCOMPLETE: OCR could not
    run" instead of dying on FileNotFoundError; the
    fail-closed cases pass. Still red, same cause.
  - `v27_negative_tests` — 54/55 under 3.13, identical to
    baseline; sole failing case is the frozen-battery
    edge_grid harness (writes no grid.json in this
    environment).
- Canonical: **48/49 suites green** (baseline 47/48; the
  +1 is the new batch fixture suite), no red beyond the
  pre-registered CE list, and no CE-listed suite left red.
- Goldens: `git diff 3303ae5..HEAD --name-only` contains
  zero golden files — byte-identical by construction.

## Lessons

Three entries are written append-ready in
`lessons-pending.json` beside this file. They were NOT
appended through scripts/append_lesson.py in this branch:
this branch's journal ends at L427, so the tool would
mint L428/L429 — but those IDs are already taken by the
E10 lessons on the kit-wt-e10topic branch (L428 = the
Bache synthesis-alias lesson), and two different lessons
under one ID would corrupt every citation. Append them
after the branches converge (the tool's rebind command
exists for exactly this), or on the parent's instruction.

## Timing records

Per the W4 schema (Batch 0 §6): `timing/*.json` in this
directory, one record per task.

## Post-mortems

1. **Fixture attempt 1 was red for two wrong reasons.**
   Evidence: the no-narration validator fixture passed on
   baseline (the legacy packet's provenance check completed
   without narration), and the "controls" reused the same
   legacy packet, so they could not isolate the variable.
   Root cause: fixture packets were copied from a shipped
   shape instead of built minimal around the measured
   variable. Fix: fixtures rebuilt on the MEASURED
   text_block shape; controls given their own complete
   inputs. Verified: the re-run red receipt shows red only
   for the target reasons (see timing record).
2. **Baseline suite log kept in /tmp was lost** when /tmp
   was wiped mid-batch. Root cause: run records kept outside
   the workspace. Fix: all batch records live in this ledger
   directory / the runtime work dir; the baseline was
   re-derived from the pristine worktree and re-recorded.
3. **F-42 applicability refinement (design catch by the
   batch's own control).** The full-preflight control
   (PhotoFull + EndCard episode) exited INCOMPLETE because
   band_draw/count_window measured nothing. Root cause: the
   first F-42 rule ("zero checked → INCOMPLETE") ignored
   subject absence — an episode with no bands has no band
   windows to judge. Fix (the status model's own rule,
   applied inside window_gates.compute): zero-checked +
   subject present in the data → INCOMPLETE; zero-checked +
   subject absent → NOT_APPLICABLE, derived from the data;
   a run where NO gate measured anything exits 3. Seal side
   updated to match: _d6_machine_errors accepts
   NOT_APPLICABLE like PASS; the trust comparison treats
   derived-N/A vs a pre-v2.11 record's PASS with the
   record's own zero count as agreement (vocabulary change,
   not fact change). The two window-gate fixtures were
   reworked and re-run red against baseline (addendum
   receipt) before going green.
4. **Brief/inventory vs code — F-41.** The inventory
   describes a "7-package presence stub" in
   package_render_inputs; no such stub exists at 3303ae5 —
   readiness was presence-only (no closure check at all).
   Implemented the closure walk the brief intends
   (lock `packages` graph from the root package's
   dependencies, optionalDependencies excluded, peers not
   walked — conservative). Recorded here per the brief's
   "report what proved wrong, with evidence" rule.
5. **Item 41 derivation off-by-one (own error, caught by
   the fixture).** First derivation used
   `HERE.parents[3].parent` for the runtime tree; parents[3]
   of TOOLCHAIN/FROZEN_FORMAT_V1/tools IS the studio-work
   tree. Fixed to `HERE.parents[3] / "runtime" / ...`; the
   fixture's expectation (repo-root.parent / "runtime")
   was correct throughout.
6. **first_reveal subject definition (second F-42
   refinement, caught by the E8_55 preflight case).** The
   first subject table defined first_reveal's subject as
   "any manifest shot"; the gate's own skip rule judges
   only shots with NO real-image element but with text —
   E8_55 (statement over a text page) is skipped by
   design, so the derived verdict is NOT_APPLICABLE, not
   INCOMPLETE. Fix: every gate's subject predicate in
   compute() now mirrors the gate's own skip/iteration
   rules predicate-for-predicate (incl. text_hold
   counting credits as subjects, count_window requiring
   anchors/a count — a static value is not a counter).
   A batch fixture pins the image-shot shape; the E8_55
   GOOD cases in window_gates/asset_mix suites pin it
   end to end.
7. **Suite-enumeration miss + stub-JPEG fixtures (caught
   by the v27 battery).** The batch enumerated suites by
   the glob `*_negative_tests.py`, which misses
   `negative_tests.py` (the v2.7 consolidated suite, run
   only inside v27's frozen battery). Under F-31/F-33/
   F-35 it failed 8 GOOD cases; v27 dropped 54/55 →
   53/55. Root causes inside it: seven validator
   invocations without --narration (CE-2, fixed by
   deriving narration from each case's own cue texts,
   falling back to the pool's narration_line values where
   the old sections carry no cue texts); A1's text_block
   without a region key (CE-3, region: null recorded at
   construction); and pool assets written as 4-byte stub
   JPEGs (b"\\xff\\xd8\\xff\\xd9") that PIL cannot open —
   invisible at v2.10 only because check_contract_aspect
   swallowed the open failure (the F-35 hole itself).
   Fixed with real 100x100 JPEGs (inside every template's
   0.35..3.4 aspect envelope). v27 restored to exactly
   54/55, sole failure the pre-existing edge_grid
   environment case. Lesson recorded (pending L-entry 3
   covers the caller sweep; the enumeration miss is the
   same defect on the suite side).

## Two-stage review

Coordinator review, 2026-11-26 (the build agent ended after
the final suite runs without writing this section or its
report; the coordinator inspected the branch directly —
post-mortem: the work was complete except this section, the
final commit, and the push, all closed by the coordinator).

Stage 1 — spec compliance (BUILD-BRIEF-v3 Batch 1):
- Baseline + pre-registered changed-expectations list
  recorded BEFORE any code change (first commit is the
  ledger; red run precedes the fix commits). PASS.
- M1: the shared check runner now exists (exactly one
  `check_runner.py` in the repo — verified by the
  coordinator) implementing PASS / FAIL / INCOMPLETE /
  NOT_APPLICABLE with N/A derived from stage data, never
  declared; all 48 inventoried fail-open sites carry a
  recorded disposition (migrated / already-closed exemplar /
  applicability-by-data / owned by a named later batch).
  PASS.
- K2a: Table A+B write sites migrated to byte writes;
  W-09 digest now on raw blob bytes; item 41 lab path
  derived from the repo root; item 40b POSIX-form match.
  Runtime-only write sites honestly recorded as deferred
  to Batch 9 (they have no library home until the builders
  are promoted) — accepted, matches Batch 0 §8.2. PASS.
- Singleton 42: quota guard (boxes default, Actions only
  as an explicit fitting exception, refusal when neither
  pool fits) + atomic reservation store with a two-process
  race fixture. PASS.
- Red discipline: every fixture red against baseline
  3303ae5 before green; the F-42-reworked fixtures were
  re-run red (addendum receipt) before going green. PASS.
- Goldens: coordinator-verified — `git diff 3303ae5..HEAD`
  contains zero golden files. PASS.
- Lessons: three entries prepared in lessons-pending.json
  but deliberately NOT appended — this branch's journal
  ends at L427 and the tool would mint L428/L429, already
  taken by the E10 lessons on the kit-wt-e10topic branch.
  The reasoning is sound and recorded; ACCEPTED as a
  deferral: append via the rebind path after the branches
  converge, before the v2.11 merge is called complete.
- Suites: coordinator re-ran the fixture suite (34 tests,
  OK, skipped=1 under 3.12) and spot-checked the two reds —
  text_scan (tesseract absent, pre-existing) and v27
  (54/55, sole failure the pre-existing edge_grid harness
  case) — both identical to baseline. Canonical 48/49.
  PASS.

Stage 2 — quality:
- The F-42 subject-derivation refinement (post-mortems 3
  and 6) is the batch's real design catch: applicability
  now comes from each gate's own skip predicates, so a
  band-less episode derives NOT_APPLICABLE instead of
  becoming unsealable, and a subject-present-but-unmeasured
  gate is INCOMPLETE. This is the adjudicated status model
  applied correctly, and it is pinned by fixtures.
- Post-mortems are evidence-based throughout, including
  two own-errors (item-41 off-by-one; the suite-glob
  enumeration miss that hid `negative_tests.py`).
- F-41: the inventory's "7-package presence stub" does
  not exist at 3303ae5; the closure walk was implemented
  as the brief intends and the discrepancy recorded.
  Accepted.
- Nit fixed in this review: the fixture count in this
  ledger read 33 in two places; the final suite is 34
  (green receipt + coordinator re-run agree).

Verdict: Batch 1 ACCEPTED. Batch 2 may start.
