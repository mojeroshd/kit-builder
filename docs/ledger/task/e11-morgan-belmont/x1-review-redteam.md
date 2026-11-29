# X1 re-check — E11 pre-lock red-team fix pass (commit b759bf3)

Independent re-check of every line changed by the pre-lock
red-team fix pass, run 2026-11-29 after the fix commit. Fix list:
FIX-01..FIX-22 plus papers fixes P1–P7 (fix-sheet.md and its
addendum, in the red-team working folder). Each changed narration
sentence was verified against the fix specification, its claim
binding, the banned-figure rule (C30), chronology, the single
quotation, and the word-count table.

## Narration fixes

- **FIX-01 PASS** — "So the government turned to two private banking houses to bring the gold back." Verbatim per sheet; the unverifiable "never done" is gone. The Question's other change also verified: "The paper dollars in every pocket could be swapped at the Treasury for gold" (claims-on-gold wording, no new assertion; bound to the Rules redemption mechanism).
- **FIX-02 PASS** — "The commission on top of it was never totalled." Verbatim.
- **FIX-03 + FIX-15 PASS** — "two firms whose book records four point nine two five percent on the money subscribed" — rate re-attributed to the book, base corrected to subscribed participations (C29).
- **FIX-04 PASS** — Landed as "what the American book records as their profit sits there to the cent — smaller than the country believed, and entirely kept." Adds "American" to the sheet's draft — a strengthening in the BLOCKER's direction (scope), referent is now the American book's record. Rhythm clean.
- **FIX-05 PASS** — Legend now ends "did its political work." ("for a generation" dropped.)
- **FIX-06 PASS** — Snapshot sentence now precedes "Twice in 1894…"; order July 1 → both issues → December → January, exactly the sheet's specified order; no backward jump remains.
- **FIX-07 PASS** — "In the offering's first week, the bonds touched a hundred and twelve cents on the dollar — early resale prices, not the blended result…" Referent anchored.
- **FIX-08 PASS** — "The syndicate's work had run on: through September 11 it deposited another sixteen million, one hundred twenty-seven thousand dollars in gold for the Treasury's notes. By December, the reserve had slid to about seventy-nine million dollars — the chain still turning." Verbatim per sheet (C10; December slide C15).
- **FIX-09 PASS** — Sept-20 sentence split after "…seventy-two cents."; second sentence "Plus interest of one and three-quarter percent on the same money: about five hundred forty-five thousand dollars."
- **FIX-10 PASS** — Premium sentence added verbatim in The Break after the delivered-gold sentence; bound to C11 ($2,800,844.62), and the rounding is now declared in the trace's roundings table.
- **FIX-11 + M5 PASS** — "The book's managers — Morgan and Belmont: Morgan's firm took about one hundred thirty-two thousand dollars of the profit; Belmont's, about one hundred thirty-six thousand." Shares labelled as profit in-sentence (C29: $131,932.13 / $135,628.34).
- **FIX-12 PASS** — Scope sentence: "…at the early resale price, a hypothetical, never a booked profit." Also carries the companion fix: "The **account** that survives is the American syndicate's alone."
- **FIX-13 PASS** — "what the men who ran it had kept."
- **FIX-14 PASS** — "The cycle had a name: the endless chain." (Cleveland attribution removed; trace notes it as the era's label.)
- **FIX-16 PASS (option c)** — "Who paid? The United States: four percent on the bonds for thirty years — two million, four hundred ninety-two thousand, six hundred sixteen dollars of interest a year." Spoken base dropped; grep confirms no bare spoken "sixty-two million" remains (The Break carries only the full exact face, C03); the trace's calculation note still derives $2,492,616 from C03, and no $62M row sits in the roundings table — as the addendum directed.
- **FIX-17 PASS** — "at about seventeen dollars and eighty cents the ounce"; trace row updated to match.
- **FIX-18 PASS** — Landed as "…could be claimed again by Friday, the same notes back at the window." (Sheet's "with the same notes…" — the adjudication granted draft latitude; Monday/Friday frame and meaning preserved.)
- **FIX-19 PASS** — "Let the record be precise: the warning was spoken, in time, and in print. No record proves that anyone in power heard it and shrugged." Finite clause, C22 caveat intact.
- **FIX-20 PASS** — "In January 1896 the Treasury went back to the public: a hundred million dollars, offered openly, with no syndicate, at just over a hundred and eleven cents on the dollar." Verbatim per sheet (C24); trace records the Feb 5, 1896 bid opening.
- **FIX-21 PASS** — "…a senator had already explained, on the record, why this machine would run the pile dry." ("exactly" dropped.)
- **FIX-22 PASS** — Card now reads "Cleveland's refused 3% gold-bond substitute would have saved $539,159 a year — $16,174,770 over 30 years" (C07 attribution present); card's Profited cell also gained the "Of the profit:" label for the two firms' shares.
- **M4 (members' repayment) PASS** — "It was the members' own money, subscribed firm by firm — and paid back as the bonds sold." Bound in the trace to C29 / gate1 §3.
- **M6 / commission scope PASS** — "The managers drew a three-quarter-percent commission on the bonds sold; the account strikes no total for it: unknown." Scoped to the account read, matching C29's scoped note.
- **M10 (garden path) PASS** — "August Belmont and Company, acting for the Rothschilds of London — the younger Belmont, not his father — and J. P. Morgan and Company, acting for J. S. Morgan and Company of London." Role precedes the correction; London firm named in full (C01/C33).
- **V-1 (Machine "paid in" clause) PASS** — Clause cut; sentence now ends "…thirty-one million, nine hundred thousand dollars was withdrawn." Trace records the cut and the reason.

## Cross-cutting checks

- **Banned figures (C30) PASS** — Four press-figure mentions, every one labelled in-sentence: Exhibit "— a newspaper's estimate, not a booked figure"; Ledger Chronicle sentence "a newspaper's hypothetical arithmetic"; Ledger scope sentence "newspaper arithmetic on the whole issue… a hypothetical, never a booked profit"; Echo legend "a newspaper's hypothetical". Nowhere is $4.83M/$4.34M stated as the syndicate's profit. Echo plural flipped to "the press's".
- **Chronology PASS** — Machine strictly forward (July 1894 → Dec 1894 → Jan 1895 → Jan 28), closing "Three years earlier" is an explicitly signalled bridge. Ledger: Sept 20 close → Chronicle (Sept 28) → "offering's first week" (explicitly anchored flashback, the FIX-07 remedy) → Sept 11 in past-perfect "had run on" → December.
- **Quotation PASS** — Spoken body contains exactly one quoted passage: "Closed." in The Exhibit, byte-identical pre/post fix. quotes-plan.json declares `Closed` (no period — the period is the narration's own punctuation) and the X7 plan records the gate's contiguity PASS; the fix pass did not touch the sentence.
- **Word counts PASS** — Independent recount (spoken words, card excluded) matches the table exactly: Exhibit 75, Question 82, Rules 178, Machine 284, Warning 147, Break 306, Ledger 409, Echo 181; total 1,662; all shares recompute correctly (Ledger 24.6%, inside 20±5).

## Papers fixes

- **P1 / C31 PASS** — Added: Jan 28, 1895 ask for gold-payable bond authority + note retirement/cancellation, not granted; S4, quotation from the message; binds the Machine's Jan-28 sentences.
- **P1 / C32 PASS** — Added: 1896 platform "condemn the trafficking with banking syndicates", finance-plank quotation. Note: it cites the new **S11** (the platform text itself, added to source-map) rather than the fix sheet's "S7" label — packet-internally consistent and a stronger source; substance as specified.
- **P2 PASS** — No "brief §…" citation remains in narration-claims.md; all repointed to research-brief-external.md §-anchors or claim IDs (C31, C32, C33 among them).
- **P3 PASS** — Cents sentence corrected: cents survive on TWO figures ($65,116,244.62 Break; $1,534,516.72 Ledger), with the correction itself recorded.
- **P4 PASS** — Resolved via FIX-16(c): the spoken $62M base no longer exists, so no roundings row is owed; premium and Exhibit press-figure roundings were added to the table instead.
- **P5 PASS** — Stewart (Nevada, silver man), Stone (Pennsylvania), panic timing stand in the narration bound to S5/C22/C23; the Warning trace entries carry the bindings.
- **P6 PASS** — gate1 §4 now reads "price = 104.4946%" with the correction recorded (recomputation in chronicle-verification concurs: the Chronicle itself prints 104.494); the "exactly" is amended — §4 now gives the exact product $1,534,516.725 against the book's struck $1,534,516.72.
- **P7 / C33 PASS** — Added: Belmont Jr. vs Sr. (d. 1890), S1 signature-block quotation ("August Belmont & Co., On behalf of Messrs. N. M. Rothschild Sons, London, and themselves"), Gate 4 identity guard noted.
- **C03 PASS** — Claim and quotation now follow HR 53-1824 p.2: "payable at the pleasure of the United States after thirty years from date"; the row's note records the earlier "redeemable after 10 years" error and its correction. (The fix sheet's "NOT fixed" list had defended the old wording; the later settlement from the contract text superseded it, and the packet now follows the contract.)
- **C05 PASS** — source_quotation is now the verbatim fifth clause: "will exert all financial influence and will make all legitimate efforts to protect the Treasury of the United States against the withdrawals of gold pending the complete performance of this contract" (gate1 row 8 text).
- **C15 PASS** — Citation aligned to gate1's verified source: S4, Cleveland's annual message of December 2, 1895, with the message's own sentence as the quotation.
- **C29 PASS** — Commission note scoped: "no commission total struck in the gold account as read — printed folios 19-24 and the September 20, 1895 settlement papers; a Commissions account is indexed elsewhere in the volume under a separate pagination and was not read, so the total remains unknown." Residual recorded, per the M6 settlement; narration wording matches this scope.
- **C30 PASS** — Repointed from the competitor description to the primary source (S10, Chronicle pp. 535–536) with the column's own figures as quotation ($4,832,800 / $4,344,428, matching chronicle-verification.md exactly); status stays CONTRADICTED with the refined note (hypothetical spread at the offer price; the same column prints the real 4.925% + 1¾% distribution).
- **C02 digit check PASS** — The claimed $17.8041 error does not exist anywhere in the packet: claim, quotation ("forty-one one hundredths cents ($17.80441)"), and trace all read $17.80441. Nothing to correct; verified absent.
- **Source-map S10/S11 PASS** — Both added with the FRASER reading details (Chronicle Vol. 61 No. 1579, pp. 535–536; 1896 platform via contemporary newspaper printing), consistent with chronicle-verification.md and C30/C32.
- **Comparison softenings PASS** — All three landed: T2's missing figure scoped to "the description or chapter map"; "the only one of the three compared treatments that opens the syndicate's own ledger"; "Belmont Jr., the contract's Belmont". Amendment note appended to comparison.md, and episode-state.json shows the comparison stage re-recorded by the fix pass with a fresh artifact hash.

## Verdict

**LOCK-READY**

## Post-check correction (A4 proof, at text lock)

The text-lock A4 proof (US-spelling gate) caught two British
spellings the fix sheet itself had carried: "cancelled" (The
Machine) and "totalled" (The Ledger) are now "canceled" and
"totaled" in the locked text, and the trace quote above was
updated to match. Spelling only — the spoken words and their
pronunciation are unchanged, and the LOCK-READY verdict stands.
The Ledger card's Profited cell was also reworded at the proof's
prompting ("J. P. Morgan & Co. — $131,932.13; …"), same figures,
same labels.
