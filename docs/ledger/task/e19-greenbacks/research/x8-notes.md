# E19 Greenbacks — X8 claim-verification notes (2026-12-11)

Artifact: `claim-verification.json` (schema
`timeledger.claim-verification.v1`, date 2026-12-11), binding
`narration.md` sha256
`aee810c41f8046ef72f83f5a3de7b582b0c104bee360f0ad1f304f6d63ffaf21`
and `claim-ledger.csv` sha256
`76db7516e850f03080b1098698dfec11acdf2f09c9e5928d8974a804e3a368af`.
Any edit to narration or ledger invalidates those bindings and
this artifact must be rebuilt/re-bound before text lock.

## Verdicts (all 34 ledger claims)

- **Confirmed (19):** C01, C03, C04, C05, C06, C07, C10, C14,
  C17, C18, C19, C21, C23, C24, C25, C26, C28, C30, C32.
- **Corrected (13):** C02, C08, C09, C11, C12, C13, C15, C16,
  C20, C22, C27, C29, C31.
- **Removed (2):** C33 (Lincoln assassinated by bankers/
  Rothschilds), C34 (debt-free money / $4 billion saved). No
  source-evidence is claimed for removed claims.
- `unresolved: []` for claims. Figure/snapshot blockers below
  are structural and are NOT hidden in `unresolved`; the
  artifact's `figures` list marks them `unaccounted-blocker`.

Each non-removed claim carries `source_evidence` → one of 32
source records (`S-C01`…`S-C32`) whose `locator` is the ledger
`source` string verbatim and whose `pinpoint` was verified as a
(normalised) substring of the bound snapshot file. All 7
quotes-plan.json quotations also substring-match both their
snapshot and the narration.

## Gaps-closure merged into verdicts

- **G1 → C08 (corrected).** Figure/definition closed:
  $447,300,203.10 is the greatest amount outstanding at any
  period excluding reissues/exchanges (Treasury statement
  forwarded Apr. 22, 1878); $449,338,902 is total original
  issue, not proven simultaneous outstanding. Peak **date**
  remains open (Jan. 30 / Jan. 3 / June 30, 1864 all
  secondary). B4 can lift for the figure, stays for the date.
- **G2 → C09, C19, C20, C26.** All five statute texts opened.
  C09: 13 Stat. 218–220 §2 proviso, "temporary loan"
  (singular). C19: 14 Stat. 31–32 is a retirement rate
  **limit** (ledger "allowed" already correct; confirmed);
  Feb. 4, 1868 suspension (15 Stat. 34) became law without
  presidential approval. C20: 18 Stat. 123–125 §6 cap is
  $382,000,000 (not $383M), no reserve use — cap confirmed,
  reissue path still secondary, so C20 stays corrected.
  C26: 20 Stat. 87 reissue rule confirmed, but the statute
  does not print $346,681,016; that stock figure is
  Treasury-derived and must stay split from the statutory
  rule (C26 confirmed with that note).
- **G3 → C10, C11, C12, C29.** Warren–Pearson 93/185/90 are
  **rounded annual averages** of the monthly index (computed
  92.67/185.33/89.58 from FRED M0448AUSM323NNBR; the
  M0448CUSM350NNBR variant is wrong). Monthly peak was
  Aug.–Sep. 1864 = 225. Derived 51.4% / 2.06× follows the
  rounded values (unrounded: 51.7% / 2.07×). Mitchell summary
  tables spot-checked (July 1864 gold 285 high, greenback
  35.09 low; 1864 averages 203.3/49.2; 1878 100.8/99.2), but
  the appendix daily rows are illegible in archive.org OCR —
  the exact July 11 day remains secondary-sourced (C11).
- **G4 → C14, C15, C16.** Statistical Abstract 1881 Tables
  2–3 match the ledger customs/interest figures FY1864–66;
  ratios 1.91×/1.10×/1.35× unchanged, still upper-bound
  (some interest was lawful-money). "Customs" is the
  Treasury category including tonnage tax, hospital dues,
  &c. — narration says "customs receipts", which is correct.
- **G6:** no ledger claim uses California/Oregon or
  fractional-currency material; nothing merged. If narration
  adds it, claims must be ledgered first.

## Conflicts with narration wording (narration NOT edited)

1. **C08 / G1:** narration says "nearly that much outstanding
   by early eighteen sixty-four" and "The exact peak of notes
   outstanding is still disputed in the record". After G1 the
   exact peak **figure** is closed ($447,300,203.10); only
   the peak **date** is unproven — and "by early 1864"
   asserts that unproven timing. Coordinator choice: either
   state the closed figure with no date, or reword the
   unknown to the date only. As written it understates what
   is known and overstates the timing.
2. **C12/C29 / G3:** narration: "Wholesale prices, which had
   stood at an index of one hundred and eighty-five in
   eighteen sixty-five, fell to ninety by eighteen
   seventy-nine". G3 requires annual-average wording
   ("averaged … for the year"); 185 is not a point-in-time
   level (Jan. 1865 monthly was 223). "About half / about
   double" remains safe on either rounded or unrounded
   inputs.
3. **C11 / G3 limit:** "On the eleventh of July" — the 285 /
   35.09 low is summary-table verified; the exact day rests
   on Spaulding/secondary dating, not a read appendix row.
   Acceptable if the coordinator accepts secondary dating;
   flagged, not blocking the figure.
4. **C30 composite:** incidence claim spans C04+C05+C13+C21;
   its single pinpoint covers the coin-door leg only. The
   other legs are verified under their own claims.

## Figures / years / comparisons accounting

Artifact `figures` list: 86 distinct entries, 161
occurrences (digit + spelled figures, bare years,
comparisons), each with ledger claim id(s), a reason-code
exemption, a declared spoken figure/comparison, or an
explicit `unaccounted-blocker` mark. **152 of 161
occurrences accounted; 9 unaccounted** (below).

- Spoken roundings binding directly within the checker's 1%
  scale cap: one hundred and two million (C14
  $102,316,152), fifty-four million (C15 $53,685,421),
  sixty-five million (C18 $64,640,838), one hundred and
  fifty-one million (C18 $150,977,698), three hundred and
  forty-seven million (C26 $346,681,016), eighty-eight
  (C10 88.3), forty-nine (C10 49.2).
- Declared `spoken_figures`: "more than two billion" →
  exact 2,381,530,295 (C18), spoken 2,000,000,000 (a floor,
  not a nearest rounding).
- Reason-code exemptions: `19` = episode-number;
  `2026` = date (consultation date in non-spoken header).
- Bare years: every spoken/footnote year 1860–1884 is
  stated by a ledger claim (mapped per year in `figures`);
  no other date exemptions needed.
- Comparisons declared against verified claims: "about
  half" (C29), "about double" (C29), "nearly that much"
  (C08), "more than a million" (C31), "more than two
  billion" (C18). None matches the checker's comparison
  regex ("as much again" / "twice as much" / "doubled"
  shapes are absent); declared anyway for accounting.
- Coincidental binds, noted in `figures` so nobody mistakes
  them for verification: ordinal "twenty-fifth" parsed as
  figure 20 (binds C05); trap-list "TEN-der" parsed as 10
  (binds C17); footnote "two" doors (binds ledger 2);
  "four million" redeemed (C28 $4,133,513) binds the exact
  $4,000,000 in C17/C27.
- The checker scans the **whole** narration.md, including
  the non-spoken header, claim footnotes and TTS trap list.
  Footnote figures mostly duplicate spoken ones and bind;
  header/trap figures produce blockers 2–4 below.

## Checker validation (real function, synthetic entry)

Ran `episode_state._claim_verification_errors` from
`TOOLCHAIN/SYSTEM/scripts/python/episode_state.py` read-only
with a synthetic text_lock entry (artifact `narration.md`,
date 2026-12-11, claim_verification bound to this artifact's
sha256, base = packet dir, ep_num=19).
**Result: FAIL, 51 errors**, in exactly three classes:

1. **38× duplicate snapshot binding** (19 extra source
   records × artifact+sha256): the 32 per-claim source
   records bind only 13 distinct snapshot files, because
   packet snapshots are grouped by topic (e.g.
   `court-and-credit-acts.md` serves C21/C22/C23/C24/C32)
   while ledger locators are per-claim distinct. The
   checker requires one source-evidence file per source.
   Fix (coordinator, outside this task's ownership): split
   each grouped snapshot into per-locator excerpt files
   (distinct bytes, each containing its pinpoint) and
   rebind, **or** normalise ledger `source` strings so
   claims sharing a snapshot share one locator/source
   record. Splitting preserves the pinpoint locators and
   is recommended. No unrelated packet file was bound as a
   "snapshot" to game uniqueness.
2. **4× digit-less ledger locator** ("not a real source
   locator"): C09 `Great Epochs resumption chapter quoting
   act`, C12 `Warren-Pearson via NBER summary`, C20
   `Secondary synthesis of Treasury record`, C26
   `Treasury-derived United States Notes text`. Fix in
   ledger (then rebind): C09 → cite 13 Stat. 218 (G2);
   C12 → cite Warren-Pearson 1910-14 / FRED
   M0448AUSM323NNBR (G3); C20 → cite 18 Stat. 123 (G2);
   C26 → cite 20 Stat. 87 + Treasury stock figure (G2).
   Artifact locators must then be updated to match verbatim.
3. **9× narration figure unaccounted:**
   - `sixty-five` ×6 — derived remainder 100−35 (C11),
     spoken in Exhibit/Machine and footnotes. No ledger
     claim_value 65; `spoken_figures` cannot honestly
     declare a derived remainder as a rounding. Fix: add
     derived 65 to C11 claim_value (100 − 35.09 = 64.91,
     spoken "sixty-five"), or change narration.
   - `1,729` ×1 — spoken word count in non-spoken header.
   - `thirty-nine` ×1 — rejected competitor figure in
     non-spoken header.
   - `one thousand eight hundred` ×1 — TTS trap-list
     misreading example, non-spoken.
   Fix for the last three: strip header/footnotes/trap
   list from the locked narration artifact (spoken text
   only), or ledger/exempt them honestly — no existing
   reason code fits them (date-exempting 1,729 would be
   false). Stripping also removes the coincidental binds
   above. Note stripping changes narration sha256 → rebind.

Everything else passes: schema/date, narration + ledger
hash bindings, all 34 claims present once with valid
verdicts, every pinpoint substring-matching its snapshot,
ledger-source = locator for all 32, all years accounted,
comparisons declared, spoken-figure and exemption shapes.

## Blockers for text lock (coordinator-owned)

1. Snapshot split (or ledger locator normalisation) — 38
   errors. 2. Four digit-less ledger locators — 4 errors.
3. Derived `sixty-five` ledger value — 6 errors.
4. Non-spoken header/trap figures — 3 errors; strip
   non-spoken material from locked narration.
5. Narration wording conflicts C08 (peak figure/date) and
   C12/C29 (annual-average) above — factual, not machine,
   blockers. After any narration/ledger edit, rebuild this
   artifact's hash bindings and re-run the checker; do not
   hand-edit sha256 fields.
