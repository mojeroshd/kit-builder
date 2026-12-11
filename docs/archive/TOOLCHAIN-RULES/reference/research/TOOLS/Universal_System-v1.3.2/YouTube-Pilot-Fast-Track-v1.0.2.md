Before topic selection or new handoff, read `../../AUDIENCE_SELECTION.md`; its single-episode selection rules supersede older market-minimum/omission/series-depth vetoes, never factual or production gates.

Before executing or returning this stage, read `../../AI1_AUTONOMY.md`: continue the commissioned AI1 chain, resolve internally solvable gaps, and stop only at a usable outcome or a genuine owner-dependent blocker. A controller output is not a request for another owner confirmation. Preserve all evidence and production gates.

Before selecting a research action, expanding a competitor audit, or resuming topic selection, read `../../POLICIES.md` → Decision economy and research stop. Use the existing cumulative decision budget; a new turn or handoff does not reset it. Close with SELECT, REJECT, or DEFER without weakening mandatory gates.

# Universal YouTube Pilot Fast Track

**Version:** YT-PILOT-FAST-TRACK-1.0.2 (adds explicit format-fit check)  
**Purpose:** Convert one validated gap into one bounded pilot episode before spending resources on a 3–5 episode series.

## Recoverable stage failures
A missing parent assessment, money-trail field or canonical file blocks acceptance of that stage, not all authorized AI1 work. Complete or repair the missing upstream input from real evidence, then rerun the affected validation without asking the owner for routine continuation. If a required factual input cannot be obtained or the frame fails mandatory criteria, narrow/reject it honestly; never fill placeholders by invention. DELTA RUN NOT REQUIRED routes automatically to direct reuse, not back to the owner.

## Transcript gate

Mandatory. The single source of truth (stop rule, operator question, `yt-dlp` command, exact gate-line grammar, waiver handling) is the **"Transcript gate"** section of `EPISODE_PACK_CONTRACT.md`. Do not restate or paraphrase it here. Every artifact this controller returns must carry the gate lines defined there (`Transcript coverage`, `Transcript gate`, and `Transcript review` when applicable).

## 1. When to use

Use this route when all are true:

- the channel or format has little useful first-party performance history;
- one case has an actual relevance/competitor/evidence assessment under AUDIENCE_SELECTION.md, using MARKET_LED or a bounded EDITORIAL_TEST; an exact-angle outlier is not mandatory;
- the operator wants one pilot, not a precommitted series;
- the gap has enough evidence for one honest proof object;
- the research plan describes a feasible, conditional publication/observation path; actual analytics and publication approval are not prerequisites for AI1 and are never invented.

Do not use it to bypass missing evidence, a failed safety gate, unresolved topic relevance, or an unusable research pack. Use the Series Architect immediately only when the operator explicitly needs a portfolio, a proven channel already has comparable baselines, or several episodes must be commissioned together.

## 2. Required inputs

1. Self-contained `Research_<gap>.md`;
2. `Claim_Ledger_<gap>.csv`;
3. calculation files when present;
4. `Validation_Report_<gap>.md` marked safe to continue;
5. actual direct/transferable demand lead and relevance-review provenance; approved-only Outlier export when used, with unknowns explicit (not a mandatory exact-angle outlier);
6. Content Audit coverage or audit report;
7. actual production constraints, including Pipeline `LIMITS.json`;
8. target market, language, format, and publication period;
9. the audit pack's Transcript gate lines (and `waivers/` when WAIVED).

Reject any parent pack that relies on unavailable earlier versions, says “same as v1.0,” omits used Source Records or Claim Cards, or requires the production agent to reconstruct evidence from chat history.

## 3. Pilot selection

Choose the single pilot entry point with the strongest combination of:

- approved topic relevance;
- observed direct/transferable demand and its limits; recurrence, where actually evidenced, is comparative;
- a reason to choose this treatment (clearer mechanism, proof, scope or real omission);
- a specific audience curiosity/understanding question;
- authoritative source availability;
- one clear visual proof object;
- fit with the production format, scored with the Gap Deep Research
  production format-fit rubric against the supplied channel profile and
  `LIMITS.json`;
- manageable safety and compliance risk;
- learning value for the day-28 decision.

Reject a pilot candidate whose production fit is 0–1 unless a documented
reframing removes the failing requirement (for example live charts, fast news,
on-camera credibility, or claimed lived experience).

Do not choose merely the largest Opportunity Score. Scores screen candidates; actual relevance and hard evidence determine eligibility. Record the selected route in the existing Decision Log. Unknown exact-angle demand can support one bounded EDITORIAL_TEST, not a proven-demand or false-outlier label.

## 4. Packaging-concept gate

Lock before episode research:

- target audience and curiosity moment;
- audience promise;
- proof object;
- thumbnail concept;
- exactly three preliminary title-thumbnail concepts under RESEARCH_STORY.md (textual only; not final images);
- exact Claim IDs or calculations that pay off the promise;
- deception limits;
- explicit exclusions;
- production runtime derived from the real word limits and narration pace.

Reject the concept if it needs a fake personal story, unsupported certainty, a proof object the format cannot show, a promise broader than the evidence, second-person personal advice, product/plan picks, or a payoff that is a viewer action ('what you should do') rather than an understanding of the mechanism or story. For this channel, lock a curiosity/understanding gap rather than a household decision moment whenever both are possible.

## 5. Claim routing

For every claim, calculation, mutable input, exception, and source used by the pilot, assign:

- consequence tier: `LOW`, `MEDIUM`, or `HIGH`;
- research action: `REUSE`, `REFRESH`, `NEW`, or `EXCLUDE`.

Use the same meanings and safety controls as the Series Architect. A mutable or jurisdiction-specific `HIGH` item normally requires `REFRESH`. `BLOCKED` material cannot enter the pilot.

If any item is `REFRESH` or `NEW`, run the Delta Episode Research Runner for this episode (pilot mode: use this pilot's `Episode_Validation` where the Runner asks for an architecture validation). After publication, the Post-Publish Evaluator runs in pilot mode (see `README_WORKFLOW.md`). If all items are valid `REUSE` and the risk controls permit it, create a direct-reuse validation report instead. Never invent new research just to force the Delta Runner.

## 6. Required deliverables

Return one bounded packet (names and zip membership exactly as the canonical file table in `EPISODE_PACK_CONTRACT.md`; on this direct-reuse path the Brief doubles as `Episode_Research_...`, and the pack also needs `HANDOFF_README.md`):

1. `Episode_Research_Brief_<slug>_E1.md`
2. `Episode_Claim_Ledger_<slug>_E1.csv`
3. `Episode_Calculations_<slug>_E1.csv|json`, when applicable
4. `Episode_Validation_<slug>_E1.md`
5. `Episode_Decision_Log_<slug>_E1.md`

The brief must contain:

- audience and curiosity moment;
- locked packaging concept;
- neutral research question and evidence-bounded answer;
- actual direct/transferable demand reference, confidence and limitations;
- documented reason to choose; do not require or invent a competitor omission;
- audience-question origin (a creator hypothesis is not a collected comment);
- current selection record, supported proof claim IDs and bounded learning/resource/stop plan;
- 4–9 provisional narrative turns, not a script;
- claim/action table;
- source records used by the episode;
- visualizable evidence handles;
- prohibited wording and exclusions;
- Pipeline constraints;
- the `## LEDGER & TIME LOCK` section defined in `EPISODE_PACK_CONTRACT.md`.

**Lock gate (STOP):** the `## LEDGER & TIME LOCK` section is valid only if every line of the `EPISODE_PACK_CONTRACT.md` template is present with a non-placeholder value (either the three money-trail lines `Who paid` / `Who profited` / `Who bore the cost` with Claim IDs, or one `Money trail: WAIVED (<reason>)` line — never both). If the section is missing, empty, or any value is still `<...>`, stop and return `LEDGER LOCK MISSING: <which line>` instead of producing a packet.

The validation report must state exactly:

```text
Research path: DELTA RUN REQUIRED
```

or:

```text
Research path: DIRECT REUSE — RUNNER SKIPPED
```

Use the **Mandatory research-handoff footer** in `EPISODE_PACK_CONTRACT.md`: `Validation scope: research-handoff.v1`, `Research handoff gate: OPEN (author-scoped)`, `Production: NOT GRANTED`, `Advice-distance check: PASS`, Run Key, Risk tier, Compared supplied transcripts and transcript lines. This is research delivery only; independent review and separate production permissions remain required. Ship as `Episode_Pack_<slug>_<episode-id>.zip`.

## 7. Production handoff

Give Pipeline only the validated episode packet and supporting calculation file. Do not attach the full competitor transcript collection or unrelated episode ideas. Pipeline may refine final title and thumbnail wording but may not change the locked audience, promise, proof object, evidence boundary, or deception limits.

## 8. Post-publish decision

Keep the production system and logging policy stable. Capture analytics at 24 hours, 72 hours, day 7, and day 28. Record title, thumbnail, scheduling, promotion, availability, and edit changes.

At day 28:

- run the Post-Publish Evaluator;
- treat one result as directional, not causal proof;
- use the Series Architect only when the pilot and evidence justify further investment;
- otherwise revise the gap, packaging, or query brief instead of manufacturing a series.

## 9. Final checks

Before delivery confirm:

- all Outlier rows used in the decision are approved for topic relevance;
- the parent research is self-contained;
- every consequential claim has source, locator, risk tier, action, and qualification;
- calculations reproduce;
- the proof object pays off the promise;
- exclusions prevent scope creep;
- the runtime overlaps the discovery universe or the mismatch is logged;
- the packet contains no script, storyboard, or final title.


## Reusable research-to-story integration
Before closing a new episode handoff, read `../../RESEARCH_STORY.md`. Use the same existing brief, claim CSV and decision log, prepare exactly three early textual concepts, and run the actual episode-check command. Internally repair solvable failures; never add another owner approval stop or bypass upstream evidence. This does not enter AI2.
