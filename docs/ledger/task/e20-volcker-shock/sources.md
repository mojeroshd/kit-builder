# Sources — Episode 20: The Volcker Shock

All sources below were actually opened and read during this pass,
2026-12-12. "Primary" = the record itself; "authoritative
secondary" = institutional/scholarly treatment the claims file
relies on; "pointer" = used to find better sources, never the
authority for a figure. Preserved snapshots with provenance:
`research/sources/` (excerpt + `excerpt_offset` in the matching
`.provenance.json` for text sources; full snapshot + transcription
for binary PDF/XLSX). Full fetched responses: `research/sources/full/`.

Provenance verification (`scripts/source_fetch.py --verify`):
11 of 17 records VERIFY OK against the live source. The other 6
(BLS API ×4, Freddie Mac PMMS page, Wikisource radio address)
fail the response-hash audit on re-fetch because the served bytes
change between requests (BLS `responseTime` field; dynamic page
chrome) — their excerpts were verified verbatim at fetch time by
`source_fetch.py` itself, which refuses a non-verbatim excerpt,
and each provenance record carries the excerpt offset. This is
recorded honestly rather than claimed as a clean verify.

FRED/FRASER note: direct fetch of fred.stlouisfed.org and
fraser.stlouisfed.org timed out repeatedly in this pass (parallel
and sequential). Board H.15 and BLS API carry the same underlying
series and were bound instead. The one FRASER-only item (Saturday
Night Special nickname, C07) is flagged as a snapshot gap.

## Primary

1. **FOMC Record of Policy Actions, meeting held October 6, 1979**
   (Board of Governors, released Nov 23, 1979): reserve-supply
   shift, discount rate 11%→12%, 8% marginal reserve requirement
   on managed liabilities, dollar decline/gold highs context.
   https://www.federalreserve.gov/monetarypolicy/files/fomcropa19791006.pdf
   Snapshot: `research/sources/fed-fomc-record-1979-10-06.snapshot.pdf`
   + `.transcription.txt`. VERIFY OK.
2. **Board H.15 monthly data package** (federal funds effective
   RIFSPFF_N.M, prime RIFSPBLP_N.M, 3-month T-bill RIFSGFSM03_N.M,
   10-year Treasury RIFLGFCY10_N.M): funds peak 19.10% Jun 1981,
   prime monthly peak 20.50% Aug 1981, T-bill 15.51% Aug 1981,
   10-year 15.32% Sep 1981 → 10.54% Dec 1982, pivot 9.71%/9.20%
   Oct/Nov 1982.
   https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&series=d7e27b7b09a3a7feae95b9c61781fcd8&lastobs=1000&from=&to=&filetype=csv&label=include&layout=seriescolumn&type=package
   Excerpt: `research/sources/fed-h15-monthly.excerpt.txt`. VERIFY OK.
3. **BLS public API, CPI-U CUUR0000SA0, 1978-84 and 2025-26**:
   annual-average inflation 13.5% (1980) → 3.2% (1983),
   year-over-year peak 14.8% Mar 1980, Aug 1979 11.8%, Oct 1982
   5.1%, Nov 2026 3.7% year over year (derived from indexes).
   https://api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SA0?startyear=1978&endyear=1984
   Excerpts: `bls-cpi-1978-84.excerpt.txt`, `bls-cpi-2025-26.excerpt.txt`.
   Excerpt verbatim at fetch; live hash varies (responseTime).
4. **BLS public API, unemployment LNS14000000, 1978-84**: 10.8%
   Nov and Dec 1982; 6.0% Aug 1979.
   https://api.bls.gov/publicAPI/v2/timeseries/data/LNS14000000?startyear=1978&endyear=1984
   Excerpt: `bls-unrate-1978-84.excerpt.txt`. Same hash caveat.
5. **BLS public API, payrolls CES0000000001, 1978-84**: 91.601M
   Jul 1981 → 88.771M Dec 1982 (−2.830M derived).
   https://api.bls.gov/publicAPI/v2/timeseries/data/CES0000000001?startyear=1978&endyear=1984
   Excerpt: `bls-payems-1978-84.excerpt.txt`. Same hash caveat.
6. **Freddie Mac PMMS historical weekly file**: 18.63% week of
   Oct 9, 1981 (record since 1971), 1981 average 16.64%, latest
   7.23% Dec 10, 2026.
   https://www.freddiemac.com/pmms/docs/historicalweeklydata.xlsx
   Snapshot: `freddie-pmms-history.snapshot.xlsx` +
   `.transcription.txt`. VERIFY OK.
7. **Freddie Mac PMMS page**: 30-year FRM averaged 7.23% as of
   Dec 10, 2026 (7.21% prior week, 6.22% a year earlier).
   https://www.freddiemac.com/pmms
   Excerpt: `freddie-pmms-current.excerpt.txt`. Dynamic-page hash
   caveat as above.
8. **Census, New Privately Owned Housing Units Started, annual**:
   2,020.3k (1978), 1,062.2k (1982), 1,703.0k (1983).
   https://www2.census.gov/programs-surveys/nrc/tables/time-series/historical-nrc/startsan.pdf
   Snapshot: `census-housing-starts.snapshot.pdf` +
   `.transcription.txt`. VERIFY OK.
9. **Reagan Presidential Radio Address, June 18, 1983**:
   reappointment request, term expiring Aug 5.
   https://En.Wikisource.org/wiki/Presidential_Radio_Address_-_18_June_1983
   Excerpt: `reagan-radio-1983-06-18.excerpt.txt`. Dynamic-page
   hash caveat as above.

## Authoritative secondary

10. **Federal Reserve History, "Volcker's Announcement of
    Anti-Inflation Measures"**: Oct 6 meeting/press conference,
    protests (farmers, car-key coffins, homebuyer letters),
    congressional attacks, credibility/Great Moderation assessment.
    https://www.federalreservehistory.org/essays/anti-inflation-measures
    Excerpt: `fedhist-anti-inflation.excerpt.txt`. VERIFY OK.
11. **Federal Reserve History, "Recession of 1981-82"**: July
    1981–Nov 1982, tight-money trigger, credit controls Mar 1980,
    sector incidence (30%/90%, construction 22%, autos 24%).
    https://www.federalreservehistory.org/essays/recession-of-1981-82
    Excerpt: `fedhist-recession-1981-82.excerpt.txt`. VERIFY OK.
12. **Federal Reserve History, "Interest Rate Controls
    (Regulation Q)"**: small-saver discrimination, Carter "unfair
    to the small saver" May 1979, DIDMCA 1980 phase-out by 1986,
    Garn-St Germain 1982 market-rate accounts.
    https://www.federalreservehistory.org/essays/regulation-q
    Excerpt: `fedhist-regulation-q.excerpt.txt`. VERIFY OK.
13. **Federal Reserve History, "Money Market Mutual Funds"**:
    workaround to Regulation Q, 36 funds (1975) → 90 (1980).
    https://www.federalreservehistory.org/essays/money-market-mutual-funds
    Excerpt: `fedhist-money-market-funds.excerpt.txt`. VERIFY OK.
14. **SF Fed Economic Letter 2004-35, "October 6, 1979"** (Walsh):
    secret special meeting, funds-rate range widened to
    11.5–15.5%, two back-to-back recessions framing.
    https://www.frbsf.org/research-and-insights/publications/economic-letter/2004/12/october-6-1979/
    Excerpt: `frbsf-october-6-1979.excerpt.txt`. VERIFY OK.
15. **Calomiris, Hubbard & Stock, "The Farm Debt Crisis and
    Public Policy", Brookings Papers 2:1986**: real farmland
    −29% 1980-84, Nebraska half, three shocks, agricultural bank
    failures 7/32/68 (1983/84/85).
    https://www.brookings.edu/wp-content/uploads/1986/06/1986b_bpea_calomiris_hubbard_stock_friedman.pdf
    Snapshot: `brookings-farm-debt.snapshot.pdf` +
    `.transcription.txt`. VERIFY OK.
16. **Dallas Fed, "In memoriam: Paul A. Volcker" (Dec 9, 2019)**:
    sworn in Aug 6, 1979; served until Aug 11, 1987.
    https://www.dallasfed.org/news/releases/2019/191209volcker
    Excerpt: `dallasfed-volcker.excerpt.txt`. VERIFY OK.

## Pointer / gap

17. **SF Fed Economic Letter, Jan 18, 1980** ("Saturday night
    special" nickname) via FRASER fulltext — read in search,
    direct fetch timed out, NO snapshot bound (C07 gap).
    https://fraser.stlouisfed.org/title/economic-letter-federal-reserve-bank-san-francisco-4960/turbulent-profitable-517349/fulltext
18. **FRASER artifact record, "Wood 2x4 Mailed to Mr. Paul
    Volcker"** (Home Builders Association of Mississippi, circa
    1980) — pointer for C17; no count claimed.
    https://fraser.stlouisfed.org/title/wood-2x4-mailed-mr-paul-volcker-chairman-board-governors-860
