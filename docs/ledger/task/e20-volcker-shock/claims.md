# Research Verification — Episode 20: The Volcker Shock

Method: every load-bearing claim checked 2026-12-12 against a named
source actually opened in this pass — the FOMC Record of Policy
Actions for 6 October 1979 (Board), Federal Reserve History essays
(anti-inflation measures, recession of 1981-82, Regulation Q, money
market mutual funds), Board H.15 monthly data package, BLS public API
(CPI-U CUUR0000SA0, unemployment LNS14000000, payrolls
CES0000000001), Freddie Mac PMMS page and historical weekly file,
Census housing-starts annual table, Calomiris/Hubbard/Stock
(Brookings Papers 1986) on the farm debt crisis, Dallas Fed Volcker
memorial, SF Fed Economic Letter 2004-35, and Reagan's 18 June 1983
radio address. Provenance snapshots (excerpt + offset, or full
snapshot + transcription for binary files) are preserved in
`research/sources/`; each claim in `claim-ledger.csv` names its
source. FRED/FRASER direct fetch timed out repeatedly in this pass,
so FRED series values were cross-read through the Board H.15 package
(same underlying Board series) and BLS API instead of binding a
FRED snapshot that could not be fetched.

**Headline counts: 34 numbered claims — 15 CONFIRMED, 13 CORRECTED,
6 REMOVED — plus a banned list of 8. Angle: present-day hook
(mortgage above seven percent, inflation fear today) against
1979-82; incidence ledger — homebuyers, builders, workers and
farmers paid first and longest; capped savers paid quietly; old
fixed-rate borrowers, market-rate savers and peak bond buyers
gained.**

Spelled-out narration forms for every figure are collected in §4.

---

## 1. WRONG, CONTESTED, OR MORE COMPLICATED — read this first

**W-1. "Fed funds hit 20% in 1981" is not the monthly record.**
Board H.15 monthly average peaked at 19.10% in June 1981 (19.08%
January 1981). Twenty percent belongs to target/range and daily
spike language of late 1980; the narration states the monthly
record and never "twenty percent" for the funds rate (C08, C29
removed). The prime rate is stated the same way: monthly average
peak 20.50% August 1981; the familiar daily 21.5% figure was not
bound to a fetched daily/weekly source in this pass and is removed
(C09, C34), not asserted false.

**W-2. 13.5% and 3.2% are annual averages, not peaks or endpoints.**
CPI-U annual-average inflation: 11.3% (1979), 13.5% (1980), 10.3%
(1981), 3.2% (1983), derived from BLS monthly indexes. The
year-over-year peak was 14.8% in March 1980. December-to-December
gives different numbers again (13.3% in 1979, 12.5% in 1980, 3.8%
in 1982 and 1983). Narration names the measure every time (C12,
C30 removed). Fed History's "inflation peaked at 11.6 percent in
March 1980" is a PCE-flavoured figure and is not used.

**W-3. Unemployment 10.8% was November AND December 1982** (BLS
LNS14000000), the post-war apex in Fed History's wording. The
brief's "December 1982" alone is corrected (C13).

**W-4. It was not one straight squeeze.** April 1980 funds averaged
17.61%, Carter's March 1980 credit controls precipitated a sharp
recession, the Fed eased (funds 9.03% July 1980), then retightened
to the June 1981 peak. Two recessions: 1980 and July 1981–November
1982 (C15). Any "Volcker raised rates and held them" single-line
version is banned.

**W-5. The farm bill lagged the rate shock by years.** Real
farmland −29% is 1980→1984; agricultural bank failures peak in
1985 (68), after disinflation. Causes in Brookings are threefold —
foreign output, overvalued dollar, high US rates — not rates alone
(C19). The circulating "300,000 farmers defaulted / Iowa −60%"
figures were not verified in a fetched authoritative source and
are removed (C31).

**W-6. Savers split; "savers gained" alone is false.** Capped
passbook savers lost to double-digit inflation; movers into money
market funds/T-bills (15.51% monthly average, Aug 1981) gained.
Ceilings phased out from 1980 (DIDMCA, converging by 1986) and
market-rate deposit accounts arrived 1982 (C20, C21). The exact
5.25%/5.5% passbook ceilings were not bound to a fetched
authoritative snapshot in this pass and are not stated.

**W-7. Nickname provenance gap.** "Saturday Night Special" is in
the SF Fed Economic Letter of 18 January 1980 (read via FRASER
fulltext in search); direct FRASER fetch timed out, so no
`source_fetch.py` snapshot is bound for C07. No figure rests on it.
Re-fetch before text lock if the seal requires a bound snapshot for
every claim.

**W-8. Present-day figures are dated, not timeless.** Mortgage
7.23% is the PMMS week of 10 December 2026; CPI 3.7% is November
2026 year over year. Narration dates both ("as this episode is
made, in December twenty twenty-six"). If publication slips
materially, re-check or soften to "above seven percent".

## 2. Claim-by-claim (summary; full ledger in claim-ledger.csv)

Confirmed (15): C01 present mortgage, C02 present CPI, C03
Volcker dates, C05 Oct 6 shift, C06 discount/managed liabilities,
C10 mortgage peak, C11 payment arithmetic, C14 payroll fall, C16
housing starts, C18 sector incidence, C20 saver ceilings/phase-out,
C21 saver escape, C22 bond peak/fall, C25 pivot, C26 reappointment.

Corrected (13): C04 inherited-inflation measure, C07 nickname
provenance, C08 funds peak, C09 prime peak, C12 inflation labels,
C13 unemployment months, C15 two recessions, C17 protests (no
counts), C19 farm timing/causes, C23 thrift squeeze qualitative,
C24 dollar both ways, C27 credibility narrowed, C28 intent wording.

Removed (6): C29 funds "20% June 1981", C30 inflation "peaked
13.5%", C31 300k farmers/Iowa −60%, C32 Volcker alone, C33 gold
$850/death-threat exact forms, C34 prime exactly 21.5% Dec 1980
(unbound in this pass).

Derived figures (arithmetic shown): payment $1,559 vs $681 on
$100,000/30yr at 18.63%/7.23% (ratio 2.29); starts −47.4%
1978→1982; payrolls −2.830M Jul 1981→Dec 1982; CPI annual averages
and year-over-year from BLS monthly indexes; Nov 2026 CPI +3.68%
→ 3.7%.

## 3. Banned list (machine form in banned-claims.json)

B1 funds rate "twenty percent" as the June 1981/monthly peak.
B2 inflation "peaked at thirteen point five".
B3 prime "twenty-one point five" exact daily form (unbound).
B4 "three hundred thousand farmers" / Iowa sixty percent land fall.
B5 Volcker "single-handedly" / alone raised rates.
B6 gold "eight hundred and fifty" / death threats / bodyguard.
B7 "deliberately caused a recession" as the goal.
B8 passbook ceiling exact "five point two five" (unbound here).

## 4. Spelled-out narration forms (bind ledger values)

seven point two three percent (7.23); three point seven percent
(3.7); eighteen point six three percent (18.63); one hundred
thousand dollars ($100,000); one thousand five hundred and
fifty-nine dollars ($1,559); six hundred and eighty-one dollars
($681); eleven point eight percent (11.8); six percent (6.0);
eleven percent to twelve percent (11→12); eight percent (8);
eleven point four three (11.43); seventeen point six one (17.61);
nineteen point one zero (19.10); twenty point five zero (20.50);
sixteen point six four (16.64); fourteen point eight (14.8);
thirteen point five (13.5); three point two (3.2); just over two
million (2,020,300 starts); one million and sixty-two thousand
(1,062,200); forty-seven percent (47); thirty percent (30);
ninety percent (90); twenty-two percent (22); twenty-four percent
(24); ten point eight percent (10.8); two million eight hundred
and thirty thousand (2,830,000); twenty-nine percent (29); seven /
thirty-two / sixty-eight bank failures (7/32/68); thirty-six to
ninety funds (36→90); fifteen point five one (15.51); fifteen
point three two (15.32); ten point five four (10.54); five point
one percent (5.1); nine point seven one (9.71); nine point two
zero (9.20); one million seven hundred and three thousand
(1,703,000). Years and dates are spelled as words throughout;
no digits in narration body except the episode number in the title.

Trap-word check: `pronounceability_lint.py` on narration.md —
no findings. Acronyms avoided in narration (no CPI/FOMC/PMMS
spoken forms); "managed liabilities", "two-by-four" and
"petrodollar" retained as plain spoken forms. EndCard line:
"NEXT, on Time and Ledger: THE PETRODOLLAR" (spoken form in
narration Echo section).
