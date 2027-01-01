# E38 FTX — Fact-Lock (claims only, no script)

Checked 2026-12-30 against primary sources first: SEC / CFTC complaints, DOJ,
federal court filings, the FTX bankruptcy estate / Recovery Trust releases,
and investors' own statements. Reporting is used only where no primary release
exists, and is labelled as reporting. Every number below is also in
`claim-ledger.csv` with its source URL.

Locked packaging context (from `packaging.md`): title
"FTX Customers Were Offered 118%. He's in Prison", thumbnail "PAID BACK?".
The word **offered** is load-bearing — see the banned list.

## Banned / corrected inaccuracies (never state)

1. **"Customers got 118% back."** Wrong as a blanket past-tense claim.
   118% was the May 2024 plan *projection* for 98% of creditors **by number**
   (not by dollars); confirmation in Oct 2024 projected ~119% for that group.
   Actual cumulative distributions by 2026-07-31 were 105% for the main
   customer classes (5A/5B) and 120% for convenience claims. Always give
   date + class + denominator.
2. **"Customers got their coins/crypto back."** Claims were fixed in
   petition-date dollars (2022-11-11) and paid in cash. 1 BTC = a
   $16,871.63 claim, whatever BTC later did.
3. **"Customers were made whole / FTX was solvent after all."** >100% of a
   frozen 2022 dollar claim is not the same as return of the assets, and
   later asset appreciation does not undo the fraud. The Second Circuit
   affirmed Bankman-Fried's conviction on 2026-06-12.
4. **"Exactly $8B was stolen in one transfer."** Use "over $8 billion"
   (SEC/DOJ) for the customer-fund diversion, or "about $8.7 billion owed /
   misappropriated at the petition date" (Ray report) — different measures,
   do not merge them.
5. **"$65B was stolen."** ~$65B was Alameda's approximate borrowing
   limit / line capacity in the code, not an amount taken.
6. **"$11B forfeiture = customer losses."** The $11,020,000,000 forfeiture
   money judgment is a separate proceeds measure, jointly and severally
   owed by Bankman-Fried, Ellison, Wang and Singh. Never add it to the $8B.
7. **"$32B valuation = $32B in the bank."** It was a private-round paper
   valuation (Jan 2022), not cash, revenue, or customer assets.
8. **"Forbes proved he was worth $26.5B."** Forbes published an *estimate*
   ($22.5B in the Oct 2021 Forbes 400; later $26.5B), based largely on his
   illiquid FTX stake. Forbes did not audit FTX.
9. **"Sequoia/Temasek did no diligence."** They say they did extensive
   diligence (Temasek: ~8 months). The locked point is what it missed:
   the undisclosed Alameda privileges and commingling.
10. **"Anthropic's later value paid customers."** The estate sold the stake
    in 2024 for ~$1.34B gross. Later Anthropic valuations are hypothetical
    and are not recovery money.
11. **"All five insiders got the same charges/sentences."** Counts and
    sentences differ sharply (see §6). "Time served" (Wang, Singh) still
    means guilty plea + supervised release + forfeiture.
12. **"Salame was convicted of stealing customer funds."** His pleaded
    counts were unlawful political contributions / defrauding the FEC and
    operating an unlicensed money-transmitting business.
13. **Exact Solana sale total as court-proven.** Reports put the April 2024
    locked-SOL sale at 25–30M SOL at $64 (~$1.9B); treat as reported range,
    not a locked exact figure.

## 1. Structure and founding dates

- Alameda Research was founded around **October 2017** by Sam Bankman-Fried
  (90% owner) and Gary Wang (10%). SEC complaint ¶14.
  https://www.sec.gov/files/litigation/complaints/2023/comp25616.pdf
- FTX began operations around **May 2019**, founded by Bankman-Fried, Wang
  and Nishad Singh. SEC complaint ¶¶13, 19. (same URL)
- FTX US was founded around **January 2020**. SEC complaint ¶22. (same URL)
- Caroline Ellison became Alameda co-CEO around October 2021 and sole CEO
  around August 2022. SEC complaint ¶14. (same URL)

## 2. The $8B diversion and the "allow negative" mechanism

- From May 2019, FTX customers' fiat deposits went into **Alameda-controlled
  bank accounts** (including North Dimension Inc. accounts); Alameda
  commingled and spent the money. The liability was hidden in an internal
  `fiat@ftx.com` account. SEC complaint ¶¶34–42.
  https://www.sec.gov/files/litigation/complaints/2023/comp25616.pdf
- That Alameda liability amounted to **more than $8 billion** in FTX customer
  assets; in 2022 it was moved to an account tied to an individual with no
  apparent Alameda connection ("our Korean friend's account" in the CFTC
  complaint), partly to avoid interest and conceal the liability.
  SEC ¶¶34–42; CFTC complaint ¶¶55–61.
  https://www.cftc.gov/media/8226/enfsinghcomplaint022823/download
- In the code, Alameda's account carried an **"allow negative flag"** —
  it could trade/withdraw without sufficient assets — plus
  "can withdraw below borrow" functionality from 2019. Its borrowing limit
  was raised to approximately **$65 billion**; it was exempt from
  auto-liquidation (from around May 2020 per SEC) and had execution-timing
  privileges. No other customer had these privileges. CFTC ¶¶55–61.
- By mid-2022 the internal ledgers showed Alameda's fiat liability to FTX at
  approximately **$8 billion**, exceeding FTX's lifetime revenue. CFTC ¶¶55–61.
- The bankruptcy estate's Second Interim Report (John J. Ray III,
  **2023-06-26**, D.I. 1704) put it differently: as of the petition date
  FTX.com owed customers approximately **$8.7 billion**, over $6.4B of it
  fiat/stablecoin misappropriated; ~$7B in liquid assets had then been
  recovered.
  https://business.cch.com/srd/20230626_FTX_Ray_report.pdf
- DOJ at sentencing: Bankman-Fried stole **over $8 billion** of customers'
  money, defrauded FTX investors of more than **$1.7 billion** and Alameda
  lenders of more than **$1.3 billion**.
  https://www.justice.gov/usao-sdny/pr/samuel-bankman-fried-sentenced-25-years-prison

## 3. Collapse timeline (exact dates)

- **2022-11-02** — CoinDesk reports a leaked Alameda balance sheet dated
  2022-06-30: ~$14.6B assets, ~$8B liabilities ($7.4B loans), ~$5.8B FTT
  exposure ($3.66B unlocked FTT + $2.16B FTT collateral). Reported leaked
  document, not an audited balance sheet. CFTC complaint ¶62 records the
  article; CoinDesk follow-up:
  https://www.coindesk.com/business/2022/11/06/binance-sells-holdings-of-ftx-token-as-alameda-ceo-defends-firms-financial-condition
- **2022-11-06** — Binance's Changpeng Zhao announces liquidation of
  remaining FTT; Ellison says the balance sheet was a subset and Alameda
  held >$10B more in assets. (CoinDesk URL above.)
- **2022-11-07** — Bankman-Fried tweets "FTX is fine. Assets are fine"
  while, per the CFTC, the internal shortfall was already apparent. CFTC ¶70.
- **2022-11-08** — Binance/FTX sign a non-binding LOI for Binance to acquire
  FTX.com subject to full due diligence.
- **2022-11-09** — Binance walks away after corporate due diligence, citing
  reports of mishandled customer funds and alleged U.S. agency
  investigations. Binance timeline to UK Parliament:
  https://committees.parliament.uk/publications/31626/standard/pdf/
- **2022-11-11** — FTX Trading Ltd. files Chapter 11 in Delaware;
  Bankman-Fried resigns, John J. Ray III takes over. With the
  **2022-11-14** filings, 101 affiliated debtors, jointly administered as
  Case No. 22-11068. https://cases.ra.kroll.com/FTX/
- **2022-11-17** — Ray's first-day declaration (D.I. 24): "Never in my
  career have I seen such a complete failure of corporate controls and such
  a complete absence of trustworthy financial information as occurred here."
  (Official docket home: Kroll URL above.)
- **2022-12-12** — Bankman-Fried arrested in the Bahamas.
- **2022-12-19** — Ellison and Wang plead guilty and cooperate.
- **2022-12-21** — Bankman-Fried extradited to the U.S. (DOJ announced
  2022-12-22).
  https://www.justice.gov/usao-sdny/pr/united-states-attorney-announces-extradition-ftx-founder-samuel-bankman-fried-united

## 4. Bankruptcy valuation, the 118%, and actual recovery

- **Petition date 2022-11-11** fixed claim values in dollars. Court-approved
  Digital Assets Conversion Table prices include **BTC $16,871.63**,
  **ETH $1,258.84**, **SOL $16.2471144** (~$16.25).
  https://fingfx.thomsonreuters.com/gfx/legaldocs/xmvjroddevr/FTX Digital Asset Conversion Table.pdf
- Customer claims carry **9.0% post-petition "Consensus Rate" interest** to
  the extent funds are available — that is how recoveries can exceed 100%
  of the frozen claim. Convenience claims are allowed claims of **$50,000
  or less** (or larger claims elected down to $50,000).
- **2024-05-07 plan filing:** 98% of creditors (by number) projected to
  receive at least / approximately **118%** of allowed claims in cash
  within 60 days of effectiveness, subject to KYC and court approval;
  forecast distributable value **$14.5B–$16.3B**.
  https://www.prnewswire.com/news-releases/ftx-files-consensus-based-plan-of-reorganization-302138948.html
- **2024-10-07 confirmation:** court confirms the plan; 98% of creditors by
  number projected at approximately **119%**; projected distributable value
  **$14.7B–$16.5B**.
  https://www.prnewswire.com/news-releases/ftx-receives-us-bankruptcy-court-confirmation-of-its-plan-of-reorganization-302269152.html
- **Plan effective date: 2025-01-03.** First distribution **2025-02-18**
  (convenience classes only).
- **Actual by the fifth distribution (commenced 2026-07-31, ~$900M):**
  Class 5A (Dotcom customers) **105% cumulative**, Class 5B (U.S. customers)
  **105% cumulative**, Classes 6A/6B 103%, Class 7 convenience **120%
  cumulative** — all of allowed petition-date dollar claims, for eligible
  (allowed + KYC/tax/onboarded) claimants.
  https://www.prnewswire.com/news-releases/ftx-announces-fifth-distribution-of-approximately-900-million-to-creditors-on-july-31-2026-302828726.html
- Derived arithmetic (label as arithmetic, not a quote): a 1-BTC claim is
  $16,871.63; 105% = **$17,715.21**; 118% = **$19,908.52**;
  119% = **$20,077.24**; 120% = **$20,245.96**.
- Recovery came from monetizing estate assets (venture stakes, tokens,
  litigation/settlements, seized/cooperator assets), not from restarting
  FTX. Robinhood example: **55,273,469 shares** formerly held by Emergent
  Fidelity Technologies were bought back from the U.S. Marshals Service for
  **$605,694,411.59** (~$10.96/share), completed **2023-08-31** — a
  government-seizure/forfeiture track, do not double-count with estate sales.
  https://robinhood.com:443/newsroom/robinhood-announces-purchase-of-shares-previously-owned-by-emergent-fidelity-technologies/

## 5. Anthropic stake

- **2021-10-05:** Alameda Research Ventures / Clifton Bay paid
  **$500,000,000** under an M-SAFE; converted **2022-05-13** into
  **44,539,240 Series B preferred shares** (~13.56% fully diluted then;
  ~7.84% by Jan 2024 after dilution). Anthropic had announced a **$580M
  Series B** on 2022-04-29 led by Bankman-Fried. Bankruptcy motion D.I. 6952
  (filed 2024-02-03).
- **First estate sale (Mar 2024):** 29,465,891 shares for **$884,109,327**
  to 24 purchasers (largest: ATIC Third International, 16,664,167 shares /
  $499,999,999). Purchaser schedule D.I. 10348-1:
  https://ia601406.us.archive.org/2/items/gov.uscourts.deb.188450/gov.uscourts.deb.188450.10348.1.pdf
- **Second estate sale (May–Jun 2024):** 15,073,349 shares for
  **$452,268,300** to 21 purchasers (largest: G Squared VI Holdco,
  4,499,325 shares / $134,999,997). Schedule D.I. 16380-1:
  https://ia801406.us.archive.org/2/items/gov.uscourts.deb.188450/gov.uscourts.deb.188450.16380.1.pdf
- Combined gross: **$1,336,377,627** (~$1.34B, ~2.67× the $500M cost,
  before costs/taxes/fees) — arithmetic from the two schedules.
- Guardrails: the **bankruptcy estate** sold the stake in 2024, not
  Bankman-Fried personally; nothing here alleges wrongdoing by Anthropic.

## 6. Criminal sentences (all Judge Lewis A. Kaplan, S.D.N.Y.)

- **Sam Bankman-Fried** — convicted **2023-11-02** on 7 counts (2× wire
  fraud, 2× conspiracy to commit wire fraud, conspiracy to commit
  securities fraud, conspiracy to commit commodities fraud, conspiracy to
  commit money laundering). Sentenced **2024-03-28**: **25 years prison**,
  3 years supervised release, **$11,020,000,000 forfeiture**; the court
  authorized using forfeiture recoveries to compensate victims.
  https://www.justice.gov/usao-sdny/pr/samuel-bankman-fried-sentenced-25-years-prison
  Statutory maximum (DOJ conviction statement, 2023-11-02): 2× wire fraud
  conspiracy + 2× wire fraud + 1× money-laundering conspiracy, each max
  **20 years**; securities-fraud conspiracy + commodities-fraud conspiracy,
  each max **5 years** (conspiracy counts, not the 25-year substantive
  maxima). DOJ states no total; sum of per-count maxima = **110 years**
  (5×20 + 2×5). Any 150-year figure is wrong — do not use.
  https://www.justice.gov/usao-sdny/pr/statement-us-attorney-damian-williams-conviction-samuel-bankman-fried
  Second Circuit **affirmed 2026-06-12** (No. 24-961-cr):
  https://ww3.ca2.uscourts.gov/decisions/OPN/24-961_opn.pdf
- **Caroline Ellison** — pleaded guilty 2022-12-19 (7 counts, cooperated).
  Sentenced **2024-09-24**: **24 months prison**, 3 years supervised
  release, $11,020,000,000 forfeiture (jointly and severally). Sentence
  terms confirmed in the CFTC consent order reciting criminal judgment
  ECF No. 520: https://online.gibsondunn.com/e/20eivo4fffvc8g
  Date/reporting: https://www.coindesk.com/policy/2024/09/24/ex-alameda-research-ceo-caroline-ellison-sentenced-to-two-years-in-prison-for-her-role-in-ftx-fraud
- **Gary Wang** — pleaded guilty 2022-12-19 (4 counts, cooperated).
  Sentenced **2024-11-20**: **time served**, 3 years supervised release,
  $11,020,000,000 forfeiture (jointly and severally). Terms recited in CFTC
  consent order (criminal judgment ECF No. 541):
  https://online.gibsondunn.com/e/30kslnrnlpvmria
- **Nishad Singh** — pleaded guilty **2023-02-28** (6 counts, cooperated).
  Sentenced **2024-10-30**: **time served**, 3 years supervised release,
  ~$11B forfeiture (jointly and severally, same $11.02B judgment structure).
  Court filing: https://ia601504.us.archive.org/4/items/gov.uscourts.nysd.591465/gov.uscourts.nysd.591465.548.0.pdf
- **Ryan Salame** — pleaded guilty Sep 2023 to conspiracy to make unlawful
  political contributions/defraud the FEC and conspiracy to operate an
  unlicensed money-transmitting business. Sentenced **2024-05-28**:
  **90 months (7.5 years) prison**, 3 years supervised release,
  $6,000,000 forfeiture, $5,593,177.91 restitution, $500,200 fine +
  assessment. His court declaration:
  https://storage.courtlistener.com/recap/gov.uscourts.nysd.627044/gov.uscourts.nysd.627044.40.7_1.pdf

## 7. VC money, Forbes, and due diligence

- FTX raised **more than $1.8B** from equity investors, including about
  **$1.1B from ~90 U.S.-based investors** (SEC complaint).
  https://www.sec.gov/files/litigation/complaints/2023/comp25616.pdf
- **2022-01-31 Series C:** $400M at a **$32B valuation** (Temasek, Paradigm,
  Ontario Teachers', NEA, IVP, SoftBank Vision Fund 2, Lightspeed,
  Steadview, Tiger Global, Insight); FTX US Series A valued FTX US at $8B.
  https://www.prnewswire.com/news-releases/ftx-trading-ltd-closes-400m-series-c-round-301471084.html
- Investors were allegedly told Alameda had no special privileges, customer
  assets were safe, and risk controls were sophisticated; audited financials
  omitted Alameda's undocumented line of credit. SEC complaint ¶¶47–54.
- **Sequoia:** invested **$213.5M** ($150M Global Growth Fund III + $63.5M
  Global Equities), marked to **$0** in Nov 2022; its letter claimed a
  "rigorous due diligence process" and cited ~$1B 2021 revenue / >$250M
  operating income (attribute those figures to Sequoia/FTX, not as audited
  truth). https://cointelegraph.com/news/sequoia-capital-marks-down-entire-214m-ftx-stake-to-zero
- **Temasek:** **US$210M** for ~1% of FTX International + **US$65M** for
  ~1.5% of FTX US = **US$275M** (Oct 2021–Jan 2022); due diligence ~**8
  months (Feb–Oct 2021)** incl. audited financials showing profitability;
  full write-down. https://www.temasek.com.sg/en/news-and-resources/news-room/statements/2022/statement-FTX
- **Ontario Teachers':** **US$75M** (Oct 2021) + **US$20M** follow-on
  (Jan 2022) = **US$95M**, written to zero; 0.4% / 0.5% stakes, <0.05% of
  net assets. https://www.otpp.com/en-ca/about-us/news-and-insights/2022/ontario-teachers--statement-on-ftx/
- **Paradigm:** reported **$278M** invested, marked to zero Nov 2022
  (reporting/trial testimony, not a Paradigm filing).
  https://www.theblock.co/news/business/2022-11-12-paradigm-marks-down-ftx-investment-to-zero-sources-186449
- **SoftBank Vision Fund 2:** **$97M** FTX investment, fully written off
  (SoftBank investor Q&A; do not round to $100M).
  https://group.SoftBank/media/Project/sbg/sbg/pdf/ir/presentations/2022/earnings-investor-call_q3fy2022_01_en.pdf
- **Forbes:** Bankman-Fried debuted **No. 32 on the Forbes 400 (Oct 2021)**
  with an estimated **$22.5B** (snapshot 2021-09-03), one of five covers;
  after the $25B-valuation round Forbes' estimate rose to **$26.5B**.
  Estimate, not verified cash; Forbes did not audit FTX.
  https://www.nasdaq.com/press-release/forbes-releases-40th-annual-forbes-400-ranking-of-the-richest-americans-2021-10-05

## Source-quality notes

- Allegations vs findings: SEC/CFTC complaints are allegations as filed;
  the core customer-fund fraud was later established by Bankman-Fried's
  jury conviction (affirmed 2026) and the insiders' guilty pleas.
- Ellison/Wang/Singh have no DOJ sentencing release; terms above rest on
  court-filed consent orders reciting the criminal judgments plus
  contemporaneous reporting for dates.
- The 118%/119% figures are projections; 105%/120% are actual cumulative
  distributions as of 2026-07-31. Later distributions will change the
  actuals — re-check before locking narration numbers.
