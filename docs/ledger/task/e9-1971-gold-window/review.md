# E9 Independent Review — 1971: the gold window

Reviewer: independent (did not write the draft). Date: 2026-11-24.
Materials: `00_PLAN.md`, `narration.md` (DRAFT, 1,532 spoken words
by the production parser, 108 sentences, 8 beats), `01_SCRIPT.md`
(parser-format twin), `narration-map.csv` (108 binding rows),
`claim-ledger.csv` (44 claims), `source-map.md`,
`01_COMPARISON.md`, `01_SCRIPT.duration-plan.json`, all 14 source
captures in `sources/`, `episode-state.json`.
Standards: `docs/STORY_FORMAT.md` (locked eight sections),
`TOOLCHAIN/RULES/story_craft.md` (review sheet, eight items +
section map), `docs/CHANNEL.md` (follow-the-money spine).

Method: every capture hash was recomputed against the ledger
and the source map; the narration map's 108 sentences were
mechanically concatenated and diffed against `narration.md` and
against the `01_SCRIPT.md` transcripts (**zero drift** — map,
narration and script are the same spoken text); every CLAIM
binding in the map was checked mechanically against the
ledger's evidence statuses; every verbatim quotation was re-run
by the reviewer as an exact-substring search against its
capture; the load-bearing numbers were re-checked against the
captures one by one; section shares were recomputed from the
duration plan's bound word counts; the narration was scanned
mechanically for the comparison's banned competitor errors.
The Checkpoint B duration-plan audit is recorded separately in
`self-check.md` (PASS, plan `d8d6952c…`). Per L353, §5 lists
every watch item as BLOCKING or ADVISORY.

## 1. Claim and source verification

**Capture integrity: PASS.** All 14 capture files in `sources/`
match the SHA-256s recorded in `claim-ledger.csv` and
`source-map.md` exactly (recomputed by the reviewer).

**Status discipline: PASS — mechanical, no exceptions.** Every
claim ID named by a CLAIM row of `narration-map.csv` exists in
the ledger with status SUPPORTED or SUPPORTED_WITH_NOTE, with
exactly the two designed exceptions: C34 (REPORTED) is bound
only to E9_104–105 — the attributed Connally sentence and its
on-record disclaimer ("No transcript records him saying it,
and this story does not ask you to believe he did") — and C42
(GAP, by design) is bound only to E9_087–089, the passage that
narrates the counterfactual cost **as unknown**. Every other
GAP or DISPUTED claim is unnarrated: C28 (Proclamation 4098's
exact day), C38 (the BLS capture behind the inflation
correction), C39 (the measure-dependent "two-thirds" figure,
DISPUTED), C41 (the French warship, folklore), C43 (the $850
peak, series not yet retrieved). Two SUPPORTED claims are
carried but deliberately not narrated (C26, the 10.7 percent
average devaluation; C33, today's Treasury gold total — the
ledger itself flags C33 "re-verify before narrated", and the
draft correctly leaves it out).

**Quotations: PASS — all four verbatim quotations verified.**
The reviewer's own substring run (whitespace-normalised)
found every quoted fragment in its capture:

- Nixon's suspension sentence (S2): "I have directed Secretary
  Connally to suspend temporarily the convertibility of the
  dollar into gold or other reserve assets" — exact; the
  narration quotes the operative clause of the address's
  sentence, which continues in the capture with the
  "except in amounts and conditions…" proviso (ledger C17
  carries the full sentence).
- The Triffin November 1960 passage (S8): "A fundamental
  reform of the international monetary system has long been
  overdue. Its necessity and urgency are further highlighted
  today by the imminent threat to the once mighty U.S.
  dollar." — exact.
- "with one hand tied behind her back" (S2) — exact; the
  capture's sentence is "…compete with one hand tied behind
  her back", America as "her", as narrated.
- The Smithsonian line (S5): "the most significant monetary
  agreement in the history of the world" — exact.

**Numbers: PASS.** Verified against the captures: the Katz
closing count, all in S11 — gold stock **$10,229M** (p. 2),
nine-bank total dollar assets **$37,274M**, swap-covered
**$2,985M**, uncovered **$34,289M** (Table 2 totals row), Fed +
Treasury foreign-currency liabilities **$4,483M**, "nearly
thirty-nine percent" (Table 1) — and the derived ratio
34,289 / 10,229 = **3.35×**, narrated as "more than three
dollars of claims for every one dollar of gold" with the
rounding declared in the ledger (C9). The 1949 anchor
**$24,563M** (S10, Z.1 1949-10-01), narrated as "twenty-four
point six billion" with "more than twenty thousand tonnes"
(~21,800 t at $35/oz — the declared rounding is honest). The
Break's trigger figures in S9's verbatim Volcker & Gyohten
chronology: Switzerland's **$50M** gold purchase in July 1971
and France's **$191M** conversion in early August (both on
Federal Reserve Greenbook basis, as the ledger's scope column
records); the Bank of England's August 12 request for cover on
about **$3B**; the Federal Reserve's **$2.2B** swap drawing,
**$750M** of it for the Bank of England — the $750M is
independently corroborated inside the primary capture itself:
S11 Table 2's United Kingdom row prints swap cover of exactly
750. August 12, 1971 was in fact a Thursday (calendrical
check; August 15 was the Sunday). The **$143B** foreign-aid
figure is the address's own (S2: "$143 billion in foreign aid"
over the past 25 years), narrated as Nixon's citation, as
spoken. The Smithsonian **7.9 percent** is the devaluation
measured in gold terms (1 − 35/38 = 7.89%), with the other
basis (the price rise, 8.57% — the Fed essay's "approximately
8.5 percent") recorded in C25 and the source map; the
narration's "cut of seven point nine percent" for dollar
holders uses the right basis. **$42.22** for February 1973 is
the enacted par value (the Smithsonian essay rounds to $42;
the packet's basis is recorded, disagreement 4). London gold
**$43.90 on January 3, 1972** (S12), narrated as "nearly
forty-four dollars".

**Banned-content scan: PASS — clean.** Mechanical scan of the
spoken text for the comparison's documented competitor errors:
no French warship in any form (the story is not narrated, not
even as folklore — C41 stays in the ledger); no "ran out of
gold" (the draft carries the correction instead: "the vault
did not empty. The gold was still there."); no fiat-from-1933
(the 1933 sentence, E9_021, is C36's supported correction —
the citizens' door closed in 1933, official convertibility ran
to 1971); no gold-standard-from-1944 assertion (E9_022 is its
refutation, C37); no IMF-as-predecessor (E9_016 builds the two
institutions "side by side", C2); no **$850** anywhere (C43
GAP, unnarrated); no "two-thirds" (C39 DISPUTED, unnarrated).
The draft does not drift into any angle a competitor owns: no
psychology-of-gold arc (T1), no was-it-a-mistake evaluation
(T2), no post-1971 chart folklore (T3).

## 2. Section map (recorded field of the sheet)

Every beat is assigned to exactly one of the eight locked
sections, in the locked order — the narration map's section
column and the duration plan's beat list agree 1:1. Shares
recomputed by the reviewer from the plan's bound word counts
(production parser; total 1,532):

| Beat | Section | Words | Share | Target (flex ±5) |
|---|---|---|---|---|
| B1 | The Exhibit | 95 | 6.2% | 6% (1–11) |
| B2 | The Question | 72 | 4.7% | 5% (0–10) |
| B3 | The Rules | 169 | 11.0% | 12% (7–17) |
| B4 | The Machine | 330 | 21.5% | 22% (17–27) |
| B5 | The Warning | 160 | 10.4% | 10% (5–15) |
| B6 | The Break | 245 | 16.0% | 15% (10–20) |
| B7 | The Ledger | 236 | 15.4% | 20% (15–25) |
| B8 | The Echo | 225 | 14.7% | 10% (5–15) |
| **Total** | | **1,532** | 100% | |

No beat is unassigned, no section is empty, no section is
skipped, and **every share sits inside the format's ±5-point
flex** — no Exceptions-register waiver is needed. The Ledger
(15.4%) sits at the low edge of its band and the Echo (14.7%)
near the top of its band; both are inside, and the boundaries
are the narratively right ones (B7 opens on "Now the ledger";
B8 opens on the Smithsonian, four months later).

## 3. Story-craft sheet (the permanent eight, evidence-cited)

1. **Hook — PASS.** The episode opens on the act itself, not
   on background: "On Sunday night, August 15, 1971, President
   Richard Nixon sat in the Oval Office and read one sentence
   to the television cameras." The sentence is then quoted
   verbatim, and the beat closes by naming the unresolved fact
   the whole episode hangs on: "And the whole thing rested on
   one small word: temporarily." No greeting, no topic
   announcement, no call to action; the most consequential
   unresolved fact — a "temporary" suspension never lifted —
   is the hook.
2. **Payoff — PASS.** The hook's promise is paid in the Echo,
   in dated evidence and then in two closing sentences: "In
   United States law, gold still carries that era's price:
   forty-two dollars and twenty-two cents an ounce, the value
   the statute writes for the Treasury's gold certificates."
   … "The suspension was announced as temporary. The window is
   still closed." The loop closes on the hook's own word; no
   recap, second ending or call to action follows it.
3. **Central question — PASS.** The question is asked out
   loud in B2 — "If the suspension was temporary, why was it
   never lifted?" — and the script's one-line answer is: by
   August 1971 the foreign claims on the gold had outgrown
   the gold itself (about 3.35 dollars of claims per dollar
   of gold on the Federal Reserve's own closing count), so
   there was never again enough gold behind the promise to
   reopen the window.
4. **Forward pressure — PASS, one exception flagged.** Beat
   closings: B1 — "the whole thing rested on one small word:
   temporarily" (what does the word hide?); B2 — the money
   questions stand open: "where the dollars went, and what
   stood behind them"; B3 — the condition itself: "The design
   holds exactly as long as the claims on the gold stay
   smaller than the gold. That condition is the whole story.";
   B4 — "The claims had simply outgrown it, and that is a
   different thing, and a worse one."; B5 — the system running
   on its last prop: "on the pool, on the swaps, on
   confidence."; B7 — the consequence that demands an
   aftermath: "The promise had been broken by its issuer, and
   the loss was posted to the accounts of everyone who had
   believed it."; B8 — the final beat closes the loop, as the
   format requires: "The window is still closed."
   **Exception — B6** closes on the speech's own rhetoric
   ("…had competed, in his words, 'with one hand tied behind
   her back.'") rather than on a substantive open implication;
   the pressure into the Ledger is carried by the announced
   package as a whole, not by the closing sentence. Flagged
   as Advisory 1; it does not fail the item.
5. **Question chain — PASS.** What did the one sentence do,
   and why does "temporarily" matter? (Exhibit) → If it was
   temporary, why was it never lifted — what had already
   broken, and who held the cost? (Question) → What exactly
   was the 1944 promise, and on what single condition did it
   hold? (Rules) → How did the claims outgrow the gold, and
   what were the numbers in the week it closed? (Machine) →
   Did anyone see it coming, on the record, in advance?
   (Warning) → What forced that weekend, and what else was in
   the package? (Break) → Who paid, who profited, who bore
   the cost — and what can the record not price? (Ledger) →
   What happened after, and is "temporary" still the state of
   the law? (Echo). Each answered question opens the next,
   deeper one; the chain is the causal chain.
6. **Escalation — PASS.** At least three turns change the
   viewer's model. (a) The 1961 crossing (B4): "By 1961,
   foreign holdings of dollars were larger than the entire
   American gold stock." — the failure was already permanent
   a decade before Nixon spoke; 1971 is reframed from cause
   to announcement. (b) The closing count and its correction
   (B4): "Understand what did not happen in August 1971: the
   vault did not empty. The gold was still there. The claims
   had simply outgrown it" — the empty-vault model is
   overturned; arithmetic, not exhaustion, killed the
   promise. (c) The statute (B8): the "temporary" price of
   $42.22 is still the value written in United States law
   today — the suspension is not history, it is current law.
7. **Written for the ear — PASS.** One idea per sentence,
   clear referents, numbers spoken in words with units
   throughout. Spot checks: "Every one of those dollars was
   a claim ticket: at the window, it could be swapped for
   gold at thirty-five dollars an ounce." (one idea, referent
   unambiguous); "Cover, not metal: London wanted a guarantee
   that its dollars would keep their gold value if the dollar
   fell." (the distinction lands in one breath); "Nobody
   knows. The record does not price it, and so this ledger
   marks it unknown: not zero, not small, unknown." (short
   declaratives carry the honest unknown). The B6 roll call —
   "Treasury Secretary John Connally. Federal Reserve
   Chairman Arthur Burns. Paul Volcker, the Treasury's
   undersecretary for monetary affairs." — is a deliberate
   spoken list, not a referent failure. One advisory: E9_048
   carries two figures in one breath ("about four and a half
   billion dollars of Federal Reserve and Treasury
   liabilities, nearly thirty-nine percent of its gold and
   reserve assets") — both are round spoken forms, not
   digit-by-digit decimals, but it is the hardest number
   sentence in the draft for the ear (Advisory 2).
8. **Source coverage — PASS.** Checked mechanically, in full
   (see §1): all 108 sentences are bound in `narration-map.csv`;
   every CLAIM binding resolves to a ledger claim at SUPPORTED
   or SUPPORTED_WITH_NOTE, except the two designed exceptions
   (C34 REPORTED on its attributed sentence and disclaimer
   only; C42 GAP on the unknown passage only); no GAP or
   DISPUTED claim is narrated as fact; every declared rounding
   in the map matches the sourced precise value in the ledger
   (24,563 → "twenty-four point six billion"; 10,229 → "ten
   point two billion"; 37,274 → "thirty-seven point three
   billion"; 2,985 → "just under three billion"; 34,289 →
   "thirty-four point three billion"; 3.35× → "more than three
   dollars… for every one"; 7.89% → "seven point nine
   percent"; $43.90 → "nearly forty-four dollars"); all 14
   capture hashes verify; all four verbatim quotations are
   exact substrings of their captures. No unmapped claim or
   number was found.

## 4. Comparison honesty

**PASS.** The owned angle is the packet's, and the draft keeps
the comparison's discipline: the three facts no competitor
carries — Triffin named and dated, the Camp David weekend as a
scene, and the closing count as figures — are the draft's
spine (B5, B6, B4), and the Ledger is filled with the real
parties where T2's nearest approach stayed abstract. The
banned-error scan (§1) confirms the draft repeats none of the
field's documented errors and carries the corrections of four
of them as supported claims (C35, C36, C37, C40).

## 5. Watch items — resolve or explicitly waive before text lock (L353)

### BLOCKING (0)

None. No item of the sheet fails, no claim is narrated past
its evidence, and the duration plan passes its independent
audit (`self-check.md`).

### ADVISORY (4)

1. **B6 closing pressure** — the Break ends on the speech's
   rhetoric rather than a substantive open implication (see
   item 4). The beat's own last factual movement — the full
   package, announced — carries the pressure; accept as is or
   let the author swap the closing emphasis. No evidence is
   at stake.
2. **E9_048 two figures in one breath** — the draft's hardest
   number sentence for the ear (see item 7). A split into two
   sentences loses nothing; the figures and their rounding
   are already exact.
3. **C20 / C22 / C23 single-vehicle basis** — the Break's
   trigger chronology (the August 12 date, the Bundesbank's
   May 10 float, France's $191M, Switzerland's $50M, the
   $2.2B drawing) rests on S9, a secondary compilation that
   quotes Volcker & Gyohten's participant chronology and the
   Federal Reserve Greenbooks verbatim; the ledger discloses
   this as SUPPORTED_WITH_NOTE, and the load-bearing $750M is
   corroborated inside the primary Katz capture (S11, Table
   2). No primary capture of the Greenbooks or of *Changing
   Fortunes* itself is in the packet. Accept knowingly — the
   handling matches E8's disclosed single-source items — or
   capture one before lock.
4. **Map classification quirks (record only)** — E9_061 is
   typed FRAMING in `narration-map.csv` while carrying claim
   IDs C14|C8 (both SUPPORTED; no coverage hole), and two
   interpretive sentences carry loose bindings (E9_008 to
   C30; E9_091 to C30). Neither affects a verdict; noted so
   the locked record is read with them in view.

## 6. Final verdict: **PASS**

All eight sheet items pass on quoted evidence; the section
map is complete with every share inside the flex; source
coverage is mechanically complete with no claim narrated past
its evidence; the banned competitor errors are absent and
their corrections are carried as supported claims. Four
advisory items stand for the lock decision — none blocks it.

**Blocking: 0 · Advisory: 4.**

The single weakest passage in the narration is the Break's
closing sentence:

> "In the same speech, Nixon reminded the country that America
> had given a hundred and forty-three billion dollars in
> foreign aid since the war, and had competed, in his words,
> 'with one hand tied behind her back.'"

It is verified, verbatim and honestly framed — but it ends
the fastest beat on the speech's self-justification rather
than on the consequence the Ledger is about to settle, the
one place where the draft's forward pressure rests on the
material instead of on the sentence.

*End of review.*
