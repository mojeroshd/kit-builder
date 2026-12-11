# E19 Greenbacks — station 2 competitor audit (2026-12-11)

Exact target query: **`what were greenbacks`** (station 1 evidence in
`demand/`, summary in `demand/demand-summary.md`).

Selection: 8 long-form competitors — the relevant top of the exact
query from the 2026-12-11 gate1 outlier + topic-check returns, plus
Legends & Ledgers `QWkVZDHq-64` (the direct who-bears-loss competitor
from the 2026-12-10 growth intel; it did **not** appear in today's
search returns, which are dominated by Shorts and title-clones) and
`EPr09qdoj4s`, a title-clone of the leader, kept to document the clone
field. No three-video cap (M1). Stats refreshed 2026-12-11 via
videos.list + channels.list on the quota transport
(`comparison/competitor-stats-2026-12-11.json`, 2 quota units).
Transcripts: `comparison/transcripts/` (typed SHA-256 manifest,
origin `agent_fetched`, method yt-dlp captions) — 7 of 8 obtained;
`EPr09qdoj4s` has no captions (recorded in
`comparison/transcripts/EPr09qdoj4s.no-captions.json`, spoken content
unverified, description never substituted). Comments:
`comparison/comments/<video_id>/comments.json` per competitor via
`scripts/comment_mining.py` (commentThreads.list, order=relevance,
limit 50, 1 quota unit each; the leader's file was cache-served at
0 units) — 101 comments preserved in total.

## Competitor table

| # | Video | Channel | Views | Subs | Published | Length | Transcript | Comments kept |
|---|---|---|---:|---:|---|---:|---|---:|
| 1 | America Had No National Currency Until 1863 — So What Were People Paying With? (`JdbHktGgztY`) | How America Worked | 387,876 | 6,700 | 2026-10-12 | 32:06 | 5,627 words | 50 (of 444) |
| 2 | The Greenback Controversy and Panic of 1873 (HOM 27-A) (`yrw8hqQTTtA`) | Professor Barth | 15,735 | 15,400 | 2020-11-02 | 21:40 | 2,934 words | 21 (of 47) |
| 3 | Financing the Civil War: Greenbacks and the National Bank Act (`aXYmBDHC1b8`) | Dollars & Debt: The Story of Money | 13,422 | 3,620 | 2021-09-04 | 14:37 | 1,981 words | 16 (of 75) |
| 4 | How Lincoln Financed the Civil War—and Remade American Money (`DAj5KiPOh2E`) | HPB EMOTIONAL RAP | 3,701 | 697 | 2026-08-05 | 26:15 | 4,517 words | 7 (of 12) |
| 5 | America Had No National Currency Until 1863 — So What Were People Really Paying With? (`EPr09qdoj4s`, clone) | Hidden Economic History | 640 | 48 | 2026-11-09 | 10:08 | **no captions** | 2 (of 2) |
| 6 | He Put His Own Face on America's Money \| The Civil War Greenback (`QWkVZDHq-64`) | Legends & Ledgers | 180 | 28 | 2026-11-12 | 20:21 | 3,359 words | 1 (of 1) |
| 7 | Greenbacks: How Lincoln Paid for the Civil War With Paper Money (`mcnSl80y_Bk`) | The Money Vault | 92 | 19 | 2026-11-28 | 26:49 | 3,051 words | 4 (of 5) |
| 8 | Greenbacks: Lincoln's Paper Money Gamble, and What It Did to Gold (`DawbL3gTHMA`) | Jeff & Sarah Reed - Gold IRA Blueprint | 25 | 1,330 | 2026-11-16 | 9:04 | 1,521 words | 0 (of 0) |

Field shape: one breakout adjacent video (58 views/subscriber, but
greenbacks are only its final act — 8 mentions in 5,627 words), two
older mid-size explainers, then a long tail of near-zero-view 2026
uploads. The craft leader (Legends & Ledgers, 180 views) and the
audience leader are different videos; nobody in the field combines
both. Median competitor length ≈ 21 min — a tight ~10 min film is
shorter than 7 of 8.

What each actually covers (from transcripts, not titles):

1. **How America Worked** — pre-1863 chaos (wildcat notes, counterfeit
   detectors, Spanish silver) as a scene-led story; greenbacks arrive
   late ("nearly 450 million issued", 1864 low "100 paper dollars
   bought about 39 dollars of gold"). No customs/interest mechanics,
   no wages/prices incidence.
2. **Professor Barth** — lecture on the post-war greenback
   controversy, resumption fight, Knox v. Lee, Panic of 1873;
   depreciation/discount discussed, wartime emission mechanics thin.
3. **Dollars & Debt** — Chase's 1861 borrowing crisis, suspension,
   greenbacks + National Banking Acts, Hepburn/Knox, creditor squeeze
   to resumption. No gold-premium path, no customs door.
4. **HPB** — systems correction: borrowing ≈2/3, taxes ≈1/5, money
   creation the smaller share (no source named for the split);
   distribution/creditor-debtor framing; gold above $40/oz in 1864.
   Customs mentioned only as tax administration, not the gold door.
5. **Clone** — unverified (no captions); 2 comments, both the
   channel's own title restated.
6. **Legends & Ledgers** — the strongest direct competitor: one-note
   device (Chase's $1), Legal Tender Act two gold doors
   (customs + bond interest in gold), Spinner's women cutters, Gold
   Room, July 1864 low ("$100 in gold cost more than $250 in
   greenbacks"; private's $16 ≈ $6 gold), Mitchell vs Kessel–Alchian
   on real wages, Jay Cooke, Confederate contrast, Hepburn,
   $347M frozen 1878, 1879 non-run ($11.5M redeemed), who-bore-loss
   ending. 20:21 for what is our ~10 min slot.
7. **The Money Vault** — cleanest mechanics explainer: demand notes,
   two exceptions stated exactly, fractional/postage currency,
   premium path 113 (1862) → ~200 (1864) → 285 on 11 July 1864,
   cost of living +~3/4, private $13→$16, resumption. 92 views.
8. **Gold IRA Blueprint** — commercial gold-channel explainer:
   demand notes hoarded for customs, $450M "pumped in", premium
   100 → 129 (Dec 1862) → 258 (summer 1864), Greenback Party,
   present-day fiat moral. No incidence ledger.

## Gap table (covered / missed / our primary-source angle)

Verified against the transcripts above. This corrects the
2026-12-10 growth-plan gap row where the transcripts contradict it:
the two-doors mechanics and qualitative incidence are **not** missed
by the field — Legends & Ledgers and The Money Vault both cover
them. What is missed is reconciliation and primary-source density.

| Topic | Covered by field | Missed / weak | Our primary-source angle |
|---|---|---|---|
| Legal Tender Act + two gold doors (customs, bond interest) | Legends, Money Vault state it exactly; Gold IRA via demand notes | Leader, Barth, Dollars & Debt omit or blur it; nobody shows the statute's exception text or sizes the two gold flows (customs receipts vs interest paid, by year) | Statute page on screen with the two exceptions highlighted; Treasury figures for customs gold in vs interest gold out — the doors as amounts, not metaphor |
| Gold-premium path / 1864 low | Everyone gives a number | **The numbers disagree and nobody reconciles them:** ~39¢ (leader), 258 (Gold IRA), 285 on 11 July 1864 (Money Vault), ">250" (Legends), gold >$40/oz (HPB) | One sourced premium series (daily/monthly, named source) charted counting to the July 1864 peak; state which quotation (close/intraday, which market) the peak is |
| Emission totals | "$450M" (leader "issued", Gold IRA "pumped in"), "$347M outstanding 1878" (Legends) | Nobody reconciles authorised vs issued vs outstanding, or dates each figure | Emission ledger: three $150M authorisations → peak outstanding → 1878 freeze figure, each from Treasury/statute record |
| Wages vs prices incidence | Legends (Mitchell basket $100→~$200, Kessel–Alchian dispute, private $16≈$6 gold), Money Vault (+~3/4 cost of living, $13→$16) | No same-date wage/price pair from a named primary series; soldier, wage-earner, farmer, creditor never in one ledger | One $100 payment in July 1864 through four hands (soldier, wage-earner, farmer, bondholder) with dated wage + price figures |
| War-finance shares | HPB: borrowing ≈2/3, taxes ≈1/5 | No source, no denominator, no period named | Financing shares with denominator + source (Treasury receipts by source, stated years) |
| Demand notes vs U.S. Notes; fractional currency | Money Vault, Gold IRA (demand notes); Money Vault (fractional) | Leader omits demand notes entirely — its own commenters correct this twice; tax-receivability of greenbacks vs customs exception explained by nobody clearly | Demand-note → greenback succession on the notes themselves; "legal tender for all debts except…" read off the document |
| Resumption 1879, who gained | Legends ($11.5M redeemed, non-run), Barth (controversy), Dollars & Debt (creditor squeeze) | Who gained at resumption is asserted, never quantified (debtor/creditor/farmer balance sheets) | Resumption ledger: what a dollar of 1864 debt cost to repay in 1879 dollars, by holder type |
| Confederate contrast | Legends (90-fold prices), Money Vault, Dollars & Debt | Fine as contrast; audience explicitly asks for more (see comments) — chain, don't duplicate | One quantified contrast line; full Confederate finance is a sequel/Short, per comment demand |
| U.S. Notes ≠ today's Federal Reserve notes | Nobody | Field lets viewers conflate them (growth intel noted on-screen conflation) | One explicit distinction beat with both notes on screen |
| Regional discount / greenbacks outside the North | Nobody | Absent everywhere | Only if primary evidence is found at research station; otherwise omit, do not assert |

## Audience wants (from 101 preserved comments)

- **Corrections to the leader's premise** (its 50 top comments):
  coins existed (Mint 1792, Spanish silver legal tender to 1857 —
  138 likes, 21 replies; "title is misleading, we had coins" 2 likes);
  demand notes of 1861/62 omitted (8 likes and 1 like, two separate
  commenters); legal/constitutional history wanted — McCulloch,
  Hepburn, Knox, Juilliard (4 likes); map errors (West Virginia,
  Canada, Lima–London route).
- **Explicit next-video requests:** Confederate engraving/finance
  collapse ("almost completely ignored by most historians", 36 likes
  on the leader; also asked on Dollars & Debt); Bank of England's
  position on the greenback (Barth); book talks (Barth).
- **Mechanism questions nobody answered:** arbitrage — borrow in
  national bank notes, repay in discounted greenbacks, pocket the
  difference: what stops it? (Barth, 3 likes); obscure National Banks
  chartered in seceded states (Dollars & Debt, 8 likes, 7 replies).
- **AI-production backlash on the leader:** "another script written
  by ChatGPT" (34 likes), AI voiceover phasing (32 likes) — the
  breakout video's audience is actively discounting synthetic
  narration/scripts. Document-on-screen density and a consistent
  human-feeling narration are a real differentiator here, not a
  nicety.
- **Present-day frame is loud but split:** gold-is-money maxims
  (52 + 36 likes), fiat-debasement framing (49 likes), MMT
  tax-receivability (4 likes), stablecoin parallels — serve the
  mechanism, never take the partisan moral either way.
- Tail competitors have almost no comment evidence (Legends 1,
  clone 2, Money Vault 4, Gold IRA 0) — absence recorded as the
  finding: distribution, not content, is what the tail lacks.

## Title concepts (query-first, 3)

1. "What Were Greenbacks? The $100 That Bought $39 in Gold"
   (figure from the leader's claim — must be verified/reconciled at
   research station before use; if the sourced peak differs, the
   sourced number replaces it)
2. "What Were Greenbacks? Lincoln's Paper Dollars and Who Paid"
3. "What Were Greenbacks? Paper for Wages, Gold for Customs"

## Thumbnail concepts (3; Flow build by coordinator later)

1. Text: **"$100 = $39"** — an 1862 greenback note (Chase $1, green
   back visible) beside a small stack of gold coins, the note
   oversized, gold shrunken. Image idea: period note + gold coins,
   hard contrast, no faces.
2. Text: **"NO GOLD BEHIND IT"** — Lincoln-era Treasury scene, a
   printing press sheet of greenbacks rolling out, empty vault door
   behind. Image idea: press + green sheet as the hero object.
3. Text: **"TWO DOORS"** — split frame: left a soldier/worker paid in
   green paper, right a customs house / bondholder paid in gold
   coin. Image idea: paper left, gold right, one vertical divide.

Every Flow prompt must contain "YouTube Thumbnail" (standing rule);
concepts only here — no image build in this station-2 evidence pass.

## Angle candidates for شورا (ranked)

1. **Incidence ledger** — one $100 payment in July 1864 through four
   hands (soldier, wage-earner, farmer, bondholder), premium chart
   counting to the sourced peak, emission totals reconciled.
   Hook: "In July 1864, a hundred paper dollars bought about
   thirty-nine dollars of gold. Who pocketed the other sixty-one?"
   (peak figure to be fixed from the primary series at research.)
2. **Two doors, sized** — the Legal Tender Act's two gold exceptions
   as amounts: customs gold in, interest gold out, paper for
   everything else; why that design kept the government able to
   borrow. Hook: "The law made paper good for your rent — and
   useless at the customs house. That was the point."
3. **The numbers nobody reconciles** — $450M authorised vs $347M
   outstanding, five different 1864 lows in the field, financing
   shares with a denominator; a document-led audit of the standard
   story. Hook: "Every video about greenbacks gives you a different
   number for the day the dollar hit bottom. Here is the record."

Recommendation: angle 1 as spine, angle 2's statute beat inside it,
angle 3's reconciliations as the figure discipline — that combination
is exactly what the field (including Legends & Ledgers at twice our
length) does not do: same who-bears-loss question, answered with a
reconciled ledger and the documents on screen, in ~10 minutes.

## Evidence index (for comparison_evidence binding)

Packet-relative (packet = `docs/ledger/task/e19-greenbacks/`):

- Stats: `comparison/competitor-stats-2026-12-11.json`
  sha256 `3a54aab1f40e9eb121946677bd0a7ed9d8af7b0eae494dda7150aeb8770d9829`
- Transcripts manifest: `comparison/transcripts/manifest.json`
  sha256 `ebddfd13fb9ac55fda7fb60dcb8e81e2e63f7658fbf03d9bec41476baa3c2a68`
  (7 items, each typed transcript / agent_fetched / yt-dlp captions /
  2026-12-11 / SHA-256 of preserved bytes)
- No-captions: `comparison/transcripts/EPr09qdoj4s.no-captions.json`
  (method, date, exact failure detail inside)
- Comments (route: commentThreads.list; count = preserved rows):
  - `JdbHktGgztY` 50 — `comparison/comments/JdbHktGgztY/comments.json`
    sha256 `d8b8daf37c69025a02af1fafde861247f1615b3bfb37c2b456be8a44c6b8ffd4`
  - `yrw8hqQTTtA` 21 — `comparison/comments/yrw8hqQTTtA/comments.json`
    sha256 `7af2ed6854f04f7106d7034b819ebc414805ff3ed79be4c4c9ddd06025f725dc`
  - `aXYmBDHC1b8` 16 — `comparison/comments/aXYmBDHC1b8/comments.json`
    sha256 `cb0dc71af39d4beb0990add020a5631fcf7f0349be7e63660a961ed4026db4c5`
  - `DAj5KiPOh2E` 7 — `comparison/comments/DAj5KiPOh2E/comments.json`
    sha256 `9175bf683384387ccd280037fb668d2073e2d0ac511176968c162ee4ae4caa5c`
  - `EPr09qdoj4s` 2 — `comparison/comments/EPr09qdoj4s/comments.json`
    sha256 `898ff54781afcfac8e7077216dbbe44c22662b8192885b39398c6743d2c68870`
  - `QWkVZDHq-64` 1 — `comparison/comments/QWkVZDHq-64/comments.json`
    sha256 `5fa91dfd478ac4ab306ae8aef6d9afe1cfe37c66144aec740728eb7b31bc8c7a`
  - `mcnSl80y_Bk` 4 — `comparison/comments/mcnSl80y_Bk/comments.json`
    sha256 `d442ed43e0f634f92bbb1a39e6cca4a9b96a2de6f98ea11c484111803610d976`
  - `DawbL3gTHMA` 0 — `comparison/comments/DawbL3gTHMA/comments.json`
    sha256 `179f4ad37d567f3159a0e9fee62862f0cafbd2d7cdbebb4bb762dd3a635c3130`
    (zero comments recorded honestly over an empty list)
