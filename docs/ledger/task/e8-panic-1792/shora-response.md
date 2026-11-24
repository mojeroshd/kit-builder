# Episode 8 — response to the شورا (text lock, 2026-11-24)

Decision record: `shora-text-lock.md` — coordinator's proposal LOCK; ChatGPT
web, Duck.ai Opus 5.5 and Gemini web all LOCK WITH SMALL CHANGES. This file
records the verification of the five open questions, the disposition of
every synthesis item, the re-verification of the packet, and the seal.

## Step 1 — capture evidence for the verify-then-decide items

- **(a) The 75-cents composition (item 2).** S7 (the commissioners' own
  report, 17 Nov 1792): under the act of March 2, 1792 the fund paid
  $242,688.31 in specie for $325,378.62 face of stock (74.6 cents average),
  bought "through the Agency of Samuel Meredith Treasurer of the United
  States and William Seton Cashier of the Bank of New York". S1 records the
  purchase authorizations spanning all three issues (Aug 1791 caps: sixes
  at par, threes at 60 percent of par, deferreds at 62.5; Mar 26 1792
  $100,000 of sixes at par; Apr 4 1792 threes and deferreds over Jefferson's
  objection). The average is therefore a **blend across all three issues**,
  and item 2's primary wording applies — no fallback needed.
- **(b) The King letter's date (item 12).** S3 places the letter **in the
  August 1791 scrip panic**: "In 1791, during the crash of a bubble
  connected with scripts, or rights to subscribe … Hamilton wrote [the
  passage] to King", in the section presenting 1791 as the trial run of
  1792. The reframe trigger fires — the narration no longer implies the
  letter belongs to the March 1792 break.
- **(c) "Never out alive" (item 13).** S8: Duer "was held in debtors'
  prison for the rest of his life", "confined to debtors' prison, where he
  died seven years later". No capture (S8 or S1) mentions any release.
  **Stands, no change.**
- **(d) The resignation motive (item 14).** S4, verbatim: "Federal law
  forbade Treasury officials from speculating in federal securities, and
  Duer himself resigned rather than obey it." **Stands, no change** (claim
  C14 already carries it).
- **(e) Meredith + the foundation quote (items 9, 11).** S7 names Samuel
  Meredith as the Treasurer doing the buying (above), so item 9 names him.
  S1's March 19 operations passage quotes Hamilton's March 19 letter to
  Seton: "'This foundation of Credit,' he reminded Seton, 'you are sure is
  a good one'" — item 11 takes its primary branch: the phrase is quoted
  properly, with attribution.

## Step 2 — disposition of the synthesis items

All wordings below are the locked text (narration.md = claim-ledger.csv,
character-identical by the packet's no-drift check).

1. **Double bet (E8_032, C18).** Applied: "He ran the game in both
   directions at once: with partnership money he bet the Bank of New York
   would be taken over, paid for in six percents; in his own account, he
   bet it would not — and a failed takeover would pay him too, because he
   had sold short stock he did not own."
2. **The 75 cents (E8_056–057, C39).** Applied, primary branch: "The
   public paid first — and bought cheap." + "Across everything it bought —
   sixes near par, the threes and deferreds far below it — the average
   came to about seventy-five cents on the dollar of face value, paid in
   gold and silver." C39's limitations now record the composition basis
   (item 1 evidence above).
3. **The 2.7M / 2.2M sentence (E8_027, C17).** Applied in ChatGPT's form:
   "By January 1792, the Bank of the United States had made two point
   seven million dollars in loans, against just two point two million in
   notes and deposits."
4. **Specie drain gloss (E8_040, C24).** Applied: "…by March 9 —
   two-thirds of its gold and silver, gone in ten weeks; its lending was
   cut by nearly a quarter." Arithmetically exact (−65 percent specie,
   Dec 29 → Mar 9 = 70 days); the arithmetic is recorded in C24's
   limitations.
5. **Final sentence (E8_079, C56).** Applied: "…the losses were left with
   those who had lent to a man whose only collateral was confidence."
6. **Sixes sentence (E8_060, C41).** Applied in Duck's recast: "The fall
   was arrested; the sixes steadied — though no one who had bought at the
   peak was made whole."
7. **Deferreds clause (E8_011).** Applied: "…the "deferreds," which
   wouldn't pay interest until 1801."
8. **Bailout sentence (E8_063).** Applied in Duck's replacement: "…because
   rescuing speculators was the one thing he could not be seen to do."
9. **The Treasurer named (E8_050, C33).** Applied: "That same night,
   before any board had voted, the Treasurer, Samuel Meredith, was
   already buying." C33's source_refs extended to "S1; S7".
10. **Lawsuit sentence (E8_052, C34).** Applied (grammar recast, facts
    unchanged): "Macomb was pulled into Duer's lawsuits; Duer was sued in
    his turn; and men who had never met either of them found their own
    notes called in."
11. **Foundation of credit (E8_049, C32).** Applied, primary branch:
    "…the market took the paper, because it was backed by government
    revenue and pledged government stock — "This foundation of Credit,"
    Hamilton reminded Seton, "you are sure is a good one.""
12. **King letter reframed (E8_035, C21).** Applied per the step-1
    evidence: "Hamilton had feared this months before, during the first
    panic: … he had written to Senator Rufus King …" — both X5 fragments
    verbatim as before; C21's claim text records S3's August 1791
    placement.
13. **"Never out alive"** — stands (evidence c). No change.
14. **Resignation motive** — stands (evidence d). No change.

Nothing on the synthesis's REJECTED list was applied.

**Delivery-pacing note (ChatGPT, advisory):** the dense rescue sequence is
carried to the voice stage as a listening instruction, with review
advisory 11 (hear E8_001 and E8_028 first). No text change.

## Seal-round verbatim corrections (not شورا items)

The gate's machine X5 extraction (`episode_state.py verify`) found two
commas **inside** quotation marks that the cited sources do not print.
Both were corrected at seal — comma moved outside the closing quote, no
word changed — in narration.md and claim-ledger.csv together:

- E8_035: `"a bubble connected with my operations,"` →
  `"a bubble connected with my operations",` (S3 prints no comma).
- E8_075: `"at a less rate than one quarter percent Commission on the
  Specie value,"` → `…Specie value",` (S6 prints no comma).

The machine extraction still reports four spans after these corrections;
none is a quotation defect:

- Three are the extractor's own parity artifacts: the quoted terms
  "threes," (7 chars) and "deferreds," (10 chars) fall under its 12-char
  minimum, so it pairs the surrounding narration text between the
  neighbouring quote marks and reports that narration as a "quotation".
  The spans are narration, not quotes.
- One is the sentence-terminal convention: the fragment "is now too vast
  for the foundation … or it will tumble." ends the narration sentence, so
  its final mark is a period where S1 — whose sentence continues — prints
  a comma. Every word is verbatim.

`verify` therefore remains red on those four spans by construction; the
record chain (`record`/`check`, which is what the next stage's gate runs)
is clean, and the packet's fragment-level X5 passes 17/17 (below). This
disclosure is the X5 attestation's evidence.

## Repairs made during the seal (process record)

- **Topic re-seal.** The review round's blocking fix corrected
  00_PLAN.md's section map *after* the topic stage had been recorded
  against the plan's earlier bytes, so the topic entry's hash no longer
  matched its artifact and the chain refused the comparison record. The
  topic stage was re-recorded against the corrected plan (T1–T4
  re-attested; the topic's substance — slate, angle, titles — is
  unchanged; the original record stands in git history at `b7187cf`).
- **CSV field repair.** The item-4 gloss added the first comma to
  E8_040's narration sentence, whose ledger field was stored unquoted
  (the old sentence had no comma); the field was quoted so the row parses
  in the generator's dialect. Verified by the drift check below.

## Step 3 — re-verification (after all edits)

- Ledger ↔ narration: **paragraph drift 0 of 11**; 79 sentences; 93
  binding rows; 56 claims.
- X5: **17 of 17** verbatim fragments are exact substrings of their cited
  captures (the original 15 plus the two foundation-of-Credit fragments
  added by item 11), and all 17 appear in the narration except "upwards
  of 80 persons", which the narration speaks in words ("upwards of eighty
  sellers") — the packet's standing spoken-number practice; the verbatim
  fragment is carried in claim C37.
- **Final counts: 1,725 words, 79 sentences, 11 paragraphs ≈ 11.5 min at
  150 wpm.** The growth over the review-fixed draft (1,660) is the شورا's
  adopted clarifications, item by item above; no padding (X4).
- Section shares, all inside the ±5 flex (X6): Exhibit 4.9 · Question
  3.9 · Rules 10.6 · Machine 20.8 · Warning 11.1 · Break 18.6 · Ledger
  19.0 · Echo 11.3.

## Step 4 — seal

Recorded in `episode-state.json` on 2026-11-24 (attestations: topic
T1–T4, comparison M1–M3, text_lock X1–X6, all `done`; text_lock evidence
binds claim-ledger.csv, review.md and self-check.md by hash):

- topic → `805b1df642156ad1098d6202f87821b34cbce2037e1ee52b0ae4f3141f74ef37`
- comparison → `4cb8d28b7552dae20f7c9f23606106f3df4f36b79d59f133d855e57b11f9c8b7`
- text_lock → `ad6548852360142f3994786be4bdbbadd0ef5d66bde0b4603ed5360e04e0aa2c`

The narration header reads LOCKED 2026-11-24 (شورا decision under the
owner's standing delegation of 2026-11-23); the sealed artifact is the
locked text.
