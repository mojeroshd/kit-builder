# G3 — Warren–Pearson 93/185/90 verified; Mitchell spot-check
Fetched 2026-12-11.

## Warren–Pearson wholesale index — CLOSED
Claim: 1910–14 = 100; 1860 = 93, 1865 = 185, 1879 = 90.
These are ROUNDED ANNUAL AVERAGES of the monthly index. Verified directly
against the FRED/NBER series and the Census Historical Statistics source
note.

### Correct FRED series (trap avoided)
- M0448CUSM350NNBR is the WRONG variant (1957–59 = 100, Jan. 1913–
  Dec. 1968). Do not cite it for 1860–1879.
- Correct series: **M0448AUSM323NNBR**, "Index of Wholesale Prices,
  Variable Group Weights for United States", Index 1910–1914 = 100,
  monthly, Jan. 1850–Dec. 1894, NBER Macrohistory m04048a.
  https://fred.stlouisfed.org/series/M0448AUSM323NNBR
  Data table: https://fred.stlouisfed.org/data/M0448AUSM323NNBR
- FRED notes, exact: "Series Is Presented Here As Three Variables--
  (1)--Original Data, 1850-1894 (2)--Original Data, 1890-1914
  (3)-- Original Data, 1913-1968. Source: G.F. Warren And F.A. Pearson,
  'Prices' Pp. 12-13" / "NBER Indicator: m04048a".

### Monthly values read from the FRED data table, annual averages computed
1860 monthly: 94, 94, 94, 93, 93, 91, 92, 92, 92, 93, 93, 91
  Sum 1,112; average 92.67 → **93** ✓
1865 monthly: 223, 217, 206, 179, 169, 159, 161, 168, 179, 190, 189, 184
  Sum 2,224; average 185.33 → **185** ✓
1879 monthly: 87, 88, 87, 86, 86, 85, 86, 86, 89, 94, 99, 102
  Sum 1,075; average 89.58 → **90** ✓

Notes:
- Monthly peak in this window: Aug.–Sep. 1864 = 225; Jan. 1865 = 223.
  "1865 = 185" is an annual average, not the intra-war monthly peak.
  Screen wording must say "annual average" or "for the year."
- Derived figures: rounded 185 → 90 is a 51.4% fall, burden 2.06×.
  From unrounded averages (185.33 → 89.58): 51.7% fall, burden 2.07×.
  Either is defensible; state which inputs were used. Existing packet
  figures (51.4%, 2.06×) follow the rounded index values.

### Historical Statistics corroboration
U.S. Bureau of the Census, Historical Statistics of the United States,
Colonial Times to 1957 (1960), chapter E (Prices and Price Indexes),
series E1–E12.
https://www2.census.gov/library/publications/1960/compendia/hist_stats_colonial-1957/hist_stats_colonial-1957-chE.pdf
Pinpoints read:
- "In 1932, the series of wholesale price indexes for 1720-1932 were
  completed by G. F. Warren and F. A. Pearson (see series 1-12)."
- "E1-12. Wholesale price indexes (Warren and Pearson), by major product
  groups, 1749-1890. Source: George F. Warren and Frank A. Pearson,
  Prices, John Wiley and Sons, New York, 1933, pp. 11-13, 25-27."
- "Two all-commodity indexes were prepared, one with fixed group weights
  throughout the whole period, and one with varying group weights. The
  latter is presented here as series 1." (= FRED "Variable Group Weights")
- Method: "weighted arithmetic averages of relatives, computed first on
  the 1876-91 base then converted to the 1910-14 base"; bulk of prices
  New York City newspapers; 113–146 products in all-items index 1797–1890;
  cotton weight reduced during Civil War scarcity (consumption-based
  1861–1866).
- Caveat: the chapter PDF's table OCR is mangled, so annual values were
  verified from the FRED monthly table above, not read off the Census
  table image. Source/method pinpoints are from the Census text.

## Mitchell appendix premium tables — spot-check done at summary level
Wesley C. Mitchell, Gold, Prices, and Wages Under the Greenback Standard
(Univ. of California Publications in Economics, vol. 1, Mar. 1908).
Full text: https://archive.org/stream/goldpriceswages0000unse/goldpriceswages0000unse_djvu.txt

Structure confirmed from table of contents:
- Appendix Table 1: "Daily Highest and Lowest Premium on Gold and Price
  of Greenbacks in Gold: 1862–1878," pp. 287–338.
- Appendix Table 2: "Relative Prices of 153 Commodities at Wholesale, by
  Quarters: 1860–1880," pp. 339–367.

Method pinpoint (Ch. I): summary tables' average columns are E. B.
Elliott's (Treasury actuary) computations from opening/highest/lowest/
closing quotations each business day; "The columns showing highest and
lowest quotations are compiled from the table in the appendix."
Quotations: New York Stock Exchange Jan. 13, 1862–June 20, 1864,
thereafter Gold Exchange (except early Oct. 1869).

Spot-checks read in Ch. I summary tables (compiled from the appendix):
- Table 1, 1864 row: gold in greenbacks lowest 151½, average 203.3,
  highest 285; greenbacks in gold highest 66.01, average 49.2,
  lowest 35.09, range 30.92. (OCR renders 35.09 as "85.09"; range check
  66.01 − 35.09 = 30.92 confirms 35.09.)
- Table 2, July 1864 row, exact: "July 222 258.1 285 45.05 38.7 35.09"
  (gold lowest 222, average 258.1, highest 285; greenback in gold
  highest 45.05, average 38.7, lowest 35.09).
- Table 2, 1864 year row: "Year 151½ 203.3 285 66.01 49.2 35.09" —
  consistent with Table 1.
- Table 1, 1878 row: gold lowest 100, average 100.8, highest 102½;
  greenbacks in gold highest 100.00, average 99.2, lowest 97.21.
- Table 1, 1862 row: gold average 113.3, highest 134; greenback average
  88.3, lowest 74.63. 1865 row: gold average 157.3, highest 233½;
  greenback average 63.6, lowest 42.78.

Honest limitation: the appendix daily tables (pp. 287–338) are printed
rotated and the archive.org OCR of them is illegible, so no individual
daily row (e.g. July 11, 1864) was read directly from the appendix in
this pass. The spot-check above verifies the appendix-derived summary
tables and their internal consistency. A secondary source (Thornton &
Ekelund excerpt) dates the 35-cent low to July 11, 1864; treat the exact
day as secondary-sourced unless the appendix page image is read.
