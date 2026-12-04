1. **BLOCKER — Claim trace: contract quantity differs from C11.**  
   **Text:** “In return, the bankers would deliver 3,570,000 ounces of gold coin, at least half of it drawn from Europe.”  
   C11 records **3,500,000 ounces of standard gold coin**, and contains no European minimum. The Ledger repeats the discrepancy as completed delivery.  
   **Minimal fix:** Use C11’s quantity and unit; remove the European minimum unless separately verified and ledgered. Distinguish contractual obligation from actual receipts.

2. **BLOCKER — Claim trace: issuance is converted into redemption.**  
   **Text:** “By December 1894, Cleveland could tell Congress the machine's full account: more than $147,000,000 in gold had been paid out of the Treasury redeeming the silver-purchase notes.”  
   C18’s **more than $147 million** describes notes **issued through July 15, 1893**, not gold redeemed by December 1894. No other supplied row supports this sentence.  
   **Minimal fix:** Delete it pending a verified redemption-total row. Do not substitute C18’s issuance total.

3. **BLOCKER — C04/C24; craft (a), (f): repeal falsely ends the chain.**  
   **Text:** “It ran on toward 1897, and the reserve — no longer drained by the chain — was drained instead by a frightened country's demand for gold.”  
   C04 explicitly says existing notes were not cancelled. Ending purchases did not establish that outstanding notes stopped draining gold. This breaks the episode’s central explanation.  
   **Minimal fix:** “Repeal stopped new silver purchases. It did not cancel the notes already outstanding, and demands for gold continued.”

4. **BLOCKER — B9 by implication; craft (a), (f): the thesis overstates causation.**  
   **Text:** “The answer is a machine — and Congress built it.”  
   Together with “This is the story of how it emptied,” this presents the Sherman mechanism as the comprehensive explanation. Railroad failures and European capital pressures subsequently appear as warnings, without an explicit explanation of their independent causal role.  
   **Minimal fix:** Identify the mechanism as **one source of reserve pressure**, then explicitly connect financial fragility and withdrawals to the panic.

5. **BLOCKER — Claim trace: unsupported reserve endpoint.**  
   **Text:** “By July 8, 1895, the reserve stood at $107,571,230 — above the old line again.”  
   Neither the date nor the amount appears in C01–C27. C16’s unresolved reserve dates do not authorize this different observation.  
   **Minimal fix:** Add a verified ledger row for this precise date and amount, or remove the sentence.

6. **BLOCKER — Claim trace: unledgered monetary-history dates.**  
   **Text:** “Since 1879, the United States had redeemed its paper money in gold coin on demand.”  
   **Text:** “Behind that promise stood a fund — the gold reserve, built up since 1879 for exactly this promise.”  
   No row establishes **1879**, the redemption scope, or the reserve’s establishment history. C13 does not supply these facts.  
   **Minimal fix:** Add verified rows identifying the relevant instruments and reserve history; otherwise remove the date and narrow the claims.

7. **BLOCKER — Claim trace: additional unledgered quantities and dates.**  
   **Text:** “The Treasury paid with $62,315,400 of 4 percent bonds.”  
   C11 supports the principal, but not **4 percent**.  
   **Text:** “The argument had not: it would consume the presidential election of 1896 and put William Jennings Bryan at the head of the President's own party, and the question beneath it — whose money the dollar really was — would outlive everyone in this story.”  
   No row supports the **1896** election claim.  
   **Text:** “Twenty years after the panic, the country built the institution it had improvised in a fortnight in June 1893.”  
   No row establishes the implied **1913** institution or the **fortnight**. C10 establishes only the certificate chronology.  
   **Minimal fix:** Ledger each retained fact; delete the unsupported interval and institutional equivalence.

8. **SHOULD-FIX — C17: unsignalled rounding.**  
   **Text:** “In that time the Treasury bought 168,674,682 ounces of silver and issued $155,931,002 in notes against it.”  
   C17 records **168,674,682.53 fine ounces**. The narration silently truncates the quantity and drops “fine.”  
   **Minimal fix:** “About 168.7 million fine ounces,” with the rounding recorded, or reproduce the precise figure.

9. **SHOULD-FIX — C18: approximate amount presented as exact.**  
   **Text:** “Between May 1892 and July 1893 alone, more than $54,000,000 of the notes went out — and $49,000,000 came back out of the reserve in gold paid for their redemption.”  
   C18 says **about $49 million**.  
   **Minimal fix:** Insert “about” before the redemption amount.

10. **SHOULD-FIX — C12: unsignalled rounding.**  
    **Text:** “July 1, 1894: $64,873,024.”  
    C12 records **$64,873,024.06**. Under the requested strict rule, dropping cents without qualification fails.  
    **Minimal fix:** Say “about $64.9 million,” or retain the cents.

11. **BLOCKER — C13/C24; craft (f): universal gold backing exceeds the evidence.**  
    **Text:** “The Treasury's gold reserve — the fund standing behind every paper dollar in the country — was down to $41,340,181.”  
    **Text:** “Every paper dollar in the country rested on one assurance: the gold is there.”  
    **Text:** “It existed for one purpose: so that any holder of the government's paper could be paid in gold on the day he asked.”  
    These statements collapse different paper instruments and legal redemption arrangements into a universal promise. C24 specifically preserves the Secretary’s discretion for Sherman notes.  
    **Minimal fix:** Name the Treasury notes being discussed and distinguish legal coin redemption from the practice of paying gold.

12. **SHOULD-FIX — C24; craft (f): practice becomes an absolute.**  
    **Text:** “In practice, the Treasury paid gold. Every time.”  
    C24 establishes gold redemption in practice, not an exceptionless transaction history.  
    **Minimal fix:** Delete “Every time.”

13. **SHOULD-FIX — C04/C24; craft (c), (f): reissue law needs its own evidence.**  
    **Text:** “By law it is reissued, and it can be presented again.”  
    The supplied rows establish redemption and non-cancellation, but do not expressly document the mandatory reissue provision asserted here.  
    **Minimal fix:** Add the precise statutory provision to the ledger and name it, or qualify the explanation to match the verified record.

14. **SHOULD-FIX — C09/C18; craft (c): the message’s procedural role is misstated.**  
    **Text:** “Cleveland described the loop himself, in the message that called Congress into special session in August 1893: a note paid out for silver, presented for gold, sent out again — an endless chain.”  
    C09 distinguishes the **June 30 proclamation**, the **August 7 convening**, and the **August 8 message**. The message did not call the session. C18’s ledger summary also does not establish this particular description.  
    **Minimal fix:** Say “his August 8 message to the special session,” and ledger the passage supporting the loop paraphrase.

15. **SHOULD-FIX — C11/C12; craft (f): invented expectations and staging.**  
    **Text:** “On February 8, 1895, the Treasury of the United States signed a contract it never expected to sign.”  
    **Text:** “The United States of 1893 was rich and at peace — and within two years its gold reserve would fall so low that the President of the United States would sit across a table from a private banker and ask for gold.”  
    The rows establish a contract and reserve level, not institutional expectations or this meeting scene.  
    **Minimal fix:** Remove the expectation and meeting reconstruction, or supply specific evidence for them.

16. **SHOULD-FIX — C19; B1 correction; craft (f).**  
    **Text:** “You will find a larger number in most tellings of this story: 500 banks, failed.”  
    **Text:** “The 500 comes closer to the count of banks of every kind that suspended at some point in those months — most of them briefly, most of them reopening.”  
    The immediate “The record does not say that” makes the rejection unambiguous; this is **not an affirmative B1 assertion**. But C19 gives **503 suspensions during May–August**, supports “most resumed,” and does not establish “most briefly” or “most tellings.”  
    **Minimal fix:** “Across all bank types, 503 suspended between May and August. Most resumed business. Suspension was not the same as permanent failure.”

17. **SHOULD-FIX — C19; craft (f): receivership becomes certain permanent disappearance.**  
    **Text:** “86 of them reopened when the fear passed.”  
    **Text:** “65 were gone for good — placed in the hands of receivers, owing $83,042,347.”  
    C19 supports resumption and receivership, not the psychological timing or “gone for good.” Also, 86 plus 65 accounts for only 151 of the 158 suspensions.  
    **Minimal fix:** Use “86 resumed business; 65 entered receivership.” Verify and explain the remaining seven if presenting this as a complete breakdown.

18. **SHOULD-FIX — C06/C19; craft (f): unsupported scale, geography and universality.**  
    **Text:** “The railroads — the largest industry in the country — had been built ahead of their traffic, on borrowed money.”  
    **Text:** “Every bank that had lent to the road, every town that lived by it, felt the ground move.”  
    **Text:** “The suspensions fell hardest on the West and the South, where the banks were smallest and the nearest help far away.”  
    The cited rows do not establish the industrial ranking, sector-wide overbuilding, universal effects, regional comparison or explanatory bank-size claim.  
    **Minimal fix:** Source these claims separately or remove their superlatives and unsupported explanations.

19. **SHOULD-FIX — C11; craft (f), (h): contractual protection becomes demonstrated success.**  
    **Text:** “The syndicate — Morgan's house in New York, Belmont, and their European partners — delivered 3,570,000 ounces of gold coin, at least half of it obtained in Europe, and undertook to protect the reserve from being drained again.”  
    **Text:** “The contract held.”  
    C11’s supplied record does not contain the protection undertaking, and the narration provides no ledgered performance test establishing what “held” means.  
    **Minimal fix:** Ledger the protective clause and its measured outcome; otherwise restrict the conclusion to documented receipts.

20. **SHOULD-FIX — C26; craft (e): profit scope is blurred.**  
    **Text:** “The syndicate's own account book answers to the cent: $1,534,516.72, divided among the American members in September 1895.”  
    The amount matches C26, but that row separately records **1.75% interest**. Presenting the amount as the complete answer to “Who profited?” can imply total compensation.  
    **Minimal fix:** Identify it as the American members’ **booked profit, with interest accounted for separately**. Preserve the explicit European-account unknown.

21. **BLOCKER — Craft (e), (f): unsupported exoneration and accusation.**  
    **Text:** “And who walked away clean? The machine's authors.”  
    **Text:** “The silver law was repealed as though it had been a weather event.”  
    **Text:** “No account was ever rendered for the chain itself.”  
    No ledger row establishes immunity from consequences, absence of accountability, or the universal negative. The last sentence also clashes with the narration’s own Cleveland accounting passages.  
    **Minimal fix:** Delete these sentences. End the accounting with documented costs and explicitly bounded unknowns.

22. **SHOULD-FIX — Craft (b): chronology reverses without a bridge.**  
    **Text:** “The warnings came in order.”  
    The preceding section reaches April 1893; this section immediately returns to November 1890.  
    **Minimal fix:** “The reserve was not the only weakness. To see the others, go back to 1890.”

23. **SHOULD-FIX — Craft (d), (g): precise numbers overwhelm one hearing.**  
    **Text:** “$41,500,000 were issued; $38,300,000 were outstanding at the peak; every dollar was redeemed by November 1.”  
    **Text:** “January 1894: $74,108,149. July 1, 1894: $64,873,024. February 8, 1895: $41,340,181.”  
    The certificate passage stacks three measurements without explaining why issuance differs from peak outstanding. The reserve sequence supplies dates but little time for the consequence to register.  
    **Minimal fix:** Speak one rounded, qualified measurement per consequence; retain exact figures in the evidence display. Explain that even after replenishment, the reserve kept falling.

24. **SHOULD-FIX — Craft (g), (h): the ending adds unsupported detours before its callback.**  
    **Text:** “Twenty years after the panic, the country built the institution it had improvised in a fortnight in June 1893.”  
    Besides its trace defects, this equates emergency clearing-house certificates with the later institution without explaining the difference. The election, 1900 law and implied 1913 institution introduce three endings.  
    **Minimal fix:** Keep one sourced consequence, then return directly to the reserve promise. The callback must acknowledge that repeal left outstanding notes redeemable.

25. **NOTE — Remaining pass results.**  
    **Claim trace:** No use of C16, C23 or C27 was found. The planned Cleveland quotation matches the approved wording supplied in the task; the underlying source text was not supplied for independent verbatim verification.  
    **Banned list:** B2–B8 are clean as written; the unemployment figure is explicitly labelled an estimate. B1 is explicitly rejected, subject to finding 16. B9 remains an implication problem under finding 4. Neither the claim-trace pass nor the story-craft pass is clean.

**FIX-THEN-LOCK**