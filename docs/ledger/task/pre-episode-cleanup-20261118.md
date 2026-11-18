# Pre-episode cleanup — bounded scope (2026-11-18)

Task branch: `task/pre-episode-cleanup-20261118` (kit-builder; Studio uses the same
branch name if its docs need a touch). Authorization: owner approved the bounded
cleanup in the main Muse («پیشنهاد خودت رو انجام بده»), recorded in
docs/DECISIONS.md at main `242c3ab`; the timing-tolerance ruling itself is the
2026-11-18 DECISIONS entry at `b67b477`.

Reuse: workflow-audit-01 implementation report (items 8 and 10); lesson L345;
the recorded kit environment (scripts/environment-manifest.json).
Step: post-E2 workflow repair — bounded pre-episode cleanup, exactly two items.

## Scope (exactly two items; nothing else)

1. **Sub-one-third-second timing tolerance.** Timing discrepancies strictly
   under 333 ms in subtitle/alignment TIMING checks pass with a recorded note
   instead of failing the step (owner ruling, DECISIONS `b67b477`). Content
   checks (subtitle words == locked narration) stay exactly as strict.
   - Kit `scripts/publication_step.py` `validate_srt` (the check that failed
     closed on the real E2 candidate over a 1 ms cue overlap, item 8 / L345):
     named constant, note recorded in the step's manifest output, regression
     tests (1 ms passes with note; ≥333 ms fails; word mismatch still fails).
   - Studio side: the global SRT assembly is a documented procedure
     (lean-render README, chunked path step 5), not code — no Studio code
     validates cross-chunk cue ordering (`srt-export.cjs` exports one render's
     cues; the only ordering validation is the kit Gate 5 check). The README
     step is aligned to the ruling (tolerance with a note; no clamping, no
     rewriting of delivered files).
   - Re-run the Gate 5 publication step once against the real E2 candidate
     package (private draft only) to prove it now completes.
   - The accepted E2 candidate's files are NOT modified.
2. **F10 code-identifier follow-up** (implementation report, item 10): the
   remaining old three-agent identifiers in code, renamed only where that is
   behaviour-preserving; load-bearing identifiers are kept with the reason
   recorded here (per the task's explicit escape hatch).

Explicitly out of scope (owner decision, DECISIONS `242c3ab`): the 165
pre-existing extended-suite failures; retiring legacy dispatch paths (F14);
any episode work; any render; any provider call; publication.

Merge criteria (owner 2026-11-10): documentation check + default suite + task
tests pass; extended suite shows no NEW failures versus main. Kit merges
before Studio (C41).

## Baselines (fresh, this branch at 242c3ab, recorded environment)

- `scripts/test_publication_step.py`: 31 tests OK.
- Real E2 candidate `validate_srt` (handoff narration vs
  runtime/e2/pieces/pkg/captions.srt): FAILS with 'SRT cue overlap or
  nonmonotonic time' — the exact item-8 failure, reproduced before the fix.
- Lesson-routing snapshot: `future_routes` recorded for all 345 journal
  entries (baseline for the Item 2 invariance proof).

## Item 2 — identifier analysis (before any change)

Every AI1/AI2 identifier named in the follow-up derives from one root fact:
the toolchain ships two distribution packages whose top-level folder names
are `AI1_Research_Agent` and `AI2_Pipeline_Agent`
(`TOOLCHAIN/SYSTEM/modules.json` `managed_roots`, 756 distributed files;
`TOOLCHAIN/SYSTEM/manager.py` refuses any other registry roots;
`TOOLCHAIN/RELEASE.json` role exports under `.build/role-archives`).

- `scripts/append_lesson.py` role loop + `TOOLCHAIN/tests/role-byte-locks.json`:
  the lock keys are distribution-relative paths of the shipped packages
  (incl. each role's `EXPERIENCE_JOURNAL.jsonl`). Renaming = renaming the
  shipped layout.
- `TOOLCHAIN/SYSTEM/front_build.py` `RESEARCH_TARGET` and the
  `.front-work/AI1_Research_Agent/TOOLS/…` staging used by
  `front_test_runner.py` / `front_test_environment.py`: the staging tree
  mirrors the research tool's distribution path by construction
  (`destination = '.front-work/' + RESEARCH_TARGET`).
- `front_route.py` publish readiness check and `manager.py`'s publish entry:
  `TOOLCHAIN/.work/AI2_Pipeline_Agent/publishing.py` is the manager-built
  distribution file itself; same for `audioflow/technical.py`,
  `module_acceptance.py`, `project_workflow.py` `.work/AI2_Pipeline_Agent`
  candidates.
- `TOOLCHAIN/SYSTEM/reference-nonkit.json` classifies external paths under
  these names; owner-facing docs (e.g.
  `TOOLCHAIN/RULES/reference/production/GITHUB_ACTIONS_PERSIAN.md`) instruct
  the owner to extract and use the `AI2_Pipeline_Agent` folder by that name;
  already-distributed copies and private releases carry the layout.
  Renaming the roots would change the shipped product surface — a behaviour
  change, excluded by the item's own "without changing behaviour" bound.
  **Decision: keep all distribution-derived identifiers; recorded here.**
- `scripts/stage_preflight.py` `COMMON_TAGS` 'advisor': ~90 journal entries
  (L56–L135, L175–L190, L246–L248, L263, L272, L312, L333, …) carry the
  immutable stage tag `advisor`; the journal is append-only with a byte-exact
  history proof (C25), so the tag cannot be renamed in existing entries, and
  removing it from COMMON_TAGS would change future routing semantics for
  advisor-tagged lessons (they would fall to the unknown-tag branch or their
  gate tags instead of the common set). **Decision: keep 'advisor' as the
  legacy routing key for that immutable history, and add 'main-agent' as the
  common tag for new lessons** — additive only; a snapshot test proves every
  existing entry's routing is unchanged.
- Studio code contains no AI1/AI2 identifiers (only historical ledger JSON
  records, which are history and are not rewritten).

## Results

- **Item 1 (kit) — done.** `scripts/publication_step.py`: named constant
  `TIMING_TOLERANCE_MS = 333` citing the ruling; `validate_srt` accepts an
  optional `notes` list — a cue starting before the previous cue's end now
  fails only when the overlap is ≥ 333 ms; below that it records a note
  (cue number, overlap ms, ruling reference, "no correction applied").
  `run()` collects the notes into the draft manifest
  (`timing_tolerance_notes`) and prints them as `TIMING NOTE:` lines.
  The word-stream equality check is untouched. Tests
  (`scripts/test_publication_step.py`, 31 → 35): the old `test_overlap`
  (1 ms, expected rejection — it encoded the pre-ruling behaviour) is
  replaced by `test_overlap_within_tolerance_passes_with_note` (1 ms passes,
  one note), `test_overlap_just_below_tolerance_passes` (332 ms),
  `test_overlap_at_tolerance_rejected` (333 ms),
  `test_overlap_above_tolerance_rejected` (400 ms) and
  `test_changed_word_with_tolerated_overlap_still_rejected` (content check
  unaffected). Registry rows updated in `front-test-boundary.json` and the
  accepted count/digest recomputed in `front_acceptance.py` (35,
  `40de2d04…`; the recomputation method was first verified to reproduce the
  previous digest `144162d6…` exactly). Fresh run: **35 tests OK**.
- **Item 1 (Gate 5 re-run) — done, completes.** The publication step was
  re-run once against the real E2 candidate (handoff
  `runtime/e2/handoff/HANDOFF_V31.zip`, ledger
  `runtime/e2/publication-ledger.json`, authored
  `runtime/e2/publication-authored.json`, SRT + SHA256SUMS from
  `runtime/e2/pieces/pkg/`, release
  `test-e2-full-candidate-20261118-01`). Result: exit 0, private draft
  written to `runtime/e2/publication-draft-rerun-20261118/` (draft.md,
  captions.srt, manifest.json; status PRIVATE_DRAFT,
  `not_approved_for_publication: true`, 95 cues) with exactly one timing
  note — cue 82, 1 ms, accepted under the tolerance. The candidate's own
  `captions.srt` is byte-unchanged (SHA-256 `b8625c18…` before and after).
- **Item 1 (Studio docs) — done.** No Studio code validates cross-chunk cue
  ordering, so nothing to change in code; `lean-render/README.md` chunked
  path step 5 now states the ruling (sub-333 ms seam overlaps pass Gate 5
  with a recorded note; keep exported cue times, do not clamp or rewrite),
  superseding the clamp remedy proposed in L345.
- **Item 2 (code) — done (additive only).** `scripts/stage_preflight.py`
  `COMMON_TAGS` gains `'main-agent'` with a comment recording why 'advisor'
  stays (immutable journal history). New assertions in
  `scripts/test_stage_preflight.py` (standalone file, not in the suite
  registry): 'main-agent' alone and with a gate tag routes to all gates;
  legacy 'advisor' still routes to all gates. Fresh run: **18 tests OK**.
  Invariance proof: `future_routes` computed for all 345 journal entries
  before and after the change — **0 differences**.
- **Item 2 (kept identifiers) — recorded, not renamed.** All distribution-
  derived AI1/AI2 identifiers (manager/modules/byte-locks/build staging/
  route readiness/reference registry) and the 'advisor' routing key are
  kept for the reasons in the analysis above: they name the shipped
  distribution layout and the append-only journal's routing keys, so
  renaming them would be a behaviour change, which the item forbids.

## Merge-gate verification (fresh, clean clones, recorded environment)

Environment: CPython 3.13.18 standalone, deps from the lock + extras
(`test-deps` → the recorded deps dir), `LEDGER_TEST_ZOD` from the Studio
checkout, run as a non-root user (the suites refuse root: "Owner
verification requires a non-root isolated agent" — a root run of the
branch showed exactly those 57 refusals and nothing else).

- Documentation check: `test_rules_docs.py` — **12 tests OK**.
- Default suite, this branch: **882 ran, 0 failures, 0 errors, 37/37
  suites, handoff PASS** (report `20261118T180032942053Z`). Registry 765
  = main's 761 + 4 net new publication tests.
- Default suite, pristine main `242c3ab`, same environment: **878 ran,
  0 failures, 0 errors, 37/37, handoff PASS** (report
  `20261118T180439790786Z`) — the recorded baseline reproduced exactly.
- Extended suite (owner 2026-11-10 criteria): branch 1,540 ran
  (2 failures, 88 errors); main 1,536 ran (2 failures, 88 errors).
  **Failing-identity sets are identical (157 each in this environment;
  zero branch-only, zero main-only)** — no new failures; the +4 ran is
  exactly the new tolerance tests. (The 165 figure in the audit
  implementation report was measured in the earlier sandbox; the paired
  same-environment comparison is the criterion.)
- Task tests standalone: `test_publication_step.py` **35 OK**;
  `test_stage_preflight.py` **18 OK**.
- Studio branch (README sentence only): lean-render discover **102 tests
  OK**, `test_catalog.py` PASS, `verify-toolkit-pins.py` PASS,
  `verify-environment.cjs` PASS.
