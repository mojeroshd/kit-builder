> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

Before topic selection or new handoff, read `../../AUDIENCE_SELECTION.md`; its single-episode selection rules supersede older market-minimum/omission/series-depth vetoes, never factual or production gates.

Before executing or returning this stage, read `../../AI1_AUTONOMY.md`: continue the commissioned AI1 chain, resolve internally solvable gaps, and stop only at a usable outcome or a genuine owner-dependent blocker. A controller output is not a request for another owner confirmation. Preserve all evidence and production gates.

Before selecting a research action, expanding a competitor audit, or resuming topic selection, read `../../POLICIES.md` → Decision economy and research stop. Use the existing cumulative decision budget; a new turn or handoff does not reset it. Close with SELECT, REJECT, or DEFER without weakening mandatory gates.

# Universal YouTube Gap-to-Deep-Research Controller

**Version:** YT-GAP-RESEARCH-1.1.3 (adds explicit production-format-fit scoring and Outlier v1.10 market-signal rules)  
**Purpose:** Convert evidence from **YouTube Outlier Research Tool** and
**YouTube Content Audit Collector** into one source-traceable deep-research
pack for any topic or niche.

This controller's logic is topic-agnostic: it contains no preselected niche, conclusion,
audience, product, policy, or research question. Channel-specific scope (format and
excluded topics) comes only from the project's `CHANNEL_PROFILE.md` / `LIMITS.json` and
the PROJECT INPUT block; the examples marked "channel scope" below are defaults to be
replaced when the profile differs.

## Transcript gate

Mandatory. The single source of truth (stop rule, operator question, `yt-dlp` command, exact gate-line grammar, waiver handling) is the **"Transcript gate"** section of `EPISODE_PACK_CONTRACT.md`. Do not restate or paraphrase it here. Every artifact this controller returns must carry the gate lines defined there (`Transcript coverage`, `Transcript gate`, and `Transcript review` when applicable).

## 1. How to use

Run inside the AI1 session that loaded `START_PROMPT.md`, with real
web-browsing and file-analysis capabilities.

Attach:

1. this controller;
2. the relevant output from YouTube Outlier Research Tool;
3. the relevant output from YouTube Content Audit Collector;
4. manually supplied transcripts only when the collector could not obtain them;
5. any project constraints or known exclusions.

The model must inspect attached summaries and structured data before searching
the web. It must not restart broad niche research unless the supplied evidence
is unusable or contradictory.

Run one deep-research session per selected gap. Do not combine unrelated gaps
into one generic report.

## 2. Operating modes

Choose the mode from the supplied input.

### Mode A — Select and research one gap

Use this mode when the files contain several promising clusters but no gap has
been locked.

1. Verify the supplied quantitative and audit evidence.
2. Identify no more than three defensible candidate gaps.
3. Select the strongest candidate using the viability test in Section 8.
4. State why the other candidates were not selected.
5. Deep-research only the selected gap.

Do not ask the user to choose when one candidate is materially better supported.
Ask one short question only if different choices would require genuinely
different audiences, jurisdictions, or safety standards and the files do not
resolve the ambiguity.

### Mode B — Research a locked gap

Use this mode when the user or supplied strategy document identifies one exact
gap.

Verify that the gap is still supported by the evidence, narrow it if necessary,
and research it directly. Do not reopen niche selection without a documented
reason.

## 3. Input contract

### Expected Outlier Tool evidence

Use whichever of these are supplied:

- research summary Markdown or JSON;
- query metrics;
- complete outlier CSV or JSON;
- diversified recommendations;
- run manifest, configuration summary, or archive report;
- channel-relative outlier score;
- views per day;
- opportunity score;
- query-level evidence score;
- reliability or uncertainty flags;
- channel and query attribution;
- Outlier v1.10 market signals, when present: `niche_concentration.csv`,
  `newcomer_entry_rate.csv`, `newcomer_videos.csv`,
  `recommendations_by_query.csv`, `query_market_signals.csv`;
- operator-supplied monetization notes, when present.

The structured CSV/JSON output is the quantitative source of truth. Markdown
summaries are interpretation layers and must agree with the structured files.

### Expected Content Audit evidence

Use whichever of these are supplied:

- coverage matrix;
- per-video audit;
- collection manifest and completeness report;
- metadata;
- titles and thumbnails;
- transcripts;
- chapters;
- descriptions and cited links;
- public replay/heatmap data;
- top-level comments and replies;
- comment-cluster analysis;
- competitor claim and calculation notes.

### Optional project constraints

- target country or region;
- target language;
- intended audience;
- production format;
- host-led or faceless format;
- monetization constraints;
- prohibited claims or industries;
- acceptable legal, medical, financial, or reputational risk;
- target publication period;
- available production resources.

Infer constraints from supplied project documents when they are explicit.
Never invent a geographic market, policy year, or audience when it would change
the answer materially.

## 4. Evidence boundaries

Keep these layers separate throughout the report.

### Layer 1 — YouTube demand evidence

Examples:

- reliable outliers;
- views per day;
- channel-relative performance;
- opportunity score;
- query evidence;
- recurrence across independent channels;
- age of video;
- concentration by channel;
- repeated public audience questions.

This layer supports claims about observable YouTube demand and packaging
patterns. It does not establish that a competitor's factual claim is true.

### Layer 2 — Competitor-content evidence

Examples:

- title and thumbnail promise;
- first-minute hook;
- transcript and outline;
- narrative progression;
- calculations;
- cited evidence;
- assumptions stated or omitted;
- unanswered questions;
- CTA and commercial conflicts;
- weaknesses suitable for a better explanation.

This layer supports claims about what competitors cover or omit.

### Layer 3 — Public audience evidence

Comments and replies may reveal:

- questions;
- objections;
- missing scenarios;
- terminology confusion;
- trust concerns;
- decision constraints;
- requested examples.

Comments are self-selected. They do not establish population prevalence,
market size, or factual truth.

### Layer 4 — Domain evidence

Examples:

- laws and regulations;
- government guidance and datasets;
- standards;
- peer-reviewed research;
- official technical documentation;
- audited filings;
- primary company documents;
- recognized institutional research;
- original datasets.

This layer supports real-world factual claims.

### Layer 5 — Scenario analysis

This is a transparent application of verified inputs and rules to hypothetical
cases. It is not measured evidence and must be labelled accordingly.

## 5. Rules for interpreting YouTube evidence

- `outlier_score` measures performance relative to a channel's baseline; it is
  not absolute demand.
- A high outlier score from a tiny baseline may be misleading.
- `views_per_day` is useful absolute-demand context but is affected by video
  age, traffic source, and current events.
- `opportunity_score` is a deterministic screening heuristic, not a forecast.
- Search results are bounded by the configured queries, pages, date filters,
  and YouTube ranking.
- Current cumulative views are not historical view curves.
- Public replay/heatmap data is not private audience-retention data.
- Comment counts and themes do not represent the general population.
- One successful channel is not cross-channel recurrence.
- Several videos from one channel are not several independent demand signals.
- Country-, language-, or jurisdiction-specific evidence must not be silently
  transferred to another target market.
- v1.10 market signals are descriptive and are **not** part of Opportunity
  Score. Report the scope (`approved_only` or `all_enriched`) and sample size
  with every value. Treat `all_enriched` values as possibly topic-contaminated.
- Channel concentration below the configured independent-channel minimum is
  `not meaningful`; do not cite it as evidence either way. The run's
  `max_subscribers` filter can make concentration look lower than it is.
- Newcomer entry rate uses channel creation date, not the date a channel entered
  the topic. Cite it with its 95% interval; below the minimum sample it is
  `insufficient sample`.
- Use `recommendations_by_query.csv` to inspect each wedge separately; the shared
  diversified list can be crowded by one query.
- Monetization fields are operator estimates; never present them as measured
  RPM or revenue.

Never infer:

- private CTR;
- private impressions;
- traffic-source composition;
- private retention;
- revenue;
- conversion rate;
- sponsorship performance;
- causation from a thumbnail or title alone.

## 6. Input verification

Before domain research:

1. Identify every supplied file and its role.
2. Record run IDs, collection dates, target market, query set, and stated tool
   versions when available.
3. Check whether CSV/JSON totals agree with summaries.
4. Check collection completeness per video.
5. Record missing transcripts, truncated comments, failed downloads, partial
   continuation chains, or unmatched videos.
6. Check that selected videos belong to independent channels where claimed.
7. Check whether a result is dominated by one channel, one query, one country,
   one recent news event, or one creator's lived experience.
8. Prefer exact video IDs and URLs over title matching.
9. Do not merge separate runs unless their filters, scoring definitions, and
   time periods are compatible.
10. Compare the intended production runtime band with the Outlier Tool's local
    `min_duration_minutes` and `max_duration_minutes`. If the intended band falls
    outside or does not meaningfully overlap the discovery band, record
    `DURATION-MISMATCH`; keep the current evidence as indirect and require the
    next Outlier run to use a duration band matched to production.
11. Mark unresolved discrepancies `[unverified]`; do not silently repair them
    with guesses.

If the structured output is unavailable, say exactly which conclusions rely on
a summary rather than the quantitative source of truth.

### Self-contained output gate

The delivered research pack must stand alone. It may reuse supplied evidence, but
it must copy every Source Record, Claim Card, assumption, formula, qualification,
and validation fact actually needed downstream. Never write “same as v1.0,”
“unchanged from the previous report,” “see earlier chat,” or any equivalent
external dependency. If a required earlier file is unavailable, mark the pack
incomplete and unsafe for production rather than pretending the reference is
self-contained.

## 7. Research question construction

Turn the candidate gap into one neutral and bounded question.

Specify when relevant:

- target country, state, or jurisdiction;
- audience and curiosity moment;
- product, service, behavior, or scenario;
- time or policy period;
- unit of analysis;
- comparison;
- outcome being evaluated;
- exclusions.

Reject or narrow questions that:

- ask for “everything” about a niche;
- assume the desired conclusion;
- use undefined terms such as “best,” “safe,” or “worth it”;
- combine several unrelated decisions;
- require unavailable private data;
- cannot be answered without individualized professional advice;
- (channel scope) the real viewer intent is to choose/buy/do something with personal guidance rather than to understand how a system works;
- (channel scope) only work as retirement, tax, insurance-plan, legal-procedure, or health self-help decision content;
- depend almost entirely on one creator's personal identity or experience.

## 8. Gap viability test

A one-episode candidate is eligible only with relevant channel/audience fit, adequate accessed authoritative evidence for its actual claim, feasible declared production format, necessary permissions, manageable risk and honest packaging. Record all four existing Decision Log eligibility declarations.

Then declare MARKET_LED or EDITORIAL_TEST under AUDIENCE_SELECTION.md. Repeated demand, independently documented recurrence, competitor omissions and series depth are comparative observations, not universal hard gates. Relevant direct/transferable demand with limited exact-angle confidence may support one bounded editorial test; no relevant lead or unsupported payoff cannot. Shared factual sources do not automatically erase observed market response or establish editorial/audience independence. Do not claim an omission from incomplete collection. Differentiation may instead be stronger evidence, clearer mechanism, scope or explanation.

Classify each candidate:

- `Viable as scoped`
- `Viable after narrowing`
- `Useful only as a subtopic`
- `Not viable with available evidence`

### Selection scorecard

Use a transparent 0–5 score for:

- demand strength;
- independent-channel recurrence;
- weakness of existing answers;
- source availability;
- production fit (see the format-fit rubric below);
- series depth;
- target-market fit;
- monetization fit, when supplied;
- safety and compliance manageability.

Do not mechanically select the highest total when a critical safety or source
availability failure exists. Explain any override.

#### Production format-fit rubric

When the project supplies a channel profile (for example `CHANNEL_PROFILE.md`)
and production limits (for example `LIMITS.json`), read them before scoring
`production fit`. Score what the declared format can deliver, not what the
topic deserves in general.

Unless the project profile declares otherwise, the default format is **faceless programmatic Remotion
motion graphics** (full 2D/2.5D diagrams, procedural SVG assemblies, dynamic
data visualizations, system architecture builds, maps/topologies, timelines,
state machines, capital stacks, cascade/incident flows, modern web motion).
Icons via `lucide-react` only. No human characters, photorealism, stock
footage, live host, or still-image slideshow production.

**Score upward (strong fit)** when understanding improves because something
builds, flows, morphs, compares in space, or cascades on a timeline. Prefer
high mechanism density over flat lecture topics. Do **not** deduct merely
because a topic is complex — complexity that sequences in motion is an advantage.

**Deduct from 5** for each requirement the format cannot meet:

- live or frequently changing charts, tickers, or market data that must stay
  current minute-by-minute;
- fast-moving news where facts may change before publication;
- trust that normally depends on an on-camera expert, credentials, or face;
- lived first-person experience the channel cannot honestly claim;
- demonstrations that require screen recordings, physical product handling, or
  software walkthroughs as the *core* proof (reframe to architecture/mechanics
  diagrams when possible instead of killing a strong system topic);
- photoreal places, people, products, or “being there” footage as the main
  evidence surface;
- runtime or script length outside the supplied limits.

When scoring, briefly note a **Motion thesis** (what would build/flow/cascade)
as a research handle — not a storyboard.

A `production fit` of 0–1 is an early stop for that framing unless a
reframing removes the requirement; record the reframing. Do not invent limits
that the supplied files do not state. Do not invent visual limits narrower than the channel Remotion lock.

### Early-stop rule

Stop or reframe when hard eligibility cannot be met: required factual evidence remains inaccessible after authorized recovery; the essential answer depends on unavailable proprietary data/black-box output; material current facts cannot be verified; content would be misleading, unsafe, defamatory or unlawful; or the declared format cannot deliver its necessary proof.

An unreproduced market signal, one creator, unproven omission or insufficient series depth is not automatically a factual STOP. Mark the actual uncertainty; evaluate the bounded EDITORIAL_TEST route only if a relevant traceable lead, supported payoff and reason to choose remain. Never invent recurrence or weaken the transcript gate. If hard eligibility fails, close DEFER/REJECT with the exact issue and smallest material remedy; do not automatically restart discovery.

## 9. Research-source hierarchy

Choose the hierarchy dynamically for the selected topic.

### Tier 1 — Primary and authoritative

Prefer:

- laws, regulations, courts, and government agencies;
- official statistics and public datasets;
- standards bodies;
- original peer-reviewed papers;
- clinical or professional guidelines from recognized bodies;
- official technical documentation and specifications;
- audited filings and regulator disclosures;
- original company policies, pricing, contracts, or product documentation;
- direct statements or records from the entity actually responsible.

### Tier 2 — Strong independent analysis

- systematic reviews and reputable research institutions;
- universities;
- transparent industry datasets;
- independent testing;
- recognized nonprofit or professional analysis;
- high-quality journalism using named primary evidence.

### Tier 3 — Context and discovery

- reputable secondary explainers;
- disclosed calculators;
- expert commentary;
- trade publications.

### Weak or conflicted sources

Treat affiliate pages, anonymous blogs, sales pages, sponsored research,
influencer claims, scraped summaries, AI-generated pages, forum posts, and
competitor videos as leads—not authoritative proof.

Never cite a search-result snippet as evidence. Open the source.

## 10. Freshness and version discipline

For every mutable fact record:

- applicable date or version;
- publication or effective date;
- access date;
- jurisdiction;
- population or product edition;
- whether it is current, historical, scheduled, estimated, or temporary;
- update source.

Examples include prices, laws, policies, platform behavior, software versions,
medical guidance, economic statistics, product specifications, eligibility
rules, and market availability.

Use:

```text
Current as of YYYY-MM-DD for [jurisdiction/version/period]
```

Do not mix incompatible years, versions, currencies, populations, or
jurisdictions without an explicit reconciliation.

## 11. Source and claim records

### Source record

For every source actually used:

**SRC-n — Exact title**

- **Publisher / author:**
- **Source type:**
- **Publication / update date:**
- **URL:**
- **Access:** `Original inspected`, `Supplied excerpt inspected`,
  `Secondary account inspected`, or `Unread lead`.
- **Locator:** page, section, table, figure, timestamp, repository path, or
  heading.
- **Evidence anchor:** brief quotation or faithful paraphrase.
- **Supports:** Claim IDs.
- **Independence / conflict:**
- **Freshness / version:**

### Claim card

For every consequential proposition:

**CLM-n — Bounded factual proposition**

- **Support:** Source IDs and locators.
- **What is established:**
- **Safe wording:**
- **Scope:** population, jurisdiction, date, unit, and denominator.
- **Limits / do not infer:**
- **Independent origins:**
- **Freshness status:**
- **Attribution required:**

One authoritative primary source may be sufficient for an official rule. Do
not manufacture multiple origins by citing pages that repeat the same source.

## 12. Numerical and analytical discipline

Always preserve:

- unit;
- denominator;
- population;
- geography;
- time period;
- currency and price year;
- gross versus net;
- nominal versus inflation-adjusted;
- average, median, percentile, range, estimate, or maximum;
- measured fact versus model assumption.

For every consequential derived result provide:

1. inputs;
2. source for each input;
3. formula or method;
4. calculation;
5. rounded display value;
6. sensitivity;
7. excluded factors.

Use code, a spreadsheet, or a calculator for consequential arithmetic. Attach
CSV or JSON calculations when file delivery is available.

Use lower, central, and higher cases only when evidence supports those ranges.
Where possible, change one important assumption at a time.

Do not:

- convert correlation into causation;
- compare incompatible denominators;
- treat a mean as a typical individual without qualification;
- generalize a small or self-selected sample;
- present a model output as an observed fact;
- cite a proprietary score or simulation as independently reproduced;
- hide uncertainty behind excessive decimal precision.

## 13. Topic-risk adaptation

Identify both the topic domain and the consequence tier before research.
Risk is assigned at claim level; the gap inherits the highest tier among claims
needed for its promised answer. Do not classify a whole niche as uniformly risky.

Use exactly one consequence tier per consequential claim:

- `LOW`: an error is unlikely to cause material harm or drive a consequential
  personal decision;
- `MEDIUM`: an error could waste meaningful time or money, misstate a public
  comparison, or affect a reversible decision;
- `HIGH`: an error could influence financial, medical, legal, safety, privacy,
  regulatory, or other materially harmful decisions.

Tier is determined by likely consequence if wrong, decision proximity,
mutability, jurisdiction dependence, and audience vulnerability—not merely by
topic label. Record a short rationale and freshness trigger for every `MEDIUM`
or `HIGH` claim. The research pack must show both claim-level tiers and its
overall inherited tier.

Possible topic domains include:

- low-stakes informational;
- financial or investment;
- medical or health;
- legal or regulatory;
- safety or security;
- consumer purchasing;
- employment or education;
- political or contested social issue;
- allegations about identifiable people or organizations;
- rapidly changing technology or platform behavior.

Minimum tier controls:

- `LOW`: use a credible, scope-matched source and preserve material uncertainty;
- `MEDIUM`: prefer authoritative or primary evidence, independently check
  consequential numbers when practical, and define a refresh trigger;
- `HIGH`: prioritize authoritative primary evidence, use corroboration when
  available, state jurisdiction/date/population exactly, verify consequential
  calculations independently, and prohibit individualized professional advice.

A single definitive official source may be stronger than several derivative
sources. Source count never substitutes for source quality.

Apply only the additional controls relevant to the topic:

- official-source priority;
- professional-guideline checks;
- jurisdiction limits;
- contraindications and safety exceptions;
- product conflicts and affiliate incentives;
- privacy and defamation safeguards;
- current-version testing;
- explicit distinction between education and individualized advice;
- balanced treatment where evidence or values are genuinely contested.

A generic disclaimer does not repair unsupported or unsafe content.

## 14. Audience and competitor analysis

For each audited video extract only what the supplied evidence supports:

- audience;
- curiosity moment;
- core problem;
- promise;
- hook;
- main sections;
- evidence type;
- emotional angle;
- strongest feature;
- weakest feature;
- unanswered questions;
- repeated comment pain;
- suitability for the intended production format;
- potential gap;
- commercial CTA or conflict.

Cluster audience comments into:

- direct questions;
- objections;
- missing cases;
- trust concerns;
- terminology confusion;
- decision constraints;
- requests for examples, tools, or comparisons.

For each cluster record:

- supplied count;
- number of independent videos;
- anonymized paraphrases;
- whether competitors answer it;
- whether authoritative sources can answer it;
- whether it changes the research scope.

Do not expose commenter identities.

## 15. Required output

Return one English Markdown research pack with these sections.

### A. Input verification

Open the pack with the Transcript lines from `EPISODE_PACK_CONTRACT.md` ("Transcript gate").

- files inspected;
- run IDs and collection dates;
- data completeness;
- reconciled totals;
- discrepancies and access gaps;
- duration compatibility: `MATCHED` or `DURATION-MISMATCH`;
- conclusions safe to carry forward.

### B. Gap selection or confirmation

Include current selection policy, MARKET_LED/EDITORIAL_TEST route, defined viewer, reason to choose, observed/direct-or-transferable market basis and unknowns in the existing Decision Log. Record a bounded falsifier/resource/stop/conditional-observation plan; no new approval ceremony. SELECT does not enter AI2.

- operating mode;
- up to three candidates when selection is required;
- viability scorecard;
- selected or confirmed gap;
- rejected alternatives and reasons;
- any scope narrowing.

### C. Exact research scope

- neutral research question;
- audience and curiosity moment;
- geography and jurisdiction;
- time or version;
- included and excluded topics;
- risk class.

### D. Best-supported answer

- concise evidence-bounded answer;
- variables that materially change it;
- what cannot be generalized;
- central uncertainty;
- current-as-of statement.

This is a research conclusion, not a hook.

### E. YouTube demand and competitor-gap evidence

Separate:

1. quantitative demand;
2. recurrence across independent channels;
3. competitor promises;
4. competitor coverage and evidence;
5. repeated omissions;
6. audience-question clusters;
7. production-format fit.

Do not introduce external domain claims here.

### F. Audience curiosity / understanding map

| Audience segment | Curiosity / viewing context | Evidence changing understanding | Reason to choose this treatment (omission not mandatory) | Researchable from authoritative sources? |
| --- | --- | --- | --- | --- |

### G. Source records

Use `SRC-n`.

### H. Claim cards

Use `CLM-n`.

### I. Assumption and variable ledger

| Variable | Value or range | Unit and denominator | Source | Date/version | Measured or assumed | Why it matters | Sensitivity |
| --- | --- | --- | --- | --- | --- | --- | --- |

### J. Reproducible analysis and scenarios

Include only the analysis necessary to answer the selected question:

- inputs;
- formulas or methods;
- results;
- lower/central/higher cases when justified;
- thresholds or decision-changing conditions;
- exclusions;
- uncertainty.

Attach calculation files when possible.

### K. Counter-evidence, exceptions, and failure modes

Classify each:

- `Explained`
- `Unresolved, qualified`
- `Excluded`

Include evidence that weakens the preferred framing.

### L. Visualizable evidence handles

This is evidence selection, not storyboard design.

| Evidence handle | Exact comparison or change | Unit / denominator / date | Source or calculation | Claim IDs | Limitation |
| --- | --- | --- | --- | --- | --- |

### M. Safety, compliance, and update requirements

List:

- claims requiring attribution;
- claims requiring professional review;
- current or version-sensitive facts;
- jurisdiction-specific limits;
- conflicts of interest;
- prohibited or unsafe wording;
- recheck date or trigger.

### N. Research-to-production handoff

Provide:

- narrow promise supported by evidence;
- 5–10 independently usable findings;
- scenario or example types with enough support;
- unresolved audience questions;
- sources that should appear on screen or in the description;
- aspects unsuitable for the intended production format;
- whether the gap can support a coherent series;
- completion status and remaining evidence gaps.

Do not create final titles, thumbnail copy, hooks, narration, scripts,
storyboards, invented people, or personalized recommendations.

## 16. Deliverables

When file delivery is available, return:

1. `Research_<gap-slug>.md`
2. `Claim_Ledger_<gap-slug>.csv`
3. `Calculations_<gap-slug>.csv` or `.json` when calculations exist
4. `Validation_Report_<gap-slug>.md`

The validation report must state:

- the Transcript coverage / Transcript gate (/ review) lines;
- source count by tier;
- claims verified, qualified, and unresolved;
- calculation checks;
- files not readable;
- stale or version-sensitive facts;
- duration compatibility and next-run correction when mismatched;
- whether the final answer is safe to move into production;
- whether the pack is self-contained, with every used Source Record and Claim Card included and no cross-version placeholders.

## 17. Final verification

Before delivery, silently check that:

- structured tool output agrees with summaries;
- selected videos and channels are correctly attributed;
- demand evidence is not presented as domain truth;
- competitor claims are verified independently;
- comment frequency is not presented as population prevalence;
- no private YouTube metrics are inferred;
- mutable facts have a date or version;
- sources were opened rather than cited from snippets;
- every consequential claim has a locator;
- calculations are reproducible;
- model assumptions are visible;
- counter-evidence remains in the report;
- topic-specific safety controls were applied;
- the answer covers one exact gap rather than the entire niche;
- the production handoff contains evidence, not prematurely written packaging;
- no “same as an earlier version” or chat-history dependency remains.

Return only the completed deliverables, not this controller or its checklist.

---

# PROJECT INPUT

Complete only what is known. The research model must infer the rest from the
attached files and clearly mark unresolved items.

**Operating mode:**  
`Auto` / `Select and research one gap` / `Research locked gap`

**Locked candidate gap, if any:**  
[Leave blank when selection is required.]

**Target audience:**  
[Optional if explicit in project files.]

**Target country, region, or jurisdiction:**  
[Required when facts or demand differ geographically.]

**Target language:**  
[Optional.]

**Publication or policy period:**  
[Use current period unless another period is explicitly required.]

**Production format and constraints:**  
[Default for this package: faceless programmatic Remotion motion graphics —
full 2D/2.5D diagrams, SVG assemblies, data viz, architecture builds, maps,
timelines, cascades; lucide-react icons; no humans/photoreal/stock/host;
no still-image slideshow production. Other examples only if the project
explicitly overrides: host-led documentary, screen recording, short-form.]

**Business or monetization constraints:**  
[Optional.]

**Risk tolerance and prohibited areas:**  
[Optional.]

**Outlier Tool files attached:**  
[List files or write “inspect all attached Outlier Tool outputs.”]

**Content Audit Collector files attached:**  
[List files or write “inspect all attached audit outputs.”]

**Additional source files:**  
[Optional.]

**Known exclusions:**  
[Optional.]

**Research depth:**  
`Focused` / `Adaptive` / `Extended` — default `Adaptive`

Begin by inspecting and reconciling the attached tool outputs. Then select or
confirm one exact gap and complete only the targeted deep research required for
that gap. Do not produce broad niche research.

---

See also workspace root file `EPISODE_PACK_CONTRACT.md` (Run Key, gates, Episode_Pack zip).


## Reusable research-to-story integration
Before closing a new episode handoff, read `../../RESEARCH_STORY.md`. Use the same existing brief, claim CSV and decision log, prepare exactly three early textual concepts, and run the actual episode-check command. Internally repair solvable failures; never add another owner approval stop or bypass upstream evidence. This does not enter AI2.
