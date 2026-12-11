# E19 Greenbacks — station 1 demand evidence (2026-12-11)

Exact target query chosen: **`what were greenbacks`**

This verifies (does not merely copy) the 2026-12-10 growth-plan query.
All artifacts below were produced 2026-12-11 by the documented
station-1 scripts (docs/PRODUCTION-LINE.md station 1,
docs/CAPABILITIES.md "Station-1 demand evidence entries",
docs/STAGE_RULES.md T6).

## Candidate queries compared

Autocomplete (YouTube suggestions, no quota), one dated typed file per stem:

| Stem queried | Artifact | What it showed |
|---|---|---|
| `what were greenback` | `autocomplete-what-were-greenback-2026-12-11.json` | 12 completions, headed by the exact target `what were greenbacks`, then `what were greenbacks in the civil war`, `what were greenback dollars`, `what were greenbacks apush` — clean historical intent, school/APUSH demand visible |
| `greenback` | `autocomplete-greenback-2026-12-11.json` | 14 completions, heavily polluted: `greenback boogie`, `greenback castle`, `greenback tn`, `greenback cutthroat trout`, `greenback expat tax services`, `greenback speakers`; only `greenbacks`, `greenbacks meaning`, `greenback dollar`, `greenbacks money`, `greenback party` are on-topic |
| `greenback dollar` | `autocomplete-greenback-dollar-2026-12-11.json` | 12 completions, dominated by the song (`greenback dollar song/lyrics`, Kingston Trio, Woody Guthrie) plus `greenback dollar general/store` — wrong intent for a history documentary |
| `lincoln greenback` | `autocomplete-lincoln-greenback-2026-12-11.json` | 13 completions, on-topic (`lincoln greenbacks`, `lincoln greenback currency`, `how did lincoln's greenbacks work`) but collector/commerce intent mixed in (`for sale` twice) and person-first, not question-first |

Verdict: `what were greenbacks` is the only candidate whose head
completion is exactly the historical question with no song/commerce/
wildlife pollution. `greenbacks` alone and `greenback dollar history`
(the latter was not run as a stem; its head term `greenback dollar`
already shows song intent) would target polluted intent.
`lincoln greenbacks` is a usable secondary phrase for title/description,
not the exact target query.

## Trends (Google Trends, US, 5-y, YouTube property)

- Exact query: `trends-what-were-greenbacks/trends-2026-12-11.json` —
  direction `insufficient_data`, 0 points. Honest negative evidence:
  the exact question phrase is below Trends' reporting threshold on
  the YouTube property. The artifact is still the dated, typed T6
  trends record for the exact query (existence/integrity is what the
  seal checks; quality is the human decision).
- Head term: `trends-greenbacks/trends-2026-12-11.json` — direction
  `falling`, recent mean 5.17 vs prior 32.42, 262 weekly points,
  peak 100, but the series is mostly zeros with isolated spikes
  (92/100/80/99/82/97/90) — spiky, low-base interest, not steady
  demand. Note this differs from the 2026-12-10 reading recorded in
  docs/CAPABILITIES.md (recent 10.33 vs prior 16.92); the underlying
  series is sparse enough that one spike moves the means.
- `trends-lincoln-greenbacks/trends-2026-12-11.json` — also
  `insufficient_data`, 0 points.

Reading: demand is search-question demand (autocomplete head +
APUSH completion), not Trends-visible volume. Do not oversell this
topic as trending; it is an evergreen school/search question with a
proven small-channel outlier (below).

## Outlier evidence (exact query)

`outlier-what-were-greenbacks/outlier-2026-12-11.json`
(`scripts/gate1_outlier.py --query "what were greenbacks" --max-results 25`):

- 19 videos returned, 5 small-channel outliers (views/subscriber ≥ 3).
- Leader: `JdbHktGgztY` "America Had No National Currency Until 1863 —
  So What Were People Paying With?" (How America Worked), 387,689
  views on 6,660 subscribers = 58.21 views/subscriber, 6,422.7
  views/day, 32.1 min, published 2026-10-12.
- **Cache caveat, recorded plainly:** quota spent = 0 calls, and the
  leader's view count is byte-identical to the 2026-12-10 run in
  docs/CAPABILITIES.md — this run was served from the quota
  transport's cache, so the outlier numbers are as of the cached
  fetch, not a fresh 2026-12-11 read. Fresh stats for the selected
  competitors were pulled separately the same day
  (`../comparison/competitor-stats-2026-12-11.json`, 2 quota units):
  leader then stood at 387,876 views / 6,700 subscribers.
- The other 4 "outliers" are Shorts on tiny channels
  (38.36, 21.20, 6.43, 3.11 views/subscriber; ≤1,688 views) — noise,
  not competition. Below the leader, the exact-query field is thin:
  next long-form are 15,728 and 13,416 views (see comparison.md).

## Topic check (per-candidate)

`topic-check-what-were-greenbacks/` (`scripts/gate1_topic_check.py
--topic "Greenbacks, 1862" --query "what were greenbacks"
--match "greenback"`; entry file `topic_check_entry.json`):

- 11 candidate-eligible long-form videos (2026-12-10 run recorded 14;
  the set moved). Verdict `INSUFFICIENT`, relevance review `PENDING` —
  by design: the verdict counts only reviewed candidates, so the
  candidate count is pre-review evidence, not a pass.
- Top candidates by views: `yrw8hqQTTtA` 15,728 / 15,400 subs;
  `aXYmBDHC1b8` 13,416 / 3,620; `DAj5KiPOh2E` 3,701 / 696.
- The 387k leader is candidate-ineligible here only because its title
  contains no "greenback" match term (`reason: no match for group 1`)
  — a matching artifact, not irrelevance; it is in the competitor set.
- Quota: 2 search calls recorded in the entry file (third search and
  stats served from cache).

## T6 binding set for the coordinator

Packet-relative paths (packet = `docs/ledger/task/e19-greenbacks/`)
and SHA-256 of the preserved bytes, for `demand_evidence`
{query: `what were greenbacks`}:

- autocomplete: `demand/autocomplete-what-were-greenback-2026-12-11.json`
  sha256 `1bbfe86b0f40db0af7d1dd9a1122c3f5c736e16edbd4d1fd91b177ddf6808881`
  (stem `what were greenback` prefixes the exact query)
- trends: `demand/trends-what-were-greenbacks/trends-2026-12-11.json`
  sha256 `e19a46ff18a993009e11437cecd364220610221e03ab20da7b3ab7cd1e6f017f`
- outlier: `demand/outlier-what-were-greenbacks/outlier-2026-12-11.json`
  sha256 `6147e6aa8520ac2a64e8ccf04ecfaa857903486128d72bb4dd517eeb052fc643`

No route failed. The two honest negatives are the exact-query Trends
series (0 points) and the topic-check verdict staying INSUFFICIENT
pending relevance review; neither was papered over.
