# v2.11 Batch 3 — N (one normalizer)

Branch: `task/v211-batch3` from Batch 1 close-out `e2b7ee1`
(runs parallel to Batch 2; coordinator merges after both land).
Spec: BUILD-BRIEF-v3 §1 row 8 (N); §2 Batch 3; §4 OQ-5;
§5 review gates; acceptance-discipline preamble.
Inventory: Batch 0 report §5.2 (shared normalizer verdict).
ERRATA-1 checked: E-1..E-6 target Batches 9, 5/7, 6, 4, 12,
13 — nothing touches Batch 3.

## Inventory survey (recorded BEFORE any code change, 2026-11-26)

Batch 0 §5.2 verdict: the shared normalizer does NOT exist.
Two private implementations, in different trees:

**A. gemini_qc core** — `TOOLCHAIN/SYSTEM/scripts/python/gemini_qc.py`
(1,125 lines; `scripts/gemini_qc.py` is its 16-line CLI shim).
A words→values parser feeding `diff_transcript`:
- `_TOKEN_RE` / `_tokens` (:427/:443) — the tokenizer.
- `_UNITS` / `_TENS` / `_SCALES` dicts (:445-452) — table copy 1.
- `_small` / `_number_run_all` (:456-566) — the grammar:
  digit-headed runs (with the v2.10 spoken-decimal branch) and
  word runs. Values are **float**; tokens are formatted
  `num<{value:g}>` — item 17's `:g` rounding lives here
  (16,410,030 and 16,410,000 both render `num<1.641e+07>`).
- `_normalize_tokens` (:569-657) — consumption order: irregular
  contractions, a fixed subject list mapping every `'s` to
  "is" (`he's` → "he is" — item 21: "He's gone" for "has"
  false-flags; `where's` is NOT in the list, so "Where's" vs
  "Where is" majors), `n't/'re/'ve/'ll`, R3 `no`→`number`
  guard, number runs, money combine (NUM dollars [and NUM
  cents]), currency-unit multiset, ambiguous (year) readings
  kept as placeholders for joint resolution in `diff_transcript`.
- Grammar gaps vs row 8, verified by reading: the word-branch
  "point" accepts only single-digit unit words, so "three
  point twenty five" parses as 3 + "point" + 25 (item 18);
  "three point ten" likewise (frac loop stops at "ten"=10);
  "oh" is not a digit word (item 18); a leading "point" is
  never a number start (item 19: "point five" → num<5>,
  "point twenty five" → num<25>); the word run SUMS bare
  consecutive units, so "one and two" and "one two" both fold
  to num<3> and "one, two, and three" equates to "six"
  (item 20); no decade forms at all ("1970s" → 1970 + stray
  "s"; "seventies" is an unknown word; "1000s" → 1000 + "s",
  and "thousands" is an unknown word).

**B. word_sync_audit** — `TOOLCHAIN/FROZEN_FORMAT_V1/tools/word_sync_audit.py`
(1,317 lines). A forms-expansion pairing engine (display
tokens ↔ ASR atoms for reveal timing); it never parses words
to values:
- `ONES` / `TENS` lists (:90-92) — table copy 2.
- `num_words(n)` (:90-119) — the int→words generator
  (canonical, no "and"). Consumed cross-tool by
  `validate_shotlist.py` (:880, :935) via `import
  word_sync_audit as _wsa`, and by `narration_assembly.py`.
- `expand_atom(word)` (:163-206) — digit token → spoken forms:
  ordinals (`_ORDINAL_WORD`, :226), decades via
  `(\d{2})(\d)0s` + `_DECADE_WORDS` (:214), `_ABBREV` (:239),
  decimals as "point" + digit words, `%` → "percent".
- `expand_variants(word)` (:270-302) — canonical + hundred-form
  + year-form + `_conjunction_form` (British "and" after the
  last hundred/scale word).
- The conjunction ride in `pair_shot_full` (:643-677) — item
  22's hole, verbatim: a display "and" rides (consumes no ASR
  form) whenever the previous token is ANY number word
  (`norm(_prev_tok) in _NUMBER_WORDS`, which includes bare
  units/tens) and the next form is a number form. So display
  "one and two" vs ASR "one two" pairs CLEAN, and "between
  twenty and thirty" spoken without "and" passes. The
  grammar's rule (and joins only after hundred/scale) is not
  what the guard tests.
- Item 24 shapes: '1970s' spoken "the seventies" cannot pair
  (expand_atom yields only ["nineteen", "seventies"]); bare
  '70s/'60s never expand (the decade regex needs 4 digits);
  "1000s" matches the decade regex as hi=10/tens=0 →
  ["ten", "hundreds"] only — "thousands" is never generated,
  and the pairing failure then advances the cursor by the
  shortest variant, eating into the next token's forms.

**C. Third surface (noted, not migrated):** `validate_shotlist.py`
imports word_sync_audit and uses `num_words` / `expand_variants`
for its A3 narration binding, plus its own `_strip_num_and`
(:891) — a local conjunction-strip over catalogue forms. It
holds NO number table of its own (its `_NUMWORDS` is built
from `num_words`), so delegating word_sync's generator moves
it transitively; `_strip_num_and` is a catalogue-variant
generator, not a parser, and validate_shotlist is outside
this batch's file scope (Batch 2/4 surfaces). Recorded so
the migration is complete on paper.

**Placement decision.** The shared module lives at
`TOOLCHAIN/FROZEN_FORMAT_V1/tools/number_normalizer.py` —
the Batch 1 precedent (`check_runner.py`, same directory):
word_sync_audit imports it directly (same directory; its
suites already put that directory on `sys.path`), and the
gemini_qc core loads it by file location through
`importlib.util.spec_from_file_location`, mirroring
`episode_state._check_runner()` (:1600-1614) exactly. One
file, one module object per consumer process; the
import-identity fixture asserts both consumers resolve the
same file path and that no second copy exists in the repo.

**Design (the one grammar).** `number_normalizer.py` owns:
- The ONE tables: UNITS, TENS, SCALES, DECADE_WORDS,
  ORDINAL_WORD, plural-scale forms, and the word-form
  abbreviation table (moved from word_sync; data only —
  gemini_qc does not apply abbreviation expansion, which its
  own suite pins as non-expanding; recorded under CE-5).
- `words_for_int(n)` — the ONE value→words generator
  (successor of word_sync's `num_words`, identical output),
  plus `conjunction_variant`, hundred/year spoken variants,
  and `words_for_decimal` (point + digit words).
- `parse_number_run(tokens, i)` — the ONE words/digits→value
  grammar returning {(Decimal value, length)} readings:
  exact Decimal values (no float, no `:g`); "point" fraction
  read as a digit SEQUENCE (each fraction word contributes
  its digit string: unit/"oh" → 1 digit, tens/teen word →
  2 digits, digit token → its digits), so "twenty five" →
  .25, "ten" → .10 ≡ .1, "oh five" → .05; a leading "point"
  starts a 0.x number; "and" joins ONLY after a
  hundred/scale word inside the phrase; bare consecutive
  units are NOT one phrase (lists stay sequences); year
  readings (two-pair) and hundred forms ride as alternate
  readings of the same run, resolved by the consumer's
  joint resolution exactly as gemini_qc does today.
- Decade/plural forms in the same grammar: "1970s",
  "'70s"/"70s", "<pair-word> seventies" and bare decade
  words canonicalize to ONE decade token `dec<1970>`;
  "1000s" carries readings {1000, dec<1000>}; a standalone
  plural scale word ("thousands") is the quantity 1000.
  Consuming a form never eats the next token ("1000s of
  people" keeps "of").
- `'s` expansion by following-word context:
  `expand_s(stem, next_word, next_next)`: participle
  evidence (irregular-participle set, or an -ed form with a
  following object token; adjective -ed set excluded) →
  "has"; verb-ing / adjective / determiner / preposition /
  adverb evidence, or a question-word stem → "is";
  a non-pronoun stem before a noun → possessive (no
  expansion); otherwise UNDECIDABLE — the token stays
  unexpanded and a minor is recorded; both readings are
  never admitted.
- `canonical_tokens(text)` — the ONE consumption order,
  declared: (1) tokenize; (2) guarded rewrites (can't/won't/
  shan't, n't/'re/'ve/'ll, R3 `no`→`number`); (3) `'s`
  resolution by following word; (4) decade forms; (5) number
  runs (longest grammatical run; ambiguity retained as
  reading sets); (6) money combine (NUM + unit [+ and NUM
  cents]) with the currency-unit multiset. Returns
  (tokens, ambiguous, minors, units) — gemini_qc's existing
  contract plus the minors channel.
- Residual forms stay OUT of the grammar (brief §3, P-5:
  the table does not grow): "three quarters" and "three
  dollars twenty-five" (no-"and" cents) produce findings,
  never silent passes — pinned by fixtures asserting the
  finding exists.

**word_sync consumption.** `num_words`, `expand_atom`'s
numeric/decade/ordinal parts, `expand_variants` and
`_conjunction_form` delegate to the normalizer (public
signatures and return shapes preserved — validate_shotlist,
narration_assembly, still_preflight and the suites consume
them); the old table copies are DELETED from word_sync_audit.
The conjunction ride's guard calls the normalizer's
`and_joins_number(phrase_tokens)`: the ride is allowed only
when the display number phrase accumulated before "and"
contains a hundred/scale word. Contraction tokens pair via
the same context rule (display side: next display token;
atom side: next atom part). word_sync also exposes
`canonical_sequence(text)` delegating to
`canonical_tokens`, so the parity fixture compares both
tools' canonical surfaces directly. An undecidable `'s` in
word_sync pairs by identity only (fail-closed; see CE-6).

## Baseline (recorded BEFORE any code change, 2026-11-26)

Interpreters as Batch 1: `python3` = 3.12.3 default;
3.13+kitdeps313 for the face/cv2 suites. Logs in
`~/workspace/studio-work/runtime/v211-batch3-work/baseline/`.

- `scripts/test_gemini_qc.py` — 42 tests, **OK** (3.12).
- `scripts/test_v211_batch1.py` — **OK (skipped=1)** (3.12).
- `fix2_wordsync_negative_tests` — **PASS** (3.12).
- `fix3_wordsync_negative_tests` — **ALL PASS** (3.12).
- `fix2_validator_negative_tests` — **PASS** (3.12)
  (consumes `wsa.num_words` — delegation guard).
- `fix3_validator_negative_tests` — **ALL PASS** (3.12).
- `fix2_pinning_negative_tests` — **all pass** (3.12)
  (imports word_sync_audit).
- Full canonical set at branch start = Batch 1's close-out:
  48/49 suites green, the 2 reds being the pre-existing
  environment gaps (text_scan/tesseract absent;
  v27 edge_grid harness, 54/55 under 3.13). `v27` also
  exercises `diff_transcript` (:177) and narration_assembly
  — re-run under 3.13 at branch end must read exactly 54/55
  with the same sole failure.
- Clean-corpus note: the suites above carry the shipped
  episode shapes; the wordsync/validator suites' GOOD cases
  (E8/E9-derived statements) are this batch's clean corpus.
  Goldens: no golden file is touched by this batch (verified
  at branch end by diff name list).

## Changed-expectations list (PRE-REGISTERED before the migration)

Anything red at branch end that is NOT on this list and was
green at baseline is a regression, not an expectation change.

- CE-1 `scripts/test_gemini_qc.py`: finding descriptions that
  embed number tokens change form — `num<2.4e+09>`-style
  `:g` float renderings become exact Decimal renderings
  (`num<2400000000>`); token strings for values ≥ 10^7 or
  with long fractions change likewise. Finding TYPES,
  severities and counts on the suite's pinned cases are
  unchanged except where a case's pinned expectation was
  itself an item-17–21 defect shape (then the case is
  updated and the update names the item).
- CE-2 gemini_qc equivalence widenings (the class's point):
  transcripts the old grammar false-flagged now diff clean —
  word/point decimals ("three point twenty five", "three
  point ten", "three point oh five", leading "point five"),
  "He's gone" for "has", "Where's" for "Where is", decade
  forms ('1970s' vs "the seventies"), "1000s" vs "thousands".
  Any suite case pinning the OLD false-flag behaviour is
  updated under this entry.
- CE-3 word_sync pairing widenings, same shapes: display
  '1970s' pairs with ASR "the seventies"; bare '70s/'60s
  display tokens expand; "1000s" pairs with "thousands"
  without eating the next token; contraction display tokens
  pair by the context expansion ("he's gone" vs atoms
  he/has/gone). Cases pinning the old failures update here.
- CE-4 word_sync conjunction ride NARROWS (item 22): a
  display "and" after a bare unit/tens (no hundred/scale in
  the phrase) no longer rides — display "one and two" vs
  ASR "one two" and "between twenty and thirty" without the
  spoken "and" now FAIL. Any suite case that relied on the
  loose ride updates under this entry; the genuine
  mid-number ride ("seven hundred and two" vs the folded
  atom) is unchanged.
- CE-5 The abbreviation table moves from word_sync_audit
  into the normalizer as data (word_sync imports it back);
  gemini_qc does NOT gain abbreviation expansion — its
  canonicalization behaviour for "dr"/"st" is unchanged.
- CE-6 Undecidable `'s`: in gemini_qc it surfaces as a
  minor finding (never a silent pass, never both readings);
  in word_sync it pairs by identity only. New behaviour,
  pinned by the batch fixtures; no baseline case covers it.
- CE-7 `validate_shotlist` / `narration_assembly` /
  `still_preflight`: no direct change; their verdicts move
  only where word_sync's delegated forms change under
  CE-3/CE-4. Their suites must stay green; a red there is
  triaged against CE-3/CE-4 before it counts as a regression.

## OQ-5 status

OQ-5 (bare punctuation-free sequences: "one two three" as a
3-item sequence or the number 123) gates ACCEPTANCE of the
ambiguous-shape fixtures only, not this build. The grammar
as built parses bare consecutive units as a SEQUENCE of
separate values (the list rule — a run is one grammatical
phrase, and two bare units are not one), which is also what
items 20/22 require. The list/sum fixtures in both
directions are built and run; their acceptance is recorded
as PENDING-OQ-5 in the fixture receipts, per the brief —
until the coordinator's ruling lands the forms surface as
findings, never silent passes, in the shipped tools either
way (a sequence never equates to a sum under this grammar).

## Fixtures and red/green receipts

RED (against pre-fix e2b7ee1, pristine worktree
kit-wt-v211-b3-base): 31 tests — 14 FAIL for the target
reasons, 9 ERROR (number_normalizer module missing), 8
pass-by-design controls. Receipt:
`fixtures-red-batch3.txt` beside this ledger; raw log in
`~/workspace/studio-work/runtime/v211-batch3-work/`.

GREEN (branch code, final): 31 tests OK in 9.281 s
(py3.12). Receipt: `fixtures-green-batch3.txt`.

NOTE — receipt filename collision (records defect, fixed
in this batch's final commit): the brief names the
receipts `fixtures-red.txt` / `fixtures-green.txt`, but
Batch 1 already owns those exact paths for its own
receipts. This batch's first receipt commit overwrote
Batch 1's `fixtures-red.txt`; the file is restored
byte-identical from e2b7ee1 in the final commit and the
batch-3 receipts live at the batch-scoped names above.
Later batches should use batch-scoped receipt names from
the start.

## What landed

- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/number_normalizer.py`
  (new): the ONE grammar — tables (units/tens/scales/
  plural scales/decade words/ordinals/abbreviations as
  data), the value→words generators, `parse_number_run`
  (exact Decimal canonical tokens, decade tokens,
  point-fractions read as digit sequences, "and" only
  after hundred/scale, bare consecutive units stay a
  sequence), the 's context rule, the Ns variant set,
  and `canonical_tokens` with the declared consumption
  order. Placement follows the Batch 1 precedent (shared
  modules live in the frozen tools dir; consumers load by
  file location, episode_state/check_runner pattern).
- `gemini_qc.py`: the private grammar (old lines 431–659)
  DELETED; `_normalize_tokens`/`diff_transcript` delegate
  to the normalizer; undecidable 's surfaces as a minor
  finding of type "ambiguous_form"; the number tripwire
  counts `num<` and `dec<` definite tokens. `_TOKEN_RE`
  kept (still used by the audio pass for token counting).
- `word_sync_audit.py`: ONES/TENS, `_DECADE_WORDS`,
  `_ORDINAL_WORD`, `_ABBREV`, `_conjunction_form` DELETED;
  `num_words`, `expand_atom`, `expand_variants` delegate;
  `expand_atom`/`expand_variants` take following-token
  context (display side: next tokens; ASR side: next atom
  parts via `asr_form_stream`); the conjunction ride now
  requires `nn.and_joins_number` on the accumulated
  phrase (item 22); `canonical_sequence` exposes the
  shared canonical stream.
- `scripts/test_v211_batch3.py`: the 31-fixture suite
  (value/word cases, 's cases, decade cases, cross-tool
  parity + consumption order, import-identity, the
  no-second-copy structural test, the round-trip property
  over 0..999,999 + a decimals grid, residual findings).

## Post-mortems

1. **'s participle refinement (found by the pinned
   gemini_qc suite during wiring).** First-cut context
   rule read "what's written" as "has". Evidence:
   test_gemini_qc's `test_subject_s_contractions_are_not_
   false_majors`. Root cause: the rule keyed only on the
   immediately following word (a participle ⇒ has), but
   after a question stem a participle is passive ("what's
   written" = is). Fix in the normalizer: been/gone ⇒
   has; other participles ⇒ question stem or a following
   "by" ⇒ is, an object following ⇒ has, standing alone
   ⇒ undecidable. Suite green after the fix; no fixture
   was weakened.
2. **Mutation-copy loader (found by fix2_pinning).**
   First green attempt of fix2_pinning failed:
   FileNotFoundError for `number_normalizer.py` under a
   /tmp dir. Root cause: the pinning suite's mutation
   harness execs a mutated COPY of word_sync_audit.py
   from a temp dir; the sibling-file loader assumed
   co-location. Fix: both consumers' `_normalizer()`
   loaders fall back to resolving the ONE module through
   the import system when the sibling/repo path is
   absent — never a second copy. Pinning green after.
3. **Receipt overwrite** — see the collision note above;
   root cause was following the brief's receipt filenames
   without checking that Batch 1 already owned them.

## Suite results vs baseline

Full table in `fixtures-green-batch3.txt`. Summary:
every baseline suite reproduces its baseline verdict
exactly — test_gemini_qc 42 OK; test_v211_batch1 34 OK
(skipped=1); fix2/fix3 wordsync PASS; fix2/fix3
validator PASS; fix2_pinning all pass; v27 54/55 with
the same sole pre-existing edge_grid harness failure.
No red was triaged as a regression; the two deviations
encountered are post-mortems 1–2 above, both fixed in
the consumers/normalizer, not in the suites.

## Goldens

`git diff e2b7ee1..HEAD --name-only` + working tree:
number_normalizer.py, word_sync_audit.py, gemini_qc.py,
batch-03.md, fixtures-red-batch3.txt,
fixtures-green-batch3.txt, test_v211_batch3.py (and the
fixtures-red.txt restoration, byte-identical to
e2b7ee1). Zero golden files.

## Deferrals / open

- OQ-5 acceptance of the list/sum fixtures: PENDING
  (coordinator ruling), as pre-registered above.
- Lessons: append-ready entries in
  `lessons-pending-batch3.json`; NOT appended here
  (lesson-ID collision across branches — the coordinator
  appends after convergence, same as Batch 1).
- Residuals by design (brief §3 P-5): "three quarters"
  and "three dollars twenty-five" produce findings,
  never silent folds. Design residual: "twenty
  twenty-five" resolves to the year reading under
  max-length consumption (vetted R6 design; the class
  map names it a triage residual).
- ERRATA-1: checked — nothing touches Batch 3; nothing
  to honour.

## Two-stage review

Coordinator review, 2026-11-26.

Stage 1 — spec compliance (BUILD-BRIEF-v3 row 8 / Batch 3):
- Inventory survey recorded before any code change; the
  Batch 0 claims about both private grammars verified by
  reading, and the third surface (validate_shotlist)
  recorded as transitive rather than silently migrated.
  PASS.
- ONE shared normalizer built; both private grammars
  DELETED (gemini_qc's grammar block; word_sync's tables
  and conjunction form) — deletion, not bypass. The
  import-identity and no-second-copy structural fixtures
  pin it. PASS.
- Every row-8 fixture family is present in the 31-fixture
  suite: value/word cases, 's context cases, decade and
  Ns cases, cross-tool parity + consumption order, the
  M2 deletion-proof, the round-trip property over
  0..999,999 + decimals grid, residuals as findings.
  Coordinator re-ran the suite: 31/31 OK. PASS.
- Red discipline: 14 target FAILs + 9 module-missing
  ERRORs + 8 pass-by-design controls against pristine
  e2b7ee1, receipts recorded. PASS.
- Clean corpus: every baseline suite reproduces its
  baseline verdict exactly (gemini_qc 42 OK; batch-1
  suite 34 OK; wordsync/validator/pinning PASS; v27
  54/55, same sole pre-existing failure). PASS.
- Goldens: coordinator-verified — zero golden files in
  `git diff e2b7ee1..HEAD`; the diff is exactly the 10
  in-scope files. No Batch 2 surface touched. PASS.
- OQ-5 handled as the brief requires: fixtures built and
  run, acceptance recorded PENDING-OQ-5, and the grammar
  never equates a sequence with a sum in the shipped
  tools. PASS.
- Lessons deferred unappended (lesson-ID collision) —
  accepted, same ruling as Batch 1.

Stage 2 — quality:
- Post-mortem 1 (the 's participle refinement) is the
  pinned suite catching a real grammar error; the fix
  landed in the normalizer and no fixture was weakened.
- Post-mortem 2 (mutation-copy loader): the import-system
  fallback resolves the ONE module — the import-identity
  fixture asserts the same file path, so the fallback
  cannot quietly become a second copy. Accepted.
- The receipt-name collision (post-mortem 3) was
  self-caught and repaired byte-identical; the
  coordinator verified Batch 1's receipts are absent
  from this branch's diff. The recommendation is ADOPTED
  as a standing rule: every later batch uses batch-scoped
  receipt names from the start.

Verdict: Batch 3 ACCEPTED. Merge into task/v211-build
is held until Batch 2 lands, per the batch plan.
