# v2.11 Batch 9 — J + K1 + K2b (helpers, guards, the committed sweep)

Status: BUILT — implementation, fixtures, RED/GREEN
receipts, baseline/post/fresh-import sweeps and the
E-1 exit re-runs all recorded in §6/§7; awaiting the
coordinator's two-stage review.
Branch `task/v211-build`, batch-start HEAD **3a73057**
(Batches 0–8 accepted; Batch 8's Class F accepted
PROVISIONALLY — this batch's exit closes it, ERRATA-1 E-1).
Spec: BUILD-BRIEF-v3 §1 row 13 (Class J, items 36/37),
row 14 (K1, item 40a), row 15b (K2b, item 33); §2 Batch 9
section; §5 review gates; ERRATA-1 E-1. Class definitions:
CLASS-MAP-v2 Class J / K1 / K2 (the brief supersedes the
map where they differ — K1's static-analyzer build is CUT
in the brief; the map's resolver language is not built).
Batch 0 inventory §3 (OQ-7 probe), §5.2, §8.1/§8.2 are the
promotion mandate. Deferrals consumed: Batch 1 ledger
(K2a runtime-only write sites W-04..W-08, W-21, W-22 →
"fixed when Batch 9 promotes the episode builders into
the library"); Batch 2 ledger §4.2 + §8 (pool_src
adoption by runtime generator copies → Batch 9
promotion); Batch 8F §5 (E-1 closing condition: this
batch re-runs `test_v211_batch8f.py` + Batch 5's suite).

## 1. Inventory survey (recorded BEFORE any code change)

### 1.1 Class J — the builders have no library home (confirmed)

- The episode-build helpers exist ONLY as per-episode
  runtime copies: `runtime/<ep>/scenes/build/` (E10:
  `build_shotlist.py` 462 lines, `make_cues.py`,
  `gen_pool_src.py` 278, `make_corrected_asr.py`,
  `prep_project.py`, `spec.py`). Nothing in the repo
  builds cues, guards assets, or generates pool-src.
  Batch 0 §8.2: any fix applied to one episode's copies
  fixes nothing for the next episode — Batch 9 must
  first give the builders a library home.
- E10 `make_cues.py` (the lineage's latest copy): the
  boundary rule is already the fixed one (boundary =
  the next sentence's first MATCHED atom, with the
  comment recording the midpoint defect), but the
  no-matched-atom fallback is the silent zero-width
  fill (`ranges[si] = [prev_last, prev_last]`) — the
  unmatched sentence is silently tiled, indistinguishable
  in the output from a matched one. No INCOMPLETE
  exists anywhere in the lineage (Batch 0 §3: E8/E9/lab
  midpoint + silent fill; E7 asserts/crashes).
- E10 `build_shotlist.py` guard (item 36): the
  dup/unused verdict consumes `used_assets`, a
  branch-local list appended inside the same pass's
  asset branch, and only PRINTS the result
  (`Counter(used_assets)` over the branch list). The
  guard never reads the shotlist/pool documents it
  produced — it trusts its own bookkeeping (Class J's
  root mechanism, verbatim).
- E10 `gen_pool_src.py`: assembles membership by hand
  (LAB reuse + new entries) and writes `pool-src.json`
  with a text-mode `write_text` — no preservation
  check (item 38's shape; the membership contract
  itself is Batch 2's `pool_src.py`, §1.4).
- The Batch 0 probe (§3.2) is the standing J fixture:
  five locked sentences, S3 "At ten eighty." compressed
  by Whisper into ONE atom `at $10.80.` (norm `at1080`,
  no locked-token match) spoken 4.5–6.5; S4's first
  spoken word at 6.8; S5 shot-final spoken 8.8–10.4;
  TOTAL_END 11.0. Required post-fix behaviour: S4's
  span starts at 6.8; S3 records INCOMPLETE (no guessed,
  tiled, or midpointed span); S1/S2/S5 spans unchanged;
  S5 ends at TOTAL_END. The probe harness lived in /tmp
  and is gone with the VM — the fixture is re-created
  from §3.2's specification as a committed fixture.

### 1.2 K1 — CSV in the current tree (fresh census)

Production writer sites (non-test, non-vendored):
exactly TWO, both already `lineterminator='\n'` into
`io.StringIO` — `TOOLCHAIN/SYSTEM/scripts/python/
front_quantities.py` :148 (DictWriter; the buffer is
encoded into the published ledger directory) and
`front_text.py` :272 (DictWriter). Reader sites:
`evidence_tools.py`, `front_handoff.py`,
`front_handoff_v2.py`, `front_research.py`,
`ledger_quantity_cues.py`, `research_bridge.py`
(DictReader, SYSTEM tree) and FROZEN
`tools/unexpected_text_scan.py` :116 (DictReader over
tesseract TSV, delimiter='\t', quoting=QUOTE_NONE).
Raw `import csv` appears in all of the above plus the
vendored `research/TOOLS/**` tree and test files —
Batch 0 §2 already scoped the vendored tree and role
tests OUT via the existing guard's own exclusion
("research/TOOLS" / "/vendor/", POSIX-form since
Batch 1's item-40b fix). No `write_csv()` helper
exists. The standing guard is `scripts/
test_fix3_packet_csv.py` (v2.10): it regex-scans for
`csv.(DictWriter|writer)(` spellings and asserts the
literal text `lineterminator` on the same line — the
value-blind/name-blind shape item 40a names (it cannot
see `writer(f)`, getattr writers, or a variable-held
`'\r\n'`). K1 deletes that guard shape, per row 14.

### 1.3 K2b — the sweep does not exist (confirmed)

No committed chart sweep exists anywhere in the tree
(Batch 0 §5.2). What exists to build it from:
`TOOLCHAIN/FROZEN_FORMAT_V1/src/layout.mjs` exports
`layoutShot` / `layoutShotList`; `layoutShot` runs
Batch 5 registration + `assertRegistrationClearance`
by default on every build (Batch 7), and clearance
failures throw `LimitError` naming "registration
clearance". `chart.mjs` holds the ONE marker geometry
(Batch 7). The 11 chart templates: MoneyFlow, BarChart,
LineChart, DualLineChart, WaterfallChart, SlopeChart,
AreaCompare, ShareDonut, TimeBreakdown, UnitGrid,
TimelineChart. Suites drive node via small generated
`.mjs` drivers importing layout.mjs (test_v211_batch7
pattern; `tools/build_manifest.mjs` is the standing
driver). `pixel_oracle.py` (FROZEN tools) exposes
`painted_bounds` / `clearance` / `band_verdict` over
rasterized frames; Batch 5's O-3 fixture is the D4
blind-spot shape (callout painted bounds overlapping
an axis label's — legacy hand-list clearance passes,
oracle clearance goes negative, at 1080p AND 540p).
`fix3_crossfade_negative_tests.py`'s item-41 hardcoded
path was already deleted in Batch 1 (derived from the
repo root) — K2b carries no further change there.
`docs/exceptions-register.json` exists (Batch 2 era) —
the register the skip rule names.

### 1.4 Adoptions — what "runtime copies adopt" can honestly mean here

The runtime episode copies are episode production
records; this batch's mandate forbids touching them.
Adoption therefore lands in the PROMOTED library home
(the K2a precedent's own wording: the sites "are fixed
when Batch 9 promotes the episode builders into the
library"):

- **pool_src**: `TOOLCHAIN/SYSTEM/scripts/python/
  pool_src.py` (Batch 2) exposes
  `membership_errors(current, proposed, deletions=())`
  over `{"assets": [{asset_id, ...}]}` documents —
  additions free, a removal stands only with a recorded
  deletion entry {asset_id, by, date, reason}, anything
  else refuses naming the unrecorded removals. The
  promoted pool generator's write path goes through
  this contract (Batch 2's M-4 fixture proved the
  contract; this batch proves the promoted generator
  PATH consumes it — different claim, new fixture).
- **K2a byte-identity**: Batch 1 migrated every repo
  write site and deferred the runtime-only sites
  W-04..W-08 (build_shotlist → shotlist.json/pool.json;
  gen_pool_src → pool-src.json; make_cues →
  cues.json; make_corrected_asr → asr-corrected.json),
  W-21 (make_cues → captions.srt, the shipped caption
  bytes) and W-22 (prep_project / face_overlay /
  build_audio_e10 — parse-consumed production tooling,
  not packet builders). The promoted builders write
  every packet artifact in binary mode (the contract:
  hashes on bytes; text written in binary mode or
  `newline=''`), so the Table A hash-bound sites
  (W-04..W-08, W-21) are adopted by construction.
  W-22's sites are not packet-artifact writers; they
  ride the same shared byte-write helper when those
  tools are promoted — named follow-up, §8, not
  silently claimed as adopted.

### 1.5 Placement precedents (reuse ladder)

- Shared cross-tree helpers live as flat modules:
  `number_normalizer.py` in FROZEN tools, loaded by
  SYSTEM's gemini_qc by file location; `pool_src.py`
  in `TOOLCHAIN/SYSTEM/scripts/python/` for the
  builder-side contract; `check_runner.py` in FROZEN
  tools defines the status vocabulary + exit codes
  (EXIT_OK 0 / EXIT_FAIL 1 / EXIT_INCOMPLETE 3) this
  batch's CLIs use.
- `scripts/*.py` are thin CLI shims inserting
  `TOOLCHAIN/SYSTEM/scripts/python` on sys.path and
  delegating to the core module's `main()`
  (scripts/gemini_qc.py pattern).
- Decision: BOTH new cores live in
  `TOOLCHAIN/SYSTEM/scripts/python/` — `csv_io.py`
  (K1; 8 of its 9 consumers are SYSTEM files) and
  `episode_build.py` (J + adoptions; builder-side,
  beside pool_src.py). FROZEN's unexpected_text_scan
  loads csv_io by file location (the number_normalizer
  pattern, reversed tree direction — recorded here
  because the direction is new).

## 2. Baseline (recorded BEFORE any code change)

Full sweep via `runtime/v211-batch9-work/run_suites.sh
baseline` (adapted from Batch 8's harness, worktree
parameterized): every `scripts/test_*.py` + every
FROZEN `*_negative_tests.py`/`negative_tests.py` under
py3.12, plus the interpreter-sensitive set under
py3.13+kitdeps313. Launched before any implementation
edit landed (the only worktree changes at launch were
this ledger and the harness copy). Measured signature
at 3a73057 (65 suite runs; logs in
`runtime/v211-batch9-work/baseline/`):

- `scripts/test_*.py` under py3.12: all rc=0 except
  `test_v211_batch6` rc=1 (failures=2, errors=22 — the
  cv2 interpreter gap).
- FROZEN negative batteries under py3.12: all rc=0
  except `asset_mix`, `fix3_face`, `preflight`,
  `window_gates` rc=1 (the detector-dependent set under
  an interpreter without cv2 — e.g. asset_mix dies on a
  missing detector record file) and `v27` rc=1 (53/55
  v2.7 consolidated cases pass; the two failures are
  the battery's own window_gates and preflight
  sub-suites under py3.12).
- py3.13 set: `asset_mix`, `fix3_face`, `preflight`,
  `window_gates`, `test_v211_batch6` — all rc=0,
  confirming the coordinator's PM-B8-4 fix (a6a556f)
  holds at this HEAD.

The six py3.12 red lines (batch6, asset_mix, fix3_face,
preflight, window_gates, v27 — one cause family: the
py3.12 environment) are the standing-red signature the
post sweep must reproduce exactly. The PM-B8-4
still_preflight greenness under py3.13 is the
coordinator's fix, not this batch's change, and must
not re-break.

## 3. Design

### 3.1 Class J — `episode_build.py` + shims

Core module `TOOLCHAIN/SYSTEM/scripts/python/
episode_build.py`:

- `build_cue_spans(sentences, words, total_end)` —
  sentences: [{id, text, ...}] in locked order; words:
  the ASR atom list [{word, start, end}]. Alignment is
  the lineage's own mechanism (difflib over normalized
  tokens — reuse, not reinvention: it is the alignment
  every shipped builder ran). Boundary rule (row 13):
  a sentence's span start = its first MATCHED atom;
  windows tile as the lineage tiles them (each span's
  end = the next EMITTED span's start; first span
  starts 0.0; last emitted span ends at total_end).
  Fallback (row 13, fail closed): a sentence with NO
  matched atom emits NO span and is returned in the
  result's `incomplete` list with its reason — never a
  midpoint, never a zero-width tile, never dragged
  into a neighbour's span as a span of its own. (The
  tiling of NEIGHBOURS is the shipped convention and
  is unchanged: the previous matched sentence's window
  ends where the next matched sentence's window
  begins; the unmatched sentence's speech is not
  assigned a span by anyone, and the INCOMPLETE record
  is what stops the packet sealing clean.) A
  shot-final sentence WITH matched atoms seals
  cleanly (ends at total_end) — the positive fixture.
- `asset_guard(shotlist, pool)` — computes over the
  FULL documents (the branch-local list is deleted
  as a mechanism): duplicates = asset ids bound to
  more than one shot in the shotlist document;
  unused = pool asset ids bound to no shot. Verdict
  derives from the documents alone — no builder
  branch state exists to consult.
- `apply_pool_proposal(current, proposed, deletions,
  out_path)` — the promoted generator's write path:
  `pool_src.membership_errors` decides; unrecorded
  removals REFUSE (nothing written); a clean proposal
  writes via the byte writer below.
- `write_bytes_json(path, obj)` / `write_bytes_text(
  path, text)` — the byte-identity writers (binary
  mode, UTF-8, the codebase's canonical JSON encoding:
  indent 1 for packet artifacts, matching the lineage's
  shipped files) every promoted builder writes
  through (K2a adoption, §1.4).

CLI shims (scripts/ wrapper pattern):
- `scripts/make_cues.py` — args-driven (narration map
  CSV + locked narration text + ASR words + total_end
  + out dir), the E10 builder's inputs generalized:
  sentence recovery from the locked body by the map's
  token runs (the lineage mechanism), then
  `build_cue_spans`. Writes cues.json + captions.srt
  through the byte writers. Exit: 0 when every
  sentence matched; EXIT_INCOMPLETE (3) with the
  incomplete sentences named on stdout and recorded
  in the written cues.json under `incomplete` when
  any fallback fires (the record is the refusal —
  consumers reading `spans` see no guessed span).
- `scripts/gen_pool_src.py` — `--current --proposed
  --deletions --out`: applies §3.1's proposal path;
  refusal exits 1 naming the unrecorded removals and
  writes nothing.

### 3.2 K1 — `csv_io.py`, the ONE csv import in scope

`TOOLCHAIN/SYSTEM/scripts/python/csv_io.py` is the
only module in the ban scope (§3.2, last paragraph)
that imports `csv`. API:
- `write_csv(target, fieldnames, rows)` — target is a
  path or a text stream. Path → opened with
  `newline=''`, encoding UTF-8. Always
  `csv.DictWriter(..., lineterminator='\n')`,
  header written, rows written. This is the ONLY way
  CSV output is produced in scope.
- `dict_reader(source, **kwargs)` — passthrough to
  `csv.DictReader` (source: text or stream), kwargs
  forwarded (delimiter, quoting, strict, ...);
  `QUOTE_NONE` re-exported for the TSV consumer.
  Reading produces no bytes; it rides the same module
  so the import ban is total and honest.

Migration: front_quantities :148 and front_text :272
write through `write_csv` (their StringIO buffers are
the target — output bytes unchanged: both already
used `lineterminator='\n'`); the seven reader sites
call `csv_io.dict_reader`. Ban check (fixture):
scan the guard scope for a raw `csv` import outside
csv_io.py → any hit fails. Scope = the standing
guard's own scope (test_fix3_packet_csv SCAN_DIRS:
SYSTEM scripts/python, FROZEN tools, FROZEN src,
scripts/) minus vendored trees (POSIX-form exclusion),
minus test files (suites plant defects by design —
the indirection plant lives in this batch's suite),
minus csv_io.py itself. The v2.10 guard suite is
re-shaped to this contract under CE-B9-1.

### 3.3 K2b — the committed sweep + the skip rule

- `scripts/test_chart_sweep.py` — the standing suite.
  Deterministic config population: exactly 600 chart
  configs (the generator's population is declared in
  the suite: the 11 chart templates × seeded data
  shapes × {1920×1080, 960×540}; the population
  definition and the recorded totals are evidence —
  the INVARIANTS are the criterion, per adjudication-2
  item M). One node driver process builds every config
  through `layoutShot` (registration + clearance
  default-on) and reports per-config: built / threw
  (non-clearance) / clearance violation (LimitError
  naming "registration clearance"). Invariants: 0
  throws, 0 clearance violations. The suite's verdicts
  run through the pixel oracle two ways: (a) the
  sweep's clearance parties ARE the registered painted
  bounds the oracle consumes — and a planted D4 config
  (callout over an axis label, Batch 5's O-3 shape)
  added to the population is caught as exactly one
  clearance violation; (b) an oracle cross-check —
  a sample of built configs' tightest party pairs are
  rasterized and `pixel_oracle.clearance` must agree
  in sign with the layout verdict. Missing inputs
  (node or the layout tree unreachable — planted via
  the suite's src-dir override) record INCOMPLETE and
  exit 3: a loud skip is not green, and no verdict is
  PASS.
- Skip classification (the release criterion's rule,
  fixture over planted suite outcomes): a suite that
  did not run blocks release UNLESS its skip is an
  exceptions-register entry (named decider + expiry,
  docs/exceptions-register.json shape); a missing-input
  skip records INCOMPLETE and blocks. The batch-level
  fresh-import evidence (§7): the full sweep re-runs
  in a fresh worktree at a different path and its
  signature is compared line-by-line with the baseline
  — every suite RAN (a silent skip would change the
  signature and block).

## 4. Pre-registered changed expectations (CE list)

Recorded BEFORE implementation. Any expectation change
beyond this list is a regression unless added here with
evidence before the batch closes.

- **CE-B9-1 (test_fix3_packet_csv.py)**: the v2.10
  guard's shape-scan (regex for writer spellings +
  same-line `lineterminator` text) is DELETED — it is
  item 40a's value-blind mechanism. The suite is
  re-shaped to the K1 contract over the SAME scope and
  POSIX exclusion: (a) no raw `csv` import outside
  csv_io.py; (b) the behavioural test writes through
  `csv_io.write_csv` and asserts LF-only bytes. The
  asserted property (no first-party CSV output carries
  CRLF) is preserved and strengthened (it now also
  covers writers the regex could not spell).
- **CE-B9-2 (front-toolchain suites)**: the csv_io
  migration is byte-preserving at both writer sites
  (both already emitted `lineterminator='\n'`), so
  TOOLCHAIN/tests expectations are expected UNCHANGED.
  Registered in advance so any front-suite mover is
  investigated as a migration defect, not absorbed.
- **CE-B9-3 (chart fixtures)**: fix3_chart / batch5 /
  batch7 chart expectations are untouched — the sweep
  is a new suite over a new population; no existing
  chart fixture changes. (Registered because the sweep
  exercises the same builders.)

## 5. Fixture plan (`scripts/test_v211_batch9.py` + the sweep suite)

Every fixture runs RED against 3a73057 first (receipt:
`fixtures-red-batch9.txt`; the RED vehicle is a pristine
worktree of the batch-start HEAD with only the fixture
files copied in), then GREEN after the fix
(`fixtures-green-batch9.txt`). Batch-scoped names,
standing rule.

Class J:
- **J-1 (Batch 0 probe, verbatim)**: the five-sentence
  fixture of Batch 0 §3.2 through the LIBRARY builder
  (scripts/make_cues.py CLI): S4's span starts at its
  first matched atom (6.8); S3 emits no span and is
  recorded INCOMPLETE (CLI exit 3, cues.json
  `incomplete` names S3); S1/S2 spans on their matched
  atoms; S5 (shot-final, matched) ends at TOTAL_END
  (11.0). Pre-fix behaviour (the E10 copy's silent
  tile / the midpoint copies) fails every clause.
- **J-2 (shot-final fallback)**: the same fixture with
  the SHOT-FINAL sentence unmatched → INCOMPLETE
  recorded for it; no span guessed; the preceding
  matched sentence's span is not extended past its
  tiling end by a dragged boundary (its end = the
  last emitted span rule: with no later span, the
  previous span ends at its own last matched atom's
  end — asserted, not assumed).
- **J-3 (positive pair)**: an ordinary packet whose
  every sentence (incl. shot-final) has matched atoms
  seals cleanly: exit 0, no `incomplete`, spans tile
  [0, TOTAL_END].
- **J-4 (dup guard)**: a planted shotlist whose
  doubled asset rides NON-credit shots (the item-36
  shape — the branch-local list's blind spot) is
  caught by `asset_guard` itself over the documents.
- **J-5 (unused guard)**: a pool asset bound to no
  shot is caught by the guard itself.
- **J-6 (guard must-build)**: a clean shotlist/pool
  pair → guard reports no duplicates, no unused (an
  always-flag guard fails).
- **J-7 (M3 independent signal)**: an independent
  count over the full source documents, computed in
  the fixture OUTSIDE the guard (its own Counter over
  the raw JSON), must agree with the guard's verdict
  on the J-4/J-5/J-6 packets.

K1:
- **K1-1 (bytes assertion + indirection plant)**: a
  planted writer produced via `lt = '\r\n';
  writer(..., lineterminator=lt)` emits CRLF bytes and
  the suite's bytes assertion CATCHES it (the
  assertion fires); the migrated call sites'
  constructions (write_csv into a stream and to a
  path) emit LF-only bytes and pass the same
  assertion.
- **K1-2 (ban check)**: the §3.2 scan over the real
  tree finds no raw `csv` import outside csv_io.py;
  a planted file with a raw import inside the scope
  makes the check fail (the check is exercised, not
  assumed).
- **K1-3 (migration behaviour)**: front_quantities'
  and front_text's CSV constructions, driven through
  csv_io, produce bytes identical to the pre-migration
  constructions' bytes on the same rows (golden
  comparison recorded in the fixture).

K2b (in `scripts/test_chart_sweep.py` + batch9 suite):
- **K2b-1 (item 33 invariants)**: the committed sweep
  runs from the checkout: exactly 600 configs, 0
  throws, 0 clearance violations; totals recorded
  (evidence file `chart-sweep-totals-batch9.json`).
- **K2b-2 (D4 through the oracle)**: the planted D4
  config is caught (exactly one clearance violation
  in the planted run), and the oracle cross-check
  (rasterized party pairs, `pixel_oracle.clearance`)
  agrees in sign with the layout verdicts on the
  sampled configs.
- **K2b-3 (missing input)**: the sweep pointed at a
  missing layout tree records INCOMPLETE (exit 3),
  never a skip, never PASS.
- **K2b-4 (skip rule)**: planted suite outcomes — a
  skip with no register entry BLOCKS; a skip whose
  register entry names decider + unexpired expiry
  stands; a ran-green suite passes. (The rule's
  fixture, over the register's real shape.)

Adoptions:
- **AD-1 (pool_src on the generator path)**: the
  promoted `scripts/gen_pool_src.py` refuses a
  proposal dropping an asset with no recorded
  deletion (nothing written, refusal names it) and
  writes a proposal whose removals are all recorded
  (must-build/must-refuse pair).
- **AD-2 (K2a byte-identity on the promoted
  builders)**: artifacts written by the promoted
  builders (cues.json, captions.srt, pool-src.json)
  contain no CRLF bytes and their digests are stable
  under the forced-CRLF simulation (the naive
  text-stream write of the same content changes
  digest; the contract path does not) — the Batch 1
  fixture shape, re-pointed at the promoted writers.

**Exit checks (ERRATA-1 E-1 + Batch 8F §5):**
`python3 scripts/test_v211_batch8f.py` re-runs against
the final cue builders (its result is appended to
batch-08f.md as the E-1 closing note — F's final
acceptance depends on it) and Batch 5's suite
(`python3 scripts/test_v211_batch5.py`) re-runs; both
recorded in §7. Clean-corpus standing rule: the
changed gates are the builders/guards, which consume
synthetic packets by design; the corpus leg is the
full regression sweep (§7) over the shipped suites,
which include the E8–E10 packet fixtures.

## 6. Implementation (as built)

**Class J** — `TOOLCHAIN/SYSTEM/scripts/python/
episode_build.py` (new, beside Batch 2's pool_src.py):

- `build_cue_spans(sentences, words, total_end)`:
  difflib alignment over normalized tokens (the
  lineage's own mechanism, reused); boundaries from
  the first MATCHED atom of the next emitted sentence;
  windows tile across emitted spans (first emitted
  starts 0.0; the last emitted ends at total_end only
  when the final sentence emitted — otherwise at its
  own last matched atom's end). A sentence with no
  matched atom emits NO span and is returned in
  `incomplete` with its reason. No midpoint, no
  zero-width tile, no dragged boundary exists in the
  module.
- `asset_guard(shotlist, pool)`: duplicates + unused
  computed from the FULL documents (dict- or
  list-shaped pool assets); the branch-local list is
  deleted as a mechanism — there is no builder state
  to consult.
- Shims `scripts/make_cues.py` (narration-map CSV +
  locked narration + ASR words + total_end → cues.json
  + captions.srt through the byte writers; exit 3 with
  the `incomplete` list recorded in cues.json when any
  fallback fires, exit 0 when all matched) and
  `scripts/gen_pool_src.py` (`--current --proposed
  --deletions --out` → `apply_pool_proposal`, which
  decides through Batch 2's
  `pool_src.membership_errors`; an unrecorded removal
  refuses with exit 1 and writes nothing).
- Byte writers `write_bytes_json` / `write_bytes_text`
  (binary mode, UTF-8, indent 1) are the K2a adoption
  vehicle: every artifact the promoted builders write
  goes through them.

**K1** — `TOOLCHAIN/SYSTEM/scripts/python/csv_io.py`
(new): the ONLY csv import in ban scope.
`write_csv(target, fieldnames, rows)` — path targets
opened with `newline=''`, UTF-8; DictWriter always
`lineterminator='\n'`, header first; stream targets
return the live writer, path targets write-and-close.
`dict_reader(source, **kwargs)` passthrough; QUOTE_NONE
/ QUOTE_MINIMAL re-exported. Migrations (byte-
preserving — both writer sites already used
`lineterminator='\n'`): front_quantities (writer +
reader), front_text (reader + writer inside
`projection()`), and the readers in evidence_tools,
front_handoff, front_handoff_v2, front_research,
ledger_quantity_cues, research_bridge; the FROZEN
`tools/unexpected_text_scan.py` reads tesseract TSV
through csv_io loaded by file location (the
number_normalizer pattern, reversed tree direction).
`scripts/test_fix3_packet_csv.py` re-shaped per
CE-B9-1 (see §7).

**K2b** — `scripts/test_chart_sweep.py` (new, committed
standing suite): the deterministic 600-config
population (seed 21109; Batch 5's GOOD_PROPS +
S14_PROPS bases, numerically jittered under
per-template constraint repairs — sums, percent
normalization, required-text regeneration in the
builders' own format, first/peak/last callouts,
UnitGrid square totals, DualLineChart's own duration)
× {1920×1080, 960×540}; one node driver builds every
config through layoutShot with registration +
clearance default-on. Oracle legs: the planted D4
pair (callout over axis label) fed to
assertRegistrationClearance is caught as exactly one
clearance violation; a seeded sample's tightest
separated party pair is rasterized and the pixel
oracle (painted_bounds recovery within
PIXEL_ORACLE_TOLERANCE_PX + clearance sign agreement)
must agree with the layout verdict. Missing inputs →
INCOMPLETE exit 3 (never a skip/PASS);
`classify_skip` implements the release classification
(no entry BLOCKS; entry without decider BLOCKS;
expired BLOCKS; named decider + unexpired expiry
STANDS).

**Adoptions**: pool_src — the promoted generator's
apply path consumes `membership_errors` (AD-1 proves
the path; Batch 2's M-4 proved the contract). K2a —
Table A hash-bound runtime sites W-04..W-08 + W-21
adopted by construction in the promoted builders
(the byte writers above); W-22 named in §8, not
claimed.

## 7. Results

**RED** (`fixtures-red-batch9.txt`, pristine 3a73057 +
the batch's test files only): `test_v211_batch9.py`
and the re-shaped `test_fix3_packet_csv.py` both fail
at import (`ModuleNotFoundError: csv_io` — the helper
does not exist at the start HEAD); the sweep suite,
run in the pristine tree, fails on its first
population (600 throws — the population's own asset
fields were missing, PM-B9-2; the planted D4 leg
already caught its violation there).

**GREEN** (`fixtures-green-batch9.txt`, the built
tree): batch9 suite **35/35 checks**; re-shaped fix3
suite **5 tests OK**; chart sweep **PASS** (below).

**Chart sweep totals** (`chart-sweep-totals-batch9.json`):
600 configs, **0 throws, 0 clearance violations**, 24
oracle cross-checks in agreement, planted D4 caught
as exactly 1 clearance violation. The invariants are
the criterion (adjudication-2 item M); this is the
first committed recording — the v2.10 report's cited
sweep was never committed (Batch 0 reconfirmed).

**Baseline → post reconciliation**: the full harness
(§2) re-run on the built tree. Diff of the two
signatures: the ONLY new lines are `test_chart_sweep
rc=0` and `test_v211_batch9 rc=0`; every pre-existing
suite is unchanged, and the six py3.12 standing-red
lines (batch6, asset_mix, fix3_face, preflight,
window_gates, v27) reproduce exactly, with the py3.13
set all rc=0. Zero movers — CE-B9-2 confirmed
empirically (the byte-preserving migration moved no
front-toolchain suite), CE-B9-3 confirmed (no chart
expectation in fix3/batch5/batch7 changed).

**Fresh-import run**: the built tree copied to a
different path (`/tmp/kit-b9-fresh`, standalone git
snapshot) and the full harness re-run there (66
suite runs). Batch 9's own suites are green at the
fresh path: `test_chart_sweep` rc=0,
`test_v211_batch9` rc=0, `test_fix3_packet_csv`
rc=0 — the K2b release criterion holds for
everything this batch shipped. The fresh signature
differs from the post sweep in exactly five lines,
all traced to pre-existing `ROOT.parent` sibling-
layout couplings in earlier batches' suites and
control-proven at pristine HEAD (PM-B9-3):
batch1, batch5, batch7 and fix3_crossfade rc=1
(corpus/lab paths), batch6 rc=0 under py3.12
(cleaner skipping away from the real root). No
other line differs.

**E-1 exit re-runs (ERRATA-1 E-1 + Batch 8F §5)** —
executed on this batch's final tree and recorded in
batch-08f.md §9 as well: `python3
scripts/test_v211_batch8f.py` → **24 tests, OK**;
`python3 scripts/test_v211_batch5.py` → **19 tests,
OK (skipped=1**, the standing skip, identical at
baseline). **E-1 is CLOSED; Class F's acceptance is
FINAL.**

**Post-mortems.**

- PM-B9-1 (fixture defect, J-1): the first GREEN run
  failed one check — the CLI/library span comparison
  compared whole span dicts across two input shapes
  (CLI spans carry `para`/`beat` through from the map
  CSV by design; the direct call's dicts did not).
  Every span value agreed; the comparison was wrong,
  not the builder. Fixed by projecting onto the shared
  fields (id, text, span_start, span_end); 35/35 on
  re-run. Lesson shape: cross-path comparisons compare
  the contract fields, not incidental carried keys.
- PM-B9-2 (sweep population construction): the
  population reached validity through four defect
  families, each proven a population defect by its
  error shape and none a product defect: (1) shots
  built without the asset fields chart templates
  require (600 throws, "requires an asset"); (2) the
  `*Text` fields are REQUIRED data in most chart
  builders, not optional overrides — dropping them
  threw "valueText missing text" (528 throws), so
  texts are regenerated from jittered values; (3) the
  value↔text binding always comma-groups
  (formatCountValue) — ungrouped regeneration threw
  on MoneyFlow targets ≥ 1000; TimeBreakdown segments
  are percents (totals are the whole, not data);
  line builders require first/peak/last callouts per
  series and jitter moves the peak; UnitGrid totals
  must be perfect squares; DualLineChart's window is
  authored for 6.633 s, not the common 6 s envelope.
  On the valid population the sweep found ZERO
  product defects (0 throws, 0 clearance violations).
  One marginal observation from this phase — the
  0.01 px stacked-bar dust at non-percent totals — is
  recorded as a named follow-up in §8, not silently
  absorbed.
- PM-B9-3 (fresh-import deltas, pre-existing, NOT this
  batch's movers): the fresh-import run (§7) differs
  from the post sweep in five lines —
  `test_v211_batch1` rc=1, `test_v211_batch5` rc=1,
  `test_v211_batch7` rc=1, `fix3_crossfade_negative_
  tests` rc=1, and `test_v211_batch6` rc=0 (py3.12,
  the favourable direction). One root family, proven
  by controls: the suites derive paths from
  `ROOT.parent` — they assume the repo sits in the
  studio-work sibling layout. Batch 5's suite sets
  `STUDIO = ROOT.parent` (line 32) and resolves the
  E10 corpus as `STUDIO/kit-wt-e10topic/.../shotlist
  .json` (FileNotFoundError anywhere else); Batch 7's
  E-2 re-run inherits it by executing Batch 5's
  coverage test (its failure is embedded verbatim);
  fix3_crossfade derives the lab shotlist as
  `ROOT.parent/runtime/lab-v29/...` and prints its
  own ENVIRONMENT GAP line naming the absent path;
  Batch 1's item-41 test asserts that same derived
  lab path EXISTS; Batch 6's suite finds partial face
  deps near the real studio-work root (errors under
  py3.12) and skips cleanly elsewhere. Controls: a
  pristine 3a73057 worktree in a sibling-less location
  reproduces ALL FIVE fresh results exactly (batch1:
  failures=1, skipped=1; batch5: failures=1, errors=2,
  skipped=2; batch6: OK skipped=24; crossfade: the
  same ENVIRONMENT GAP line) — the couplings predate
  Batch 9, which touched none of these suites. The
  standing verdicts in the real tree are unaffected
  (all five suites at their baseline rc there; batch6
  py3.13 rc=0 in every sweep). Named as a follow-up
  in §8: the standing tree does not yet meet the
  fresh-import criterion for these suites, and Batch
  9 does not silently absorb that.

## 8. Named follow-ups (not built, with reasons)

- W-22 runtime write sites (prep_project /
  face_overlay / build_audio_e10): not packet
  builders; their artifacts are parse-consumed
  production records, and the runtime copies are
  untouchable episode records. They adopt the shared
  byte writer at their own promotion. (§1.4)
- still_preflight's sealed-alignment wiring and its
  stale boundary-exemption comment (Batch 8F §5):
  E11 pipeline follow-up, outside this batch's files.
- TimeBreakdown stacked-bar registration dust: during
  sweep population development, breakdown configs whose
  segment totals were NOT the percent whole (totals of
  53/42 produced by jitter before the population was
  made percent-true) threw registration-clearance on
  adjacent stacked bars overlapping by 0.01 px × 58 px
  — exactly at CLEARANCE_DUST (0.01) — a bbox-rounding
  residue between neighbours that share an edge, 200×
  below the pixel oracle's 2 px tolerance and invisible
  in any render. The committed population is the
  percent-true shape (segments sum to the declared
  whole, the template's data contract) and is green.
  Whether the dust threshold or the stacked-bar bbox
  derivation should absorb sub-0.02 px shared-edge
  residue is a Batch 5/7 surface question (H-2's
  constant), NOT chased in Batch 9; recorded here with
  its evidence so the red-team round can adjudicate.
- Sibling-path couplings in the batch1/batch5/
  batch6/batch7/fix3_crossfade suites (PM-B9-3):
  they derive corpus/lab/deps paths from
  `ROOT.parent` (the studio-work sibling layout —
  `kit-wt-e10topic`, `runtime/lab-v29`, the face-deps
  tree), so none of them is green on a fresh import
  at an arbitrary path, though all are green in the
  real tree. The fix (an explicit corpus/deps root —
  env override with the standing location as default)
  belongs to those suites' owners / a hardening
  batch; Batch 9 names it because the brief's
  fresh-import release criterion cannot be honestly
  claimed for the whole tree until it lands. Batch
  9's OWN suites (test_v211_batch9, test_chart_sweep,
  the re-shaped test_fix3_packet_csv) carry no such
  coupling — all inputs resolve inside the tree —
  and their fresh-import lines are verified in §7.

**Lessons**: `lessons-pending-batch9.json` (append-
ready; append_lesson.py NOT run — the coordinator
appends after convergence, per the round's standing
arrangement).

## 9. Coordinator two-stage review — ACCEPTED (2026-11-26)

**Stage 1 — spec compliance.** Row 13 (J): the
builders have one library home (`episode_build.py`);
boundaries derive from the first matched atom of the
next sentence; the no-match fallback fails closed to
INCOMPLETE — no midpoint, zero-width tile, or dragged
boundary exists in the module; the guard computes
over the full shotlist/pool documents (branch-local
list deleted as a mechanism); Batch 0's probe is the
committed J-1 fixture, verbatim. Row 14 (K1): one
`write_csv()`/`csv_io.py`; the raw-import ban is
AST-exact; the v1 static-analyzer build was NOT built
(the brief's cut honored); the variable-indirection
plant is caught by the output-bytes assertion, as
specified. Row 15b (K2b): the 600-config sweep is a
committed standing suite through the pixel oracle;
missing inputs record INCOMPLETE (exit 3), never a
green skip; `classify_skip` blocks any non-register
skip. Adoptions are claimed exactly as far as they
reach: pool_src consumed on the generator path
(AD-1), K2a Table A sites W-04..W-08 + W-21 adopted
by construction in the promoted builders; W-22 is
named NOT adopted, with its reason — not silently
absorbed. E-1 executed at exit (§7, batch-08f.md §9).
The J fixtures drive the shipped CLIs end-to-end
(J-1 runs `scripts/make_cues.py`), satisfying the
end-to-end acceptance rule adopted at Batch 8.

**Stage 2 — quality (coordinator's own runs on
40bad4a).** `test_v211_batch9.py` 35/35;
`test_v211_batch8f.py` 24/24 OK;
`test_v211_batch5.py` 19 OK (skipped=1, the standing
skip); `test_fix3_packet_csv.py` 5 OK;
`test_chart_sweep.py` PASS — 600 configs, 0 throws,
0 clearance violations, 24 oracle cross-checks in
agreement, planted D4 caught as exactly 1 violation.
Baseline→post diff is exactly the two new suites;
the six py3.12 standing-red lines reproduce.

**Adjudication — PM-B9-3 (sibling-path couplings).**
The five suites' `ROOT.parent` couplings are
control-proven pre-existing at 3a73057 and honestly
named; Batch 9's own suites carry none. K2b's
fresh-import criterion binds the ROUND's release
(the merge), not this batch's acceptance, so Batch 9
stands accepted — and the fix is assigned as a named
item in Batch 13's scope: an explicit corpus/deps
root (env override, standing location as default) for
batch1/batch5/batch6/batch7/fix3_crossfade, after
which the pre-merge replay runs the FULL sweep from
a fresh sibling-less checkout and the criterion is
tested for the whole tree. The TimeBreakdown
stacked-bar dust (§8) goes to the bounded red-team
round as recorded (an H-2 constant question), not
chased here.

**Verdict: ACCEPTED.** Class F's acceptance is
FINAL with E-1 closed (batch-08f.md §9 + the
coordinator confirmation appended there).
