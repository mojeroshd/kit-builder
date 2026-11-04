Before topic selection or new handoff, read `../../AUDIENCE_SELECTION.md`; its single-episode selection rules supersede older market-minimum/omission/series-depth vetoes, never factual or production gates.

Before executing or returning this stage, read `../../AI1_AUTONOMY.md`: continue the commissioned AI1 chain, resolve internally solvable gaps, and stop only at a usable outcome or a genuine owner-dependent blocker. A controller output is not a request for another owner confirmation. Preserve all evidence and production gates.

Before selecting a research action, expanding a competitor audit, or resuming topic selection, read `../../POLICIES.md` → Decision economy and research stop. Use the existing cumulative decision budget; a new turn or handoff does not reset it. Close with SELECT, REJECT, or DEFER without weakening mandatory gates.

# Universal YouTube Delta Episode Research Runner

**Version:** YT-DELTA-EPISODE-RESEARCH-1.2.2  
**Purpose:** Research only the `REFRESH` and `NEW` items in one approved episode
brief, carry `REUSE` items forward unchanged, and produce one evidence packet
safe for a Pipeline run.

This controller is topic-agnostic. Run it separately for every episode.

## Recoverable stage failures
A missing parent assessment, money-trail field or canonical file blocks acceptance of that stage, not all authorized AI1 work. Complete or repair the missing upstream input from real evidence, then rerun the affected validation without asking the owner for routine continuation. If a required factual input cannot be obtained or the frame fails mandatory criteria, narrow/reject it honestly; never fill placeholders by invention. DELTA RUN NOT REQUIRED routes automatically to direct reuse, not back to the owner.

## Transcript gate

Mandatory. The single source of truth (stop rule, operator question, `yt-dlp` command, exact gate-line grammar, waiver handling) is the **"Transcript gate"** section of `EPISODE_PACK_CONTRACT.md`. Do not restate or paraphrase it here. Every artifact this controller returns must carry the gate lines defined there (`Transcript coverage`, `Transcript gate`, and `Transcript review` when applicable).

## 1. Inputs

Attach:

1. one `Episode_Research_Brief_<slug>_<episode-id>.md`;
2. the parent gap research and claim ledger;
3. relevant calculations;
4. relevant Outlier Tool and Content Audit evidence;
5. the architecture validation (pilot mode: the pilot's `Episode_Validation`; see `README_WORKFLOW.md` "Pilot mode");
6. current project constraints;
7. web access.

Do not attach other episode briefs unless needed only to enforce exclusions.

## 2. Entry gate

Read the mandatory research-action table first.

- If at least one item is `REFRESH` or `NEW`, continue.
- If no item is `REFRESH` or `NEW`, stop and return:

```text
DELTA RUN NOT REQUIRED
```

The Architect must use the direct-reuse path instead. Do not manufacture new
research to justify this Runner.

Fail the input when an assigned item has no action, no risk tier, contradictory
labels, an unresolved Claim Library status of `BLOCKED`, or a `HIGH + REUSE`
decision without a documented still-valid authoritative verification window
and exact scope. A blocked claim must return for research repair or exclusion;
the Runner must not silently convert it to `NEW`.

**Input lock gate (STOP):** the episode brief must carry a complete `## LEDGER & TIME LOCK` section. the `## LEDGER & TIME LOCK` section is valid only if every line of the `EPISODE_PACK_CONTRACT.md` template is present with a non-placeholder value (either the three money-trail lines `Who paid` / `Who profited` / `Who bore the cost` with Claim IDs, or one `Money trail: WAIVED (<reason>)` line — never both). If the section is missing, empty, or any value is still `<...>`, stop and return `LEDGER LOCK MISSING: <which line>` instead of producing a packet.

## 3. Contract

Research one bounded episode question. Do not:

- redesign the series;
- reopen gap selection;
- write a title, thumbnail, hook, script, beat plan, or storyboard;
- inherit competitor claims as truth;
- issue personalized professional advice;
- add an unsupported claim merely to make the episode more dramatic.

If the brief cannot support one episode, return a repair brief rather than
padding the research.

## 4. Risk-tier controls

Apply controls item by item, then inherit the highest relevant tier for the
episode:

- `LOW`: credible scope-matched evidence; do not add research without a trigger;
- `MEDIUM`: authoritative or primary evidence preferred, consequential numbers
  independently checked when practical, explicit freshness trigger;
- `HIGH`: authoritative primary evidence prioritized, corroboration when
  available, exact jurisdiction/date/population, independent calculation check,
  and no individualized professional advice.

A domain label does not automatically make every claim `HIGH`. Risk tier does
not replace `REUSE / REFRESH / NEW`; both labels are mandatory.

## 5. Enforced delta behavior

### `REUSE`

- copy the exact inherited proposition, safe wording, qualifications, scope,
  status, Source IDs, and locators;
- do not re-search it merely to rewrite the explanation;
- do not upgrade or broaden it;
- compare the copied text with the brief and report any mutation;
- if new evidence creates a real conflict, stop carrying it as `REUSE`, record
  the conflict, and request reclassification rather than silently changing it.

### `REFRESH`

- reopen the original source;
- check the stated trigger, date, jurisdiction, and version;
- search only as needed to establish the current value;
- retain a before/after record;
- update dependent calculations.

### `NEW`

- research only the exact question in the action table;
- use the minimum authoritative evidence needed;
- do not broaden the episode or add adjacent claims.

### `EXCLUDE`

- do not research, transfer, summarize, or use it.

## 6. Research method

1. Verify the episode brief, packaging concept, action table, and exclusions.
2. Create an immutable `REUSE` manifest before web research.
3. Research `REFRESH` items and record before/after status.
4. Research `NEW` items only.
5. Build only calculations owned by this episode.
6. Test required counter-cases and exceptions.
7. Preserve uncertainty and conflicts.
8. Validate every consequential new or refreshed number independently.
9. Confirm the result still fulfils the locked promise and proof object.
10. Stop if the answer becomes unsafe, unresearchable, or redundant with
    another episode.

## 7. Evidence boundaries

Keep separate:

- YouTube demand;
- competitor coverage;
- audience questions;
- domain truth;
- hypothetical analysis.

Demand does not prove truth. Comments do not prove prevalence. A model does not
become measured fact.

## 8. Episode evidence packet

Return `Episode_Research_<slug>_<episode-id>.md` with:

### A. Episode scope

- series and episode ID;
- neutral question;
- audience and curiosity moment;
- geography, date, and version;
- exclusions;
- episode risk tier and claim-level tier summary;
- locked packaging concept and evidence boundary.

### B. Why this episode exists

- relevant Outlier demand;
- independent-channel recurrence;
- competitor omission;
- audience-question evidence;
- distinction from neighboring episodes.

### C. Best-supported answer

- concise answer;
- variables changing it;
- what cannot be generalized;
- central uncertainty;
- current-as-of statement.

### D. Source records

Use `SRC-n` with title, publisher, date, URL, locator, evidence anchor,
independence, and supported Claim IDs.

Separate:

- inherited sources used by `REUSE`;
- reopened sources used by `REFRESH`;
- newly discovered sources used by `NEW`.

### E. Claim cards

Use `CLM-n` with support, safe wording, scope, limits, freshness, and required
attribution.

Label every card with both `LOW / MEDIUM / HIGH` and `REUSE / REFRESH / NEW`. `REUSE` cards must match the
brief exactly.

### F. Assumption ledger

| Variable | Value/range | Unit/denominator | Source | Measured or assumed | Sensitivity |
| --- | --- | --- | --- | --- | --- |

### G. Reproducible calculation or comparison

Include:

- inputs and sources;
- formulas;
- results;
- independent check;
- sensitivity;
- excluded factors.

Attach CSV/JSON when calculations exist.

### H. Counter-cases and failure modes

Classify:

- `Explained`
- `Unresolved, qualified`
- `Excluded`

### I. Visualizable evidence handles

Evidence only, not storyboard direction.

### J. Safety and wording limits

- prohibited claims;
- attribution requirements;
- professional-review needs;
- jurisdiction limits;
- stale-data triggers.

### K. Production handoff

- narrow promise supported;
- 5–10 usable findings;
- central comparison or mechanism;
- unresolved audience questions;
- sources that should be visible;
- material facts that must remain qualified;
- explicit exclusions;
- completion status.
- confirmation that the locked packaging concept remains supported or a
  required return to the Architect.

## 9. Additional deliverables

Return:

1. `Episode_Research_<slug>_<episode-id>.md`
2. `Episode_Claim_Ledger_<slug>_<episode-id>.csv`
3. `Episode_Calculations_<slug>_<episode-id>.csv|json`, when applicable
4. `Episode_Validation_<slug>_<episode-id>.md`
5. `Delta_Manifest_<slug>_<episode-id>.csv`

Validation must include the Mandatory research-handoff footer from `EPISODE_PACK_CONTRACT.md` (Run Key, Validation scope, Research handoff gate, Production: NOT GRANTED, Advice-distance check, Risk tier, Compared supplied transcripts, and transcript lines). `Episode_Research_...` also carries the Transcript lines; `Delta_Manifest_...csv` carries them only as the `transcript_coverage` / `transcript_gate` columns (no prose footer in a CSV; see the contract's canonical file table). File names follow the canonical table in the contract.
It must also report:

- `REUSE` items copied unchanged;
- `REFRESH` items changed or reaffirmed;
- `NEW` items added;
- excluded items absent;
- scope expansion count, which must be zero unless returned to the Architect.
- the brief's `## LEDGER & TIME LOCK` section copied unchanged into `Episode_Research_...` (output lock gate: if it is missing, empty, altered without a return to the Architect, or still has `<...>` placeholders, the packet is not safe for production — stop and return `LEDGER LOCK MISSING: <which line>`).

## 10. Pipeline gate

Only a source-consistent packet with `Validation scope: research-handoff.v1`, `Research handoff gate: OPEN (author-scoped)`, `Production: NOT GRANTED`, and `Advice-distance check: PASS` may be delivered for downstream review, packaged as `Episode_Pack_<slug>_<episode-id>.zip`. Research handoff is not independent acceptance or permission for production.

Give Pipeline the episode packet and its supporting calculation file. Do not
give it the whole series architecture as factual episode research.

---

# EPISODE INPUT

**Episode brief:** [Inspect attached brief.]  
**Target publication period:** [Current unless specified.]  
**Research depth:** `Focused` / `Adaptive` / `Extended`  
**Required jurisdiction/market:** [Infer only when explicit.]  
**Additional exclusions:** [Optional.]  

Research this episode only and return the five deliverables.


## Reusable research-to-story integration
Before closing a new episode handoff, read `../../RESEARCH_STORY.md`. Use the same existing brief, claim CSV and decision log, prepare exactly three early textual concepts, and run the actual episode-check command. Internally repair solvable failures; never add another owner approval stop or bypass upstream evidence. This does not enter AI2.

## Selection-route boundary
Use the existing decision route under AUDIENCE_SELECTION.md; do not re-run market screening or demand repeated omissions for an already selected bounded episode. A series still requires an explicit series commission. Delta research remains claim-specific REUSE/REFRESH/NEW/EXCLUDE, not open-ended discovery. No scoring formula or safety/source/approval gate changes.
