# Episode 10 — Topic brief: Silver Thursday (the Hunt brothers, 1979–80)

Status: TOPIC STAGE, prepared 2026-11-25. Episode 10 is the first
counted episode under library v2.10 (stability baseline
docs/ledger/stability-baseline-v210-20261125.json); gates and templates
are frozen from here. Bench: runtime/topic-bench-e10.md candidate 1
(RECOMMENDED), selected under the standing autonomy rule. The v2.9 lab
episode used this topic as a compressed pipeline exercise; its SOURCE
work (the SEC report retrieval and page verification) is reused here,
but this episode's claim ledger and narration are written fresh at full
length. The lab's narration text and shot design are not reused.

## Topic (T1)

Two Texas oil heirs, Nelson Bunker Hunt and William Herbert Hunt,
accumulated roughly 195 million ounces of silver — bullion plus futures
— by 1 January 1980, driving the price from about $9 to a $50 high;
when the exchanges restricted trading to liquidation only and the price
collapsed, they could not meet margin calls, and silver closed at
$10.80 on Thursday 27 March 1980. A private $1.1 billion bank loan
through the family's Placid Oil refinanced the debt; the brokers were
repaid, the brothers were not saved. A federal jury found them liable
for conspiring to corner the market in 1988; regulators banned them
from commodities trading in 1989. The US connection is central, not
peripheral: US exchanges (Comex, CBT), six SEC-registered US
broker-dealers, US regulators (SEC, CFTC) and a US federal jury.

## Sources (T3 — origins)

- S1 [native_collection, agent-fetched]: *The Silver Crisis of 1980: A
  Report of the Staff of the U.S. Securities and Exchange Commission*,
  October 1982. PDF via the SEC Historical Society collection link as
  cited by Wikipedia; the live sechistorical.org file returned 404 on
  2026-11-25, so the identical file was retrieved from the Internet
  Archive's Wayback snapshot of that URL (snapshot 2026-03-10, digest
  5HKK6VS7HFIJGP5Y5N2XWKPMP5Z3MS7T). Local copy:
  runtime/lab-v29/research/sec-silver-crisis-1980.pdf, sha256
  7930164922792af05d05adf37521999c132f6b6fe39a1b49ae4a8b26cc8cb0b7,
  172 pp. US federal government work — public domain. The spine
  document: every core number and all three verbatim quotations come
  from it. Page references in the claim ledger are to the report's
  printed pagination.
- S2 [native_collection, agent-fetched]: Wikipedia, "Silver Thursday"
  (fetched 2026-11-25) — used ONLY for the post-1982 tail the SEC
  report cannot contain (1988 Minpeco judgment, September 1988
  Chapter 11 filings), each cross-checked against the case citation
  the article gives (*Minpeco SA v. Hunt*, 693 F. Supp. 58, S.D.N.Y.
  1988).
- S3 [native_collection, agent-fetched]: Wikipedia, "Nelson Bunker
  Hunt" (retrieved via search, 2026-11-25), citing Eichenwald, "2
  Hunts Fined And Banned From Trades", *New York Times*, 21 Dec
  1989 — the December 1989 CFTC settlement ($10M fine each, trading
  ban); corroborated the same day by APMEX's history guide and
  MarketsWiki.

## Claim ledger (T2, T4)

`claim-ledger.csv` in this packet: 43 claims, every narrated claim
with its source quotation, document and printed page. Only claims
marked SUPPORTED or SUPPORTED_WITH_NOTE (and the one DERIVED figure,
C38, declared arithmetic on two sourced figures) are narrated as fact.
Unsupported or scope-ambiguous items are recorded as gaps in the
ledger, not narrated: C40 (the Hunts' total final loss — the record
documents obligations, not a settled loss figure) and C41 (the banks'
ultimate earnings on the loan) are narrated as unknown; C22 is a
standing scope trap (the $1.1B of account equity at the six firms is a
different quantity from the $1.1B rescue loan) and is narrated only
scoped, with the coincidence named once in the Ledger. The four
load-bearing numbers: 195M oz controlled at 1 Jan 1980 (C06); 19,350
futures contracts / ~96.8M oz, so each $1/oz move was ~$96.8M of daily
cash flow (C09); the $10.80 close on 27 Mar 1980 (C17, with C14); the
$1.1B Placid loan from 13 banks (C18, C33). Entity names and roles are
preserved exactly as the sources give them (T4): Nelson Bunker Hunt,
William Herbert Hunt, IMIC (International Metals Investment Co.,
Ltd.), Bache Halsey / Bache Group, Merrill Lynch, E.F. Hutton, Engelhard
Minerals & Chemicals Corporation, Placid Oil Company, Minpeco.

## Shape

Locked 8-section format (docs/STORY_FORMAT.md), ~1,500 words,
9–10 minutes at the channel's measured pace. The story is a private
corner that breaks: the Exhibit is the government's own post-mortem
(the SEC staff report, opened on its first sentence); the Warning is
double — a written internal warning at Merrill that was renewed over,
and a public reassurance from Bache that disclosed nothing; the Ledger
settles brokers (repaid in full), Engelhard (paid in oil licences and
retained silver), Minpeco (paid on the other side of the trade, repaid
in part by the 1988 judgment), the Hunts (obligations, verdict,
bankruptcy, ban) and two honest unknowns. Three QuoteCards are planned
and spoken in the narration (quotes-plan.json at text lock): the
report's opening sentence (C01), Bache's public statement (C11), and
the London bullion offer (C15) — each a contiguous passage of the
locked narration, per rule X7.
