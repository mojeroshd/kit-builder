# E14 text — pre-lock red-team adjudication (2026-12-04)

Rounds: (1) Xingchi Sol via Codex CLI — packet
`redteam-packet.md`, reply `redteam-xingchi-reply.md` (25
findings, verdict FIX-THEN-LOCK). (2) Independent fresh-context
reader, same brief (19 findings, verdict FIX-THEN-LOCK). Both
rounds read the packet's own claim-ledger.csv and
gate1-verification.md — which the drafting had not done (the
draft was written from a context summary whose claim paraphrase
had drifted; see the episode friction log). Every finding was
adjudicated against the csv and the verification record; the
narration was then rewritten as v2 and the changed material
sent for a delta re-check (packet `redteam-packet-v2.md`).

## Material errors — sustained, fixed in v2

1. Contract quantity 3,570,000 oz → **3,500,000 ounces** of
   standard gold coin (csv C11; both rounds, BLOCKER). The
   Ledger now states performance in the record's own receipts
   form: gold coin and bullion received, $65,116,244.62, last
   deposit June 24, 1895 (C11; E11 W-3).
2. "$147,000,000 in gold paid out redeeming the notes" →
   the figure is notes **issued** in total to July 15, 1893
   (C18, BLOCKER). Moved to Machine, stated as issuance with
   the exact window (May 1, 1892 – July 15, 1893); the Ledger
   sentence was deleted.
3. Liabilities $83,042,347 scoped to the 65 receiverships →
   attached to all 158 suspensions, with the full breakdown
   86 resumed / 65 insolvent to receivers / 7 in examiners'
   hands (C19, gate1 W-2; BLOCKER).
4. "No longer drained by the chain" after repeal → repeal
   cancelled no outstanding note (C04); v2 states the notes
   stayed redeemable and the demands continued (BLOCKER).
5. Europe clause asserted as performed fact in the Ledger
   (B8 adjacency, BLOCKER) → Exhibit keeps it as a contract
   term in obligation voice ("to be drawn from Europe"); the
   Ledger makes no Europe-performance claim (gate1 §3 ruling:
   quotable as written only).
6. Syndicate protection undertaking (not in E14's rows) →
   removed from the Ledger. "The contract held" (Echo) is
   grounded on completed receipts (C11) and the recovered
   reserve (gate1 §3 spine).
7. B1 passage execution → rebuilt on the exact form: 503
   suspensions of all bank types, May–August 1893, most
   reopening; "briefly" dropped; the false form is one clause,
   immediately corrected (C19).
8. B2: the unemployment estimate now names its source
   (Lebergott), keeps its label, and restores the verified
   precision (18.4 in every 100, 1894) (C20).
9. B9 by implication → Warning opens with the distinction in
   terms: the machine explains the reserve, not the whole
   panic; the other causes follow (C22, C06, C24).
10. Machine dramatization ("holder demands gold") contradicted
    the record's wording fix → holder demands coin; the choice
    of metal was the Secretary's; the Treasury paid gold
    (C01, C24).
11. Precision restorations: "about $49,000,000" (C18);
    168,674,682.53 **fine** ounces (C17); $64,873,024.06 with
    cents (C12); the 1894 bond issues stated exact
    ($58,633,295.71 / $58,538,500, C25); profit "plus interest"
    and the September 20, 1895 distribution date (C26);
    "answers to the cent" completeness claim dropped.
12. Special session: the message is now "his message to the
    special session in August 1893" (convened August 7 on the
    June 30 proclamation; message August 8) (C09).
13. Staged/invented material removed: "a contract it never
    expected to sign"; "sit across a table … ask for gold"
    (now outcome voice); "Every time." after the gold-practice
    sentence; the universal "every paper dollar" (scoped to
    the government's paper / Treasury notes).
14. Untraced framing removed: Bryan and the 1896 election;
    the unnamed institution "twenty years after" and the
    "fortnight"; the West/South suspension geography; the
    railroads-as-largest-industry generality. Warning rebuilt
    on C22 (Baring) and C06 (the Reading's debt of more than
    $125,000,000). The Echo's 1900 beat now states the
    statutory figure (C05: $150,000,000).
15. Walked-away-clean: the unnamed "machine's authors"
    passage (a universal negative no row supports) is deleted.
    The Ledger names the syndicate — performed, paid in full,
    kept its booked profit (C11, C26). The silver sellers are
    named as the notes' recipients (Machine: "pays the
    sellers").
16. Transitions: Warning carries the "go back to 1890"
    signpost; the certificates passage now distinguishes
    issued-in-all from peak-outstanding (C10).

## Adjudicated — retained with the trace stated

17. July 8, 1895 reserve $107,571,230 (both rounds: "no csv
    row"). The figure is confirmed in gate1-verification.md
    §3's confirmed spine (Cleveland, December 2, 1895 message)
    and sits inside C16's row text; C16's UNRESOLVED scope is
    only the four month-end figures, none of which is used.
    Retained; trace stated in narration-claims.md.
18. "Since 1879" (Xingchi BLOCKER). Gate1 §2 C13's source text
    carries the fund's establishment and its January 1, 1879
    level; the sentence is scoped to the Treasury's own
    redemption practice. Retained; trace stated.
19. "4 percent bonds" (Xingchi). Gate1 §2 C11 confirms the
    brief claim including "4% 30-year bonds" against the
    sealed E11 ledger (House Report 53-1824 contract text).
    Retained.
20. Reissue of redeemed notes (Xingchi). Stated as Cleveland's
    own description (C24 discussion: notes reissued after
    redemption, "endless chain" in substance); no statutory
    provision is asserted. Retained as attributed mechanism.
21. Exact-figure density for the ear (both rounds, NOTE /
    SHOULD-FIX). Not adopted for the text file: the series
    convention (E13 lock) keeps figures exact in the
    narration; the scene stage carries them visually and the
    voice stage paces them. Considered rejection, recorded
    here so it is not mistaken for an oversight.
22. "Every bank that had lent to the road, every town that
    lived by it" (Xingchi). Retained as plainly figurative
    narration; no figure, date or causal claim rests on it.

## Delta re-check of v2 (Xingchi Sol, packet `redteam-packet-v2.md`)

Verdict FIX-THEN-LOCK, narrowed to five wording items.
**Banned list B1–B9: CLEAN.** Numerical claim trace: clean
(the 158-bank breakdown sums: 86 + 65 + 7; no C16/C23/C27).
Story craft NOTE: "the narrative structure works… the ending
earns its promise-and-number callback." The five items, all
closed by adopting the reviewer's own prescribed remedies
(v2.1, verified line-by-line against the csv):
(i) "never cancelled" (Echo) and the Ledger's unbounded
redeemability → both bound to the repeal: notes left in
circulation, redeemable in coin (C04's exact scope).
(ii) The 1879 sentence narrowed from a universal redemption
practice to the fund proposition the record carries: the
reserve "maintained since 1879 for the redemption of the
government's paper" (gate1 §2 C13 discussion); the notes'
own redemption terms are carried by C01/C24 where they
belong. (iii) The opening's assurance line reframed as a
*public* assurance (confidence, the episode's thesis), and
the Rules purpose sentence put in practice voice ("would be
paid"). (iv) "The contract held" → "The deliveries were
completed" (performance departed from the Europe term;
receipts are what the record proves). (v) The syndicate
conclusion scoped to the documented account: "its American
account closed with a booked profit" — the exclusive-winner
flourish deleted; the European unknown stands stated in the
same paragraph. The ear-density NOTE stands under item 21's
considered rejection.

## Clean passes recorded by the rounds

No use of C16's unresolved figures, C23, or the dropped C27
anywhere in the text. The Cleveland quotation is verbatim
against C13. B3–B7 individually clean in round 2's audit
(B3/B4/B5/B6/B7), B1/B2/B8/B9 clean after the fixes above.
