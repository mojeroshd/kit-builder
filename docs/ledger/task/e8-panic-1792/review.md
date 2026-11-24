# E8 Independent Review — Panic of 1792

Reviewer: independent (did not write the draft). Date: 2026-11-24.
Materials: `00_PLAN.md`, `narration.md` (DRAFT, 1,647 words,
79 sentences), `claim-ledger.csv` (56 claims, 93 binding rows),
`source-map.md`, `comparison.md`, `research-brief.md`,
`self-check.md`, all 8 source captures in `sources/`, all 3
competitor transcripts in `transcripts/`, `episode-state.json`.
Standards: `docs/STORY_FORMAT.md` (locked eight sections),
`docs/CHANNEL.md` (follow-the-money spine).

Method: every capture hash was recomputed against the source
map; the ledger's 79 sentences were mechanically concatenated
and diffed against `narration.md` (**zero drift** — the ledger
and the draft are the same text); every verbatim quotation in
the narration was re-run by the reviewer as an exact-substring
search against the captures; the load-bearing numbers were
re-checked against the captures one by one; section shares were
recomputed from the actual sentences; the comparison's error
attributions were spot-checked verbatim against the three
transcripts. Per L353, §6 lists every watch item as BLOCKING
or ADVISORY so each is resolved or explicitly waived before
text lock.

## 1. Claim verification

**Capture integrity: PASS.** All 8 SHA-256s in `source-map.md`
match the files in `sources/` exactly.

**Quotations: PASS — all 15 narration fragments verified.**
The reviewer's own substring run found every quoted fragment
in its capture: the Duer "purity of my heart" letter (S4),
Seton's "blessings of thousands" (S1 and S3), the King "bubble"
letter (S3), "pernicious" / "giving a wild air to everything"
(S1), the February 10 prophecy (S1), the March 2 "honest Men &
knaves" letter (S4), "too long and too Painful to detail" /
"act with fortitude and honor" (S1), "declare on whose account
you act" (S1), "upwards of 80 persons" (S1), and both Buttonwood
fragments (S6, whose capture itself prints "one quarter percent
Commission on the Specie value", as the narration renders it).
Two fragments fail a naive continuous-substring test because
**the source itself splits them around its own attribution**
(S1 prints "'The superstructure of Credit,' Hamilton noted,
'is now too vast…'"); the narration mirrors that split, exactly
as `self-check.md` X5 discloses. The words are Hamilton's,
verbatim, both times.

**Numbers: PASS, one overstatement (Watch Item 1).** Verified
against the captures: $64.5M funded domestic debt (S1);
$203,000 Livingston loan and Gordon's 56-name roster (S4);
$2.68M discounts / $2.17M liabilities at January 31 (S1, S5);
specie $706,000 → $244,000 (S1, S3 — dated **December 29** in
S3, see Advisory 4); sixes 125.83 (Mar 5) → 95 (Mar 20), −25%
(S1; S3's peak print 126.25 supports "nearly a hundred and
twenty-six"); scrips $25 → $280 New York / past $300
Philadelphia (S5, S3, S1); Seton's 1791 New York purchases
$200,000 exactly, Philadelphia $148,984.71 (S1); the March 22
letter's design — deposits "not exceeding a million", 7
percent, $500,000 Treasury backstop (S1, letter quoted in
full); the March 26 authorization of $100,000 (S1); share
falls BUS −30% / SEUM −45% / BNY just under −20% (S3);
Jefferson's $5M loss figure (S4); the $3M later estimate
(S8 extract, labelled as such in the capture); eighty-one
years before Bagehot (S1); ten of the twenty-four Buttonwood
signers among Seton's sellers (S3, verbatim: "Ten of the 24
had sold securities to the Treasury in the open market
purchases of March and April"); growth every year 1790–96,
no bank failure until 1809, no peacetime crisis until 1819
(S1). The primary source S7 carries its figures **spelled out
in words**, and they match the ledger to the cent:
$325,378.62 face for $242,688.31 specie under the main act
(ratio 74.6¢ — the narration's "about seventy-five cents on
the dollar" is honest), $268,658.27 across both acts, signed
"On behalf of the Board / Th: Jefferson" (C39, C40 confirmed).
Derived figures also check: March 22 → May 17 is exactly
eight weeks (E8_004); the discounts cut $2.68M → $2.05M is
−23.5%, spoken as "nearly a quarter"; **March 25, 1792 was in
fact a Sunday** (calendrical check by the reviewer — see
Advisory 10 on the packet's evidence for it, not the fact).

**The one overstatement — C41 / E8_060.** "Everyone who held
his sixes was made whole by the recovery." The captures do not
support the blanket claim. S1's April record shows distress
gone by mid-April and Hamilton's April 12 *proposal* — his own
words in the capture: "I fear it is now too late" — to settle
unexecuted contracts with sixes valued at 115 percent of par.
A holder who bought at the March 5 print of 125.83 and held
was **not** made whole at 115, and the 115 figure is a proposed
settlement value, not a market recovery print; the word
"recovery" does not appear in the S1 capture at all. The
claim's own limitation column concedes the scope, but the
spoken sentence is unqualified and sits in the Ledger's
"profited" column, where this channel's evidence standard is
highest. → Watch Item 1 (BLOCKING).

**Disclosed single-source items — honestly recorded, not
defects of concealment.** The partnership terms and the
long/short double game (C15, C18, Gordon only), the
twenty-five failures (C29, Gordon only, his sequencing
compressed, spoken undated and hedged as "were reported"),
and the $3M estimate (C45, S8 search extract, attributed in
the narration as "a cooler later estimate") are all flagged
in the ledger and the self-check. They are watch items for
the شورا to accept or trim, not hidden weaknesses →
Advisories 8–9.

## 2. Section map verification

Shares recomputed by the reviewer from the actual sentences,
grouped by the **claim ledger's** beat assignments:

| Section | Sentences (ledger) | Words | Share | Target (flex ±5) |
|---|---|---|---|---|
| The Exhibit | E8_001–005 | 84 | 5.1% | 6% (1–11) |
| The Question | E8_006–008 | 67 | 4.1% | 5% (0–10) |
| The Rules | E8_009–018 | 182 | 11.1% | 12% (7–17) |
| The Machine | E8_019–034 | 341 | 20.7% | 22% (17–27) |
| The Warning | E8_035–041 | 171 | 10.4% | 10% (5–15) |
| The Break | E8_042–054 | 310 | 18.8% | 15% (10–20) |
| The Ledger | E8_055–070 | 299 | 18.2% | 20% (15–25) |
| The Echo | E8_071–079 | 193 | 11.7% | 10% (5–15) |
| **Total** | **79** | **1,647** | 100% | |

Every section is inside the flex under the ledger's
assignment, no section is skipped, no waiver is needed, and
the ledger's boundaries are the narratively right ones
(E8_035's King letter opens The Warning; E8_042's stoppage
opens The Break; E8_055 "Now the ledger" opens The Ledger;
E8_071 opens The Echo). **But `00_PLAN.md`'s section map
prints different sentence ranges** — B4 as E8_019–035, B5 as
E8_036–042, B6 as E8_043–057, B7 as E8_058–072, B8 as
E8_073–079 — while its word counts and shares silently follow
the ledger's assignment. Recomputed on the plan's printed
ranges, The Break comes to 20.5%, **outside** the flex. The
plan table as printed therefore contradicts both the ledger
and its own numbers, and a reader of the plan alone would
conclude the draft breaches X6. The draft does not; the
record does. → Watch Item 2 (BLOCKING, packet-only fix).

Total length 1,647 words ≈ 11.0 min at 150 wpm — at the top
of the packet's declared 1,450–1,650 band, inside it.

## 3. Story-craft sheet (the permanent eight, evidence-cited)

1. **The Exhibit — PASS.** Opens on one primary document with
   a human inside it and a visible discrepancy: Duer's March 22
   letter ("I am now secure from my enemies… I defy the
   world") against the next day's debtors' prison, and the
   Buttonwood page planted as the paragraph's closing hook.
   No background; the death toll of the story — a man's life
   in a cell — lands in sentence three.
2. **The Question — PASS.** The spine is asked out loud in
   the channel's own terms (E8_008): "So who paid for the
   first Wall Street crash, who profited, and who was left
   holding the paper?" E8_007's "the Treasury Secretary
   invented the rescue central banks still use" is a strong
   frame, but it is S1's documented thesis (Bagehot's rules,
   eighty-one years early), not an invention of the draft.
3. **The Rules — PASS.** Only the rules the viewer needs:
   the funded issues (sixes / threes / deferreds), the BUS
   charter and scrip, the gear the crash turns on (installments
   payable three-quarters in sixes), and the sinking fund with
   its five commissioners named by office. Every rule is spent
   later — the gear in the corner, the fund in the rescue, the
   commission in the March 26 vote and Jefferson's signature.
   Nothing decorative.
4. **The Machine — PASS.** The anti-sag rule holds: every
   step is tied to an actor, a document and an incentive —
   the 1791 trial run (Hamilton / the commissioners'
   authorization / stop the slide; and its incentive shadow,
   the lesson that Hamilton would buy), the BUS credit flood
   (the bank / its own balance sheet / lend), the partnership
   (Duer + Macomb / their mutually endorsed notes / credit
   from signatures), the two-move plan and the double game
   (partnership money long, his own account short), the money
   pouring in (Livingston's $203,000 against the 56-name
   roster), sixes 110 → 125. The driest single sentence is
   E8_027 (Advisory 1); the section does not sag.
5. **The Warning — PASS.** The signal is in dated writing,
   not hindsight: January 18 ("pernicious… giving a wild air
   to everything"), the February 10 prophecy ("The
   superstructure of Credit is now too vast for the
   foundation… or it will tumble"), the March 2 line between
   "honest Men & knaves". Accident becomes choice twice over:
   Hamilton begged for gradual tightening and got a hard
   brake, and the brake itself became the trigger.
6. **The Break — PASS.** Fastest pacing in the draft, hard
   dates throughout: March 9 stoppage, 125.83 → 95 by
   March 20, the endorsement web carrying one default into
   twenty-five reported failures, Macomb in early April, then
   the rescue dated step by step (March 19 / that night /
   March 22 / Sunday March 25 / March 26) to the mid-April
   close. Duer's plea and Hamilton's refusal ("act with
   fortitude and honor") sit inside the collapse, where they
   belong.
7. **The Ledger — PASS WITH FIXES.** The three columns are
   settled and the walk-aways are named: paid — the public,
   $243,000 (with the 74.6¢ discount stated in the next
   breath; see Advisory 6 on the framing); profited — the
   eighty-plus sellers who got a buyer, Hamilton in the only
   currency he was collecting; bore the cost — Livingston's
   $203,000 and his insolvency, Duer (everything, then his
   freedom, then his life), and the unnamed lenders with
   their recovery **marked unknown in words** (E8_064: "how
   much was ever repaid is unknown: Duer died owing it"),
   exactly as the format requires. The two loss estimates are
   each attributed to their estimator and never blended
   (Jefferson's $5M; the later $3M). Jefferson signing the
   report of purchases he had voted against is the section's
   best documented irony. The one fix is E8_060 (Watch
   Item 1).
8. **The Echo — PASS.** The verdict follows the evidence and
   no stronger: "the system gets rescued; the speculator does
   not." The consequences are the documented ones (no
   recession; no bank failure until 1809; no comparable
   crisis until 1819), the debt-reduction framing is named as
   Hamilton's own cover (C52), and the Buttonwood close is
   handled with the channel's discipline — the tree signing
   flagged as legend, the paper quoted verbatim, its home in
   the NYSE archives stated, and the ten-of-twenty-four
   overlap with Seton's sellers landing the final twist. The
   next file is the paper itself.

## 4. Ear test

Read as a listener, the draft is spoken, not bookish: short
declaratives carry the Break, quotations are attributed
before or inside them, and figures are spoken in words
throughout. Flags, all advisory:

- **E8_027** — "it had discounted two point six eight million
  in loans against two point one seven million of notes and
  deposits": two digit-by-digit decimals in one breath is the
  hardest number sentence in the draft for the ear, and
  "notes and deposits" is doing unexplained work (the sources'
  term is monetary liabilities). It is also The Machine's
  driest sentence. A rounding recast ("two point seven
  million… against two point two million in notes and
  deposits") loses nothing the Ledger needs.
- **"Specie"** is first used at E8_040 ("The national bank's
  specie drained…") with no gloss; the draft glosses it only
  later, at E8_057 ("in gold and silver"). A first-time
  listener meets the term cold. Gloss at first use.
- **E8_038** — "Hamilton begged the banks to ease off
  gradually. They slammed on the brakes instead." The record
  is that Hamilton urged *gradual tightening*; "ease off"
  points the ear in the opposite direction before the brake
  metaphor corrects it. "Begged the banks to tighten
  gradually" says what happened.
- **E8_001** (~42 words, quotation embedded) and **E8_028**
  (~45 words, the Duer biography list) are the two longest
  sentences. Both breathe at their punctuation and survive a
  read-aloud; they are the two sentences to listen to first
  in the voice sample.
- No unclear pronouns found: "he went further" (E8_052),
  "the Treasurer" (E8_050) and the Ledger's named subjects
  all resolve on first hearing. No sentence needs the text in
  front of the listener.

## 5. Comparison honesty

**PASS — the owned angle holds, and the error attributions
are real.** The reviewer spot-checked `comparison.md`'s
charges verbatim against the transcripts: V1 does say "what
we would call a depression today" and "hamilton starts the
stock exchange with the bank of new york"; V2 does say the
BUS was "in many ways a direct response to the financial
instability that the panic…" (chartered February 1791 — the
comparison's "chronologically false" is correct); V3 does say
"insiders like Duer's creditors eventually recovered their
money" and builds its pact framing on the May 17 agreement.
On the angle itself: the words **sixes, installment, scrip
and endorse occur zero times in all three transcripts** —
no competitor explains the installment gear, the corner, or
the endorsement web; "sinking" and "Seton" occur zero times
in all three; V2's only creditor lines are generic ("his
creditors demanded repayment, he defaulted") and V3's
creditor claim is the false one above. No competitor follows
the leverage chain or settles a ledger, and the draft does
not drift into any angle a competitor owns — it avoids V1's
Scioto detour (dropped in the source map, correctly), V2's
morality-survey shape, and V3's pact framing (the draft's
Buttonwood is a *response* to the crash, dated after it).
The field verdict (most-viewed treatment 1,255 views) is as
retrieved; the topic is unowned as claimed.

## 6. Watch items — resolve or explicitly waive before text lock (L353)

### BLOCKING (2)

1. **E8_060 / C41 — "made whole" overstatement (narration).**
   "Everyone who held his sixes was made whole by the
   recovery" is not supported as spoken: the captures show
   distress gone by mid-April and a *proposed* settlement
   valuing sixes at 115 (against a 125.83 peak print), not a
   recovery that made every holder whole. Recast to what the
   record supports (e.g. "the sixes themselves recovered —
   the fall was arrested, and by mid-April the distress had
   vanished") or waive explicitly with this finding named.
2. **00_PLAN.md section map — sentence ranges contradict the
   claim ledger (packet).** The plan's printed ranges
   (B4 E8_019–035, B5 E8_036–042, B6 E8_043–057, B7
   E8_058–072, B8 E8_073–079) disagree with the ledger's beat
   assignments (B4 …–034, B5 035–041, B6 042–054, B7 055–070,
   B8 071–079) at five boundaries, while the plan's word
   counts follow the ledger. On the plan's ranges The Break
   computes to 20.5% — outside the X6 flex; on the ledger's,
   18.8% — inside. Correct the plan's ranges (and its
   sentence counts for B4/B6/B7/B8) to the ledger's before
   lock, so the locked record does not certify a breach the
   draft does not commit. No narration change.

### ADVISORY (12)

3. **E8_027 decimals** — digit-by-digit spoken figures and
   the unexplained "notes and deposits" (see §4); a rounding
   recast is available at no evidentiary cost.
4. **E8_040 "at Christmas"** — the $706,000 specie figure is
   dated **December 29** in S3 (and S1's extract). "In late
   December" or "at year's end" is exact; "at Christmas" is
   four days loose.
5. **E8_051 "a letter secret for two centuries"** — S1's
   record is "not in the public domain until 2005": a private
   letter unpublished for 213 years, not a secret one. The
   flourish is defensible; the exact wording is available if
   wanted.
6. **E8_056 "The public paid first, and least"** — the
   $243,000 was an outlay that bought the government's own
   debt at 74.6¢ on the dollar, as the next sentence says;
   as a "paid" entry it is an expenditure, not a loss. The
   Ledger would be marginally more exact opening the column
   on the outlay and letting the discount line land as the
   public's near-miss. No figure changes.
7. **E8_033 scale line** — "barely five dozen New Yorkers
   were worth half that": Gordon's roster is 56 names (1828)
   worth at least $100,000. 56 is *not quite* five dozen, and
   the roster's 1828 date is not spoken. Declared as a
   rounding in the self-check; noted here so the acceptance
   is the review chain's, not only the builder's.
8. **C29 twenty-five failures** — Gordon only, uncorroborated
   in S1, and Gordon's own sequencing is compressed
   (recorded in the ledger). The narration's hedge ("were
   reported", undated) is the right handling; the شورا
   accepts it knowingly or the sentence is trimmed.
9. **C15 / C18 / C45 single-source basis** — partnership
   terms, the long/short double game, and the $3M estimate
   each rest on one source, all disclosed in the packet.
   E8_032 speaks the double game unhedged; it is Gordon's
   account and is attributed there in the ledger. Accept
   knowingly or add a spoken attribution.
10. **C35 "Sunday, March 25"** — the weekday is **true**
    (the reviewer verified it calendrically), but the
    packet's evidence is a Christie's lot description read
    via search-result text and not captured in `sources/`.
    Capture the page before lock for the record, or let the
    calendar verification stand as the basis.
11. **E8_001 / E8_028 length** — the draft's two longest
    sentences; listen to them first in the voice sample
    (see §4).
12. **C32 ledger wording** — the claim text prints Hamilton's
    "This foundation of Credit, you are sure is a good one"
    as one continuous quotation; S1 splits it around its
    attribution ("…Credit,' he reminded Seton, 'you are sure
    is a good one"). The narration does not quote it (it
    paraphrases), so this is ledger precision only.

## 7. Final verdict: **PASS WITH FIXES**

The spine, the structure, the quotations and every
load-bearing number but one survive independent checking;
the comparison's owned angle is honestly earned. Two
blocking items — one narration sentence (E8_060) and one
packet record (the plan's section map) — and twelve advisory
items stand between this draft and text lock.

**Blocking: 2 · Advisory: 12.**

The single weakest passage in the narration is E8_060:

> "Everyone who held his sixes was made whole by the recovery."

It is the one sentence that claims more than its evidence —
in the Ledger, the section where this channel's promise to
the listener is cashed.

*End of review.*
