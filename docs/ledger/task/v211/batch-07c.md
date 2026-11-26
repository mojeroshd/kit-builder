# v2.11 Batch 7C — Class C (quote opt-in, items 13–14)

Branch `task/v211-batch7c`, base be19bf8 (accepted Batch 6 tree).
Parallel half: Batch 7 H+31 builds in the main worktree; this
half touches only `episode_state.py` quote/proof checks, the
X7 line of `docs/STAGE_RULES.md`, and test fixtures. No shared
files with H+31.

Contract: BUILD-BRIEF-v3 §1 row 7 — quotes_plan binding
becomes required text_lock data unconditionally (the
attestation-date trigger is deleted); the narration is
identified by its seal binding (the filename-suffix path is
deleted); extraction anchors on the plan's DECLARED passages
verified verbatim (punctuation-pairing discovery is deleted).

## 0. Inventory survey (recorded before any code change)

The quote machinery lives in
`TOOLCHAIN/SYSTEM/scripts/python/episode_state.py` (the
`scripts/episode_state.py` CLI carries no quote logic):

- `_quote_plan_errors` (X7's machine half): gated on
  `_applicability_date(entry) < PROOF_FROM` — the check
  borrows the PROOFING era (the v2.9 release) although X7
  shipped in v2.10; the two derive to the same day
  (2026-11-25) today, but the trigger is the wrong rule's
  date, and a dateless entry escapes entirely
  (`entry_date is None -> []`). Inside the era: no plan
  bound -> INCOMPLETE (Batch 1, F-28); malformed/unreadable
  plan fails closed; the narration is read only when its
  name ends `.md` (else `[]` — the suffix escape); passages
  verify via A3's `_align_passage` + negation coverage.
- `_quote_errors` (X5's machine half): identifies the
  narration by the same `.md` suffix test (else `[]`), then
  DISCOVERS quotations in the narration with
  `_extract_quotes` — sequential pairing of straight marks,
  zip-pairing of curly marks, spans containing a newline
  dropped, spans under 12 chars dropped — and checks each
  discovered span against the source corpus. Item 14's
  escapes live here: mixed curly/straight pairs never form,
  inch marks (`5'11"`, `6" pipe`) pair with each other and
  fabricate a "quotation" out of narration prose, a
  two-paragraph quotation is dropped by the newline rule.
- `_proof_errors` (A4): era gate (PROOF_FROM, Class DATE's —
  not this batch's) plus the same `.md` suffix test.
- Adapters `_stage_check_quotes/_proof/_quote_plan` gate on
  `rules_bound(record)` only; record / transition / verify
  share the one set (Batch 2, M2). No other caller of
  `_extract_quotes` exists in the repo (grep-verified).
- `byte_source` is never read by any quote check; the
  item-13 "byte_source -> []" escape entered through the
  date and suffix gates in front of the narration read.

Measured behaviour of the pre-fix `_quote_plan_errors`
(synthetic entries, narration present, no plan bound):
2026-11-24 + X7 attested -> `[]`; 2026-11-25 + X7 -> F-28
INCOMPLETE; 2026-11-27 no attestations -> INCOMPLETE;
2026-11-24 no attestations -> `[]`; 2026-11-19 + X7 -> `[]`;
no date at all -> `[]`.

Corpus facts (measured on the sealed packets): every
rules-bound packet's text_lock artifact is `narration.md`.
E1 (2026-11-20), E7 (11-23), E8 (11-24), E9 (11-24) carry
NO X7 attestation and bind no plan; LAB (2026-11-25) binds
no plan and carries no X7 attestation; E10 (2026-11-25,
X7 'done') binds a 6-passage plan — all 6 passages verified
present in E10's narration (token-core level) and in its
source corpus (normalised substring) by a prototype run of
the new normalisation, so the anchored X5 keeps E10 clean.
E10's plan texts match the narration's written forms (no
spoken-variant dependence), so X7 keeps A3's
`_align_passage` as its verifier — row 7 deletes
DISCOVERY, and A3 agreement is what makes X7 a true
early-warning for the scene stage; a stricter home-grown
verbatim test would fail plans A3 would pass.

### 0.1 Trigger adjudication (measured, not assumed)

Three readings of "the attestation-date trigger is
deleted" were tested against the accepted suites:

1. Check runs on every rules-bound entry (no trigger at
   all): retro-fails E1/E7/E8/E9 sealed text_locks,
   repealing row 5's era fixture ("a v2.8-sealed record
   evaluates under v2.8 rules") and Batch 2's
   `test_pre_cutoff_entry_is_not_retro_checked`. REJECTED.
2. Check runs when X7 binds by date OR the entry carries
   an X7 attestation: prototyped by monkeypatch over the
   combined suites (306 tests) — 29 patch-attributable
   reds, every stepping-stone flow that records text_lock
   with the suite's full `attest()` helper at a
   pre-adoption date (voice / cold-review / stills /
   waiver gates). Batch 2's idiom is that a pre-adoption
   entry EXCLUDES X7 (`attest(..., exclude=('X7',))`);
   attestation presence is a consequence of binding, not
   a trigger. REJECTED on measurement.
3. ADOPTED: the check's applicability becomes X7's OWN
   rule binding — `_rule_binds('text_lock', 'X7',
   _applicability_date(entry))` — deleting the borrowed
   PROOF_FROM gate. Consequences: an entry whose date is
   absent or unparseable now BINDS (fail closed, the
   standing `_rule_binds` semantics) where the old gate
   returned `[]`; applicability follows the first seal for
   governed entries, so a declared date forged back inside
   tolerance does not escape; pre-adoption entries (no X7
   attestation, X7 not binding) keep their era — the
   corpus is preserved. Row 7's "ANY attestation date" is
   read as: any date at which the X7 attestation binds the
   entry — the adoption day itself, the old hand-typed
   trigger day, and every day after — plus the dateless
   shape. Corpus baseline (sweep at be19bf8, §3): LAB —
   the F-QUOTE-1 packet, sealed on the adoption day with
   no plan — ALREADY carries the F-28 INCOMPLETE under the
   old gate (its applicability date binds both gates), so
   the predicted corpus delta of this reading is ZERO
   components on every packet.

## 1. What was built

All changes in `TOOLCHAIN/SYSTEM/scripts/python/episode_state.py`
unless noted; no other production file is touched.

1. **Trigger** — `_quote_plan_errors`' borrowed PROOF_FROM
   gate is deleted. New `_x7_binds(entry)`: the plan regime
   binds iff `_rule_binds('text_lock', 'X7',
   _applicability_date(entry))` — X7's own binding under the
   DATE machinery (adoption day binds; governed entries key
   on their first seal, so a forged declared date does not
   escape; absent/unparseable date binds, fail closed).
2. **One plan loader** — `_declared_quote_plan(base, entry)`
   returns (plan, errors): no plan bound (key absent, spec
   null, or no evidence) -> the F-28 INCOMPLETE marker;
   malformed binding / unreadable / unparseable / wrong
   shape -> the v2.10 fails-closed lines. `_quote_plan_errors`
   and `_quote_errors` both consume it; the plan's own
   verdicts are recorded once, by X7's check.
3. **X7 half** — `_quote_plan_errors` runs under `_x7_binds`;
   the narration is read from the entry's seal-bound
   artifact with NO suffix test (the `.md` gate is deleted);
   an unreadable bound narration records the F-26
   INCOMPLETE (byte_source is never consulted). Passage
   verification is unchanged: A3's `_align_passage` +
   negation coverage (see §0 for why the verifier stays).
4. **X5 half** — `_extract_quotes` is DELETED (grep: no
   caller remains) and `_quote_errors` is rewritten to
   anchor on the plan's DECLARED passages: each declared
   passage must appear verbatim in the source-side corpus
   (same corpus assembly as before — sources/, transcripts/,
   source-map.md, claim ledger, research brief, matched
   case-insensitively by name). The comparison normaliser
   now also folds curly quote marks to straight
   (`_fold_quote_marks`) on both sides, so mixed-mark and
   newline-spanning declared passages verify (item 14);
   un-declared narration text — inch marks, quoted terms,
   multi-paragraph quotations — is never promoted to a
   quote. A declared passage with no corpus to verify
   against keeps the [X5] refusal, reworded to the declared
   model. Entries the X7 regime does not bind return []
   (no declared passages exist for them).
5. **Proof** — `_proof_errors` loses its `.endswith('.md')`
   early return (its PROOF_FROM era gate is Class DATE's
   and stays): the proof runs on the seal-bound artifact,
   whatever its name.
6. **Role schema** — `EVIDENCE_ROLE_SCHEMAS` gains
   `'quotes_plan': 'json-quote-plan'` and
   `_evidence_content_errors` the matching shape check
   (JSON list of {text, source} with non-empty text; the
   R5-#14 failure line otherwise). The registry's own rule
   requires a schema for a role in production use; without
   it, every honest binding of the now-required plan would
   record the F-18 INCOMPLETE (E10's sealed record carried
   exactly that component — §3, ΔC-1).
7. **Checklist** — `docs/STAGE_RULES.md`'s X7 line: the
   stale "Applies to text locks recorded on or after
   2026-11-26" clause is replaced by the required-data
   statement (binding required whenever X7 binds the entry;
   declared passages are what X5/X7 verify). The
   STAGE_RULES mirror tests stay green.

## 2. Fixtures — red/green and changed expectations

New suite `scripts/test_v211_batch7c.py` (18 tests).
Recorded RED run against be19bf8 (`fixtures-red-batch7c.txt`):
16 tests, 6 failures — every failure a planted escape:
C-1 dateless entry (old gate returned []), C-3 .txt
narration vs corpus and vs narration (suffix escape), C-4
absent .txt narration with byte_source (suffix escape),
C-5 newline-spanning declared passage missing from the
corpus (discovery dropped it), C-6 inch-mark fabrication
(discovery promoted prose). The in-era C-1 record cells
(adoption day / old trigger day) were already refused
pre-fix via F-28 and stay refused; C-2/C-7's in-era cells
likewise extend standing behaviour to the new shapes.
GREEN run (`fixtures-green-batch7c.txt`): 18/18 OK.

Row-7 fixture mapping: unbound plan refuses record at any
binding date -> C-1 (+ dateless and forged-date cells,
+ pre-adoption control, + bound-empty-plan declaration);
missing narration / null spec -> INCOMPLETE -> C-2 (+ C-4);
.txt escape -> C-3; byte_source no substitute -> C-4;
mixed marks + newline span verify verbatim -> C-5
(including the mutated-twin proof that the mixed-mark
passage is verified, not skipped); inch marks +
two-paragraph quotation promote nothing -> C-6;
role schema -> C-7.

Changed expectations (pre-registered here, per §5 of the
brief — each preserves its asserted property verbatim;
only the feeding mechanism changed, because Class C
deletes the mechanism the fixtures consumed):

- CE-7C-1/2 — `test_v211_batch2.py` M2 trio
  (`test_m2_fabricated_quote_refuses_at_record`,
  `test_m2_true_quote_records`,
  `test_m2_fabricated_quote_fails_at_transition`): the
  packet now declares its quotation in a bound
  quotes_plan and the entry sits on the adoption day with
  X7 attested. Property unchanged: a fabricated quote
  fails at RECORD and at TRANSITION through the ONE
  shared check set; 'not found verbatim' assertion
  unchanged.
- CE-7C-3/4 — `test_episode_state.py` X5Repair
  (`test_fabricated_quotation_still_fails`,
  `test_real_quotation_in_lowercase_named_corpus_passes`):
  the quotation is declared in a bound plan; assertions
  unchanged. The third X5Repair test (prose between
  quoted terms) is untouched — it now passes because
  un-declared text is never promoted, the C-6 property.

Regression (`regression-batch7c.txt`): test_episode_state
153 OK; test_v211_batch1 OK (1 skipped, standing);
batch2 OK; batch3 OK; batch4 ALL PASS; batch5 OK
(1 skipped, standing); batch6 34 OK under py3.13 +
kitdeps313 (its own interpreter convention; under the
default python its face fixtures error on the missing
YuNet deps, exactly as at baseline); batch7c 18 OK.

## 3. Corpus sweep (clean-corpus rule)

Method as Batch 2: E9/E10/LAB packets mirrored into this
worktree at their repo-relative ledger paths (untracked
scratch, removed after the sweep); E1/E3–E8 read in
place. `verify_stage` per stage + full text_lock component
sets, before and after the change.

Result: ONE delta, registered here:

- ΔC-1 (expected, improvement): E10 text_lock components
  5 -> 4 — the 'quotes_plan' F-18 INCOMPLETE is gone
  because the role now carries its registered schema (§1.6).
  E10's verdict cell is unchanged (FAIL on the remaining
  pre-existing components: three F-18 roles + the Batch-2
  Δ2 X7 negation component).

Everything else is identical: E1/E3/E4/E5/E6/E7/E8 all
stages OK with 0 text_lock components; E9 text_lock FAIL
on its 3 standing F-18 components; LAB text_lock FAIL on
its 3 standing components (attestation coverage, F-18
proof_allowlist, F-28 quotes_plan — the last already
present at baseline, as §0.1 records); E10/LAB
scene_sample and E10 final_package keep their standing
FAILs (Batch-2 (b)/(c), untouched by this batch).

## 4. Files

- `TOOLCHAIN/SYSTEM/scripts/python/episode_state.py` —
  §1.1–1.6.
- `docs/STAGE_RULES.md` — X7 line (§1.7).
- `scripts/test_v211_batch7c.py` — new fixture suite.
- `scripts/test_episode_state.py`, `scripts/test_v211_batch2.py`
  — CE-7C-1..4 fixture re-shapes only.
- Receipts in this ledger dir: `fixtures-red-batch7c.txt`,
  `fixtures-green-batch7c.txt`, `regression-batch7c.txt`.
- Lessons: `lessons-pending-batch7c.json` (4 entries,
  append-ready; NOT appended — L428/L429 are taken on the
  E10 branch; append via the rebind path after
  convergence, as Batches 1–6 did).

## 5. Scope discipline

No changes to layout.mjs, check_render.py, chart code or
any H+31 file; no GitHub Actions dispatched; nothing
pushed. The H half's E-2 coverage re-run at Batch 7 exit
is unaffected by this half (no drawable or registration
surface touched).

## Coordinator review — ACCEPTED (2026-11-26)

Two-stage review, per AGENTS.md. Stage 1 (spec compliance):
brief row 7 (C) complete — the attestation-date trigger is
deleted and X7 binds on its own rule binding (dateless
entries bind fail-closed); the narration is identified by
its seal binding in the quote and proof checks alike (the
.md suffix path is gone); _extract_quotes discovery is
DELETED and X5 anchors on the plan's declared passages,
verified verbatim with mark folding. The quotes_plan
evidence role is registered — without it the now-required
binding would itself record INCOMPLETE.
Stage 2 (quality): the trigger adjudication is the batch's
core judgement and it is measured, not argued — both
alternative readings were prototyped and killed by evidence
(era-fixture repeal; 29 patch-attributable reds), and the
adopted reading produces zero suite reds and exactly one
registered corpus delta (ΔC-1: E10's quotes_plan F-18
component closed by the new schema; verdict unchanged).
Coordinator's own runs: batch7c suite OK and episode_state
OK in the b7c worktree at 982e478, and again on the merged
tree (1a2f1b1) together with batch7, trust model 31/31 and
batch 6 under py3.13.
ACCEPTED as Batch 7's parallel half. The b7c worktree is
retired after this merge.
