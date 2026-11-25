# E9 scene — word-order fix report (2026-11-25)

Status: **fix built and frame-verified; ONE gate (word_sync) fails on
the corrected data — STOPPED per the brief, pending a coordinator
decision (see "The blocker"). NOT sealed; scene record NOT updated;
preflight record NOT rewritten; this batch is NOT committed.**
**→ RESOLVED the same day: see the Completion addendum at the end
of this report (ASR stamp + array correction applied; all gates
PASS; batch committed; still NOT sealed).**

## The defect

In four KineticStatements, a word is rotated to the front of a small
word group, scrambling the on-screen sentence (spoken narration is
correct throughout):

- E9_07: "…the International Monetary Fund and **Bank, the World**"
  for "…and **the World Bank**."
- E9_41: "The men who **window. closed the** Nixon and Connally…"
  for "The men who **closed the window.** Nixon and Connally…"
- E9_42: "…everyone **had who** believed it…" for "…everyone
  **who had** believed it…"
- E9_45: "…was devalued **time a second** to $42.22…" for "…was
  devalued **a second time,** to $42.22…"

Plus E9_49 (lesser facet): statement "History puts one more
sentence in Connally's mouth From Rome that autumn" drops the
locked narration's comma and capitalises "From".

Verified clean, untouched: E9_13, E9_15, E9_31 (digit renderings
and punctuation only).

## Root cause (proven)

Source: `runtime/e9/voice/asr-words.json` — Groq whisper-large-v3
atoms from the kit audioflow (`voice/run_asr_master.py`). In each
case the rotated word's atom has a **correct end but a start stamped
too early**, landing inside an earlier word of its phrase:

| shot | atom | stamped start | true onset (= end of the atom it jumped) |
|---|---|---|---|
| E9_07 | idx 195 "Bank," | 68.24 | 68.80 (end of idx 197 "World") |
| E9_41 | idx 1195 "window." | 466.001 | 466.461 (end of idx 1197 "the") |
| E9_42 | idx 1231 "had" | 476.801 | 477.281 (end of idx 1232 "who") |
| E9_45 | idx 1298 "time" | 505.621 | 506.121 (end of idx 1300 "second") |

Mechanism: `runtime/e9/frozen/build/build_shotlist.py::_words_for()`
sorts the window's ASR atoms by `start`, and `ks_words2()` derives
BOTH the display text and the per-word reveal times from that
sorted order — a timing error becomes a text error on screen.
Ordering the same atoms by `end` reproduces the locked narration
order exactly for all four shots (replication script
`runtime/e9/wordorder-work/sort_diff.py`: exactly 4 divergences
among all 17 words-mode shots; the other 13 identical under both
sorts). Groups-mode statements (hand-authored spec text) and
QuoteCards (literal text) are not exposed.

Why no gate caught it: the validator checks holds/coverage, not
text-vs-narration order; word_sync pairs the shotlist against the
SAME ASR atoms (same order — passes); check_render §J checks
rendered-vs-manifest (same text). **No gate binds words-mode
statement text/order to the locked narration.** That missing check
is the v2.7 item (below).

E9_49's facet: the display text inherits the ASR transcription
itself — ASR wrote "mouth" (comma dropped) and sentence-initial
"From" after the pause.

## Sweep E1–E8 (same audit; instrument: `runtime/e9/wordorder-work/sweep.py`)

Method: for every statement/quote text ≥4 tokens, test token
subsequence against the shot's own locked cue span (cue-span mode
where cues.json exists; windowed narration mode otherwise), both
sides expanded with the auditor's `expand_atom` (symmetric digit
expansion; ordinal folding; money-with-cents spelled out — the
auditor's decimal reading of "$42.22" is harvest-5 F5). The
in-class population is the **words-mode** (ASR-derived) statements;
groups-mode texts in E7/E8/E1/E6 are hand-authored paraphrases by
design and were read manually. Calibrated on E9: flags exactly the
four rotations; E9_13/15/31 clean.

- **E1 — 1 violation: B3_C1.** Rendered "what almost nobody **at
  noticed the time**." Locked narration: "Here is what almost
  nobody **noticed at the time**: the economy had already turned."
  Same rotation signature. The other 7 words-mode statements are
  verbatim; remaining flags are authored texts (incl. the Babson
  QuoteCard's historical "Sooner or later" wording — order correct)
  and designed graphics (B5_C7 loop diagram, B5_C9 two-pile card).
- **E2–E5 — no Frozen Format shotlist exists** (pre-format producer
  tooling; packets carry narration only). Not auditable in shotlist
  form. Their producer scripts contain no ASR-sort text assembly
  (the only ASR references are the vendored audioflow library), so
  the class cannot occur there by the same construction; their
  on-screen texts were hand-authored.
- **E6 — CLEAN.** All 10 words-mode statements pass in BOTH
  shotlists (frozen-pilot `0c0e69a7…` and flawfix `f0cb0e4d…`);
  7 flags are 3 authored paraphrase texts, all correctly ordered.
- **E7 — 1 violation: E7_22.** Rendered "…the banks could no
  longer **on count** filling it." Cue text: "…could no longer
  **count on** filling it." The 2-word group [count, on] rotated.
  The other 8 words-mode statements are verbatim modulo
  punctuation/digit rendering; the remaining 30 flags are authored
  paraphrase statements, all read as correctly ordered.
- **E8 — CLEAN.** All 7 words-mode statements verbatim modulo
  digit rendering (E8_27 "110"/"125" for "a hundred and ten"/"a
  hundred and twenty-five"; E8_59 "rule book" for "rulebook" — ASR
  compound split, order correct); 63 flags are the episode's
  authored all-caps paraphrase statements, all read as correctly
  ordered.

**E1 (scheduled today, 2026-11-24 16:00 ET) and E7 (scheduled
2026-11-25) each carry one instance of the class.** Both are
already scheduled; remediation is a coordinator/owner decision —
this report only establishes the fact and the exact wording.

## The fix (built, data-side, no library code)

`runtime/e9/frozen/build/spec.py`: a `WORD_FIX` table + `KSWF`
wrapper replaces the five affected statements' derived word lists
with corrected (text, at) lists. For the four rotations only the
rotated word moves; its `at` becomes its true onset (previous
word's ASR end, shot-relative): E9_07 "Bank," 11.267 · E9_41
"window." 2.328 · E9_42 "had" 5.248 · E9_45 "time" 5.654. Every
other word keeps its own timing. The wrapper asserts the
replacement is a pure single-word relocation of the derived list
(E9_49: text-only at identical ats), so upstream drift fails the
build. E9_49's text is the locked narration exactly: "History
puts one more sentence in Connally's mouth, from Rome that
autumn:".

Known residuals (atom punctuation, out of the brief's scope —
order-only for the four): E9_07's statement ends "…the World
Bank," (the ASR atom carries a comma where the narration has a
period); E9_45 reads "a second time to $42.22" (the atom carries
no comma after "time"). Both read as correct English on frame.

## Delta proof

- Shotlist diff vs pre-fix: **only the five shots'
  props.statement** (text + words) changed; metadata identical;
  **pool byte-identical** (`4a925882…`).
- Manifest diff: only the five shots' statement elements (text,
  lines, wordTimes; E9_41/E9_45 line re-wraps and the builder's
  derived plate bbox/frames for those same elements); env
  identical; 308 elements both.
- Re-render: SampleP only (677 frames verified; SampleD `501c51b4…`
  and SampleM `9da27373…` byte-identical, so ADJ-E9-D11/D40 hold);
  full-proxy SegA/SegE/SegF re-rendered and re-joined (2921 / 2779
  / 2817 frames verified); samples file reassembled via
  `build_audio_e9.py`; review encode rebuilt (CRF 30).
- Stills: all 156 re-extracted; against the preflight record's
  bound key-still hashes, **exactly the five fixed shots' key
  stills changed; the other 47 are byte-identical**. Stills pack
  rebuilt — only pack.json + sheets 02/13/14/15/16 differ.

## Verification

(a) Subsequence audit on the NEW E9 shotlist: **zero order
violations** across all 40 checked statement/quote texts (control:
the pre-fix shotlist flags exactly the four rotations).

(b) Frame verdicts (final stills, full 1920×1080, saved under
`runtime/e9/postfix-evidence/wordorder/`):
- E9_07: "…the International Monetary Fund and the World Bank," ✓
- E9_41: "Who walked away clean? The men who closed the window.
  Nixon and Connally never had to reopen it, defend it, or hand
  the gold back." ✓
- E9_42: "…everyone who had believed it. Four months later, the
  world's money ministers met at the Smithsonian…" ✓
- E9_45: "…the dollar was devalued a second time to $42.22 an
  ounce…" ✓ ($42.22 rendering kept)
- E9_49: "History puts one more sentence in Connally's mouth,
  from Rome that autumn:" ✓ (comma, lowercase "from", colon)

## Gate results (v2.6, fixed data)

- validate_shotlist: **PASS** (52 shots, 108 cues exactly once,
  46 assets, D6 holds)
- window_gates: **ALL PASS** (plate_lead · text_hold · band_draw ·
  count_window · first_reveal — 0 violations)
- asset_mix (D15): **PASS** — 39.233% (identical to pre-fix)
- check_render: **ADJUDICATED (2)**, exit 0, failures [] — §J PASS
  (outcomes: `frozen/check-render-samples-wordorder.json`)
- final_gates: **PASS** — 11487/11487 frames, LUFS −14.8,
  TP −1.63, silence 0, black 0
- small_speaker: **PASS** — REL −13.81, band −2.57, 79 gaps,
  recovery 0.987 (identical to pre-fix)
- **word_sync (standalone): FAIL — 45 violations** (see blocker)
- still_preflight: **NOT RUN** — its word-sync layer is the same
  auditor and would fail identically; running it would also
  rewrite `preflight-record.json` into a failed state. The record
  on disk still binds the pre-fix hashes and must be rewritten by
  whichever resolution is chosen.

## The blocker — word_sync vs the corrected order

`word_sync_audit.pair_shot` pairs shotlist tokens **sequentially**
against the ASR form stream in file (start) order, then checks each
word's `at` against its atom's stamped start (tolerance
−0.05/+0.20 s). The corrected shotlist diverges from the ASR
stream at each rotation, so pairing desyncs and cascades (E9_07:
3 violations; E9_41: 18; E9_42: 2; E9_45: 22). The adjudication
register covers single-form **spelling** variants only — it cannot
express an order/timing correction, and using it to waive 45
pairing failures would be the fabricable-waiver pattern v2.6's B2
fix exists to prevent. With the ASR file as-is, **no shotlist can
simultaneously (a) show the words in narration order at their true
spoken onsets and (b) pass word_sync** — the gate treats the
mis-stamped ASR file as ground truth for both order and onsets.
This is the same blind spot as the missing narration-binding
check, from the other side.

**Recommended resolution (root cause, data-side, no library
change): correct the four proven-bad start stamps in
`runtime/e9/voice/asr-words.json`** — idx 195 "Bank," 68.24 →
68.80; idx 1195 "window." 466.001 → 466.461; idx 1231 "had"
476.801 → 477.281; idx 1298 "time" 505.621 → 506.121 (each := the
end of the atom it jumped; ends and texts untouched). Then:
- `ks_words2`'s start-sort yields the narration order **by
  derivation** — the spec-side WORD_FIX for the four shots becomes
  unnecessary and can be reverted (E9_49's text correction stays);
  the resulting shotlist is **identical** to the one already built
  and frame-verified (the WORD_FIX `at` values ARE these
  end-derived values), so no re-render is needed.
- word_sync pairs in the corrected stream order and timing-checks
  against the corrected stamps — expected PASS (to be re-run and
  reported, with still_preflight, before any seal).
- Seal safety: the voice seal binds voice.md + tts-journal
  (`9739ec22…`) — **asr-words.json is bound by neither name nor
  hash in episode-state.json** (verified: zero references; its
  sha `a43cf0b7…` appears only in the unsealed, per-batch
  preflight record). The file is a scene-stage build input derived
  from the sealed master; the master itself is untouched.
- The correction must be recorded as a new, dated artifact (a
  correction record next to asr-words.json, with the four atoms,
  old/new values and this evidence) — never a silent edit.

Alternatives, for the record: (i) keep the spec fix and ship
scene_sample with a failed word_sync — rejected: a FAIL on record
breaks the stability definition and hides a gate conflict;
(ii) revert the four fixes — rejected: ships known scrambled
on-screen text; (iii) change the auditor — out of scope (frozen
library; the narration-binding check belongs to v2.7).

**Decision needed from the coordinator:** authorise the
asr-words.json stamp correction above, after which the remaining
steps are mechanical: revert the four KSWF wrappers, rebuild
shotlist/manifest (verify byte-identical), re-run word_sync +
still_preflight (record rewritten), update the scene record,
commit + push.

## v2.7 gate item (noted, not built)

A validator check binding words-mode statement/quote word ORDER
(and each word's onset) to the **locked narration / corrected
timing source of truth**, so the class fails closed at build time
instead of passing every existing gate. Companion item: word_sync
should not treat raw ASR stamps as unappealable truth — a
hash-bound timing-correction record (like the spelling-variant
register, git-proven per B2) is the mechanism that would have made
this fix routine.

## New hashes (built artifacts; scene record NOT updated)

- shotlist `40963508e4d090af2a80e77b5f22481baeee5fe29de813ddfe1e9a2c03f03fc2`
  (was `fca9be93…`)
- manifest `715af36707f290b510d34861185af727ddd8b8067c7aa0d8112ee6d13b537fba`
  (was `b03a87e1…`; 308 elements)
- pool `4a9258820dab6e75a28d949b8e65cc6d5719d281e7d5f0f844feb8df3d420498`
  (unchanged)
- samples file `9a75eda3d7c5e07cecdc8cb904b0ee10a07fd3e6cb0e05803d459436dd5afb35`
  (was `50eb50a4…`)
- review encode `1575ea8dad0676ca8e15aa85cb785f9a759537ccbadde42ab2bbe41a5e482c0c`
  (was `fdc6d4ab…`)
- stills pack `91deb8eee08e3f67d77150cecc641fd0b5f72b76b0c6ae7355618abe266481a5`
  (was `99db6b16…`)
- preflight record: **stale** (still binds `fca9be93…` /
  `b03a87e1…` / `99db6b16…` / asr `a43cf0b7…`) — rewrite pending
  the blocker decision.

## State

scene_sample remains **REVIEW-READY-ON-V2.6-POSTFIX-CHARTFIX,
NOT SEALED**. Working tree carries: spec.py WORD_FIX (runtime),
rebuilt shotlist/manifest/pack in packet + runtime, the
cold-review addendum, and this report — **uncommitted**, awaiting
the blocker decision.

---

## Completion addendum (2026-11-25) — blocker RESOLVED, batch committed

The coordinator authorised the recommended resolution. It was
executed exactly as recommended, with one completion the
recommendation did not foresee (recorded in the correction record
BEFORE it was applied — see its addendum):

1. **Correction record first:** `asr-correction-record.md` (this
   packet) — the four atoms, old/new starts, the per-atom evidence,
   the mechanism, and the seal-safety argument.
2. **Stamps corrected** in `runtime/e9/voice/asr-words.json`:
   idx 195 "Bank," 68.24 → 68.8; idx 1195 "window." 466.001055 →
   466.461065; idx 1231 "had" 476.801055 → 477.28105500000004;
   idx 1298 "time" 505.62052500000004 → 506.12052500000004 (each :=
   the end of the atom it jumped; ends and texts untouched). The
   spec WORD_FIX wrappers for E9_07/41/42/45 were reverted
   (E9_49's text-only correction kept) and the rebuild was
   **byte-identical**: shotlist `40963508…`, manifest `715af367…`.
3. **But word_sync still failed — same 45 violations.** Read from
   the auditor's code (`word_sync_audit.py::pair_shot`): it filters
   the ASR array into the shot window **in array order and never
   sorts**, then pairs sequentially. The whisper array itself
   carries the four atoms in the rotated positions (array order and
   the bad stamps agree — which is why the scrambled shotlist
   passed originally), so a stamp-only correction leaves the file
   internally inconsistent. **Completion:** the same four atoms,
   values unchanged, were repositioned in the array to their
   start-sorted (= locked-narration) positions ("Bank," after
   "World"; "window." after "the"; "had" after "who"; "time" after
   "second"). Atom multiset identical (1,442 atoms); **zero
   start-order inversions remain anywhere in the file**; the
   corrected file's sha256 is `7e9226e2…`. The rebuild was
   re-proven **byte-identical** after the move (build_shotlist
   sorts by start and is insensitive to array order), so no
   re-render was needed and every render-bound artifact is
   unchanged (samples `9a75eda3…`, review encode `1575ea8d…`,
   stills pack `91deb8ee…`, SampleD/SampleM adjudication bindings).

### Gate results (v2.6, final artifacts — ALL PASS)

- word_sync (standalone): **PASS** — 444 words in 17 words-mode
  shots, 4 adjudicated variant pair consumptions (the corrected
  pairing now checks every word; the blocked run had desynced at
  318). Outcomes in the run log; the auditor consumed the corrected
  asr-words.json (sha `7e9226e2…`).
- still_preflight: **PASS — ALL LAYERS** (validator, layout,
  geometry, word-sync 444 words, window-gates, asset-mix, stills
  pack); preflight record REWRITTEN (shotlist `40963508…`,
  manifest `715af367…`, pack `91deb8ee…`, asr-words `7e9226e2…`,
  adjudications `d6135236…`; record_sha256 `2ce1ba7a…`).
- validate_shotlist: **PASS** (52 shots, 108 cues exactly once,
  46 assets, D6 holds).
- window_gates: **ALL PASS** (plate_lead 106 pairs · text_hold ·
  band_draw · count_window · first_reveal — 0 violations).
- asset_mix (D15): **PASS** — 39.233%, identical to pre-fix.
- check_render: **ADJUDICATED (2)**, exit 0, failures [] — §J PASS
  (44 single-line elements); ADJ-E9-D11 / ADJ-E9-D40 VALIDATE on
  the unchanged SampleD/SampleM (outcomes:
  `frozen/check-render-samples-asrcorr.json`).
- final_gates: **PASS** — 11487/11487 frames, LUFS −14.8,
  TP −1.63, silence 0, black 0 (samples file `9a75eda3…`).
- small_speaker: **PASS** — REL −13.81, band −2.57, 79 gaps,
  recovery 0.987 (`frozen/small-speaker-samples-asrcorr.json`).
- Word-order subsequence audit (re-run on the final shotlist,
  `runtime/e9/wordorder-work/sweep.py`, cue-span mode): **CLEAN —
  40 statement/quote texts checked, 0 order violations.**

### v2.7 scope note (E1/E7 mechanism)

The same ASR start-stamp failure mode is the presumed mechanism
behind the two rotations the sweep found in earlier episodes —
**E1 B3_C1** ("at noticed the time" for "noticed at the time") and
**E7 E7_22** ("on count" for "count on"): same signature (a
phrase-final word rotated to the front of its group in an
ASR-derived words-mode statement), same construction (display text
and order derived from ASR atoms sorted by a corrupt start). The
owner decided on 2026-11-25 that E1 and E7 ship as-is; the class
is to be fixed at the root in the v2.7 build (narration-bound
assembly — words and order from the locked narration, ASR atoms
supply timings only; an ASR stamp sanity check; and a fail-closed
validator subsequence gate binding statement/quote order to the
locked narration at shotlist build time). See the v2.7 gate item
in the main report above.

### State

scene_sample remains **NOT SEALED** (the coordinator seals after
the focused cold re-review of the changed windows on the current
samples file). The scene record (`scene-sample-record.json`) is
updated with the final hashes and a `wordorder_asrcorr` entry.
This batch — the word-order fix, the postfix/chartfix artifacts it
builds on, the correction record, the rewritten preflight record
and this report — is committed with this addendum.
