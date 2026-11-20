# Review — E5 1873 Crime of '73, Gate 2 independent review record

Reviewed: `narration.md` (1,466 spoken words by the token rule
[A-Za-z0-9]+(?:'[A-Za-z]+)?, beats B1–B10) against
`Episode_Claim_Ledger_1873-crime-of-73_E5.csv` (C01–C29),
`source-map.md` (S1–S8), `00_PLAN.md`, and the bound competitor
comparison (`comparison.md`). Both reviewers were independent of the
author. Review 1 and the re-review were run as separate agent passes
on 2026-11-20; their findings are recorded here in full substance.

## Review 1 — factual audit + story-craft sheet: FIX-FIRST

**Factual audit.** All ten mandated load-bearing spot-checks were run
against live sources (Federal Reserve History; NBER; Wikipedia
"Coinage Act of 1873" / "Long Depression" / "Bland–Allison Act";
Harper's Encyclopedia via Perseus; the Resumption Act record):
Cooke's failure (Sept 18, 1873, Northern Pacific) CONFIRMED; NYSE
first closure (Sept 20, ten days) CONFIRMED verbatim; NBER 65 months
CONFIRMED; Coinage Act facts CONFIRMED; 371.25 grains and the
$8,045,838 / $145,141,884 totals CONFIRMED; the derived bullion
values recomputed exactly ($1.29769 × 0.7734375 = $1.004; $1.16414 ×
0.7734375 = $0.900; $0.63479 × 0.7734375 = $0.491); Bland and Kelley
quotations BOTH VERBATIM; Bland–Allison CONFIRMED. **No BLOCKER: no
false date, figure, or quotation in the spoken text.** Findings:

- **A-10 (MAJOR, B9/C23):** "submitted at Congress's request"
  broadens the source, which names Rep. Samuel Hooper. Under the E3
  precedent (a draft failed for one misattributed agent), must fix.
  The clause "not in his papers" was unmapped.
- **A-11 (MAJOR, ledger C17):** the ledger recorded Friedman &
  Schwartz's ~3%/yr as REAL growth; in the source, 3%/yr is MONEY
  (nominal) NNP growth 1869–79 and REAL national product growth is
  6.8%/yr (real per capita 4.5%/yr). The narration never speaks the
  number, so the text escaped the error — the ledger had to be fixed
  before lock so the error cannot migrate into graphics/description.
- **A-12 (MAJOR, B5):** "it kept falling for twenty years" asserts a
  monotonic slide; the record has a partial recovery after mid-1876
  and the 1890 Sherman-purchase spike. Compression that changes
  meaning; must fix.
- MINORs: A-08 Kelley needs the House qualifier ("introduced the bill
  in the House"); A-05/A-15/A-23 two factual sentences unmapped (the
  1853 subsidiary-coinage sentence; the Jackson/no-central-bank
  sentence, whose "forty years" needs a declared anchor); A-19 B9's
  "three years" vs B4's "almost three years"; A-24 word-count
  reconciliation (wc -w 1,436 vs the token rule — the channel's
  canonical counter is the token rule; see the re-review).
- NOTEs (no fix required): A-01 "most trusted banker" is
  characterization; A-03 "free" → the author adopted "on demand";
  A-13 "in practice a gold debt" accepted as C16's declared framing;
  A-14 the B6 "prices fall by a third" passage is explicitly
  conditional in the spoken wording, as the brief declares; A-17 the
  author adopted the softer "forecast, in writing" / "would fall".

**Story-craft sheet (first pass): 6 PASS / 2 FAIL.**
1. Hook — PASS ("On the morning of September 18, 1873, the most
   trusted banker in America closed his doors." … "So how did the
   money get this fragile?").
2. Payoff — PASS ("No bribe. No burglary. Just a coin missing from a
   list — and a generation left to pay the difference.").
3. Central question — PASS (answer: no bribe or concealment; a
   deliberate, documented closing of the Mint door before silver's
   foreseeable fall, whose deflation transfer debtors experienced as
   theft).
4. Forward pressure — **FAIL**: B2's closing ("The silver dollar's
   disappearance went unremarked.") and B7's closing ("The
   contraction ran its sixty-five months.") are flat cadences.
5. Question chain — PASS (one lateral link B6→B7 noted).
6. Escalation — PASS (three model-changing turns: accident→decision;
   price fall→transfer machine; bribery plot→colder policy verdict).
7. Written for the ear — PASS (minor flags: B7's resumption sentence
   is the densest; neither blocks first-hearing comprehension).
8. Source coverage — **FAIL** (ledger-level: two unmapped sentences,
   one unmapped detail, and the C17 misstatement; nothing unmapped
   was found false).

## Fix pass (author) — all seven required fixes

1. C17 corrected in the brief, the packet ledger and the builder:
   real growth 6.8%/yr; 3%/yr labelled money NNP, with the migration
   warning recorded.
2. B9: "submitted at a congressman's request" (Hooper named in both
   ledgers); "not in his papers" trimmed — the sentence now reads
   "No trace of the bribe money has ever been found."
3. B5: "…a dollar sixteen by 1876, and on down — with brief
   recoveries — for twenty years."
4. B8: "the man who had carried the bill through the House".
5. C28 (1853 subsidiary coinage) and C29 (Jackson/no central bank;
   "forty years" anchored to the October 1833 deposit removal,
   39 years 11 months to September 1873) added to brief, builder and
   CSV.
6. B2 now closes: "The silver dollar's disappearance went unremarked
   — in part because, by then, the silver dollar had nearly
   disappeared already." B7 now closes: "Sixty-five months of it.
   Somebody, the country decided, had to be to blame."
7. B9 aligned to "nearly three years in Congress"; word count fixed
   to the token rule (1,466), independently reproduced at re-review.
   Also adopted from NOTEs: B2 "coined into money on demand"; B4
   "forecast, in writing… its price would fall".

## Re-review — DELIVER (condition satisfied in this packet)

Fixes 2–7 verified PASS in full. Fix 1 verified PASS in the
narration, in C17 of the brief and in the builder; the re-review's
sole remaining item was one stale line in the brief's S6 *source
summary* still associating ~3% with real growth. That line is
corrected in the brief and in this packet's copy (S6 now reads:
money (nominal) national product ~3%/yr, real national product
~6.8%/yr, real per capita ~4.5%/yr, 1869–79), satisfying the stated
condition. Item 4 re-judged **PASS** (all ten beat closings quoted;
both fixed beats now close on substance that pulls forward). Item 8
re-judged **PASS** (every number, date, name and quotation in the
locked text maps to C01–C29; the two formerly unmapped sentences are
closed). Final sheet: **8/8 PASS.**

Watch items carried forward (recorded by the re-review as
non-blocking; do not silently "improve" the locked text for them):
B9's "No trace of the bribe money has ever been found" is stronger
than its locator's "scant evidence" wording — its basis is declared
in C23's limitation; B8's "carried the bill through the House" is a
stronger verb than the ledgers' sourced "introduced the bill in the
House" (defensible for the bill's House sponsor; flagged ambiguity);
B2's "disappearance… nearly disappeared" echo is the weakest line in
the set by ear. Any future change to the locked text voids this
review and requires re-review of the changed material.

## Correction — external review, 2026-11-20 (post-lock)

An external independent review of the locked text (reviewer outside
this pipeline, findings vetted before adoption) returned three items:
**1 new defect + the 2 watch items above, confirmed.** Per this file's
own rule, the locked text was changed and the changed material is the
reviewer's prescribed minimal fixes, adopted verbatim; nothing else in
the text moved (diff = 3 sentences; new word count 1,460).

1. **B4 (new defect).** "Milton Friedman, **no enemy of the gold
   standard**, put it plainly a century later: the omission was
   intentional." The characterization is historically backwards —
   Friedman criticized the gold standard and the 1873 omission itself —
   and it was unsourced: claim C24 supports only the intentionality.
   Fix: the characterization is deleted — "Milton Friedman put it
   plainly a century later: the omission was intentional." No
   substitute characterization was added. C24's limitations column
   carries the note; the claim itself is unchanged.
2. **B8 (watch item 2, confirmed).** "the man who had **carried** the
   bill through the House" → "the man who had **introduced** the bill
   in the House", matching C21's sourced wording.
3. **B9 (watch item 1, confirmed).** "**No trace** of the bribe money
   has ever been **found**" → "**No evidence** of the bribe money has
   ever been **produced**", inside C23's scope ("scant evidence exists
   that the 1873 act had a corrupt motivation").

Text Lock re-sealed in `episode-state.json` against the amended
`narration.md` (2026-11-20). Sections B4, B8 and B9 were re-recorded
from the amended text; see `voice.md`, "Correction 2".
