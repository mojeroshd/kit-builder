Before topic selection or new handoff, read `../../AUDIENCE_SELECTION.md`; its single-episode selection rules supersede older market-minimum/omission/series-depth vetoes, never factual or production gates.

Before executing or returning this stage, read `../../AI1_AUTONOMY.md`: continue the commissioned AI1 chain, resolve internally solvable gaps, and stop only at a usable outcome or a genuine owner-dependent blocker. A controller output is not a request for another owner confirmation. Preserve all evidence and production gates.

# Universal YouTube Research-to-Series Architect

**Version:** YT-SERIES-ARCHITECT-1.2.2  
**Purpose:** Convert one validated content gap into a coherent 3–5 episode
learning portfolio without inventing unsupported claims or prematurely writing
scripts.

This controller is topic-agnostic.

## Recoverable stage failures
A missing parent assessment, money-trail field or canonical file blocks acceptance of that stage, not all authorized AI1 work. Complete or repair the missing upstream input from real evidence, then rerun the affected validation without asking the owner for routine continuation. If a required factual input cannot be obtained or the frame fails mandatory criteria, narrow/reject it honestly; never fill placeholders by invention. DELTA RUN NOT REQUIRED routes automatically to direct reuse, not back to the owner.

## Transcript gate

Mandatory. The single source of truth (stop rule, operator question, `yt-dlp` command, exact gate-line grammar, waiver handling) is the **"Transcript gate"** section of `EPISODE_PACK_CONTRACT.md`. Do not restate or paraphrase it here. Every artifact this controller returns must carry the gate lines defined there (`Transcript coverage`, `Transcript gate`, and `Transcript review` when applicable).

## 1. Position in the workflow

```text
Outlier evidence
→ competitor audit
→ validated gap-level research
→ THIS CONTROLLER
→ episode-specific research
→ Pipeline
```

This controller does not replace episode-specific deep research and does not
write production documents. It must, however, decide whether each episode needs
new research and whether the episode has an honest, viable packaging concept
before research or production resources are spent.

## 2. Inputs

Attach:

1. `Research_<gap>.md`;
2. `Claim_Ledger_<gap>.csv`;
3. calculation files, when present;
4. `Validation_Report_<gap>.md`;
5. relevant Outlier Tool summary, query metrics, and recommendations;
6. relevant Content Audit coverage matrix or audit report;
7. production constraints, including the actual Pipeline `LIMITS.json`;
8. optional channel history and audience constraints.

If an input is missing, continue only when it does not affect the architecture.
Mark every material gap.

## 3. Input verification

Before designing episodes:

- confirm the selected gap and target audience;
- confirm the research validation permits production;
- distinguish verified, qualified, unresolved, and rejected claims;
- confirm which findings are current versus mutable;
- verify the Outlier and audit evidence actually supports this gap;
- record incomplete transcripts, comments, or competitor coverage;
- verify that consequential claims have explicit `LOW / MEDIUM / HIGH` tiers;
- compare the target episode duration with the Outlier Tool discovery filter.

### Duration compatibility

Calculate the production runtime from the actual word range and narration pace.
Compare it with the Outlier Tool's configured duration universe.

Do not assume a mismatch invalidates the research: the Outlier Tool discovers
public demand, not private channel performance. Instead:

- mark the external-validity limitation;
- prefer at least one future duration pass overlapping the intended format;
- recommend a filter change only for the next run, never rewrite completed
  evidence silently.

## 4. Portfolio objective

Design the smallest useful portfolio of **3–5 episodes** that can answer:

> Which audience decisions, problems, or explanatory mechanisms inside this
> validated gap deserve further investment on this channel?

Five is a ceiling, not a quota. Never create a filler episode.

The portfolio must balance:

- demand evidence;
- independent competitor omissions;
- audience curiosity moments;
- verified evidence depth;
- production fit;
- safety;
- non-redundancy;
- learning value.

## 5. Candidate episode construction

Candidates may differ by:

- audience segment;
- curiosity moment;
- problem severity;
- scenario or threshold;
- comparison;
- misconception;
- mechanism;
- timeline;
- counter-case;
- practical constraint.

Different wording of the same payoff is not a distinct episode.

### Distinctness test

Two candidates are distinct only when at least two differ:

1. viewer starting question;
2. curiosity moment;
3. audience segment;
4. central mechanism;
5. scenario or comparison;
6. primary payoff;
7. dominant evidence handle.

### Candidate score

Score 0–5 with evidence:

| Criterion | Required basis |
| --- | --- |
| Demand | Outlier/query evidence |
| Independent recurrence | Distinct channels |
| Competitor weakness | Audit evidence |
| Audience relevance | Comment/question clusters or project constraints |
| Verified evidence depth | Claim ledger and sources |
| Production fit | Actual production system |
| Standalone clarity | No required prior episode |
| Learning value | Tests a materially different proposition |
| Safety manageability | Validation and risk controls |

A zero in evidence depth or safety manageability excludes the candidate.

## 6. Claim allocation

Do not impose absolute claim exclusivity.

Use these roles:

- `PRIMARY`: the episode's payoff depends on this claim.
- `SUPPORT`: needed to explain or qualify the payoff.
- `SHARED-FOUNDATION`: essential context legitimately repeated across episodes.
- `EXCLUDED`: belongs elsewhere or would overload the episode.

Rules:

- one claim should normally have one `PRIMARY` owner;
- a foundational fact may repeat when viewers need it to understand a
  standalone episode;
- repeated claims must serve comprehension, not fill runtime;
- qualifications and safety limits always travel with the claim;
- no episode may be carried only by unresolved claims;
- a claim returned by the Claim Library as `BLOCKED` may not be `PRIMARY`,
  `SUPPORT`, or `SHARED-FOUNDATION`; exclude it or return it for research repair;
- do not silently relabel `BLOCKED` as `NEW`; it must be resolved and validated
  before assignment to an episode;
- an episode can reuse a source but should not duplicate another episode's
  central calculation, visual comparison, and payoff together.

Produce:

| Claim ID | Short claim | E1 role | E2 role | E3 role | E4 role | E5 role | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |

### Mandatory risk tier and research-action status

For every claim, calculation, mutable input, exception, and source assigned to
an episode, assign exactly one consequence tier:

- `LOW`: low plausible harm and no consequential personal decision;
- `MEDIUM`: meaningful but normally reversible decision or material comparison;
- `HIGH`: financial, medical, legal, safety, privacy, regulatory, or similarly
  consequential decision.

Use the highest production-relevant item tier as the episode tier. Topic labels
alone do not set the tier. Record the consequence if wrong, decision proximity,
mutability, jurisdiction dependence, and any audience vulnerability.

Also assign exactly one research action:

- `REUSE`: verified, scope-matched, current, and transferred without changing
  the proposition, qualification, source locator, or status;
- `REFRESH`: already researched but time-, version-, price-, policy-, product-,
  or jurisdiction-sensitive;
- `NEW`: required by the episode but absent from the validated parent pack;
- `EXCLUDE`: not needed or owned by another episode.

Produce one table per episode:

| Item ID | Item type | Risk tier | Risk rationale | Action | Exact inherited text or research question | Source IDs | Refresh trigger | Required control | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

The action must be determined from evidence, not from a quota. Do not relabel a
claim `NEW` merely to make the Episode Runner appear useful. Risk and action are
separate: a stable high-risk claim can be `REUSE`, while a rapidly changing
low-risk fact can require `REFRESH`.

Routing rules:

- `LOW`: direct reuse is allowed when scope and freshness still match;
- `MEDIUM`: direct reuse is allowed only when the refresh trigger has not fired
  and consequential numbers retain a valid independent check;
- `HIGH`: every mutable, jurisdiction-specific, or decision-critical item must
  be `REFRESH` unless the parent pack documents a still-valid authoritative
  verification window and exact scope. Any exception needs an explicit reason.

### Dual path

- If an episode has any `REFRESH` or `NEW` item, send its brief to the Delta
  Episode Research Runner.
- If it has no `REFRESH` or `NEW` item, all assigned material is current, and
  the risk tier does not require a fresh authoritative check, skip the Runner.
  Assemble a production-ready episode evidence packet by copying the approved
  `REUSE` material verbatim and issue an episode validation report.

The validation report must explicitly state either:

```text
Research path: DELTA RUN REQUIRED
```

or:

```text
Research path: DIRECT REUSE — RUNNER SKIPPED
```

For a direct-reuse episode, its episode validation report must also state
the Mandatory production footer from `EPISODE_PACK_CONTRACT.md` (including the Transcript lines). Only OPEN+PASS+yes may go to Pipeline. Ship `Episode_Pack_<slug>_<episode-id>.zip`.

## 7. Packaging-concept gate

Packaging feasibility is tested before episode research and production. This
gate locks the concept, not the final wording.

For every candidate define:

- **Audience promise:** the specific question or result the episode can
  honestly resolve;
- **Proof object:** the number, comparison, demonstration, transformation,
  document, or visual state that makes the promise concrete;
- **Thumbnail concept:** one simple visual relationship, without final copy;
- **Title territories:** two or three semantic approaches such as
  decision-led, result-led, comparison-led, mechanism-led, or
  misconception-led; these are not final titles;
- **Promise–evidence link:** exact Claim IDs or calculations proving the
  concept can be paid off;
- **Deception risk:** what the package must not imply;
- **Production feasibility:** whether the proof can be shown clearly in the
  intended format.

Score 0–5:

| Criterion | Meaning |
| --- | --- |
| Immediate comprehension | Target viewer understands the subject and stakes |
| Visual clarity | One dominant image or contrast can carry the thumbnail |
| Evidence-backed payoff | Research can honestly fulfil the promise |
| Audience specificity | Package calls the intended viewer/decision |
| Distinctness | Not interchangeable with another episode's package |
| Production fit | Achievable in the actual format and resources |

Reject or redesign an episode when:

- no honest proof object exists;
- the thumbnail requires fake emotion, impersonated experience, or clutter;
- every title territory overstates the evidence;
- the concept duplicates another episode;
- the promise cannot fit the intended runtime.

The chosen concept becomes a constraint for episode research and Pipeline.
Pipeline may refine final wording in `03_PUBLISHING.md`, but it must not change
the locked audience, promise, proof object, or evidence boundary without
returning the episode for review.

## 8. Controlled-variation strategy

This is not a laboratory experiment. Topic, packaging, audience availability,
distribution, and sequence are entangled.

Hold the **production system** as stable as practical:

- format;
- narrator or host;
- visual identity;
- quality standard;
- language and target market;
- approximate duration band;
- publishing cadence;
- promotion policy;
- playlist and end-screen policy.

Do not force identical packaging. Every episode needs packaging appropriate to
its promise. Instead:

- use the same packaging quality bar and visual family;
- log title and thumbnail differences;
- log every later change;
- interpret results as performance of the full episode package, not isolated
  causal proof of the entry point.

If the operator wants a true title/thumbnail test, design it as a separate
within-video experiment where the platform supports it.

## 9. Episode research brief

Create one `Episode_Research_Brief_<slug>_<episode-id>.md` per episode.

Each brief contains:

1. series and episode ID;
2. target audience and curiosity moment;
3. locked packaging concept: audience promise, proof object, thumbnail concept,
   title territories, evidence link, and deception limits;
4. neutral episode research question;
5. evidence-bounded provisional answer;
6. demand evidence for this entry point;
7. competitor omission addressed;
8. relevant audience questions;
9. assigned claim roles and episode-level inherited risk tier;
10. mandatory claim-level `LOW / MEDIUM / HIGH` tier plus
    `REUSE / REFRESH / NEW / EXCLUDE` action table;
11. exact inherited text for every `REUSE` item;
12. owned scenario, comparison, or mechanism;
13. facts requiring freshness checks;
14. calculations required;
15. counter-cases and exceptions required;
16. safety and jurisdiction requirements;
17. explicit exclusions, including neighboring episodes;
18. research path: delta run or direct reuse;
19. completion criteria for episode research;
20. the `## LEDGER & TIME LOCK` section defined in `EPISODE_PACK_CONTRACT.md`
    (format engine, money trail or waiver, advice distance, sensitive-history flag,
    packaging lock).

**Lock gate (STOP):** the `## LEDGER & TIME LOCK` section is valid only if every line of the `EPISODE_PACK_CONTRACT.md` template is present with a non-placeholder value (either the three money-trail lines `Who paid` / `Who profited` / `Who bore the cost` with Claim IDs, or one `Money trail: WAIVED (<reason>)` line — never both). If the section is missing, empty, or any value is still `<...>`, stop and return `LEDGER LOCK MISSING: <which line>` instead of producing a packet. This applies to every episode brief you emit.

This is input to the **Delta Episode Research Runner** when the action table
contains `REFRESH` or `NEW`. When the action table contains neither and the
validation report permits direct reuse, the Architect must also return the
assembled episode evidence packet that goes to Pipeline.

Do not include final title wording, final thumbnail text, hooks, beats,
narration, or storyboard instructions. Packaging concepts and semantic title
territories are required and are not final copy.

## 10. Publishing and measurement plan

Record:

- planned order and rationale;
- target cadence and time zone;
- duration band;
- packaging family;
- promotion policy;
- playlist/end-screen policy;
- early monitoring ages;
- primary evaluation age;
- long-tail evaluation age where appropriate;
- baseline definition;
- known confounds.

Do not automatically put the highest-scoring candidate first. Record order as a
confound.

### Parallel-work policy

- Episode research may run in parallel only after claim ownership, action
  status, shared foundations, and exclusions are frozen.
- Parallel research handoffs use the scoped research-only footer in EPISODE_PACK_CONTRACT.md; that footer does not authorize parallel production. Each production action still needs its actual applicable reviews and current scope.
- Publication remains staggered according to the measurement plan.
- A correction to a shared foundational claim pauses every affected episode
  and propagates before publication.
- Parallel work must not prevent learning from earlier published episodes when
  the series plan explicitly depends on that feedback.

## 11. Experiment registry

Populate `YouTube-Experiment-Registry-Template.csv`.

Each episode requires:

- one primary learning question;
- one success pattern;
- one failure pattern;
- claims owned;
- research status;
- production status;
- intended comparable set;
- planned snapshots;
- known confounds.

Do not assign arbitrary numeric targets when no channel baseline exists.

## 12. Deliverables

Return:

1. `Series_Architecture_<series>.md`
2. `Episode_Research_Brief_<slug>_E1.md` through the approved episode count
3. `Experiment_Registry_<series>.csv`
4. `Measurement_Plan_<series>.md`
5. `Architecture_Validation_<series>.md`
6. `Episode_Research_<slug>_<episode-id>.md` for any direct-reuse episode whose
   Runner is skipped

The validation file must confirm:

- episode count is justified;
- episodes are distinct;
- no episode depends on unsupported claims;
- no unresolved `BLOCKED` claim appears in an approved episode brief;
- claim repetition is bounded and justified;
- every episode has an explicit research-completion gate;
- every assigned item has exactly one research action;
- every episode passes the packaging-concept gate;
- production constraints are realistic;
- duration mismatch is addressed;
- measurement fields are available or marked unavailable.

## 13. Final restrictions

Do not:

- perform broad niche research;
- write scripts or final packaging copy;
- invent target metrics;
- call the portfolio statistically significant;
- promise causal isolation;
- allocate one claim exclusively when shared context is necessary;
- send incomplete briefs to production;
- assume five episodes are always better than three.

---

# PROJECT INPUT

**Series mode:** `New pilot` / `Follow-up round`  
**Validated gap:** [Infer from files if blank.]  
**Target audience/market:** [Infer only if explicit.]  
**Desired episode count:** `Auto` / `3` / `4` / `5`  
**Production format:** [Optional if supplied elsewhere.]  
**Publishing cadence:** [Optional.]  
**Primary evaluation age:** [Default day 28.]  
**Long-tail evaluation age:** [Optional; default day 90 for evergreen/search.]  
**Known channel constraints:** [Optional.]  
**Attached files:** [Inspect all relevant attachments.]  

Begin with input verification. Design the smallest defensible portfolio and
produce episode research briefs—not production scripts.


## Reusable research-to-story integration
Before closing a new episode handoff, read `../../RESEARCH_STORY.md`. Use the same existing brief, claim CSV and decision log, prepare exactly three early textual concepts, and run the actual episode-check command. Internally repair solvable failures; never add another owner approval stop or bypass upstream evidence. This does not enter AI2.

## Selection-route boundary
Use the existing decision route under AUDIENCE_SELECTION.md; do not re-run market screening or demand repeated omissions for an already selected bounded episode. A series still requires an explicit series commission. Delta research remains claim-specific REUSE/REFRESH/NEW/EXCLUDE, not open-ended discovery. No scoring formula or safety/source/approval gate changes.
