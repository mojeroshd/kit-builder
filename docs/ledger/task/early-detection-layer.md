# Early-detection layer — task ledger

Branch: `task/early-detection-layer` (from origin/main `ea2b08e`,
library v2.1). Step: Gate 4 tooling (frozen-format funnel). Reuse:
check_render.py section A (existing text-overlap + plate-lead gates),
contact_sheets.py layout, the tesseract TSV route of the episode
band pipelines, episode_state.py's cold_review machinery (D13/F7).

## Goal

The owner asked (2026-11-23, main chat) why defects surface only
after rendering and approved the coordinator's 4-method
early-detection proposal (👍, 2026-11-23): catch the E7 defect
classes in data, stills and structured cold review BEFORE the video
render spends the time and tokens. This build adds the layer to the
frozen-format funnel; it changes no template behaviour (goldens
unchanged).

## Inventory survey (before any new design)

- check_render.py section A already gates (root-fix, L383):
  text-vs-text overlap while co-visible (> 0.5 px²), and a
  plate-lead gate (gates.plate_max_lead_s = 0.3) that pairs a plate
  with its text by GEOMETRIC CONTAINMENT and silently skips a plate
  with no contained text (`if not kids: continue`).
- The two E7 escapes map exactly onto the gaps in that pairing:
  (a) the court-DocPage caption PLATE covered the credit's glyphs —
  the covering element was a plate, and the text-vs-text check
  cannot see a plate; (b) a plate whose content is not contained
  in its box (or that carries nothing) escapes both the hug and
  the lead gates.
- Survey of every plate element in the E1 (76 shots) and E7 (55
  shots) manifests: 124 plates; the only plate with neither
  contained nor id-matched text is `B2_C5:chart-plate` (excluded
  by the existing `:chart-plate` rule). A plate-vs-foreign-text
  check and an orphan-plate fail therefore have zero false
  positives on all shipped data.
- OCR: no OCR module exists in the repo. The established route is
  the system `tesseract` binary via subprocess TSV — the DocPage
  band pipelines' route (episode builds' make_pool.py). The scan
  tool uses the same route; nothing new is installed.
- contact_sheets.py assembles review sheets from RENDERED video
  segments. The stills pack needs the same layout from probe
  STILLS (pre-render), so the pack builder reuses its layout
  constants and narration-strip design on still files.
- episode_state.py's cold_review gate (D13/F7) is the record
  pattern to mirror for stills_review: cutoff date, mandatory
  gemini-web route, triage_ref resolving to a structured triage
  file, triage_sha256 pinned on sealed entries.

## Plan

1. Manifest math checks in check_render.py section A:
   plate-vs-foreign-text overlap; orphan-plate fail; id-paired
   plate-lead. Negative tests in tools/gate_negative_tests.py
   built from the E7 type-case geometry/numbers. (Gate-file
   commit, five-move summary.)
2. tools/unexpected_text_scan.py: OCR probe stills of
   non-document shots; flag words neither declared on screen nor
   recorded in the pool asset's audit fields. Triage report, not
   a hard fail; an empty scan fails closed. Negative tests.
3. Stills-review record: episode_state.py `_stills_review_errors`
   (rules D14/F8, cutoff 2026-11-24), STAGE_RULES.md lines,
   `--stills-review` CLI, tests in scripts/test_episode_state.py.
   (Gate-file commit, five-move summary.)
4. tools/build_stills_pack.py: contact sheets of ALL shots'
   probe stills + questions.json (muted-viewer probe expected
   readings extracted from the shotlist/manifest) + pack.json
   with per-sheet hashes. Stills cold prompt added to the
   cold-review skill (kit skills/ copy).
5. DECISIONS entry (owner approval, 2026-11-23) + FROZEN_FORMAT_V1
   build record.
6. Proof: negative tests fire on the E7 type cases and pass on
   clean data; the new checks run over the E1 + E7 manifests; the
   OCR scan runs over the E7 sample stills (pre-fix data: the
   HOUSEKEEPING flag expected); all suites green; goldens
   unchanged. Lesson appended (next after L383).

## Results

1. **Manifest math checks — DONE, commit `0f2c676`.** Section A
   gains plate-vs-foreign-text (≥90% containment = the plate's
   own text; any other co-visible overlap > 0.5 px² fails),
   orphan-plate fail (kid-less plates fail; `:chart-plate`
   keeps its recorded exclusion), and id-paired plate-lead
   (statement onsets via wordTimes/groupTimes/shotlist props,
   mirroring `_kid_onset`). 7 new gate negative tests from the
   E7 type-case geometry at the real 960×540 scale: gate suite
   18/18 PASS; negative_tests and render_pipeline_negative_tests
   PASS. Shipped-data proof (stash-compared): the modified
   checker on the E1 manifest reports exactly the same 3 known
   residuals as the unmodified checker — zero new findings; on
   the corrected E7 manifest, CHECK PASS.
2. **Unexpected-text scan — DONE.** `tools/
   unexpected_text_scan.py`; negative suite
   `tools/text_scan_negative_tests.py` 4/4 PASS (undeclared word
   flagged, declared words not; clean still passes; empty map
   and document-only map both exit 1 SCAN EMPTY). OCR recipe as
   recorded in the tool docstring (options before input;
   grayscale + autocontrast; whole-frame 2×, 3×2 tiles, 4× edge
   strips each read under PSM 11 AND PSM 6) plus two tolerances
   added after the first suite run caught tile-fragment garbles
   of declared words: interior crop-edge words are dropped as
   truncated-by-construction, and a read within one letter of a
   declared word counts as that word. The PSM 6 strip pass was
   added after a re-run in a replaced VM garbled the running
   head under PSM 11 only (HOUCSEAEEPIANG, conf 30, below the
   flag floor): under PSM 6 the same strip reads HOUSEKEEPING.
   cleanly at conf 75 — OCR mode is as load-bearing as scale on
   letterpress page furniture. E7 proof on the PRE-fix stills
   against the POST-fix records: HOUSEKEEPING flagged (conf
   75) among a small set of OCR-noise and column-edge flags
   (ANES, SHAPE, YORK-L — triage noise, adjudicated here as
   misreads of the ship engraving's own texture and the
   declared "New York-bound"); THOUSAND also flagged — an
   artifact of mixing pre-fix stills with post-fix records,
   stated here rather than hidden. Cost ~2–4 min/still on this
   VM; parallelizable per shot.
3. **Stills-review record — DONE, gate commit `f03bf31`.**
   episode_state.py `_stills_review_errors` + MACHINE_RULES
   D14/F8 + STAGE_RULES.md lines (adoption 2026-11-24, the day
   after the decision, so E7's in-flight scene_sample seals
   under D13 alone and every later entry binds) + CLI
   `--stills-review`. Tests: new StillsReviewGate class, 11
   cases; scripts.test_episode_state 77/77,
   scripts.test_youtube_upload 46/46, test_rules_docs 12/12.
4. **Stills pack + muted probe — DONE, commit `dfac275`.**
   `tools/build_stills_pack.py` + `tools/
   stills_pack_negative_tests.py` 4/4 PASS (complete set builds;
   hash chain verifies; expected readings correct incl.
   key-still selection; a shot without a still fails the build,
   named). On the real E7 data the builder fails closed naming
   the 53 shots that have no probe stills yet — the designed
   completeness behavior (the E7 samples build kept only two
   ad-hoc stills). The stills cold prompt is a new fixed
   artifact in skills/cold-review/SKILL.md; the verbatim video
   prompt is untouched. NOTE for the coordinator: the installed
   copy at ~/workspace/custom-skills/cold-review/SKILL.md needs
   the same section (skill sync rule).
5. **Docs — DONE, commit `2dc6547`** (DECISIONS entry +
   FROZEN_FORMAT_V1 build record).
6. **Proof sweep.** Frozen suites: gate_negative_tests PASS,
   negative_tests PASS, render_pipeline_negative_tests PASS,
   text_scan 4/4, stills_pack 4/4. Goldens: `git diff
   origin/main` shows zero changes under src/ and goldens/ —
   no template behavior changed, so golden renders cannot move.
   `TOOLCHAIN/run.py test` (Phase-1 acceptance) does not run in
   this fresh worktree: it stops at its own setup check
   ("Missing Python dependencies" — the worktree lacks the
   provisioned dep tree the main clone carries; fetching was
   not needed for this build). For reference, the same command
   on the untouched main clone completes with pre-existing
   failures (712 ran, 6 failures, 100 errors, handoff blocked
   on an unrelated Text Lock fixture) — none of it touches this
   build's surface. The binding suites above are the proof, as
   in the root-fix build.
7. Lesson appended via append_lesson.py (next after L383) on
   this branch; merge to main hook-clean follows.
