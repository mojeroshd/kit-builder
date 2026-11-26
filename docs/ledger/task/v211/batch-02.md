# v2.11 Batch 2 — DATE + A1 + M2 (the seal complex): build ledger

Spec: `runtime/v211-triage/BUILD-BRIEF-v3.md` (frozen) §1 row 1 (A1),
row 3 (M2), row 5 (DATE); §2 status model; the Batch 2 section; §5
review gates; the acceptance preamble. ERRATA-1 checked: **no Batch 2
items** (E-1..E-6 touch Batches 9, 5/7, 6, 4, 12, 13) — nothing to
honour here. Batch order inside the batch is frozen: migration →
DATE → A1 → M2. Start HEAD: `e2b7ee1` (Batch 1 landed and
coordinator-accepted). Run logs:
`~/workspace/studio-work/runtime/v211-batch2-work/` (never /tmp).

Method (Batch 1's, kept): baseline first, recorded before any code
change; CE list pre-registered before touching the seal code; every
fixture run RED against the batch-start HEAD with the receipt
recorded verbatim (`fixtures-red-batch2.txt` beside this ledger —
batch-scoped names per the coordinator's correction of 2026-11-26:
the brief's generic `fixtures-red.txt` / `fixtures-green.txt` in
this directory are Batch 1's receipts; Batch 3 overwrote one by
following the generic names and had to restore it byte-identical.
This batch had written NEITHER generic file when the correction
arrived — verified by an empty `git diff e2b7ee1` over both paths —
so no restore was needed here), reworked
fixtures re-run red (addendum receipt); green run recorded the same
way (`fixtures-green-batch2.txt`); clean-corpus rule — changed gates run
against the shipped packets with pre-recorded expected verdicts
(baseline + the pre-written expected-delta ledger below); goldens
byte-identical, verified by diff name list at batch end.

Interpreters (Batch 1's record): default `python3` = 3.12.3 (no
cv2); face-capable = `runtime/python313/bin/python3.13` +
`PYTHONPATH=runtime/kitdeps313`. No pytest — test files run
directly.

## 0. Baseline (recorded BEFORE any code change; HEAD e2b7ee1)

### 0.1 Suites

- All 15 `scripts/test_*.py` suites: exit 0 (logs in
  `runtime/v211-batch2-work/baseline/suites/`), including
  test_episode_state, test_trust_model, test_v211_batch1,
  test_stage_preflight.
- FROZEN negative suites (34, logs in `baseline/suites312/` +
  `baseline/suites313/`): under py3.12, 28 green; text_scan FAIL
  (tesseract binary absent — known env gap); fix3_face reports
  its ENVIRONMENT GAP line (cv2/YuNet unavailable under 3.12);
  asset_mix / window_gates / preflight fail under 3.12 only
  because their still_preflight subprocess needs the face
  interpreter — under the 3.13+kitdeps313 combo all four PASS,
  as does fix3_face. v27 under 3.13: **54/55**, sole failure the
  pre-existing edge_grid harness case (under 3.12 it reads
  53/55, the two extra "failures" being the window_gates and
  preflight battery members hitting the same interpreter gap).
  fix3_packager 9 PASS / 0 FAIL; render_pipeline 28 PASS / 0
  FAIL under 3.12. Net baseline: everything green except
  text_scan (env) and the v27 edge_grid case — Batch 1's two
  recorded pre-existing reds, NOT this batch's to fix.

### 0.2 Corpus verdicts (clean-corpus baseline)

Method: packets E9/E10/LAB mirrored at their true repo-relative
ledger paths inside this worktree (untracked scratch, removed
after each sweep) so root-relative triage refs resolve against
this worktree's register; E1/E7/E8 read in place. Sweep script +
full output: `runtime/v211-batch2-work/baseline/corpus-verdicts*.txt`
(`check` per recorded stage, code = e2b7ee1).

| packet | topic | comparison | text_lock | voice | scene_sample | full_render | final_package |
|---|---|---|---|---|---|---|---|
| E1 | OK | OK | OK | OK | OK | OK | OK |
| E7 | OK | OK | OK | OK | OK | OK | OK |
| E8 | OK | OK | OK | OK | OK | OK | OK |
| E9 | OK | OK | **FAIL** (a) | OK | OK | OK | OK |
| E10 | OK | OK | **FAIL** (a) | OK | **FAIL** (b) | OK | **FAIL** (c) |
| LAB | OK | OK | **FAIL** (a) | OK | **FAIL** (b) | OK | missing (by design) |

(a) Batch 1's F-18: an evidence file bound under a role with no
registered content schema ('checkpoint_b_audit' E9, 'duration_plan'
E10, 'proof_allowlist' LAB) → INCOMPLETE. Pre-existing under
e2b7ee1; not this batch's scope; the verdict must not change.
(b) stale_tool: the preflight receipt binds still_preflight.py's
hash; Batch 1 changed the tool, so the receipt is stale.
Pre-existing under e2b7ee1.
(c) E10's final_package waivers W4/W5 name rows that live in the
e10topic branch's exceptions register, absent on this branch —
a branch-divergence fact (converges at merge, the same
convergence Batch 1's lessons deferral waits on); verdict must
not change on this branch.

Corpus content facts the designs key on (measured, not assumed):

- E2 has no episode-state.json (pre-system). E3/E4/E5: markerless,
  no seals (legacy). E1/E6/E7/E8: date-only seals ('2026-11-24'
  for E8 — grandfathered). E9/E10/LAB: full-timestamp seals,
  governed. E9 text_lock sealed 2026-11-24T12:00Z; E9 scene_sample
  binds `preflight-record.json`, full_render binds
  `preflight-record-fix1.json` (both on the entry). LAB
  full_render binds its preflight on the entry.
- Bound preflight records by CONTENT: E9's are stamped '2.2' with
  no receipt, no layers.face_overlap, no face_check,
  narration_sha256 null → pre-receipt era under content
  derivation. LAB's is stamped '2.7' WITH a receipt and a
  narration_sha256, no face_check section → receipt era, not
  face era. E10's scene_sample record is stamped '2.10' with
  receipt, layers.face_overlap=PASS, face_check
  {adjudicated: [], violations: []}, narration_sha256 present →
  face era, clean.
- **E10's full_render entry carries `preflight = null`**, but its
  bound artifact `full-render-record.json` names
  `inputs.preflight_record_sha256` = the preflight record's
  `record_sha256` self-hash, and its join command used
  `--preflight-record inputs/gates/preflight-record.json`. The
  binding is derivable from artifact content; no sealed-record
  edit is needed (see §1).
- E10 text_lock (sealed 2026-11-25): X7 attested ✓, quotes_plan
  bound ✓, narration proofs CLEAN under proof_narration (measured:
  `([], [])`). LAB text_lock (sealed 2026-11-25): X7 NOT attested
  (6 attestations), NO quotes_plan bound, narration proofs CLEAN
  (measured). E9 text_lock (sealed 2026-11-24): X7 not attested,
  no quotes_plan — pre-v2.9, stays unbound.

## 1. Migration (frozen step 1 — before any field deletion)

**Disposition: the receipt backfill honestly rewrites ZERO sealed
records.** The backfill instrument is derivation at verify time,
not mutation of sealed files:

1. *Depiction receipts:* no corpus packet carries one — E10's
   face_check.adjudicated is empty; E9/LAB are pre-face-era by
   content. There is nothing to backfill; A1's standing-receipt
   derivation (§3.3) governs any future record that carries one.
2. *E10's full_render preflight binding:* derivable from the
   bound artifact's `inputs.preflight_record_sha256` (§3.4) —
   the verify path resolves it; the sealed entry's
   `preflight = null` is left exactly as sealed.
3. *Era membership of every corpus record:* derivable from
   content (§3.1) and from first-seal applicability (§2) — no
   record needs a stamp added, corrected or removed.

Any corpus change NOT in the expected-delta ledger below, at
batch end, is a regression.

### 1.1 Expected-delta ledger (pre-written, before any code change)

Verdicts are stage-level PASS/FAIL under `check`, mirror method
of §0.2. "Error set" deltas name components, not full strings.

- **Δ1 — LAB text_lock:** error set GAINS two components when
  PROOF_FROM and X7's effective date derive to the v2.9 release
  date 2026-11-25 (§2): the X7 attestation error (the lab's lock,
  sealed on the release day, does not attest a check its own
  release introduced — the brief's release-day fixture made
  corpus-real) and the F-28 quotes_plan INCOMPLETE (no plan
  bound, now inside the governed era). The proof itself runs and
  passes (measured clean). Verdict stays FAIL (already FAIL on
  F-18).
- **Δ2 — E10 text_lock:** the proof and quote-plan checks now RUN
  (era derived to 2026-11-25) and PASS (measured: proof clean,
  X7 attested, plan bound and valid). Error set unchanged (F-18
  only). Verdict stays FAIL.
  **CORRECTION (close-out, 2026-11-26 — the prediction above was
  wrong in one component; post-mortem per house rule):** the
  proof does run clean and X7 is attested, but the quote-plan
  check does NOT pass — it gains one component: "planned quote
  drops the negation 'not' of its locked sentence". Evidence:
  the full untruncated `check` output at close-out (sweep lines
  truncate at 220 chars, which is why the baseline error set was
  never fully inventoried — the root cause of the misprediction:
  Δ2 was written from component-level spot measurements, not a
  full error-set diff). Adjudication: the fire is the shipped
  v2.10 sentence-level A3/X7 negation-coverage rule applied to
  the in-text quote 'administrative problems' — its locked
  sentence is "…because of "administrative problems," it could
  not meet the call within twenty-four hours", where 'not'
  belongs to the main clause (the non-payment) and the quote is
  the stated reason in a subordinate phrase; quoting it reverses
  nothing. The batch changed only the rule's APPLICABILITY
  (X7 binds from its release day 2026-11-25 — E10's seal day —
  exactly the brief's release-day requirement), not the rule.
  Disposition: NOT a regression — verdict stays FAIL as
  pre-declared, the component is the designed consequence of
  DATE landing, and E10 itself is sealed and published under
  v2.10 (nothing re-opens). The rule's clause-blindness is a
  candidate refinement for a future batch (coordinator's call);
  it is NOT fixed here — changing A3's coverage rule is outside
  Batch 2's scope and would move other verdicts.
- **Δ3 — E9 text_lock:** sealed 2026-11-24, before the v2.9
  release — proof/X7 stay unbound under the derived dates.
  Error set unchanged. Verdict stays FAIL (F-18 only).
- **Δ4 — E10 + LAB scene_sample:** verdict stays FAIL
  (stale_tool). This batch edits still_preflight.py (§3.1), so
  the receipts remain stale; the failing component is unchanged
  in kind.
- **Δ5 — E10 full_render:** the preflight binding is now DERIVED
  (§3.4) and resolves via the artifact's
  `inputs.preflight_record_sha256` to the scene_sample preflight
  record (derived kind: full). Verdict stays OK.
- **Δ6 — E1/E7/E8:** no verdict or error-set change anywhere.
- **Δ7 — E9 scene_sample/full_render, LAB full_render, E10
  voice/topic/comparison:** no change (content-era exemptions;
  the new full_render binding requirement applies to governed
  entries — E9's and LAB's full_render entries bind their
  preflight on the entry already; E10's derives per Δ5).

## 2. DATE design (frozen step 2)

- **Delete `_git_seal_errors`** (the C-F5 git check): git commit
  dates stop being an input to any verdict, in every clone shape.
  C-F5's question — "was this seal backfilled?" — is asked of the
  receipt chain instead: new `_receipt_chain_errors` checks the
  chain's ORDER consistency (first-seal timestamps non-decreasing
  along the STAGES order among chain-bound entries, compared at
  the granularity the seals carry) on top of `_chain_errors`'
  existing hash-linkage. The chain is trusted for order and
  hash-linkage ONLY, never for timestamps as wall-clock truth.
- **Applicability from the first seal, never the declared date:**
  verified in the code before designing — `_applicability_date`
  already returns the FIRST SEAL's date for governed entries,
  and attestation coverage (`stage_rule_errors`) and the era
  gates already judge on it; `_is_governed` is likewise
  seal-keyed. The declared `date` remains only as backfill
  bookkeeping (the 24h tolerance `_backfill_errors` polices)
  and the display date. So the live forged-date escape is the
  misaligned CUTOFF, not the applicability key: a governed entry
  sealed 2026-11-25 with its declared date forged back to
  2026-11-24 (inside the tolerance) sits outside the proofing
  era today only because PROOF_FROM is hand-typed 2026-11-26.
  Deriving the cutoff from the release date (§2, third bullet)
  closes it — the forged declared date then moves no verdict
  (fixture D-3).
- **Release table:** `LIBRARY_RELEASES` in episode_state.py —
  version → release date, each evidenced by its version-bump /
  release-record commit in this repo's history: 2.4 → 2026-11-24
  (36ff31d), 2.5 → 2026-11-25 (74e1b06), 2.6 → 2026-11-25
  (6627553), 2.7 → 2026-11-25 (2148128), 2.8 → 2026-11-25
  (6ce6714), 2.9 → 2026-11-25 (01c29d2), 2.10 → 2026-11-25
  (a8f0e47). Checks carry introduced-in versions: the proof (A4)
  was introduced in **2.9** and X7 in **2.10** (its own
  docstring: "v2.10, lab F-QUOTE-1"); `PROOF_FROM` DERIVES as
  `release_date('2.9')` and `RULE_EFFECTIVE_DATES['X7']` as
  `release_date('2.10')` — both **2026-11-25** (item 15: the
  hand-typed '2026-11-26' was the one-day gap). The remaining hand-typed
  cutoffs (GOVERNANCE_CUTOFF, LEGACY_CUTOFF, COLD_REVIEW_CUTOFF,
  STILLS_REVIEW_CUTOFF, EVIDENCE_FROM, BACKFILL_FROM,
  NA_FORBIDDEN_FROM) are شورا DECISION dates — policy facts, not
  release dates — and stay; the distinction is recorded here so
  a future reader does not "fix" them into the table.
- Era derivation consumes the table + the sealed chain; a
  v2.8-era record (first seal before the 2.9 release) evaluates
  under v2.8 rules on a fresh import (fixture D-4); a lock sealed
  on the release day binds the release's checks (fixture D-5).

## 3. A1 design (frozen step 3)

### 3.1 Preflight eras from CONTENT, not the `version` self-stamp

`_writer_version_tuple` / `_is_receipt_era` / `_is_face_era`
(currently stamp-based: receipt ≥ (2,7), face ≥ (2,10)) are
rewritten to derive from the record's content:

- **face era** iff the receipt binds `face_overlap.py` in
  receipt.tools, OR the record carries `manifest_540p_sha256`,
  OR `layers` carries `face_overlap`, OR a `face_check` section
  is present;
- **receipt era** iff a `receipt` dict is present, OR the
  `narration_sha256` KEY is present (v2.7+ writers emit the
  field; E9's v2.2 records do not carry the key at all —
  measured), OR `layers` ⊇ D6_GATE_MANIFEST['receipt_layers']
  (the 7-layer set incl. assembly + band_fit; E9's 6-layer set
  does not cover it — measured), OR the record is face-era;
- else **pre-receipt** (binding-level checks only, as today).
  `record_sha256` alone does NOT mark the receipt era (the
  self-hash predates the receipt; the D6Machine suite's passing
  fixture carries one and must stay binding-level). One
  recorded semantic shift: the trust suite's strip-receipt case
  keyed era membership on the retained stamp; under content
  derivation the same case keeps its layers set, which carries
  the era — the stamp was the self-stamp being deleted, and a
  record stripped of EVERY content signal is indistinguishable
  from a genuine pre-receipt record under any content rule
  (the stamp was equally forgeable; the receipt's tool hashes
  and the self-hash remain the tamper evidence).

`still_preflight.py` stops stamping `version` into new records
(the field is deleted as an input everywhere; old records keep
their stamped field, unread). Restamp fixtures ('2.9' string,
numeric 2.10) must move no verdict (fixture A-1). Corpus effect:
E9's records derive pre-receipt (exempt, as their '2.2' stamp
implied), LAB's derives receipt-era, E10's face-era — matching
§0.2's measured content facts.

### 3.2 narration_sha256 recomputed at seal time (control row A1b)

Wherever a preflight record is bound at seal time (the D6
machine checks), the seal RECOMPUTES the narration digest from
the text_lock entry's bound artifact bytes and requires equality
with the preflight record's `narration_sha256`. The check lives
in stage_rule_errors' governed-D6 block (the one path that has
the episode record; the trust suite's direct _d6_machine_errors
calls are unit-level and unaffected). Semantics, on the v2.7
trust model: a present hash that MISMATCHES is a re-derivation
contradiction → FAIL (not excusable); a receipt/face-era record
with the field absent or null → BLOCKED (reason key
`narration_unbound`, excusable by the same loud hash-bound
override file as the other D6 reasons); pre-receipt records are
exempt by content era (E9's shape stays sealable). Measured on
the corpus before designing: E10's and LAB's stamped values
MATCH their locked narrations' digests — the corpus stays clean
under this check. Fixture A-2 covers mismatch, absence and the
matching twin.

### 3.3 Depiction receipts stand or fall (item 3; adjudication-2 A)

The face verdict is DERIVED from `face_check` content in the
seal: `violations` non-empty → FAIL (this also kills the
PASS-with-recorded-violation shape: today the face-era block
reads only `layers.face_overlap`, so a record can carry a
violation in face_check and still pass — the ML.ai F-12 shape).
`adjudicated` non-empty → every receipt must STAND, on the
exceptions-register pattern: the preflight record's
`face_adjudications_sha256` is non-null; the adjudications file
resolves in the packet BY THAT HASH; every adjudicated entry
traces to a row of kind `depiction` naming a decider (`by`), a
scope (shot + face box) and an `expires` date unexpired on the
entry's applicability date. Standing receipts → the derived face
status is **ADJUDICATED** (the run-record vocabulary already
carries it), surfaced in `_seal_diff` and `status()` — never a
plain PASS — and the stage seals on the governed receipt path.
A non-standing receipt FAILS. Plumbing: `face_overlap.py`'s
adjudicated entries and still_preflight's copy into
`face_check.adjudicated` must carry `by`/`expires` from the
adjudication row (today only shot_id/coverage/note are copied).

### 3.4 full_render preflight binding (item 12)

For GOVERNED full_render entries the seal resolves the preflight
binding in order: (1) the entry's `preflight` {artifact, sha256};
(2) the full-render artifact's `inputs.preflight_record_sha256`
→ the packet file whose `record_sha256` self-hash equals it;
(3) an artifact-internal `preflight_record`/`preflight` dict
(the `_bound_preflight` fallback pattern). Missing or unbound →
refuse; file-hash mismatch → refuse; the bound record's DERIVED
kind (§3.5) must not be samples. E10's shape resolves via (2)
(§1.1 Δ5); E9's and LAB's via (1).

### 3.5 Samples kind derived from the plan envelope (item 12)

ONE derivation, in `package_render_inputs.py`: the plan envelope
is the shot_id set of the project's `src/data.json`
(`segments[].shots[].shot.shot_id` — the path render_chunks.py
itself reads). pkg ⊊ plan → **SAMPLES**; pkg == plan with
full-res segments (≥1920×1080) → **FULL**; pkg == plan with
proxy-res segments (≤960×540) → **INCOMPLETE** (addendum-sol #5:
full-shot-count at proxy resolution is not "samples"); pkg ⊄
plan or empty → **INCOMPLETE**. The packager's `--samples`
derives: FULL → refuse (SystemExit); INCOMPLETE → exit 3 (the
F-41 IncompleteError pattern). The samples-record records the
derivation evidence; downstream never trusts its declared kind.
The workflow gate step (BOTH render.yml copies, kept
byte-identical) replaces the presence-only "Require a gate
record" test with `package_render_inputs.py --verify-inputs
inputs`, re-deriving from the extracted package: a preflight
record must self-hash and shotlist-hash match (full); a samples
record must re-derive SAMPLES and hash-match. The join
(render_chunks via `--samples-record`) re-verifies the
derivation before recording determinism NOT_APPLICABLE.

### 3.6 Lock completeness (control row A1d)

Batch 1 already landed the closure walk (F-41:
`_lock_closure_missing` + IncompleteError, exit 3; presence
failures stay exit 1). This batch only re-proves the 7-package
stub refusal as a pass-by-design control (fixture A-7) — no
rework.

## 4. M2 design (frozen step 4)

### 4.1 One shared check set (item 10; stream3 F01)

Today the three paths diverge: `verify_stage` runs
stage_rule_errors + _all_artifacts_errors + _chain_errors +
_date_errors + _git_seal_errors + _evidence_errors + the
text_lock trio (`_quote_errors` / `_proof_errors` /
`_quote_plan_errors`); `record_stage` runs for the NEW entry
only stage_rule_errors + _evidence_errors (a fabricated-quote
packet RECORDS fine today — measured shape, fixture M-2);
`_previous_stage_errors` (transitions) runs only
stage_rule_errors for the previous stage. `_proof_errors`'
docstring even claims "at record and verify time" — the code
never did it at record time.

Fix: ONE `stage_check_errors(record, stage, entry, base,
record_path)` = stage_rule_errors + _evidence_errors + the
text_lock trio, backed by a module-level `STAGE_CHECKS` registry
(a tuple of adapter callables with uniform signatures). All
three paths call it; the hand-assembled per-path lists are
DELETED. The verify-only whole-record checks
(_all_artifacts_errors, _chain_errors, _date_errors, the new
_receipt_chain_errors) stay verify-side — they are properties of
the whole record, not of one stage entry; the registry carries
the per-stage set the brief names ("record / transition / verify
call ONE shared complete check set" for the stage's checks).
`status()` stays on stage_rule_errors alone — it is a display
surface, not a verdict path (recorded design note; no fixture).
Propagation proof: a probe check appended to the registry fires
in record, transition and verify (fixture M-1).

### 4.2 Pool membership (item 38)

`gen_pool_src.py` / `pool-src.json` do not exist in this repo
(Batch 0 §8.1: per-episode runtime copies only — E10's generator
is a hand-written script that assembles membership with no
preservation check). This batch builds the library home: a
`pool_src` module in `TOOLCHAIN/SYSTEM/scripts/python/`
implementing the membership contract over pool documents of the
shipped shape (`{"assets": [{asset_id, ...}]}`): a regeneration
proposal is checked against the current pool — additions are
free; a removal stands only if the asset id is named in a
recorded deletion entry {asset_id, by, date, reason}; anything
else refuses, naming the unrecorded removals. The equal-count
swap (drop 6, add 6) refuses (fixture M-4). Runtime generator
copies adopt the module at Batch 9 promotion (recorded
deferral, the K2a runtime-write-sites precedent).

## 5. Changed-expectations (CE) list — pre-registered

- **CE-B2-1:** the C-F5 / git-seal check is DELETED by DATE.
  Amended at fixture-writing time (evidence: grep over
  scripts/test_*.py and the FROZEN negative suites): NO
  committed test pins `_git_seal_errors` — the harvest C-F5
  tests were audit-side probes, never committed. The deletion
  is therefore suite-neutral; the new contract (history-rewritten
  shape passes; order judged on the receipt chain) is pinned by
  this batch's own fixtures D-1/D-2/D-6 instead.
- **CE-B2-2:** fixtures in test_episode_state.py / v27 battery
  sealed 2026-11-25..26 near the proof/X7 boundary: under the
  derived 2026-11-25 dates, a lock sealed 2026-11-25 is now
  proof- and X7-bound. Any existing fixture whose expectation
  flips for THIS reason is updated (date moved or attestation
  added) and listed in the batch-end CE reconciliation.
- **CE-B2-3:** test_trust_model.py / preflight suites keyed on
  the `version` stamp for era membership: re-keyed on content
  (§3.1). The stamp's presence in NEW still_preflight records
  ends; suites asserting the stamped field in fresh records are
  updated if found (grep at baseline found none in
  preflight_negative_tests).
- **CE-B2-4:** the v27 battery inherits CE-B2-1/2/3 through its
  episode-state / trust / preflight members.
- **CE-B2-5:** fix3_packager / render_pipeline suites: the
  packager gains the §3.5 derivation refusals; a suite case that
  packages a full-coverage set under `--samples` expecting
  success would flip to refusal — grep at baseline shows the
  samples cases use partial sets; any flip found is reconciled
  here at batch end.

## 6. Fixture plan (scripts/test_v211_batch2.py)

DATE: D-1 history-rewritten clone (governed packet, seals
2026-11-22/23, all git commits 2026-11-25) — no C-F5 fire, era
verdicts identical to the no-git copy. D-2 epoch-timestamp clone
and `.git`-removed clone — identical verdicts. D-3 forged
declared date inside the backfill tolerance — proof/X7
applicability follows the FIRST SEAL: dirty variant fails, clean
twin passes. D-4 v2.8-era record (sealed 2026-11-24, British
spelling, no X7) passes on fresh import (control). D-5
release-day lock (sealed 2026-11-25) binds proof: dirty fails,
clean twin passes. D-6 receipt-chain order: voice sealed before
text_lock refuses; in-order twin passes.

A1: A-1 restamp invariance on the E8-shaped samples binding
('2.10' / '2.9' / numeric 2.10 / stamp deleted → identical
verdicts). A-2 narration_sha256: forged/stale hash refuses;
null hash on a receipt-era record refuses; matching hash
passes. A-3 depiction receipts: violation-in-face_check with
layers PASS refuses; standing adjudication (hash-bound file,
rows with by/scope/expires) seals with derived status
ADJUDICATED; row missing `by` refuses; expired row refuses.
A-4 full_render binding: governed entry with no binding
anywhere refuses; E10-shaped artifact-inputs binding resolves
and passes; samples-record binding refuses; hash mismatch
refuses. A-5 packager derivation: subset+`--samples` packages;
full-plan full-res + `--samples` refuses; full-plan proxy-res +
`--samples` exits 3 (INCOMPLETE); `--verify-inputs` refuses a
samples-claiming package whose segments cover the full plan at
full res. A-6 workflow: both render.yml copies carry the
`--verify-inputs` gate step, no presence-only gate test, and
stay byte-identical. A-7 lock-completeness control: the
7-package stub refuses with exit 3 (Batch 1 behaviour,
re-proved).

M2: M-1 propagation: a probe check appended to STAGE_CHECKS
fires in record, transition and verify. M-2 fabricated-quote
packet: record REFUSES; a pre-recorded copy FAILS the transition
check; corpus-true twin records fine. M-3 proof at record: a
proof-era entry with a British spelling refuses at record.
M-4 pool: additions-only stands; drop-6/add-6 refuses naming
the six; the same swap with recorded deletion entries stands;
one unrecorded removal refuses.

Red run next, against e2b7ee1, receipts verbatim in
`fixtures-red-batch2.txt`.

## 7. Landing log

- **Fixtures + red receipt** (commit 0f1b436): 35 tests; red run
  = 24 assertion failures + 5 red-by-absence errors + 6 designed
  controls passing. Two fixture-authoring bugs were fixed before
  the official red run (sys.path shadowing of the native module;
  record_stage's evidence argument shape) — code under test
  untouched; provenance recorded in the receipt header.
- **DATE landed**: `LIBRARY_RELEASES` + `release_date()`;
  PROOF_FROM derives from 2.9, X7's effective date from 2.10
  (both 2026-11-25); `_git_seal_errors` DELETED (with its cache
  and both call sites) and replaced by `_receipt_chain_errors`
  (order + the existing hash-linkage; git is not a verdict
  input in any clone shape); record_stage's first-seal comment
  and the module docstring updated to match. Fixture-side
  precision fixes after the first green attempt: D-1/D-2
  records moved to 2026-11-22 (EVIDENCE_FROM is 2026-11-23, one
  day earlier than the design assumed — the entries sat inside
  the evidence era); X7 assertions key on the coverage error
  ('must cover exactly'), not the bare substring (Batch 1's
  F-28 INCOMPLETE text also names X7). CE-B2-2 executed:
  exactly the 3 pre-registered flips in test_episode_state.py
  (A4ProofWiring pre-cutoff, QuotePlanWiring pre-cutoff,
  QuotePlanWiring X7 boundary pair) — fixture dates moved to
  the derived boundary with the reason recorded inline.
  Results: DateFixtures 7/7; test_episode_state 153/153;
  test_trust_model 31/31.
- **A1 landed**: era derivation rewritten on content
  (`_is_receipt_era` / `_is_face_era` read the receipt, the
  narration field, the layer set, the receipt's tool
  bindings, the 540p binding and the face_check section;
  `record_sha256` alone is NOT an era signal — the trust
  suite's binding-level fixture depends on it);
  `_writer_version_tuple` and the era version constants
  DELETED; still_preflight no longer writes the `version`
  self-stamp. Narration re-derivation wired at scene_sample
  (via `_d6_machine_errors(..., narration_sha256=...)`) and
  at full_render (via the new resolver): receipt-era +
  unbound → BLOCKED (`narration_unbound`, excusable through
  the D6 overrides register like its sibling keys); mismatch
  → FAIL. Depiction receipts: `_face_content_errors` derives
  the face verdict from face_check CONTENT (a recorded
  violation under a declared PASS now FAILs), and each
  adjudicated entry must trace to the hash-bound
  adjudication row with matching decider + expiry, the
  decider named and the expiry unexpired at the entry's
  applicability date; `_derived_face_status` returns
  PASS / ADJUDICATED / FAIL and `_seal_diff` stores it as
  `face_status` for face-era records. Plumbing:
  face_overlap's adjudicated entries and still_preflight's
  record copy now carry the row's `by` / `expires` (and the
  face box as the receipt's scope). full_render binding:
  `_full_render_preflight_errors` resolves entry binding →
  artifact-internal binding → the artifact's
  `inputs.preflight_record_sha256` self-hash scan (E10's
  shipped shape — Δ5 holds with no sealed-record edit);
  samples-kind bound at full_render refuses; underivable
  kind is INCOMPLETE. Packager: `derive_package_kind` +
  `--verify-inputs` (self-hash + shotlist binding + kind
  re-derivation) in package_render_inputs.py; --samples
  derives BEFORE packaging (FULL refuses, non-SAMPLES is
  INCOMPLETE/exit 3) and the samples record carries
  `derived_kind` as evidence; both render.yml copies run
  --verify-inputs instead of the presence test and pass
  --samples-record to the join; render_chunks re-derives
  the samples kind before recording the determinism
  NOT_APPLICABLE (a failed derivation records ERROR and
  blocks). CE-B2-3 executed: the trust suite's two stale
  era comments reworded to the content derivation,
  assertions unchanged. Fixture reworks at landing (each
  re-run RED against pre-A1 code — addendum receipt
  `fixtures-red-batch2-addendum.txt`, 2 errors on the absent
  APIs): (1) A-3 gained the `_seal_diff` face_status
  assertion; (2) A-5's empty-package expectation — the
  first design's empty→INCOMPLETE rule had no brief basis
  (the brief's must-refuse pairs are the two masquerade
  shapes) and collided with the shipped fix3_packager stub
  (empty dummy shotlist + zero-shot project): the
  derivation now reads empty package = vacuous SAMPLES,
  empty plan + empty package = SAMPLES, empty plan +
  non-empty package = INCOMPLETE; the masquerade shapes
  are unchanged and still refused. A-3 assertion-text fix:
  the receipt refusals speak of the adjudication row, not
  "face" — assertions key on 'adjudicat'. Results:
  A1EraFixtures + A1FaceFixtures + A1FullRenderBinding
  12/12; A1PackagerKind 10/10; test_trust_model 31/31;
  test_episode_state 153/153; test_v211_batch1 OK;
  FROZEN under 3.13: preflight / fix3_face / asset_mix /
  window_gates PASS; under 3.12: fix3_packager ALL PASS,
  render_pipeline / determinism / gate /
  check_render_outcome / harvest7 PASS (logs in
  `runtime/v211-batch2-work/a1/`).
- **M2 landed**: `STAGE_CHECKS` registry + `stage_check_errors`
  in episode_state.py — the ONE per-stage check set (stage
  rules, evidence, and the text_lock trio behind uniform
  adapters). record_stage, `_previous_stage_errors` and
  verify_stage all call it; the three hand-assembled lists are
  DELETED (verify keeps only its whole-record checks after
  it). `_proof_errors`' "at record and verify time" docstring
  claim is now true and annotated so. One landing correction,
  proven by a shipped suite: the trio adapters fire only on
  rules-bound records — the trio has no legacy gate of its
  own, and the first cut made the transition path adjudicate
  the shipped legacy e5-1873 packet's quotations (X5), which
  no path had ever demanded of a rules-vacuous record;
  `test_real_legacy_episode_records_still_verify` caught it.
  The gate keys on `rules_bound(record)` — the same condition
  record_stage itself uses to run any checks. Pool:
  `TOOLCHAIN/SYSTEM/scripts/python/pool_src.py` —
  `membership_errors(current, proposed, deletions=())`:
  additions free; each removal must be named by a COMPLETE
  deletion entry {asset_id, by, date, reason}; one error per
  unrecorded removal, naming the asset. Results: M2Fixtures
  6/6; full batch suite 35/35; all 16 scripts suites exit 0
  (logs in `runtime/v211-batch2-work/m2/`).

## 8. Close-out (2026-11-26)

### 8.1 Fixtures
- Red (pre-registered, commit 0f1b436): 24 assertion failures +
  5 red-by-absence errors + 6 designed controls passing —
  `fixtures-red-batch2.txt`. Two reworks re-run red against
  pre-A1 code — `fixtures-red-batch2-addendum.txt`.
- Green (HEAD 5d0ef7c): **35/35 OK** —
  `fixtures-green-batch2.txt`.

### 8.2 Suites vs baseline
- scripts suites: all 16 exit 0 (baseline: all green).
- FROZEN under 3.12 (logs `runtime/v211-batch2-work/final312/`):
  28 exit 0; the six exit-1 suites are exactly baseline's
  interpreter/env set — asset_mix / preflight / window_gates
  (still_preflight subprocess needs the face interpreter),
  fix3_face (ENVIRONMENT GAP line), text_scan (tesseract
  absent), v27 53/55 — with failure signatures identical in
  kind to the baseline logs.
- FROZEN under 3.13+kitdeps313 (`final313/`): asset_mix,
  fix3_face, preflight, window_gates PASS; v27 **54/55**, sole
  failure the same pre-existing edge_grid harness case as
  baseline. Net: no suite moved in either direction.

### 8.3 Goldens
`git diff e2b7ee1..HEAD --name-only` lists 14 files (plus this
close-out's records); no golden file appears — byte-identical
by the diff-name-list method, as at baseline.

### 8.4 Corpus (mirror method, §0.2)
Final sweep (`runtime/v211-batch2-work/corpus-verdicts-final.txt`):
all **27 shared verdict cells identical to baseline**; E1/E7
all OK. Error-set deltas against §1.1, verified on full
untruncated output: Δ1 exact (LAB gains X7 attestation + F-28,
verdict FAIL); Δ2 corrected (E10 gains the X7 negation
component — adjudicated designed consequence, see §1.1);
Δ3 exact (E9 F-18 only); Δ4 exact (stale_tool, this batch
edited still_preflight.py again); Δ5 exact (E10 full_render
OK, binding derived from the artifact's inputs hash);
Δ6/Δ7 exact. No unlisted verdict change; the one unlisted
error-set component is adjudicated and recorded, not silent.

### 8.5 Two-stage review (house rule: spec pass, then quality pass)

**Stage 1 — spec compliance.** Frozen order honoured:
migration disposition BEFORE any deletion (receipt backfill
rewrites zero sealed records; derivation at verify time is
the instrument); DATE before A1's stamp deletion; M2 last.
DATE: every row-5 fixture present (D-1 history-rewritten,
D-2 epoch/.git-removed identical verdicts, D-3 forged date,
D-4 pre-v2.9 control, D-5 release-day lock, D-5b table
derivation, D-6 chain order); git deleted as a verdict input
with both call sites; the chain is trusted for order +
hash-linkage only. A1: narration re-derived at both seals
(A-2); depiction receipts stand/fall on the hash-bound row
with decider + expiry (A-3) and the derived face status is
stored in the seal summary; samples kind derived at
packager, workflow and join (A-5/A-6/A-7); the governed
full_render binding derived three ways (A-4); era from
content (A-1); the `version` self-stamp deleted from the
writer. A1d: Batch 1's closure landing re-proved by the A-7
control, per §3.6 — no rework claimed. M2: one registry,
three call sites, hand-assembled lists deleted (M-1 probe
propagation; M-2 fabricated quote refuses at record AND
transition; M-3 proof at record); pool membership contract
with the equal-count swap refusing (M-4). ERRATA-1: no item
touches Batch 2 (verified at baseline). Records discipline:
batch-scoped receipt names per the coordinator's correction
(the generic names were never written by this batch —
verified by empty diff at the time); lessons written to
`lessons-pending-batch2.json`, append_lesson.py NOT run.

**Stage 2 — quality.** Derivation boundaries are stated
where they are subtle and are enforced by fixtures:
`record_sha256` alone is not an era signal (a binding-level
record must not become receipt-era by carrying a self-hash);
the empty-package derivation reads by what a shape can
smuggle, after a shipped suite vetoed the invented refusal;
the trio's `rules_bound` gate sits in the adapters, not at
call sites, so no future path can re-introduce the legacy
overreach. Known limits, recorded rather than hidden:
`_packet_file_by_self_hash` scans packet files ≤ 8 MiB
(bounded; gate records are small by construction); the
samples derivation at the join re-reads the project data
(it is a join-time cost, paid once); `status()` remains a
display surface on stage_rule_errors alone (design note in
code). The Δ2 misprediction is the batch's real process
failure: the delta ledger was written from spot measurements
against truncated sweep output — the correction and the
full-error-set rule are recorded in §1.1 and in the pending
lessons. Deferrals (recorded, not dropped): pool_src
adoption by runtime generator copies → Batch 9 promotion
(K2a precedent); clause-level refinement of A3's negation
coverage → coordinator's call for a future batch (E10's fire
adjudicated a false-positive shape, §1.1); lessons append →
coordinator after branch convergence (L428/L429 taken).

## 9. Coordinator two-stage review (2026-11-26)

Stage 1 — spec compliance. Frozen order honoured end to end:
migration disposition (zero sealed records rewritten;
derivation at verify time) recorded BEFORE any deletion;
DATE before A1's stamp deletion; M2 last as the vehicle.
DATE: `_git_seal_errors` deleted with both call sites; the
receipt chain is trusted for order + hash-linkage only;
PROOF_FROM and X7 derive from the release table to
2026-11-25, closing the hand-typed one-day gap that exempted
release-day locks; all row-5 fixtures present. A1: era from
record content; narration digest recomputed at both seals;
depiction receipts stand/fall on the hash-bound row (named
decider, scope, unexpired) with the derived face status
stored in the seal summary and never rendered as plain
PASS; samples kind derived at packager, both workflow
copies, and the join; governed full_render binding derived
three ways — E10's resolves from its artifact with no
sealed-record edit. M2: ONE registry feeding record /
transition / verify, the hand-assembled lists deleted, the
propagation probe firing in all three paths, the fabricated
quote refusing at record AND transition, the equal-count
pool swap refusing. Red discipline intact (24 + 5 + 6,
addendum re-runs for both reworks). Coordinator re-ran the
batch fixture suite (35/35 OK) and test_episode_state
(153/153 OK); the branch diff carries zero golden files
and Batch 1's receipts are untouched. Corpus: 27/27 shared
verdict cells identical to baseline. PASS.

Stage 2 — quality. The Δ2 misprediction is the batch's real
process failure and it is handled the right way: caught by
the batch's own full-output sweep, corrected in the ledger
with evidence, adjudicated (applicability change only; the
shipped sentence-level rule unchanged; E10 sealed and
published under v2.10 — nothing re-opens), and converted
into a recorded lesson (delta ledgers are written from full
untruncated error sets). The two landing corrections are
both cases of shipped evidence vetoing an overreach — the
invented empty-package refusal (no brief basis) and the
trio's legacy overreach (caught by the shipped e5-1873
suite) — and both fixes sit at the right layer. Coordinator
ruling on the deferred A3 clause-level negation refinement:
post-round backlog; it does not enter any frozen batch's
scope, and E10's shipped record is unaffected.

Verdict: Batch 2 ACCEPTED. Batch 3 (already accepted)
merges into this branch next; Batches 4 and 5 follow.
