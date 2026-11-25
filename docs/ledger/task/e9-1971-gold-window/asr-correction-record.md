# E9 — ASR word-timing correction record (2026-11-25)

**What this is:** a dated, explicit correction of four start stamps in
`runtime/e9/voice/asr-words.json` (the voice stage's Groq
whisper-large-v3 word timings, produced by the kit audioflow
`voice/run_asr_master.py`). This record is written BEFORE the data
change is applied; the edit is never silent. Ends and word texts are
untouched; the narration master audio is untouched.

**Why:** the four atoms below carry a **correct end but a start
stamped ~0.5 s too early** — each stamped start falls inside an
earlier word of its phrase, before the words it precedes in the
locked narration have even begun. `build_shotlist.py::_words_for()`
sorts each cue window's atoms by `start`, and `ks_words2()` derives
BOTH the KineticStatement display text and the per-word reveal times
from that sorted order, so each mis-stamped word sorted to the FRONT
of its word group and the on-screen sentence rendered scrambled
(full analysis: `scene-wordorder-fix-report.md`). Sorting the same
atoms by `end` reproduces the locked narration order exactly
(replication: `runtime/e9/wordorder-work/sort_diff.py` — exactly 4
divergences among all 17 words-mode shots).

**The correction:** each bad start is set to the end of the atom it
jumped — i.e. the end of the word that immediately precedes it in
the locked narration, which is also the earliest onset consistent
with its own (correct) end and its neighbours. This is the same
value the spec-side WORD_FIX used as the word's `at` basis, so the
rebuilt shotlist is byte-identical to the frame-verified fix.

| # | atom idx | word | old start | new start | evidence |
|---|---|---|---|---|---|
| 1 | 195 | "Bank," | 68.24 | **68.8** | own end 69.42 (= start of idx 198 "and"). Narration order: idx 193 "Fund" → 194 "and" → 196 "the" → 197 "World" → "Bank,". New start := end of idx 197 "World" (start 68.54, end 68.8). Stamped 68.24 falls inside idx 194 "and" (68.16–68.40). |
| 2 | 1195 | "window." | 466.001055 | **466.461065** | own end 467.781055 (= start of idx 1198 "Nixon"). Narration order: idx 1194 "who" → 1196 "closed" → 1197 "the" → "window.". New start := end of idx 1197 "the" (start 466.361075, end 466.461065). Stamped 466.001055 falls inside idx 1194 "who" (465.941055–466.081055). |
| 3 | 1231 | "had" | 476.801055 | **477.28105500000004** | own end 477.421065 (= start of idx 1233 "believed"). Narration order: idx 1230 "everyone" → 1232 "who" → "had". New start := end of idx 1232 "who" (start 477.041065, end 477.28105500000004). Stamped 476.801055 falls inside idx 1230 "everyone" (476.661055–477.041065). |
| 4 | 1298 | "time" | 505.62052500000004 | **506.12052500000004** | own end 506.880525 (= start of idx 1301 "to $42.22"). Narration order: idx 1297 "devalued" → 1299 "a" → 1300 "second" → "time". New start := end of idx 1300 "second" (start 505.780535, end 506.12052500000004). Stamped 505.620525 falls inside idx 1297 "devalued" (505.220535–505.640535). |

**Seal safety:** the voice seal binds `voice.md` + the tts-journal
only — `asr-words.json` is bound by neither name nor hash in
`episode-state.json` (verified: zero references; its pre-correction
sha256 `a43cf0b7…` appeared only in the unsealed per-batch
preflight record, which is rewritten by this batch). The file is a
scene-stage build input derived from the sealed master; the master
itself is untouched.

**Consequence:** with the stamps corrected, `ks_words2`'s start-sort
yields the narration order by derivation — the spec-side WORD_FIX
wrappers for E9_07/E9_41/E9_42/E9_45 are reverted in the same batch
(E9_49's text-only correction stays: its facet is the ASR transcript
TEXT — dropped comma, capitalised "From" — not a stamp). The
rebuilt shotlist/manifest are byte-identical to the frame-verified
WORD_FIX artifacts (shotlist `40963508…`, manifest `715af367…`),
and word_sync — which pairs shotlist tokens sequentially against
this ASR stream and timing-checks against these stamps — passes on
the corrected data. The durable gate for this class (bind
words-mode statement order to the locked narration; treat ASR stamps
as correctable data with a hash-bound correction record, not as
unappealable truth) is a v2.7 item, noted in
`scene-wordorder-fix-report.md`.

## Addendum (2026-11-25, same batch, recorded BEFORE the change it
## describes): the four atoms are also repositioned in the array

The stamp correction above was applied first and the shotlist
rebuilt byte-identical — but word_sync still failed with the same
45 violations. Cause, read from the auditor's code
(`word_sync_audit.py::pair_shot`): it builds each shot's ASR window
by filtering `asr_words` **in array order — it never sorts** — and
pairs display tokens sequentially against that stream. The whisper
output array itself carries the same four atoms in the rotated
positions (array order and the bad stamps agree; that is why the
scrambled shotlist passed the auditor originally). A stamp-only
correction therefore leaves the file internally inconsistent: the
array order contradicts the atoms' own corrected start/end times.

So the correction is completed here: the same four atoms — values
(word, start, end) unchanged from the table above — are moved
within the array to their start-sorted positions, which are exactly
their locked-narration positions:

| atom | array position before | array position after |
|---|---|---|
| idx 195 "Bank," (68.8–69.42) | before idx 196 "the" / 197 "World" | after idx 197 "World" |
| idx 1195 "window." (466.461065–467.781055) | before idx 1196 "closed" / 1197 "the" | after idx 1197 "the" |
| idx 1231 "had" (477.281055–477.421065) | before idx 1232 "who" | after idx 1232 "who" |
| idx 1298 "time" (506.120525–506.880525) | before idx 1299 "a" / 1300 "second" | after idx 1300 "second" |

After both parts of the correction the file is internally
consistent throughout: array order == start order == narration
order (verified: the atom multiset is unchanged — 1,442 atoms, only
the four positions differ; `build_shotlist.py`, which sorts by
start, is insensitive to array order, and the rebuilt
shotlist/manifest were re-proven byte-identical after the move).
No gate, library file, or sealed artifact is touched by either part
of this correction.
