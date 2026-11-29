# Episode 11 — competitor comparison (Gate 1, stage: comparison)

Status: COMPARISON STAGE, prepared 2026-11-29. Structured record:
evidence/transcripts/comparison.json. Verified fact base for all
error calls: research-brief.md + gate1-verification.md +
claim-ledger.csv in this packet.

## Inputs and retrieval record (M1)

The competitor set was found by agent web search on 2026-11-29
(queries on the 1895 gold syndicate, the Cleveland gold crisis and
J. P. Morgan's 1895 rescue) and capped at three per the stage
rules. Further candidates considered and not selected:
acerrzi4lmo ("J.P.Morgan Locked 120 BANKERS, ONE NIGHT TO SAVE
AMERICA" — an ~8-minute popular biography; 1895 gets ~80 seconds;
superseded by T3, the more substantial documents-based treatment),
x1_a20ZDBlU ("J.P. Morgan: The Man Who Owned America" — repeats
the "$9 million left" error and the "22 minutes" legend),
KJsRRAR36Sg ("The Banker Who Bailed Out America With $62 Million
in Gold"), zsQeDOmYr_Y (a 1907 panic film).

**Transcript retrieval — attempted, failed, recorded honestly.**
Per the K25 rule the agent route was tried first for all three
videos on 2026-11-29:

- yt-dlp 2026.11.23 (default clients): all three videos refused —
  "ERROR: Sign in to confirm you're not a bot". Zero files.
- yt-dlp with alternate clients (tv, web_safari) on BpOSnKmH1oM:
  same refusal.
- Transcript mirror (youtubetotranscript.com) for BpOSnKmH1oM:
  HTTP 429 after three attempts — hard stop, not repeated.
- Web search for indexed mirror transcripts of all three videos:
  none found.
- No cookies were used (credential route out of scope).

So no competitor transcript was retrieved. Following the E10
precedent (lab finding F-COMP-1: a transcript that cannot be
retrieved does not block the stage), the comparison rests on each
video's full public description, chapter map and source list,
agent-fetched [agent_fetched] from the YouTube watch page on
2026-11-29 and preserved verbatim below. The transcript gap is
disclosed here and per video in comparison.json; the K25 fallback
(owner fetches the transcripts via DownSub, files labelled
owner_supplied) remains available to the parent before Text Lock
if a fuller comparison is wanted. Nothing was skipped silently.

Preserved inputs (SHA-256 of the exact files in comparison/):

- T1 comparison/t1-mortimer-description.txt —
  sha256 f414ac789e1450ef2fcc0c8c6779adf21df25427329d6056302eb308bdda7885
- T2 comparison/t2-history-and-commerce-description.txt —
  sha256 fbd0b79ac13229aaed4aea638a0f046fd678a2419fa93049d1780c74d7c6c88d
- T3 comparison/t3-central-bank-description.txt —
  sha256 c79026a32c339db543bc2c1c66b37b8cc4f8d8777b3750418bb30a8bf6fab3e8

## T1 — "J.P. Morgan Saved the U.S. Treasury. What Did He Charge?" (BpOSnKmH1oM)

Narrated by "Mortimer" (AI host; channel name not exposed on the
fetched watch page). ~13 minutes (chapters end 12:24 + closing).
The closest competitor in form: it audits Morgan's rescues "like a
set of books", credit against debit.

- **Opening angle:** the February 5, 1896 sealed-bid opening —
  4,640 bids for a $100 million loan — then the question: "What did
  America pay for in that first rescue: the gold, the speed, or
  the confidence only Morgan could deliver?"
- **Covers:** six "entries" (1861 Hall carbine, 1895, 1896, 1907,
  1912, Pujo examination). 1895 is one chapter of six
  ("Entry 2: The Run on the Treasury", 3:05–5:48). Its 1895
  contract numbers are accurate at description level: ~$65.1M in
  gold for $62.3M face of 4% 30-year bonds at 104.49, sourced to
  the Congressional Record and House Doc. 400. It also covers the
  1896 sequel (Morgan bid 110.6877 for all $100M, awarded ~$33M).
- **Wrong / misses:** its profit figure is the Commercial &
  Financial Chronicle's September 28, 1895 newspaper estimate —
  $4.83M gross / $4.34M net — which the video itself honestly
  flags: "That is an estimate, not the syndicate's accounts."
  It has no better number because it does not use the syndicate's
  own books: the booked American-syndicate profit was 4.925% =
  $1,534,516.72 plus 1¾% interest, distributed September 20, 1895
  (claim C29). It also lacks the subscriber ledger, the managers'
  own shares (Morgan $131,932.13; Belmont $135,628.34), the ¾%
  managers' commission, and the London prospectus price (£227 per
  $1,000, ≈110.5) behind its "public offering 12 days later at
  112¼" line. The machine behind the crisis (endless chain, the
  two failed 1894 issues, the substitution clause) cannot fit in
  a 2¾-minute chapter.

## T2 — "How J.P. Morgan Took the Rothschilds' Crown" (saq67QAj5AA)

Channel: History & Commerce (@historyandcommerce). Long-form
(five dated movements, 1837–1915; exact duration not exposed on
the fetched watch page).

- **Opening angle:** the November 2, 1907 locked-library night,
  then the long arc: how the Rothschilds lost the American seat
  between 1837 and 1915.
- **Covers:** Belmont's 1837 arrival as the Rothschilds' hired
  agent, Junius Morgan's London bridge, 1895 as the moment the two
  houses "rescued the U.S. gold reserve together as equals", then
  1915 and the dollar's rise. It is the only competitor that gives
  Belmont real presence.
- **Wrong / misses:** (a) its Belmont is August Belmont **Sr.**,
  the agent of 1837 — the description never separates him from
  August Belmont **Jr.**, the son who actually signed the 1895
  contract; the two men blur into one. (b) "the reserve fell under
  $45 million" — loose: on February 8, 1895 it was $41,340,181
  (C13). (c) "Morgan told President Cleveland the United States
  was hours from running out of gold" — dramatised; no such line
  is in the documentary record we verified. (d) the syndicate "he
  split with N.M. Rothschild and Sons" omits J. S. Morgan & Co.
  as London co-manager and the two-account structure (American
  participations $31,157,700). (e) No profit figure at all in
  the description or chapter map: the price of the rescue is
  never audited there.

## T3 — "J.P. Morgan: The Man Who Was America's Central Bank" (zB0wKRhwaT8)

Channel name not exposed on the fetched watch page. ~22–23
minutes (last chapter begins 21:38).

- **Opening angle:** the 1907 locked-library night again — "the
  key sits in one old man's pocket".
- **Covers:** a documents-based Morgan biography in five acts;
  1895 is Act II (03:57–07:21, ~3.4 minutes) on the way to U.S.
  Steel, 1907, Pujo and the Federal Reserve Act. It is careful
  craft: rumours are marked as such, staged archive film is
  disclosed as mood, not evidence.
- **Wrong / misses:** no factual error found in its description;
  the misses are scope. Its key sources are strong on 1907, steel
  and Pujo but thin on 1895 specifically — Cleveland's December
  20, 1895 message is listed, but not House Report 53-1824 (the
  contract), the Treasury Annual Report tables, or the syndicate
  books. With ~3.4 minutes for 1895 it cannot open the account:
  no booked profit, no subscriber ledger, no substitution clause,
  no December relapse of the reserve. The price question — what
  the rescue cost and who was paid — is not its subject.

## Synthesis — what our episode does differently (M2)

Every competitor treats 1895 as one chapter in a Morgan story.
Ours is the whole episode, and it is the only one of the three
compared treatments that opens the syndicate's own ledger:

1. **The booked number, not the newspaper estimate.** The
   strongest competitor (T1) still has to lean on the Chronicle's
   1895 estimate ($4.34M net) and admits it is "not the
   syndicate's accounts". We have the accounts: participations
   $31,157,700, profit 4.925% = $1,534,516.72, interest 1¾% =
   $545,259.75, account closed September 20, 1895 — plus the
   managers' personal shares and their ¾% commission. The Ledger
   section can state who was paid, who profited and who bore the
   cost from the book itself.
2. **The machine, at full length.** The endless chain, the two
   failed 1894 issues ($58.6M and $58.5M in, straight back out),
   the substitution clause and Cleveland's $16,174,770
   counterfactual, the separate $16.1M exchange operation, and the
   reserve's relapse to $79,333,966 by December — the rescue
   bought months, not a cure. No competitor has room for this.
3. **The right Belmont.** Belmont Jr., the contract's Belmont, kept
   distinct from his father — with a cleared portrait of the son,
   where T2 blurs the two men into one.
4. **Honest edges kept:** the Europe clause is stated as written,
   with Carlisle's performance caveat (W-4); Cleveland's reserve
   argument keeps its attribution (W-5); the 112¼ / $4.83M /
   $4.34M figures appear, if at all, only as what the press
   reckoned in 1895 — never as the syndicate's profit (W-2).

## Stage-rule notes

- M1: three competitors, agent retrieval attempted and recorded
  above; transcripts NOT retrieved (bot-check refusal + mirror
  429), descriptions/chapters/source lists preserved and bound by
  SHA-256 instead; gap disclosed, owner-supply fallback flagged.
- M2: comparison is content — angles, gaps, errors and the
  treatment difference are stated above from the preserved inputs.
- M3: this comparison is recorded in episode-state.json at Gate 1,
  before any Text Lock.

---

*Amendment, 2026-11-29 (pre-lock red-team fix pass): three
synthesis wordings were scoped to the evidence actually gathered —
T2's missing profit figure is now scoped to its description and
chapter map; "the only treatment that opens the syndicate's own
ledger" is scoped to the three compared treatments; "the
contract's signer" became "the contract's Belmont" (the firms
signed, per the contract's signature block). No evidence,
verdict, or competitor finding changed. The comparison stage was
re-recorded in episode-state.json on this amendment.*
