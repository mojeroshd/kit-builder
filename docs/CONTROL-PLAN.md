# V2.11 CONTROL PLAN — AS BUILT

**Status: SHIPPED with v2.11 Batch 13 (2026-11-27).** This is
the finalized form of the control plan drafted 2026-11-26
(`CONTROL-PLAN-DRAFT.md` in the v211 triage directory, revised
per the coordinator's adjudication of the red-team). The 43
rows below carry their AS-BUILT dispositions: the batch that
landed each, the mechanism as built, and the fixture that
proves it. R1–R4 stand as the named residuals they always
were. The metrics the draft promised (first-pass yield,
escaped-defect rate) are computed by the W4 roll-up
(`TOOLCHAIN/FROZEN_FORMAT_V1/tools/run_rollup.py`, Batch 13)
from tal-run-record v1 files — definitions in ERRATA-1 E-6.

## How this plan works

- **A new defect enters the plan first.** When a defect is
  found, it gets ONE row here — failure mode, severity,
  earliest detecting stage, owning gate, disposition — before
  any code changes. The shared definition (this plan / the
  invariant list / `docs/DELIVERABLE-SPEC.md`) is updated
  FIRST, the code second.
- **A new permanent rule is the LAST resort.** Dispositions
  are tried in ladder order: prevent-by-construction (delete /
  derive / restrict to vetted presets / refuse to build) →
  detect (a check on the rendered output) → accept-with-owner
  (a named person, a named review condition; acceptance never
  turns a gate green).
- **Every "detect" row names its planted-defect fixture.** A
  gate's green counts only if the gate is on record failing
  its fixture. Every escaped defect becomes a minimized
  regression fixture, generalized into a property test where
  the shape allows.
- **Retirement rule.** A check is retired only through this
  plan: when its failure mode is prevented by construction,
  or the check is superseded by a derivation, the row's
  disposition changes to *prevented — check retired*, with
  the evidence named (the construction that closes it + the
  fixture that now fails earlier). No check is deleted
  silently; no check is kept "just in case" without a row. A
  falsified construction (a defect in a class declared
  impossible) is counted separately as a construction bug,
  target zero.

Severity key: **viewer-visible** = a viewer can see/hear it
in the shipped film · **correctness** = a wrong verdict or
wrong content can pass silently · **process** = time, money
or suite trust lost, no direct viewer impact.

Stages: topic · comparison · text_lock · voice · scene_sample
(picture lock) · full_render · final_package.

## The plan (44 rows, as built)

| # | Failure mode | Severity | Earliest stage | Owning gate / check (as built) | As-built disposition | Planted-defect fixture |
|---|---|---|---|---|---|---|
| A1a | Seal believes self-declared verdicts: a self-written "depiction" row excuses a covered photographic face; restamped era / PASS-with-recorded-violation records seal | correctness | scene_sample (seal) | episode_state seal (Batch 2): every derivable verdict re-derived from the bound artifacts; self-stamp fields deleted; non-derivable verdicts stand only as loud hash-bound receipts | prevented by construction — the self-declared verdict fields are retired; the seal re-derives | Restamped record ("2.9" / numeric version) FAILS the seal; depiction row over the E9_32 face stands as a visible receipt, never a silent PASS |
| A1b | `narration_sha256` merely required non-null: narration changed, hash untouched, seal stays green | correctness | text_lock (seal) | Seal RECOMPUTES `narration_sha256` from the bound artifact at seal time (Batch 2) | prevented by construction | Packet with a stale/forged narration hash refuses to seal |
| A1c | Samples kind is self-declared; packager, workflow and join accept `samples-record.json` on file presence | correctness | scene_sample (packaging) | Kind derived from the plan envelope in packager + workflow + join (Batch 2); full_render seal binds the preflight record hash AND refuses a bound record whose derived kind is samples | prevented by construction | E8's full 66-shot packet labelled samples refuses at packaging, at the workflow, and at the full_render seal |
| A1d | Packaging accepts a shallow package-lock stub (7 root packages) on file PRESENCE | process | scene_sample (packaging) | Lock completeness derived against a clean resolve (count/coverage per platform) (Batch 2); presence is not evidence | prevented by construction | The 7-package stub lock refuses packaging |
| M1 | Fail-open defaults: a check that cannot run, does not apply, or receives empty input returns [] and reads as PASS | correctness | all stages (runner) | ONE runner-level rule (Batch 1): cannot-run / not-applicable / empty input returns INCOMPLETE, never []; the seal refuses any non-PASS status; applicability derived from the stage's data, never from an attestation | prevented by construction (one central rule) | Zero-shots + null-model packet, unbound plan, region-less block, and pre-cutoff seal each record INCOMPLETE and refuse |
| M2 | Duplicate sources of truth drift: two validation paths for one stage; a generator and hand-edited `pool-src.json` both claim the pool | correctness | text_lock / scene_sample | One shared complete check set called by record, transition and verify — second path deleted (Batch 2); `pool-src.json` is the single source of truth, the generator proposes additions only, removals need an explicit recorded deletion | prevented by construction — the second validation path is retired | Fabricated-quote packet fails at RECORD, not only at verify; a regeneration swapping six pool assets for six others refuses |
| M3 | The checker shares the builder's input or model: band vs its own `text_block`, sweep with the layout's blind spot, cues validated against their own atoms | correctness | scene_sample / full_render | Differential pixel oracle (Batch 5) is the required independent signal for the highlight proof and the chart sweep; word_sync cue cross-validation runs against the sealed narration alignment; every new gate names its independent signal in this plan | detect (independent signal, by design) | Band certified against its own source record and the D4 blind-spot sweep are caught by the pixel oracle; a stale cue validated by its own atoms FAILS against the sealed alignment |
| DATE | Calendar time as a trust anchor: era keyed on record self-stamps, hand-set cutoffs, C-F5 verdicts from git commit dates | correctness | text_lock (seal) | Era and cutoff derived from the library version + the sealed receipt chain (Batch 2); git commit dates and record self-stamps deleted as verdict inputs | prevented by construction — date-keyed verdict inputs retired | History-rewritten clone neither false-fires the C-F5 tests nor re-assigns an era; a release-day lock binds its release's checks |
| B1 | Face detection runs on the composited still; the gate's own plate over the eye band makes the face undetectable → PASS | viewer-visible | scene_sample (preflight) | Face layer detects on the RAW backing at native resolution (Batch 6, OQ-12 basis) | prevented by construction | E9_32 composited still with eye-band plate FAILS via the raw-backing detection |
| B2 | Coverage scored by box area only: a frosted line across both eyes passes at 8.27–9.6% | viewer-visible | scene_sample (preflight) | Landmark-weighted coverage (Batch 6, OQ-12): covering EITHER EYE is a violation at any area; translucent elements register as occluders; area ≥ 15% of the derived true box is a violation | prevented by construction | Plate over both eyes of the E9_32 fixture FAILS |
| B3 | Face layer samples probe stills while cameras move; a face can cross behind a plate between probes | viewer-visible | scene_sample (preflight) | Coverage computed from the scene graph over the shot's camera path — the property is coverage at ANY moment; the worst frame decides (Batch 6) | prevented by construction | Face covered at 3 s with probes clean at 1 s / 5 s / 9 s FAILS |
| B4 | The gate's cited floor is below the detector's real cliff; small faces are invisible, not passed | correctness | scene_sample (preflight) | Subject floor evaluated on the DERIVED on-screen width (maximum over the shot): ≥ 2% of frame width (OQ-12, Batch 6); 1.5–2% is the logged glance band; faces < 11 px native record `resolution_limited` INCOMPLETE | detect | Planted faces at the stated on-screen floor are detected; low-res backing zoomed ~3× is judged at its on-screen size |
| B5 | Layer scope keyed on a `kind=="photo"` declaration and a hand-listed occluder set; DocPage bands, mattes, maps never occlude | viewer-visible | scene_sample (preflight) | Layer runs on photographic ASSETS — every backing asset incl. document scans; occluders derived from the closed-world scene graph, translucent included; no raw backing → INCOMPLETE (Batch 6) | prevented by construction | DocPage shot with its band over a printed portrait is checked and FAILS |
| B6 | Detector false positives excused through an unbound adjudication path at author-chosen parameters | process | scene_sample (preflight) | "Detector false positive" is a governed exception (Batch 6): valid only with gate-FIXED re-detection parameters showing no face on the raw backing + a viewed crop recorded as a receipt | prevented by construction (restriction to a governed type) | E10_24 phantom adjudication submitted without the fixed-parameter re-detection proof is refused |
| B7 | A malformed (3-number) occluder row aborts `face_overlap.py` with a raw traceback | process | scene_sample (preflight) | Hand-written occluder rows deleted by the scene-graph derivation (Batch 6); any surviving hand-authored row type validates before use — named error (shot + row), no traceback | detect | 3-number occluder row produces the named validation error and a clean nonzero exit |
| C1 | Quote/proof checks run only if the author opts in: unbound plan, missing narration or null spec returns [] | correctness | text_lock | quotes_plan binding is required text_lock data, unconditionally (Batch 7C); the attestation-date trigger is deleted; missing plan/narration/spec records INCOMPLETE (M1) at any date | prevented by construction — the opt-in trigger is retired | X7-"done" packet with unbound plan fails text_lock record at ANY attestation date |
| C2 | Quote extraction discovers quotes by punctuation pairing: mixed marks, newline spans, inch marks and multi-paragraph quotes evade or invert it | correctness | text_lock | Extraction anchors on the quotes_plan's DECLARED passages, verified verbatim against the narration (Batch 7C); punctuation-pairing discovery deleted | prevented by construction — punctuation-pairing discovery retired | Declared passages in mixed-mark and newline-spanning shapes verify verbatim; inch marks and a two-paragraph quote do not promote un-declared text |
| N1 | QC number tokens rounded through `:g` (6 sig. digits): 16,410,030 vs 16,410,000 produces NO finding | correctness | voice (QC) | ONE canonical number grammar (Batch 3); comparison keys are exact numeric VALUES (normalized Decimal); `:g` deleted from token construction | prevented by construction | Script 16,410,030 vs heard 16,410,000 produces a number finding |
| N2 | Word-form, mixed, leading-point and "oh" decimals are not folded into numeric tokens | correctness | voice (QC) | The same single grammar (Batch 3) parses digits, words, mixed, decimals incl. leading "point" and "oh" | prevented by construction | "three point twenty five" vs 3.25 clean; "three point oh five" = 3.05 clean; heard "point five" = 0.5 |
| N3 | The word-number parser SUMS lists and folds any "and" | correctness | voice (QC) / scene_sample (word_sync) | One grammar consumed by BOTH tools (Batch 3): lists are sequences; "and" joins only inside a number per hundred/scale rules | prevented by construction | Both list/sum repro pairs produce findings; display "one and two" vs ASR "one two" FAILS in word_sync |
| N4 | Two divergent hand-listed equivalence tables (gemini_qc vs word_sync) | correctness | voice (QC) / scene_sample (word_sync) | ONE shared equivalence table + ONE consumption order for both tools (Batch 3); `'s` expands by following-word context, undecidable → minor finding; "1000s" generates "thousands" and never eats the next token | prevented by construction + restriction (table as vetted preset set) — the second table is retired | "He is gone" vs heard "He has gone" flags or minors, never silently passes; "1000s of people" keeps "of"; '1970s' spoken "the seventies" clean |
| F1 | word_sync trusts its cue file: a stale cue end truncates the leftover-speech scan shot-wide | correctness | scene_sample (word_sync) | D7 cap scoped to the shared cue's own atoms; scan continues to shot end; cross-validation runs against the sealed narration alignment (Batches 5 + 8F), not the cue's own atoms | prevented by construction | Stale cue end 3.5 in a 6 s shot, and omitted words at 3.5–5.2 s, both FAIL |
| F2 | A sub-atom tail near the cut rides the boundary exemption ("bank"+"ers", 0.08 s) | correctness | scene_sample (word_sync) | The boundary exemption is DELETED (Batch 8F): a sub-atom tail is never exempt; words match whole atoms or they are findings | prevented by construction — the boundary exemption is retired | "bank"+"ers" tail starting 0.08 s before the cut is a FINDING |
| F3 | Terminal-carry flush keys on atom start < shot end; an atom starting exactly AT the end is never decided | correctness | scene_sample (word_sync) | The flush flushes pending carries UNCONDITIONALLY at shot end (Batch 8F) | prevented by construction | Atom starting at exactly 6.0 in a 6 s shot is decided, not dropped |
| G1 | Measurer infers columns/extents from width fractions and majority rules: real gutters merge, minority lines truncate | viewer-visible | scene_sample (ingest) | Extents and line membership from connected ink components grouped by line row (Batch 4); `CHANNEL_MERGE_FRAC` and the majority rule deleted; a cross-channel merge requires the channel to be INTERRUPTED within the row band | prevented by construction (derive), with the named residual R4 | Aligned columns sharing baselines measure true OR refuse to a human — never silently merge |
| G2 | Partial/sliced status computed from two unrelated constants — wide regions can never mark partial | correctness | scene_sample (ingest) | Partial derived from ink at the region edge, in one place (Batch 4); the two-constants pair is deleted | prevented by construction — the two-constants pair is retired | Sliced block at region [0.05,0.1,0.85,0.9] marks partial |
| G3 | The validator's sliced-edge guard re-guesses from a bbox tolerance and treats a region-less block as clean by default | correctness | scene_sample (validation) | Guard consumes the measurer's recorded evidence only (Batch 4); a region-less block records INCOMPLETE (M1) | prevented by construction | Block with `region_edge_ink: ['left']` at x0=0.0075 FAILS the guard; a region-less block records INCOMPLETE |
| H1 | Chart clearance assertion's obstacle set omits axis labels; the D4 sweep was measured by a checker with the same blind spot | viewer-visible | scene_sample (layout) | Clearance asserted over the scene graph of PAINTED (rasterized) bounds: every registered drawable is an obstacle, axis labels included (Batch 7); kinds the renderer cannot supply rasterized bounds for stay the named residual R3 | prevented by construction where rasterized bounds exist; detect via the oracle sweep | "SPOT" callout over "MAR 27" at 1080p and 540p FAILS clearance |
| H2 | Marker geometry exists in two copies: layout scales discs by s, the renderer paints a fixed r=10 ring | viewer-visible | scene_sample (layout) | ONE shared marker-geometry definition consumed by layout and renderer (Batch 7); the fixed-size copy deleted | prevented by construction — the second geometry copy is retired | 540p DualLineChart: painted ring vs label clearance verified on rendered pixels at BOTH resolutions |
| H3 | check_render section D reconstructs the DocPage camera analytically — a second camera implementation that drifts from the renderer (phantom rect on E10_37) | correctness | full_render (check_render) | The analytic camera reconstruction is DELETED (Batches 5 + 7); the differential pixel oracle is the check | detect (independent pixel signal) — the analytic reconstruction is retired | Pan-h and pan-v banded shots (E10_37 shape) measured by pixels: oracle delta within tolerance of the true-rect delta |
| I1 | The highlight band is authored geometry copied from an under-measuring `text_block` record, and the band-fit gate compares the band against that same record | viewer-visible | scene_sample (ingest) | Data names only the passage; the band is derived per line from true ink against ALL nearby ink (Batch 8); the authorable band rectangle and the band-from-`text_block` path are deleted; an unconstructable band refuses into an approved safer presentation. ONE shared ink-measurement routine serves G and I | prevented by construction — the authored band rectangle is retired | E10's five original banded shots yield contained bands or a refusal; a band shifted 6 px fails the perimeter ink-slicing check |
| J1 | The builder's dup/unused guard counts only credit-bound templates, so a doubled non-credit asset reads as "no duplicates" | correctness | scene_sample (build) | Guard computes over the FULL shotlist/pool data (Batch 9); the branch-local list deleted | prevented by construction — the branch-local list is retired | Shotlist with a doubled non-credit asset is caught by the guard itself |
| J2 | Cue span boundaries placed at atom-index midpoints misplace boundaries when Whisper compresses atoms | correctness | scene_sample (build) | Boundaries derived from the first MATCHED atom of the next sentence (Batch 8F); the fallback (no next sentence / no matched atom) fails closed to INCOMPLETE (M1) | prevented by construction | Compressed-atom narration fixture places boundaries on matched atoms; a shot-final sentence records INCOMPLETE, not a midpoint guess |
| K1 | Guards check form, not values: the CSV guard passes a `lineterminator='\r\n'` writer and misses writer spellings | process | suite (all stages) | Guards evaluate the actual values in force and resolve writer callables (Batch 9) | detect | A `lineterminator='\r\n'` writer FAILS the CSV guard; `writer(f)` and getattr spellings are seen |
| K2a | Text/byte identity is platform-dependent: CRLF text-mode translation breaks str-bound hashes | process | suite (all stages) | BYTE-IDENTITY contract (Batch 1): hashes are computed on bytes; text is written in binary mode or with `newline=''` | prevented by construction (contract) | A value hashed, written through a text stream, and re-hashed produces the same digest on any platform |
| K2b | Suites and validation claims assume the author's machine and history: a negative-test suite hardcodes one machine's path; the 600-config sweep was never committed | process | suite | Suite inputs derived from the repo root; a suite that cannot find its inputs records INCOMPLETE (M1) — a loud skip is not green; the sweep is committed as a standing suite (Batch 9). The sibling-layout remainder — five suites deriving corpus/lab/deps paths from the checkout's PARENT — is closed by Batch 13 (PM-B9-3): one corpus-root rule (`TAL_CORPUS_ROOT` override, standing location as default) in each of the five suites | detect | `fix3_crossfade_negative_tests.py` from a clean checkout at a different path passes or records INCOMPLETE; the committed sweep re-runs and reproduces its recorded totals; the five decoupled suites pass in the live tree AND in a fresh sibling-less copy (Batch 13 acceptance) |
| S31 | Chart layout search is order-sensitive: the same data throws in one order/resolution and builds in another | process | scene_sample (layout) | Joint re-search over names + callouts in the builder (Batch 7) | detect | Forward/reverse repro pair builds identically or refuses identically at BOTH resolutions |
| S42 | Render dispatch never checks remaining Actions minutes; a run had to be cancelled by hand at 1,801/2,000 minutes | process | full_render (dispatch) | Guard compares ESTIMATED job cost with remaining minutes (Batch 1); Actions is the render route during the trial phase and the boxes are the fallback (owner route rule, 2026-12-06; corrected 2026-12-07 — this row previously named the boxes the default route and Actions the exception path); the Batch 12 dispatch runner is the one dispatch mechanism | prevented by construction (refusal) | Two concurrent dispatches whose combined estimate exceeds the remaining minutes do not both dispatch; a simulated low-quota state refuses and names the boxes route |
| S43 | `youtube_upload.py` refuses any upload without Gate-5 `--approved`, contradicting the owner's viewing-first rule; the viewing path existed only as an interim driver — a second copy of the upload contract | process | final_package | The tool FORCES private in the call (privacy is not a flag value); Gate-5 approval gates only the visibility change; the interim driver is merged into the one tool (Batch 10) — the interim driver is retired | prevented by construction | A viewing upload succeeds without `--approved`, its record shows viewing ≠ approval, and no flag combination produces a public upload |
| R1 | Detector error itself: YuNet phantoms and faces below the honest on-screen floor are missed (residual of B) | viewer-visible | scene_sample (preflight) | Planted-face fixtures at the stated floor, re-run whenever the gate changes; below-floor faces are a recorded accepted risk | accept-with-owner — RESIDUAL, stands | Fixture set re-run on every face-gate change; a missed planted face at/above the floor blocks the round |
| R2 | Genuinely ambiguous spoken numbers survive any grammar: "twenty twenty-five" (year vs quantity); punctuation-free ASR sequences | correctness | voice (QC triage) | QC number findings read against the sealed transcript in triage (existing practice, named here); the punctuation-free-sequence treatment remains an OPEN decision, recorded in CLASS-MAP-v2 §6 | detect — RESIDUAL, stands | The harvest-9 number repro set stays in the grammar's property fixtures; a triage decision on an ambiguous form is recorded, not silent |
| R3 | A drawable that escapes scene-graph registration — or a kind the renderer cannot supply rasterized bounds for — is invisible to clearance and occlusion checks (residual of H/B) | viewer-visible | scene_sample (layout) | Registration automatic in the draw path is the closing construction, not yet built; until then, pan-h/pan-v negative fixtures + the committed chart sweep are the standing checks | detect — RESIDUAL, stands | A test drawable drawn without registration must fail the build once registration is automatic; before that, the sweep totals are the evidence |
| R4 | Genuinely ambiguous pages (forms, tables with aligned rows) defeat ink-structure measurement (residual of G) | viewer-visible | scene_sample (ingest) | Low-confidence measurement fails the build to a human; the ingest completeness check (every ink pixel inside some measured line box) is the standing check — it detects under-coverage only, stated honestly | detect — RESIDUAL, stands | The aligned-columns page either measures correctly or fails to a human — never silently "correct" an extent |
| T1 | On-screen text that no manifest declares and no pool record carries (stray rendered text: production notes, wrong strings, leaked internals reaching the frame) | viewer-visible | scene_sample (preflight triage) | `unexpected_text_scan.py` — OCR of non-document-shot stills, compared against the manifest-declared text and the pool records' text | detect — TRIAGE INSTRUMENT, not a gate (Batch 14): it asserts no deliverable-spec value — there is no spec row for it, and its mapping names this row, not a spec section; it blocks nothing by itself; findings feed human triage | A still carrying undeclared text is flagged; a still whose text is all declared/recorded scans clean |

## Metrics that watch this plan

First-pass yield per stage and escaped-defect rate per
episode, computed by the W4 roll-up
(`tools/run_rollup.py`, Batch 13) over tal-run-record v1
files, with the E-6 definitions: a task is one task_id
(Batch 16: one CANONICAL task identity — Unicode- and
path-normalised — grouped into lineages per the scope
lines below);
first-pass yield counts TASKS whose attempt-1 outcome is
PASS over tasks with an attempt-1 record (reruns are
attempts of their task, reported beside the yield); an
escaped defect is a task carrying a PASS at ANY attempt
followed by a later attempt with `rerun_cause =
"defect"` (Batch 14 redefinition — the attempt-1-only
form let a fail→pass→defect-rerun task escape the
metric; Batch 16: escapes count PER DEFECT RECORD, so
one escape no longer hides a second). A task with records but no attempt-1 record
makes the population partial: the roll-up reports
INCOMPLETE (exit 3) naming the task and computes no
metrics (Batch 14). Contradictory records (same
task+attempt under different run_ids — whatever the
outcomes say; same run_id, different content) fail the
roll-up's validation, naming both records — they are
never silently merged. KNOWN LIMIT (Batch 14, recorded,
not code-fixable): `rerun_cause` is a vocabulary, not a
proof — a defect rerun mislabelled with an in-vocabulary
cause ("superseded", "operator") is invisible to the
metric. The cause is written mechanically by the Batch
12 dispatch runner at dispatch time; a mislabelled
cause is a process violation the metric cannot see, and
no roll-up code can close it — the defence is the
runner's mechanical writing plus audit of the records
themselves. Batch 16 (Class R, شورا Q3 hybrid) narrows
the window: after a FAILED attempt the runner derives
the cause ("defect", marked derived) and the roll-up
flags any record declaring another cause after a
failure as a contradiction — the remaining mislabel
surface is the no-failure rerun, whose declared cause
comes from the closed vocabulary.

**Roll-up scope — HOUSE RULES (Batch 16, شورا Q4; these
are house rules, not standard mappings):**

- **Scope line 1 (lineage population).** First-pass
  yield and escaped-defect metrics are computed per
  LINEAGE, not per task_id spelling: a renamed rerun
  is the same task when the dispatch runner recorded
  the link at dispatch time (authoritative), or when
  the attempt-1 artifact hash links the records (the
  backstop for records the runner did not write).
  Enforcing check: `tools/run_rollup.py` (lineage
  grouping; canonical task identity).
- **Scope line 2 (build population).** Records
  carrying different build ids (the toolchain tree
  hash the dispatch runner writes into every record)
  are SEPARATE populations: a lineage link never
  merges across builds, and the non-merge is reported,
  not smoothed over. Enforcing check:
  `tools/run_rollup.py` (lineage build guard).
- **Missing lineage (defined behaviour).** A defect
  record that no PASS precedes in its lineage and
  that follows no failure either is an UNATTRIBUTED
  escape: the roll-up counts it and names it in the
  report — it is never silently zero and never merged
  into a lineage by guesswork. A defect record
  following a failure is an ordinary repair and
  counts nothing.

Success
for the round = escapes fall and no "eliminated" class
recurs — never queue size. Checker-share of audit
findings above ~1/3 in two consecutive audits is the
stop signal for further hardening.

## Gate → row mapping (machine-readable)

Gate ids are enumerated from the sources by the Batch 13
fixture (`scripts/test_v211_batch13.py`, B13-10):
`seal:<adapter>` from `episode_state.py`'s
`_stage_check_*` functions, `check_render:<section>`,
`final_gates:<check id>`, `still_preflight:<layer>`, and
the standalone `tool:<name>` CLIs. Gates whose checks
enforce `docs/DELIVERABLE-SPEC.md` values and have no
failure-mode row carry a `spec:` disposition naming the
owning spec section (per the W6 design: for
final_gates.media and final_gates.flash the spec section
IS the disposition). Four non-gate mechanisms that own
rows are keyed by mechanism (`runner:`, `qc:`, `suite:`,
`dispatch:`).

```json
{
  "seal:rules": ["A1a", "A1c", "A1d", "M1", "M2", "DATE"],
  "seal:evidence": ["A1a", "A1b", "A1c", "K2a"],
  "seal:proof": ["C2"],
  "seal:quote_plan": ["C1"],
  "check_render:A": ["spec:DELIVERABLE-SPEC.md — text placement / plate hug"],
  "check_render:B": ["spec:deliverable-spec.json render_checks — pixel probe of rendered shots"],
  "check_render:C": ["spec:DELIVERABLE-SPEC.md — per-shot black screen / plate lead"],
  "check_render:D": ["H3", "I1", "M3"],
  "check_render:E": ["spec:DELIVERABLE-SPEC.md — frozen/still photo motion"],
  "check_render:F": ["spec:DELIVERABLE-SPEC.md — credit legibility at end state"],
  "check_render:G": ["spec:DELIVERABLE-SPEC.md — DocPage content floor"],
  "check_render:H": ["spec:DELIVERABLE-SPEC.md — centre content"],
  "check_render:I": ["spec:DELIVERABLE-SPEC.md — map registration"],
  "check_render:J": ["spec:DELIVERABLE-SPEC.md — single-line text completeness"],
  "final_gates:frame_count": ["spec:DELIVERABLE-SPEC.md — frame count exact"],
  "final_gates:av_parity": ["spec:DELIVERABLE-SPEC.md — A/V parity 50 ms"],
  "final_gates:silence": ["spec:DELIVERABLE-SPEC.md — silence runs"],
  "final_gates:black": ["spec:DELIVERABLE-SPEC.md — black events"],
  "final_gates:loudness": ["spec:DELIVERABLE-SPEC.md — loudness / true peak"],
  "final_gates:media": ["spec:DELIVERABLE-SPEC.md — container / codec / encode pin"],
  "final_gates:flash": ["spec:DELIVERABLE-SPEC.md — flash safety (BT.1702-3 Guideline 1, both legs)"],
  "final_gates:sync_offset": ["spec:DELIVERABLE-SPEC.md — join audio handling (post-join sync-offset proof, A/V parity ±50 ms)"],
  "still_preflight:band": ["I1"],
  "still_preflight:face": ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "R1"],
  "tool:validate_shotlist": ["G1", "G2", "G3", "H1", "H2", "J1", "J2", "S31", "R3", "R4"],
  "tool:word_sync_audit": ["F1", "F2", "F3", "N3", "N4", "J2"],
  "tool:face_overlap": ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "R1"],
  "tool:determinism_check": ["spec:DELIVERABLE-SPEC.md — determinism vs preflight"],
  "tool:small_speaker_check": ["spec:DELIVERABLE-SPEC.md — music bed level"],
  "tool:pixel_oracle": ["M3", "H1", "H3", "I1", "R3"],
  "tool:render_chunks": ["A1c", "K2a"],
  "tool:window_gates": ["spec:DELIVERABLE-SPEC.md — plate lead / first reveal"],
  "tool:text_scan": ["T1"],
  "tool:youtube_upload_captions": ["S43"],
  "runner:status-model": ["M1"],
  "qc:gemini_qc": ["N1", "N2", "N3", "N4", "R2"],
  "suite:guards": ["K1", "K2a", "K2b"],
  "dispatch:dispatch_runner": ["S42"]
}
```
