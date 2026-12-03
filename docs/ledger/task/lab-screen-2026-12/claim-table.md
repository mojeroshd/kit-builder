# Lab claim table — filed as the lab's claim-binding record (design §4 item 4: SUBSTITUTED, not skipped)

Verbatim copy of design.md §2 (2026-12-03). DERIVED figures are declared in the table itself.

## 2. Lab claim table — every on-screen number, traced

Source ledgers (all read for this design):
`kit-wt-e13/docs/ledger/task/e11-morgan-belmont/claim-ledger.csv` (E11),
`…/e12-jekyll-island/claim-ledger.csv` (E12),
`…/e13-eo-6102/claim-ledger.csv` (E13). Claim ids below are per-episode
(E11 C19 ≠ E13 C19). Rows marked **DERIVED** are arithmetic over the cited claims —
they are declared here, never presented as ledger claims.

| Shot | On-screen figure(s) | Source claim | Exact ledger figure |
|---|---|---|---|
| LAB_02 | 58.63 ($M) — 1894 issue no. 1 | E11 C19 | $58,633,295.71 realised |
| LAB_02 | 58.54 ($M) — 1894 issue no. 2 | E11 C20 | $58,538,500 realised |
| LAB_02 | 65.12 ($M) — the contract's gold | E11 C08 | $65,116,244.62 received in gold |
| LAB_02 | 182.29 ($M) — target total | **DERIVED** = E11 C19+C20+C08 | $182,288,040.33 (payload closes exactly at displayed precision: 58.63+58.54+65.12 = 182.29) |
| LAB_03 | Reserve 64.9 / 41.3 / 107.6 / 79.3 ($M) | E11 C12 / C13 / C14 / C15 | $64,873,024.06 (Jul 1 1894) / $41,340,181 (Feb 8 1895) / $107,571,230 (Jul 8 1895) / $79,333,966 (Dec 1895) |
| LAB_03 | Fund line 100 ($M), flat | E11 C27 | Cleveland's framing: the $100M reserve held to meet notes on demand, "could not legally be touched" — **attributed advocacy in the ledger; the narration attributes it to Cleveland, never states it as the chart's own claim** |
| LAB_04 | Axis Jul 1894 – Jan 1896; span and milestone dates | E11 C12, C01, C09, C29, C14, C15, C24 | Jul 1 1894 snapshot; contract Feb 8 1895; last deposit Jun 24 1895; account closed Sep 20 1895; Jul 8 1895 snapshot; Dec 2 1895 message; public issue Jan 6 1896 |
| LAB_05 | Segments 6 / 15 / 12 / 12; whole 45 | E12 C21 (single claim) | Board of 45: 6 ex officio + 15 branch-elected + 12 share-weighted + 12 co-opted |
| LAB_05 + S5 | "Banks chose 27" (narration only) | **DERIVED** grouping of E12 C21 | 15 branch-elected + 12 share-weighted = 27 |
| LAB_06 | Grid total 25, highlighted 5 (= 20%) | E12 C20 | Each bank subscribes 20% of its own capital; 50% paid in, 50% callable |
| LAB_07 | Dividend 4 → 6 (%) | E12 C23 → E12 C36 | Aldrich: dividends 4%, capped 5% · FRA: 6% cumulative |
| LAB_07 | Subscription 20 → 6 (%) | E12 C20 → E12 C34 | Aldrich: 20% of capital · FRA: 6% of capital and surplus |
| LAB_07 | Surplus cap 20 → 40 (%) | E12 C23 → E12 C36 | Aldrich: surplus to 20% of paid-in capital · FRA: surplus to 40% |
| LAB_07 | Gold reserve 50 → 40 (%) | E12 C26 → E12 C37 | Aldrich: 50% reserve against **all demand liabilities** · FRA: 40% gold **against notes** (35% vs deposits not used). **Bases differ — recorded here; the narration says only "the gold held in reserve"** |
| LAB_08 | Before 6 / 27 / 12, total 45 | E12 C21 (27 = DERIVED grouping, as LAB_05) | See LAB_05 row |
| LAB_08 | After 2 / 0 / 5, total 7 | E12 C35 | FRA Board of 7: Treasury Secretary + Comptroller ex officio (2) + 5 presidential appointees; the 0 for bank-elected is **DERIVED from C35's complete enumeration** — the Act's board contains no bank-elected seat |
| LAB_09 | Start 2805.51 ($M) — the write-up | E13 C30 | Write-up $2,805,512,000.87 (gold written up to $7,018,263,925.70, Feb 1 1934) |
| LAB_09 | Step −2000 ($M) — to the fund | E13 C27 | GRA §10: $2,000,000,000 Exchange Stabilization Fund |
| LAB_09 | Total 805.51 ($M) — general fund | **DERIVED** remainder; narrative basis E13 C29 | C29: $2B to the fund, "the balance to the Treasury's general fund"; the balance figure is C30 − C27 = $805,512,000.87, displayed at $M precision |

Precision rule applied throughout: payload values are stated at display precision
($M, 2 dp for flows/waterfall; $M, 1 dp for the reserve line; whole percents), and
each `valueText` satisfies the toolchain's `valueTextConsistent` (text numeric part
= value × 10^k at the text's decimal count, `src/format.mjs`). The validator's
totals invariants (MoneyFlow, ShareDonut, TimeBreakdown exact; WaterfallChart
within its 0.5% tolerance) close **exactly** at payload precision — verify in the
build, do not re-round.

---
