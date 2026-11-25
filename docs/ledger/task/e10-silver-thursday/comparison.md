# Episode 10 — Comparison: Silver Thursday vs existing coverage

Prepared 2026-11-25. Competitor set: three treatments (K25 cap),
each retrieved by the agent on 2026-11-25.

## Inputs and retrieval record (M1)

1. **Hero Bullion — "Hunt Brothers vs. Silver Thursday"**
   (YouTube vbfzZRlc4zc; bullion-dealer channel, general audience).
   Input: the FULL TRANSCRIPT, as published by the creator on the
   video's own publisher page
   (https://www.herobullion.com/hunt-brothers-silver-thursday-video/),
   agent-fetched [agent_fetched] via browser fetch 2026-11-25.
   File: comparison/t1-herobullion-transcript.txt
   SHA-256: a1fda0423e38c9c2535c3e43adde04d1c97a9d5dbdb4cb695801e9bbd6c47ece
2. **Booms, Busts & Swindles Ep. 18 — "Silver Thursday: The Day the
   Hunt Brothers' Empire Collapsed"** (The Money Vault, YouTube
   80JoNR4S1QQ, ~10 min — the bench's named competitor).
   Input: the video's full public description, chapters and source
   list, agent-fetched [agent_fetched] from the YouTube watch page
   2026-11-25.
   File: comparison/t2-bbs-ep18-description.txt
   SHA-256: a9a717152568dc1142ee7e42e0aa231a35b7401af2e65bd43fe5deb44c78f8d9
   Transcript: NOT retrieved. Attempt recorded honestly (the lab's
   F-COMP-1 pattern): YouTube serves no transcript to a text fetch;
   yt-dlp is not installed in this environment; during the lab build
   (2026-11-25) two yt-dlp client configurations were both refused by
   YouTube ("Sign in to confirm you're not a bot"), and a
   transcript-mirror fetch for this video returned HTTP 429, which is
   a hard stop — not retried. The comparison proceeds on the
   description, the chapter map, the published source list, and the
   video's stated figures, all of which the lab verified against the
   SEC report (below); the M2 reading of this competitor rests on
   those, and the gap is disclosed here rather than papered over.
3. **"The Silver Bubble of 1980 — When Two Brothers Tried to Corner a
   Metal"** (YouTube FRhlvQKooBI, ~16 min).
   Input: the video's full public description, agent-fetched
   [agent_fetched] via web search result 2026-11-25.
   File: comparison/t3-silver-bubble-1980-description.txt
   SHA-256: 8008cad2f4071ff5c0e5803a8337156fd11d85c332b619886fff5a9f46409840
   Transcript: not retrieved (same environment limitation as above);
   the description is the creator's own detailed summary, including
   chapters, and is compared as such.

Every factual claim below about a competitor is traceable to the
saved input above; competitor errors are checked against the episode's
spine source, the SEC staff report (claim ledger S1).

## What each competitor covers (M2)

**Hero Bullion (transcript).** A stacker-audience retelling: family
biography (H.L. Hunt, the three brothers), a futures explainer, the
build-up, Silver Rule 7, one $100M margin call, the $1.1B loan framed
as a bailout ("It gets bailed out, of course!"), the 1988 judgment,
bankruptcy, and a closing fairness question to the audience ("greedy
thieves… or smart businessmen who were shot down when the exchanges
changed the rules mid-game?").

**Booms, Busts & Swindles Ep. 18 (description/chapters/sources).**
The strongest treatment: built on the same spine source (the SEC
report) plus CFTC testimony, the Minpeco case, Volcker's testimony
and contemporary press. Chapters run: $50 an ounce → The Texas stack
→ The mountain → The rule → The margin → Silver Thursday → The
brokers and the refinancing → The verdict → The vault of silver bars.
Its stated figures check out against the SEC report wherever the lab
verified them (195M oz, about half in futures, $10.80 close, the
COMEX sequence, the Placid refinancing, the 1988 verdict, no criminal
charges), and its description itself records that the refinancing was
a private bank loan and that Volcker testified no official instigated
or guided it.

**The Silver Bubble of 1980 (description).** A pattern-framed
treatment: price arc, three rule changes in fourteen days, Silver
Thursday, a "Fed-brokered bailout", bankruptcy, verdict, and a closing
pattern chapter (1869 gold, 2010 cocoa, 2022 nickel) — "Exchanges
Change the Rules. Every Time."

## Errors found in competitor coverage (checked against S1)

Hero Bullion (from the saved transcript):
- Says the brothers "caused gold to skyrocket from $6 per ounce to
  almost $50" — the metal was silver; a narration slip in the video's
  own words.
- Holdings "totaled around $4.5 BILLION" — the report puts the
  position's apparent value at $6.6 billion at 31 Dec 1979 and over
  $9.8 billion at the high (ledger C23).
- "The margin call was unprecedented – $100,000,000" — no single
  $100M call exists in the record; the documented calls are Merrill's
  $44.6M call to IMIC (10 Mar) and Bache's $44M house calls (17 Mar)
  (C28, C30).
- "A catastrophic loss of $1.7 billion if they failed to pay" — the
  report documents roughly $1.75 billion of OBLIGATIONS at default,
  not a $1.7B loss figure (C32); the Hunts' total final loss is not
  settled in the record at all (C40).
- "In just four days, the price of silver plummeted by over fifty
  percent" after the 7 January rule — the chronology is wrong: after
  the 7 January position limits the price ROSE to the 17 January
  high; the break followed the 21 January liquidation-only rule
  (C13, C14). The video also merges "Silver Rule 7" (a margin rule)
  with the 7 January position limits.
- "The Hunt Brothers made billions of dollars, settled their futures
  contracts, and rode off into the sunset" — a false beat the video
  itself retracts; the paper value was never realized.
- The $1.1B loan is framed as a government-style bailout; the report
  records a private, fully collateralized loan to Placid Oil,
  guaranteed by the brothers (C33).

The Silver Bubble of 1980 (from its description):
- "In 1989 a civil jury found them liable" — the Minpeco jury verdict
  was 1988; 1989 was the CFTC settlement (C20, C21).
- "Federal Reserve Chairman Paul Volcker brokered an emergency $1.1B
  bailout" — contradicts Volcker's own testimony (recorded in Ep.
  18's own description) and the report's account of a private bank
  consortium (C33).
- "Failed to meet a one hundred million dollar margin call to Bache"
  — unsupported by the spine record (C28, C30).
- "$50.50" high — the report's figure is a $50.00 high (intraday
  $50.36) (C14).
- "One hundred twenty-two percent of total silver stocks in licensed
  depositories" for March 1980 futures alone — not a figure in the
  spine report, whose frame is 195M oz total position against 339.6M
  oz of reported US stocks (C06, C08); unverified.

Ep. 18: no factual error found in its description's stated figures
against the spine source. Its limits are of scope, not accuracy
(below).

## Gaps all three leave (M2)

- **The blindness.** None of the three builds its middle on the
  report's central finding: no single broker could see the whole
  position (C10, C34), and Merrill's own staff wrote the danger down
  in 1979 — that a joint default could leave the firm unable to
  liquidate or hedge — and the relationship was renewed over the
  warning (C25). Ep. 18's "rule" chapter is about the exchanges; the
  warning inside the brokers is not its subject.
- **The reassurance.** Bache's public statement that it knew of no
  reason for concern, issued while its own Hunt accounts were sliding
  (C11, C31), appears in none of the three.
- **The settlement arithmetic.** The Ledger is nobody's ending:
  Engelhard paid $702M in North Slope oil licences with the silver
  collateral retained (C19); the brokers repaid in full out of the
  refinancing (C39); the coincidence of the two $1.1B figures —
  account equity at the six firms vs the rescue loan — named and
  separated (C18, C22); and the two honest unknowns (the Hunts' total
  loss, C40; the banks' earnings, C41). Hero Bullion and Ep. 18 both
  end on the metal or the men, not on who was paid, who profited and
  who bore the cost.
- **Audience need.** Hero Bullion's closing question shows the live
  audience question is fairness: were the brothers cheated by a
  mid-game rule change? The record answers it precisely — the limits
  came after the position was built, and the legal answer arrived in
  1988 (jury) and 1989 (CFTC) — but none of the three puts that
  answer in the Ledger's terms. (No comment data was retrievable in
  this environment; the audience-need reading rests on the videos'
  own framing, disclosed as such.)

## Our treatment's difference (M2/M3)

**One line: the competitors narrate the brothers; E10 narrates the
system's six days and then settles the account.** The episode opens
on the government's own post-mortem — the SEC staff report, quoted in
its own first sentence (C01) — and treats the report as the Exhibit.
Its Warning is the documented blindness (no firm could see the whole
position; the internal memos; the public reassurance that disclosed
nothing), not the rule change. And it closes on the Ledger: brokers
repaid in full, Engelhard paid in oil licences, Minpeco repaid in
part by the 1988 judgment, the Hunts' obligations and ban — with the
two unknowns marked unknown and the two $1.1B figures kept apart.
Where Hero Bullion says "bailed out" and The Silver Bubble says
"Volcker brokered", E10 follows the report: a private, collateralized
bank loan — and says why the distinction matters.
