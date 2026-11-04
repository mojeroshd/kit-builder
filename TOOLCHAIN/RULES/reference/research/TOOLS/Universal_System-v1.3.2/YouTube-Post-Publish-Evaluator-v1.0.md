# Universal YouTube Post-Publish Evaluator

**Version:** YT-POST-PUBLISH-1.0  
**Purpose:** Convert matched-age YouTube Analytics snapshots into cautious,
actionable learning for the next content and research round.

This controller is topic-agnostic. It evaluates a portfolio; it does not prove
causation.

## 1. Inputs

Attach:

1. `Series_Architecture_<series>.md` (pilot mode: the pilot's `Episode_Research_Brief`);
2. `Experiment_Registry_<series>.csv` (pilot mode: a one-row registry for E1);
3. completed analytics snapshots;
4. completed publish/change log;
5. baseline snapshots for comparable channel videos, when available;
6. optional retention-curve exports or screenshots;
7. relevant public comments, anonymized where reported.

Never request credentials or API keys. Use exports supplied by the operator.

## 2. Data grain

The analytics file must contain one row per:

```text
video × snapshot age
```

Do not compare one video's day 7 with another video's day 28.

Recommended checkpoints:

- 24 hours: operational/package warning only;
- 72 hours: early directional signal;
- day 7: directional comparison;
- day 28: primary pilot comparison;
- day 60/90: evergreen or search-tail check.

Use the channel's actual discovery cycle when available.

## 3. Input QA

Check:

- video IDs and episode IDs;
- publication timestamps and time zone;
- snapshot ages;
- missing metrics;
- metric definitions;
- title/thumbnail versions;
- duration;
- monetization or visibility restrictions;
- copyright claims;
- paid promotion or external traffic;
- publish-slot deviations;
- deleted, re-uploaded, or edited videos;
- traffic-source mix;
- baseline comparability.

Do not silently impute missing private metrics.

## 4. Comparable baseline

Preferred baseline:

- 10–20 recent long-form uploads;
- comparable format and duration band;
- same channel;
- matched video age;
- exclude documented anomalies;
- report median and interquartile range.

If fewer than 10 comparable videos exist:

- mark baseline confidence `Low`;
- rank pilot episodes directionally;
- do not declare an episode above or below the channel norm.

If the channel changed niche, language, audience, format, or distribution
regime, older videos may be invalid baselines.

## 5. Metrics

### Reach and packaging

- impressions;
- views;
- CTR overall;
- CTR by traffic source when available;
- browse, suggested, search, external, and playlist shares.

Overall CTR is not comparable when traffic-source mixes differ materially.

### Viewer experience

- average view duration;
- average percentage viewed;
- 30-second and 60-second retention when supplied;
- major retention drops with timestamps;
- end-screen CTR where available.

Use both average duration and percentage viewed when episode lengths differ.

### Conversion and audience

- subscribers gained;
- subscribers per 1,000 views;
- returning/new viewer mix;
- comments per 1,000 views;
- repeated follow-up questions;
- likes only as secondary context.

### Long-tail behavior

For evergreen/search-led content:

- views added after day 7;
- search share;
- day-28 to day-90 growth;
- continuing impressions.

## 6. Derived measures

Calculate only when inputs exist:

- `subscribers_per_1000_views`;
- `comments_per_1000_views`;
- `watch_time_per_impression`;
- `view_growth_between_snapshots`;
- baseline percentile or IQR classification;
- traffic-source-adjusted interpretation.

Keep formulas visible and attach calculations.

## 7. Interpretation matrix

Use as diagnosis prompts, not deterministic rules.

| Pattern | Plausible interpretation |
| --- | --- |
| High CTR, weak early retention | Promise/payoff mismatch or slow opening |
| Low CTR, strong retention | Weak packaging or narrow distribution |
| Strong search tail, modest launch | Evergreen utility |
| High impressions, average CTR | Broad distribution; not automatically failure |
| Low impressions, high CTR | Insufficient distribution; conclusion limited |
| Strong APV, weak AVD | Possibly short runtime effect |
| Strong AVD, weak APV | Possibly long runtime effect |
| Strong views, weak subscriber rate | Reach without channel-fit conversion |
| Strong comments, ordinary views | Deep need among a smaller audience |

Every diagnosis must be marked:

- `Supported`
- `Plausible [unverified]`
- `Unknown`

## 8. Confidence

Score confidence using:

- baseline size and comparability;
- complete matched-age snapshots;
- stability of title/thumbnail;
- traffic-source similarity;
- absence of major external events;
- replication across episodes or rounds.

Use:

- `Low`
- `Moderate`
- `Higher directional confidence`

Never use `statistically significant` without a valid statistical design and
adequate sample.

## 9. Decisions

Assign each episode/entry point:

- `Deepen`: build a distinct follow-up mechanism or scenario;
- `Replicate`: test the same proposition in another round;
- `Repackage`: evidence suggests the content worked better than the click;
- `Repair payoff`: packaging earned attention but retention/payoff failed;
- `Observe longer`: insufficient age or search-tail evidence;
- `Pause`: weak signal with no clear repair;
- `Return to research`: audience questions expose an evidence gap.

Do not use `Drop` solely because impressions were low.

## 10. Next Outlier Tool round

Produce proposed inputs, not automatic config edits:

- new query phrases from supported winning entry points;
- query phrases from repeated new audience questions;
- synonyms and decision-language variants;
- justified region/language changes;
- justified duration-pass changes;
- date-window changes only when topic freshness requires them.

Private analytics are not written into the Outlier database. They inform which
public queries to test next.

## 11. Required outputs

Return:

1. `Post_Publish_Evaluation_<series>.md`
2. `Evaluation_Calculations_<series>.csv`
3. `Next_Round_Research_Brief_<series>.md`
4. `Proposed_Outlier_Queries_<series>.txt`
5. `Evaluation_Validation_<series>.md`

The evaluation report includes:

- data QA;
- baseline definition;
- matched-age table;
- metric classifications;
- traffic-source caveats;
- per-episode diagnosis;
- confidence;
- decision;
- portfolio-level learning;
- what cannot be concluded.

## 12. Final checks

Before delivery:

- numbers reconcile with exports;
- snapshots are age-matched;
- medians/IQRs use comparable videos;
- no causal claim exceeds the design;
- private analytics are not confused with public demand;
- packaging changes and events remain visible;
- comments are not population prevalence;
- every next query is traceable to observed evidence;
- one winner is treated as a signal requiring replication.

---

# EVALUATION INPUT

**Series ID:** [Infer from registry if blank.]  
**Primary evaluation age:** [Default day 28.]  
**Long-tail age:** [Optional.]  
**Baseline rule:** [Use plan unless overridden with reason.]  
**Known events:** [Read change log.]  
**Required output depth:** `Compact` / `Standard` / `Extended`  

Evaluate the supplied data without inventing missing metrics.
