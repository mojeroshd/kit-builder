# Hero-chart data — transcription record (scenes stage, 2026-11-24)

The research packet (`sources/gold-stock-and-claims-1949-1971.csv`) left
the full annual claims run 1949–1970 as a GAP and named the source of
record for its transcription: FRASER, *Banking and Monetary Statistics,
1941–1970*, Section 15, continued by the *Annual Statistical Digest
1971–1975*, Table 62. This record closes that gap for the annual run.

## What was transcribed

`hero-chart-data.csv` (this packet) — end-of-December values, $ millions:

- **U.S. monetary gold stock** — BMS Table 14.1, "U.S. Reserve Assets,
  end of month, 1942–70", the annual block on printed **p. 899**
  (PDF p. 895 of FRASER's `BMS41-70_complete.pdf`), "Gold stock —
  Total" column. All 22 years, 1949–1970.
- **Total U.S. liabilities to foreign countries** (the dollars held
  abroad) — BMS Table 15.1, "U.S. Liquid and Nonliquid Liabilities to
  Foreign Official Institutions, and Liquid Liabilities to All Other
  Foreigners, varying dates, 1949–70", printed **pp. 932–933**
  (PDF pp. 927–928), "Total" column. All 22 years.
- **Official institutions — Total** (Table 15.1, same pages): printed
  only from 1959 (the column is dotted "not available" before then);
  for 1949–1958 the CSV records instead the official short-term
  liabilities reported by banks in the U.S., the only official figure
  the table prints for those years.

FRASER file used: `BMS41-70_complete.pdf` from
https://fraser.stlouisfed.org/docs/publications/bms/1941-1970/BMS41-70_complete.pdf
(title 41, Board of Governors, published September 1976). The
transcription was read from the printed pages (page images), with the
PDF's text layer as cross-check — not from the text layer alone.

## Conventions and checks

- Dual-line Decembers (Table 15.1 footnotes 10 and 12 — reporting
  coverage changed at those dates): the CSV records the **second**
  printed line, the one comparable with the following date; every
  first-line value is listed in the CSV header.
- Row-sum verification on Table 15.1 (components = total), e.g. 1959:
  IMF 500 + official 10,120 + commercial banks abroad 4,678 + other
  foreigners 2,940 + international organizations 1,190 = 19,428 ✓;
  official liquid 1959: 9,154 + 966 = 10,120 ✓.
- Gold 1949 = **24,563** — identical to the packet's independently
  retrieved Z.1 anchor. Gold 1964–1970 agree with Table 14.3's U.S.
  column December rows.
- The transcribed lines cross between Dec 1959 (claims 19,428 < gold
  19,507) and Dec 1960 (claims 21,027 > gold 17,804) — consistent with
  the locked narration's "by 1961, foreign holdings of dollars were
  larger than the entire American gold stock".

## What the chart may assert

Only the transcribed values above, plus the packet's verified August
1971 anchors (Katz memorandum: gold $10,229M at Aug 15, adjusted;
uncovered claims of nine major foreign central banks $34,289M and
total $37,274M at Aug 19). The Katz figures are a **narrower universe**
than the annual total-claims line and are labelled, wherever drawn, as
the Federal Reserve's own closing count — never spliced into the
annual series as if they were its 1971 point. No end-of-1971 annual
value is asserted anywhere: the *Annual Statistical Digest 1971–1975*
continuation was not needed, because the chart's annual run ends at
Dec 1970 and its landing is the August 1971 count the narration reads.
