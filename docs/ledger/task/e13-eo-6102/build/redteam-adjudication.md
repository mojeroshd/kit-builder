# E13 Gate 2 red-team adjudication (combined, 2026-12-02)

Two parallel pre-lock rounds on narration-draft.md: Xingchi Sol
(13 findings, build/redteam-xingchi-reply.md) and Duck Opus 5.5
(17 findings; full reply in the coordinator session record of
2026-12-02 18:48 EST, findings enumerated in the Duck section
below). Both verdicts: FIX-THEN-LOCK. All accepted findings
were fixed in narration.md; the changed material was then
re-reviewed (x1-recheck.md).

---

# E13 red-team round (Duck, Opus 5.5) — reply summary + coordinator adjudication
# Full reply: browser handoff 2026-12-02 18:48 EST (Duck chat, Env 1).
# Verdict: FIX-THEN-LOCK. No banned items, no traps present.

## Adjudication (coordinator, against claim-ledger.csv)
1. Question flow — ACCEPT, REAL ERROR CAUGHT. C45's $1.2B is what
   had been RETURNED, not withdrawn; my draft's first clause
   mis-stated it, creating the contradiction Duck heard. Fix:
   rewrite with C45 + C46 ($760M still outside on Mar 31).
2. "Extraordinary hardship" — REJECT. The phrase is EO 6102 s.7's
   own standard (C17, from the order text); not a loose paraphrase.
3. "One price — set by one man" — ACCEPT (softened): the price was
   set by proclamation inside the band Congress wrote (C21: not
   more than 50% reduction; C28: 59.06%). New form: "one price —
   set by proclamation, inside limits Congress had written."
4. Zero convictions — ACCEPT the record form (C49's screen-safe
   wording): "the record shows no conviction under Executive
   Order 6102 itself."
5. Swiss firm — VERIFIED (C39: Uebersee Finanz-Korporation A.G.
   v. Rosen; $1,250,000; cert. denied). ACCEPT: name it once.
6. Gold-stock figures — figures REJECT Duck's doubt (C47: 1933
   $4,323M, 1934 $8,238M, FRBNY table). Attribution ACCEPT: add
   that the 1934 figure is at the new valuation AND includes the
   inflow from abroad (C47's own caveat), so the rise is not
   credited to revaluation alone.
7. Prosecuted cases — VERIFIED against C38's corrected details
   (Farber: San Francisco, acquiring, no license; Ruffino: EO
   6260, 78 oz, 6 months/$500). No change; the claim map names
   the cases.
8. Double Eagle — ACCEPT fixes: drop "escaped the story
   entirely"; tell the 1944 license + Treasury settlement plainly
   (C48); "a record price for a coin" tied to the 2021 sale.
9. "Own gold again" — ACCEPT: "own gold freely again."
10. Penalty — ACCEPT: "the maximum punishment."
11. Quote aside + "Equivalent" — ACCEPT: dashes for the aside;
    "In practice, equivalent meant the old legal price: ..."
12. "The June before" — ACCEPT: "In June 1933, ..."
13. "Paid:" — ACCEPT in form: keep the column name, make the
    verb explicit ("everyone who delivered gold was paid twenty
    dollars and sixty-seven cents an ounce — months before ...").
14. "Courts closed the difference" — ACCEPT: "refused to make up
    the difference."
15. "Taken by the calendar" — ACCEPT: "decided by the calendar
    alone."
16. Closing line — ACCEPT reworded: "the gold went up in price,
    the paper stayed where it was, and the difference stayed
    with the Treasury." ("The house" casino metaphor cut.)
17. "Savers whose insurance..." — ACCEPT rewrite to fact (ties
    to C04): "the savers who had kept gold outside the banks —
    the very holding the order named hoarding."

Fixes are applied AFTER the Xingchi round lands, in one pass.

---

# E13 red-team round (Xingchi Sol) — adjudication, 2026-12-02
# Reply: runtime/e13/redteam-xingchi-reply.md. Verdict: FIX-THEN-LOCK.
# Combined with the Duck round (redteam-duck-adjudication.md);
# all accepted fixes applied to the draft in one pass.

ACCEPTED:
- 1a "two-page" dropped — not in the ledger (my invention).
- 1b C04 definition restored in full: "the withdrawal AND
  WITHHOLDING of gold ... from the recognized and customary
  channels of trade" (the draft had dropped "withholding").
- 1c Exhibit opener reworded so the crime is hoarding (keeping
  gold back), not bare possession.
- 2 Panic direction — same real error Duck caught (C45's $1.2B
  is the RETURNED figure). Rewritten with C45 + C46.
- 4 "One owner / one vault-keeper" cut: C25 vests only the
  Reserve Banks' gold. New ending for The Machine (also carries
  Duck 3): one owner for the Banks' gold; price set by
  proclamation inside Congress's limits.
- 6 "Paid in paper" for bondholders -> "paid in legal tender,
  dollar for dollar" (C22's own terms).
- 9a "Kentucky" dropped (not in the ledger) -> "Fort Knox".
- 9b C34 reworded to describe the vault's contents, not to claim
  all public coins became bars (B2 hygiene).
- 12 Chronology cue added at The Warning's opening.

REJECTED, with evidence:
- 3 The long C13 quotation STANDS: the brief's C13 carries the
  order s.4 wording verbatim; only my claim-ledger CSV row
  compresses it. The X5 corpus at lock includes the brief.
- 5 Perry's causation STANDS: the Gate 1 addendum's settled C24
  states it expressly (no actual loss BECAUSE gold coin could
  not lawfully be held or exported). Xingchi read only the CSV.
- 7 Swiss firm: the brief's C39 supports "paid in paper money;
  appeals denied" in outcome; the sentence is nevertheless
  reworded to the addendum's precision and the firm is NAMED
  (Duck 5).
- 8b "San Francisco jeweler" STANDS: C38's corrected details
  name Gus Farber, San Francisco diamond and jewelry merchant.
- 8c "New York refiners" STANDS: C38 — Baraban Refining Co.,
  New York; David and Jacob Baraban. (8a, the savers line, was
  already accepted for rewrite under Duck 17.)
- 10 "King" STANDS in precise form: the addendum's C48 names the
  ex-King Farouk coin and the 1944 Treasury export license.
- Header note: the draft header is packet metadata, not voice
  script — the lock artifact is built from the sections only
  (the E11/E12 pattern). No action.
- Preflight/transcripts remark: speculative; the comparison
  record follows the E11/E12 precedent (transcripts not
  retrievable; descriptions + chapters). The actual
  --review-ready preflight run decides; it is run before the
  lock is recorded.
