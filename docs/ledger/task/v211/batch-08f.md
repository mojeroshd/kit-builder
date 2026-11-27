# v2.11 Batch 8F — Class F (scan scope, items 23/25/26)

Branch `task/v211-batch8f` (from the accepted Batch 7 tree,
HEAD `1bd6bac`). Brief: BUILD-BRIEF-v3 §1 row 9 (Class F),
the Batch 8 section, ERRATA-1 item E-1. Class map:
CLASS-MAP-v2 items 23/25/26 + the Class F section.
Adjudication: ADJUDICATION §14 (items 23/25/26 rulings).
Control plan: row F2.

**Acceptance is PROVISIONAL (ERRATA-1 E-1):** Batch 9
promotes the shared cue builders (Class J); F's fixtures
must be re-run against the final cue builders there. The
whole batch is re-runnable as one invocation:
`python3 scripts/test_v211_batch8f.py`. Nothing in this
report claims final acceptance.

## 0. Inventory survey (recorded before any code change)

`word_sync_audit.py` (1,497 lines at inventory) already
carried: Batch 3's ONE normalizer delegation (no second
grammar); Batch 5's `_alignment_cross_check` — a GLOBAL
onset-guided DP over the episode's paired stream in which
skipping a sealed narration token costs 1 and produces NO
violation (correct for excerpts, and exactly the item-25
hole); the leftover (full-consumption) scan with reference
end `min(shot_end, cue_end)` and a −0.1 s boundary grace
(the v2.10 D7 rule, lab F-SYNC-3); the carry flush keyed on
the pending atom's START (v2.10), with the at/after-end
shape routed to the INCOMPLETE channel by Batch 1's F-36
disposition — where the 3-value `pair_shot` contract drops
it from every caller's view.

`episode_state.py` patterns available for the binding:
`checks.<name> = {artifact, sha256}` bindings validated by
dedicated `_xxx_errors` helpers (precedent
`_tts_journal_errors`, called from `stage_rule_errors` for
stage 'voice'); `_locked_narration_sha(record, base)`
recomputes the text_lock narration digest from bound
bytes; `_is_governed` / `_applicability_date` era gating
with the `COLD_REVIEW_CUTOFF` policy-date precedent;
frozen-tool modules loaded by file location via
`_frozen_tools_dir()` (the `_check_runner` pattern);
STAGE_CHECKS (M2) means a check added to
`stage_rule_errors` runs identically on record, transition
and verify.

Consumers inventoried: `still_preflight.py` calls
`wsa.audit(...)` WITHOUT an alignment (the sealed-alignment
cross-check is CLI-only today) and always passes the cue
sheet; `narration_assembly.py` consumes `pair_shot`
(3-value) and its own cue logic. Neither is in F's file
scope; the preflight wiring gap is recorded in §5.

Probes against the pre-fix code (2026-11-26, all
reproduced the recorded defects before any fixture was
written): item 23's "bank"+"ers" tail (5.92–6.3, shot
0–6) → `pair_shot_full` problems []; item 25's cue_end 3.0
with omitted words at 3.5–5.2 → problems [] (the no-cue
control flags them, so the D7 cap is precisely the
silencer); independence (cue + atoms corrupted together,
sealed alignment intact) → violations []; stale-early
(statement/atoms end 3.5 in a 6 s shot, sealed speech to
6.0) → violations []; stale-late (+0.7 s tail shift) →
already fails pre-fix via the DP's onset-disagreement
path (kept as a guard fixture).

## 1. Design adjudications

1. **Item 23 — the boundary exemption is DELETED, not
   refined.** §14: five red-team voices killed every
   scoping (continuation-form, proximity, atom-local);
   "ers" IS a continuation form. The leftover scan loses
   the −0.1 s grace and the cue-end reference: every
   unconsumed form starting before the shot end is
   charged to that shot by `pair_shot`. §3 records the
   episode-level completion (accounting by ownership)
   that keeps the genuine corpus green without reviving
   a positional pardon.
2. **Item 25 — the scan reference is the shot end,
   unconditionally.** A cue end inside the shot never
   truncates the scan; a cue end past the shot end
   (shared cue) never extends this shot's responsibility
   — the surviving D7 scope is the shared cue's OWN
   atoms, i.e. atoms starting at/after the shot end were
   never this shot's leftovers, which the shot-end cap
   already expresses. The cue sheet's authority over the
   scan is deleted with the cap (`shot["cue_end"]` is no
   longer read by the scan; the binding in `audit()` is
   kept for the other layers that consume the sheet).
3. **Item 26 — the carry flush is UNCONDITIONAL.** A
   pending carry at shot end always produces the "not
   fully shown" problem, regardless of the atom's start;
   the F-36 INCOMPLETE branch is removed (the channel
   plumbing in audit/main/preflight stays; it receives
   nothing from this source). This supersedes Batch 1's
   interim F-36 disposition per §14 ("reply-9's
   arithmetic is correct") → CE-8F-1 (§4).
4. **Item 25 — cue authority is replaced by per-shot
   cross-validation against the sealed alignment.**
   Batch 5's global DP cannot see common-mode omission
   (it skips sealed tokens silently). The replacement
   keeps the matcher (onset-guided monotone DP, the ONE
   normalizer's canonical spans) and changes the domain:
   for every audited statement shot, the sealed tokens
   owned by the shot's span must ALL be accounted by the
   shot's pairings, in order, with agreeing onsets. An
   unaccounted sealed token is omitted speech however
   the cue and atoms agree; an unmatched paired token or
   a disagreeing onset is a stale cue in either
   direction (stale-early / stale-late fixtures both
   fail). Ownership is by token MIDPOINT — the module's
   own straddle doctrine (harvest-5 F15) — plus a
   matching fringe of the audit's `early_tol` beyond
   each edge; omissions are charged solely to the core
   owner, and withdrawn when an adjacent audited shot's
   display actually paired the token. The corpus
   evidence for both refinements is in §3.
5. **Seal binding.** Voice entries bind
   `checks.narration_alignment = {artifact, sha256}`;
   `_alignment_binding_errors(record, entry, base)` runs
   from `stage_rule_errors` for stage 'voice' beside
   `_tts_journal_errors` (so M2's single assembly carries
   it to record/transition/verify). It verifies: binding
   shape; file existence; file-bytes sha256 == binding
   sha256; the artifact's internal consistency via the
   ONE alignment module's `artifact_problems()` (loaded
   by file location, the `_check_runner` pattern); and
   `narration_sha256 == _locked_narration_sha(record,
   base)` recomputed from the bound narration bytes
   (Batch 2's doctrine — the recorded digest is never
   the comparison value; unavailable bytes → the M1
   INCOMPLETE marker). The artifact's `asr_sha256`
   linkage is deliberately NOT seal-checked: it is
   enforced at consumption by word_sync's existing hash
   gate, and the report states the split rather than
   duplicating the check. Gating: non-governed entries
   untouched; required when governed AND (applicability
   date is None/unparseable — fail closed, the
   `_rule_binds` pattern — OR ≥ `ALIGNMENT_FROM =
   '2026-11-26'`, a policy adoption cutoff of the
   COLD_REVIEW_CUTOFF kind); a binding present on any
   governed entry is verified at any date. E8/E9/E10
   voice entries (applicability 2026-11-24/25) are not
   required to bind → corpus-safe. The CLI gains
   `--narration-alignment FILE`, mirroring
   `--tts-journal`, so the documented record path can
   write the binding.

## 2. What was built

`TOOLCHAIN/FROZEN_FORMAT_V1/tools/word_sync_audit.py`:
- Leftover scan: reference end is the shot end,
  unconditionally; the −0.1 s grace and the cue-end cap
  are deleted; the comment block records the deletion
  rationale and the surviving shared-cue scope.
- Carry flush: unconditional "not fully shown" problem;
  the F-36 INCOMPLETE branch is deleted and the comment
  block records the supersession.
- `_pair_shot_full_impl` (the old `pair_shot_full` body)
  additionally returns the leftover forms as
  (form, start, end) tuples; `pair_shot_full` keeps the
  established 4-value contract for all other callers
  (narration_assembly included — untouched).
- `_scan_cross_shot_accounting` (new, audit-level): see
  §3.
- `_alignment_cross_check`: rewritten per-shot per §1.4;
  `audit()` now groups pairings by shot and passes
  `early_tol` as the fringe width.
- Stale texts updated in place: the `pair_shot` contract
  note, the `--cues` CLI help (the sheet is still parsed
  fail-closed; it no longer scopes the scan).

`TOOLCHAIN/SYSTEM/scripts/python/episode_state.py`:
`ALIGNMENT_FROM`, `_alignment_tool()`,
`_alignment_binding_errors(...)`, and the `stage_rule_errors`
call site for stage 'voice'.

`scripts/episode_state.py` (CLI): `--narration-alignment`
argument, binding construction, usage + doc text.

`scripts/test_v211_batch8f.py` (new, 24 tests):
BoundaryExemptionDeleted (2), D7CapRescoped (2),
CarryFlushUnconditional (2), ScanCrossShotAccounting (4),
AlignmentAuthority (7), AlignmentSealBinding (8 — one
class counts 8 with the registry test). All row-9
fixtures are present verbatim in shape: the
"bank"+"ers" tail at 0.08 s before the cut; stale-early
AND stale-late; cue_end 3.0 with omitted words at
3.5–5.2 s; the independence fixture; the positive
shared-cue pair (own span passes, scan continues to shot
end and flags the sibling's omission inside it); the
atom at exactly 6.0–6.49 against shot_end 6.0 decided
(not dropped), plus its 6.2–7.0 twin; the
cue-agrees-on-its-own-span / words-unscanned-after-its-end
per-shot coverage fixture.

## 3. The corpus completion (why the accounting exists)

The first implementation of §1.1–§1.2 charged 14 forms on
the sealed E10 corpus (Batch 5's A-5 test): 8 were the
next statement shot's first word stamped a hair before
the cut (the E9_52 shape the deleted exemption was
written for); 6 were speech carried by the following
document/chart shot. None was a genuine omission. The
brief's clean-corpus rule and §14's deletion are both
satisfiable only by deciding ownership from EVIDENCE,
not position: `_scan_cross_shot_accounting` withdraws a
leftover charge when the form's midpoint owner is a
non-statement shot (carried speech) or when the owning
statement shot's pairing actually consumed the form
(shown, one shot later); every other charge stands —
including the item-23 tail, whose midpoint owner never
consumed it, and any word omitted deep inside a shot
(its own midpoint span). The same midpoint doctrine,
plus the `early_tol` fringe, arbitrated the alignment
coverage: onset ownership flagged 8 tokens in 5 E10
shots; midpoint cleared 7; E10_46's "One" — a 0.02 s
point stamp whose midpoint lands 0.0008 s before its
shot's start — is the fringe's evidence. After the
completion: A-5 passes with zero violations, and every
defect fixture in §2 still fails pre-completion shapes
as designed (the accounting fixtures pin all four
directions: consumption rescue, carriage rescue, tail
NOT rescued, partial rescue keeps the unrescued form).

## 4. Changed expectations (CE register)

- **CE-8F-1** — `scripts/test_v211_batch1.py::
  WordSyncTerminalCarry`: Batch 1's interim F-36
  disposition (boundary-atom carry → INCOMPLETE) is
  superseded by §14 / row 9 item 26 (unconditional
  flush). Re-shaped in place: same shape and stamps;
  the test now asserts the "not fully shown" problem
  and an EMPTY incomplete channel. The M1 channel
  itself is untouched.
- **CE-8F-2** — `tools/fix3_wordsync_negative_tests.py`,
  four D7 checks (LAB_007 with cue end; split-cue
  next-word; the two `audit(cue_ends=...)` mirrors):
  the exemption expectations flip to findings — the
  exemption they asserted is the mechanism §14
  deleted. Shapes, stamps and cue bindings unchanged;
  each check is renamed with the CE marker and the
  file header records the deletion. The D7 checks that
  asserted findings (no-cue LAB_007; split-cue mid-shot
  omission) pass unchanged, as do fix3's A1/D5/D6
  checks.
- No other suite changed an expectation. In particular
  Batch 5's A-5 keeps its original assertion (the
  genuine E10 packet passes) — it is met by the §3
  completion, not by re-shaping. One Batch 8F fixture
  was vacuous pre-fix by construction and is noted
  honestly: the seal-binding registry test passed
  before the fix because no alignment errors existed
  to filter; it is a wiring guard, and the binding's
  red evidence is the other seven binding tests'
  pre-fix AttributeError run.

## 5. Follow-ups named, not built (outside F's files)

- `still_preflight.py` does not pass the sealed
  alignment to `wsa.audit(...)`: the cross-validation
  (Batch 5's, now F's per-shot form) runs only via the
  word_sync CLI. Wiring preflight to pass `--alignment`
  is a preflight change, outside F's file scope — named
  here for the coordinator (E11 pipeline follow-up).
  A stale comment in still_preflight (the cue sheet is
  parsed "for the boundary exemption") is likewise
  noted, not edited.
- The Batch 9 re-run (E-1): `python3
  scripts/test_v211_batch8f.py` against the final cue
  builders, plus Batch 5's suite, is the provisional
  acceptance's closing condition.

## 6. Evidence

- RED run (pre-fix tree, unconditional):
  `docs/ledger/task/v211/fixtures-red-batch8f.txt` —
  20 tests, FAILED (failures=7, errors=7); the 7
  assertion failures are exactly the defect fixtures,
  the 7 errors are the not-yet-built binding.
- GREEN run: `fixtures-green-batch8f.txt` — 24 tests OK
  (the suite grew by the 4 accounting fixtures during
  the §3 completion).
- Regression: `regression-batch8f.txt` — baseline and
  post-build runs of test_episode_state, test_trust_model
  and batches 1–7/7C suites plus the tools negative
  suites, compared line by line; the only deltas are
  the CE-8F-1/CE-8F-2 re-shapes above, both green after
  re-shaping. Standing environment reds are unchanged
  and identical before/after (v27 consolidated 53/55
  under py3.12 — the known edge_grid cases; window_gates
  blocked by the pre-existing still_preflight
  record-good failure already in Batch 7's baseline
  exit-1 set). Batch 6 and fix3_face run under
  py3.13+kitdeps313 (the cv2 interpreter split) and pass.
- Lessons: `lessons-pending-batch8f.json` (append-ready;
  append_lesson.py NOT run, per the round's deferral).

## 7. Scope discipline

Touched: `word_sync_audit.py`, `episode_state.py`
(native + CLI wrapper), `scripts/test_v211_batch8f.py`,
`scripts/test_v211_batch1.py` (CE-8F-1),
`tools/fix3_wordsync_negative_tests.py` (CE-8F-2), this
ledger's receipts/lessons/report. NOT touched: the band
derivation / ingest / scene-build code (Class I's
parallel half), narration_assembly, still_preflight,
check_render, the face gate, any Batch 9 file. No push;
no GitHub Actions dispatched.

## 8. Coordinator two-stage review — ACCEPTED PROVISIONALLY (2026-11-26)

**Stage 1 — spec compliance (brief v3 row 9; ERRATA-1
E-1).** Item 23: the boundary exemption is DELETED —
the −0.1 s grace and the cue-end reference are gone;
the leftover scan runs to the shot end. Item 25: cue
authority is replaced by per-shot cross-validation
against the sealed alignment over the whole shot; the
independence fixture (cue + atoms corrupted together,
sealed alignment intact) FAILS, and stale-EARLY and
stale-LATE both FAIL. Item 26: the carry flush is
UNCONDITIONAL (the 6.0–6.49 atom against shot_end 6.0
is decided as a problem, not dropped). Seal binding:
voice entries bind checks.narration_alignment =
{artifact, sha256}, verified through the ONE alignment
module; ALIGNMENT_FROM = '2026-11-26', fail-closed;
E8–E10 not retro-failed. Fixtures present verbatim in
shape; the RED run was unconditional (20 tests, 7
failures + 7 errors — exactly the defect fixtures and
the unbuilt binding). Changed expectations registered:
CE-8F-1, CE-8F-2, nothing else moved. Scope held:
still_preflight untouched; its sealed-alignment wiring
is named in §5 as the E11 pipeline follow-up, not
built here.

**Stage 2 — quality.** §3's corpus completion is the
honest hard part and it is done right: the naive
deletion charged 14 boundary forms on the sealed E10
corpus; midpoint ownership plus cross-shot accounting
charges only the true defects, and the accounting
fixtures pin all four directions (consumption rescue,
carriage rescue, the item-23 tail NOT rescued, partial
rescue keeps the unrescued form). Batch 5's A-5 keeps
its original assertion and is met by the completion,
not by re-shaping. The one vacuous-pre-fix fixture
(the registry wiring guard) is declared as such in
§4 — that candour is the standard.

**Coordinator verification (my own runs, merged tree
46bfb35).** Batch 8F suite 24/24 OK via the single
invocation `python3 scripts/test_v211_batch8f.py` —
the E-1 re-run contract. episode_state 153/153 OK;
trust model 31/31; batch6 34/34 (py3.13); batch7
16/16; batch7c 18/18.

**Verdict: ACCEPTED PROVISIONALLY.** Final acceptance
lands at Batch 9's exit, when this suite re-runs
against the final (Class J) cue builders per
ERRATA-1 E-1 — the closing condition named in §5.

## 9. E-1 closing note — Batch 9 exit (2026-11-26)

ERRATA-1 E-1 executed at Batch 9's exit, on Batch 9's
final tree (the tree whose cue builders are the
promoted Class J library builders,
`TOOLCHAIN/SYSTEM/scripts/python/episode_build.py`):

- `python3 scripts/test_v211_batch8f.py` — **24 tests,
  OK** (the single-invocation re-run contract named in
  §8; also rc=0 inside Batch 9's full post sweep and
  baseline sweep alike).
- `python3 scripts/test_v211_batch5.py` — **19 tests,
  OK (skipped=1**, the suite's standing skip, present
  identically at Batch 9's baseline) — the Batch 5
  re-run this ledger's §5 named as part of the closing
  condition.

Both suites pass unchanged against the final cue
builders. **E-1 is CLOSED: Class F's acceptance is
FINAL** (superseding §8's provisional verdict).
Recorded in batch-09.md §7 as well.

**Coordinator confirmation (2026-11-26):** I re-ran
`python3 scripts/test_v211_batch8f.py` myself on the
final tree (Batch 9 HEAD 40bad4a): 24 tests, OK; and
`test_v211_batch5.py`: 19 OK (skipped=1). Class F is
accepted FINAL by the coordinator; §8's provisional
verdict is superseded.
