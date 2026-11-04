Before topic selection or new handoff, read `../../AUDIENCE_SELECTION.md`; its single-episode selection rules supersede older market-minimum/omission/series-depth vetoes, never factual or production gates.

Before executing or returning this stage, read `../../AI1_AUTONOMY.md`: continue the commissioned AI1 chain, resolve internally solvable gaps, and stop only at a usable outcome or a genuine owner-dependent blocker. A controller output is not a request for another owner confirmation. Preserve all evidence and production gates.

Before selecting a research action, expanding a competitor audit, or resuming topic selection, read `../../POLICIES.md` → Decision economy and research stop. Use the existing cumulative decision budget; a new turn or handoff does not reset it. Close with SELECT, REJECT, or DEFER without weakening mandatory gates.

# Universal YouTube Evidence-to-Learning Workflow

**Version:** YT-WORKFLOW-1.3.2 (format-fit rubric; Outlier v1.10 market-signal interpretation)  
**Scope:** Any topic, niche, language, market, or channel stage.

## System map

```text
1. YouTube Outlier Research Tool
   Finds bounded public demand signals and candidate videos.

2. Human Topic-Relevance Gate
   Approves only semantically relevant results before niche comparison.

3. YouTube Content Audit Collector
   Collects public competitor evidence without strategic conclusions. Audit in
   the smallest useful bounded sample, then expand only for a named decision-changing issue within the cumulative budget. Market uncertainty alone routes to explicit MARKET_LED/EDITORIAL_TEST assessment; unresolved hard eligibility closes DEFER/REJECT.

4. YouTube Gap Deep Research Controller
   Selects or confirms one gap and verifies the domain truth in a self-contained pack.

5A. Pilot Fast Track — default for a new or unproven channel
   Locks one packaging concept and prepares one bounded episode packet.

5B. Research-to-Series Architect — conditional
   Designs a 3–5 episode portfolio only when first-party evidence or an explicit
   commissioning need justifies a series.

6. Delta Episode Research Runner
   Researches only REFRESH and NEW items. It is skipped when verified REUSE
   evidence is sufficient.

7. Pipeline
   Converts one validated episode packet into plan, script, storyboard, and
   publishing documents.

8. Production and publication
   Remain operator-owned.

9. Post-Publish Evaluator
   Compares matched-age analytics and determines whether to expand, revise, or stop.
```

## Required rule

Never send a broad gap-level research pack directly through Pipeline multiple
times. Each episode must receive its own bounded research pack. Reuse verified
source records where valid, but refresh mutable facts and calculate only the
scenario owned by that episode.

Before episode research, lock a packaging **concept**: audience promise, proof
object, thumbnail concept, and title territories. Final wording remains
Pipeline's job.

## Files in this package

### Core — use for every new gap

- `README_WORKFLOW.md`
- `Outlier-to-Audit-Handoff-v1.1.2.md`
- `make_audit_input.py`
- `YouTube-Gap-Deep-Research-v1.1.3.md`
- `YouTube-Pilot-Fast-Track-v1.0.2.md`
- `YouTube-Experiment-Registry-Template.csv`
- `YouTube-Post-Publish-Evaluator-v1.0.md`
- `YouTube-Analytics-Snapshot-Template.csv`
- `YouTube-Publish-Change-Log-Template.csv`

### Conditional

- `YouTube-Research-to-Series-Architect-v1.2.2.md`: use after a pilot when evidence justifies a portfolio, or when the operator explicitly commissions a series;
- `YouTube-Delta-Episode-Research-Runner-v1.2.2.md`: only when an episode has `REFRESH` or `NEW`;
- `YouTube-Audit-Saturation-Template.csv`: only when deciding whether to expand beyond the initial audit batch.

### Optional — normally useful from the second series onward

- `YouTube-Claim-Library-Controller-v1.1.md`
- `YouTube-Claim-Library-Template.csv`

Test files and changelogs are maintenance references, not workflow steps.

## Recommended use

Run the controllers inside the AI1 session that loaded `START_PROMPT.md`, with real file-reading capabilities. Start a new chat only when context runs out, after delivering the project-memory update.

### Before production

1. Complete the Outlier topic-relevance review and use approved-only rows for comparison.
2. Audit the smallest decisive competitor set under AUDIENCE_SELECTION.md; no universal minimum three-channel recurrence or mandatory saturation expansion. Log budget/access limits honestly.
3. Run the Gap Deep Research Controller once per selected gap and require a self-contained pack.
4. For a new or unproven channel, run the Pilot Fast Track for one episode. Use the Series Architect instead only when first-party evidence or an explicit commissioning need justifies 3–5 episodes.
5. Run the Delta Episode Research Runner only when the selected route assigns `REFRESH` or `NEW`.
6. Give only the validated episode packet and its calculation file to Pipeline.
7. Stop AI1 at its usable research outcome. Only after the separate existing approvals may AI2/production/publication proceed. This software change grants none.

### After publication

1. Record snapshots at consistent video ages.
2. Record every packaging, promotion, scheduling, or availability change.
3. Run the Post-Publish Evaluator after the planned evaluation window.
4. Treat the result as directional evidence, not causal proof.
5. Feed only proposed public-search queries and justified filter changes into
   the next Outlier Tool run.

## Default checkpoints

- Early operational check: 24 and 72 hours.
- Directional comparison: day 7.
- Primary pilot comparison: day 28.
- Longer-tail check when the niche is search/evergreen-led: day 60 or 90.

Change these only when channel history shows a different discovery cycle.

## Confidence rule

- Fewer than 5 pilot episodes: exploratory.
- Fewer than 10 comparable baseline uploads: low-confidence channel baseline.
- One winning episode: signal only.
- Repeated performance across a second round: stronger directional evidence.
- None of these conditions alone establish causation or statistical
  significance.

## Transcript gate (mandatory)

Defined once in `EPISODE_PACK_CONTRACT.md` ("Transcript gate"): stop rule, one operator question (A supply files / B waive), `yt-dlp` command with a language parameter, and the exact `Transcript coverage` / `Transcript gate` / optional `Transcript review` lines that every artifact carries. A `BLOCKED` or missing gate line keeps `Production gate: CLOSED`.

## Template enums

- Research action (per item): `REUSE | REFRESH | NEW | EXCLUDE`. The Experiment Registry has `reuse_item_ids`, `refresh_item_ids`, `new_item_ids` and `exclude_item_ids`.
- Claim Library `status`: `VERIFIED | QUALIFIED | UNRESOLVED | BLOCKED`. `BLOCKED` claims may not be PRIMARY or enter an episode brief.
- Claim Library risk: `risk_tier` (`LOW|MEDIUM|HIGH`, drives gates) and `risk_class` (free-text topic category, e.g. `personal-decision`, `mutable-statistic`); only `risk_tier` is used by the gates.

## Pilot mode (new channel)

The Delta Runner and the Post-Publish Evaluator list some series-only inputs. In pilot mode they are optional with these substitutes: *architecture validation* → the pilot's `Episode_Validation`; `Series_Architecture_<series>.md` → the pilot's `Episode_Research_Brief`; `Experiment_Registry_<series>.csv` → a one-row registry for E1. With fewer than 10 comparable uploads the Evaluator runs in its low-confidence mode (§ "fewer than 10 comparable videos") and reports a signal, not a baseline comparison.

## Audit-input naming

`make_audit_input.py` writes `<output>` and `<output stem>_review.csv`. Use `videos_batch_1.txt` / `videos_batch_1_review.csv`, `videos_batch_2.txt` … and pass the *file* to the collector (`yt-audit collect --input videos_batch_1.txt`). The script exits non-zero and writes nothing when no video is selected.

## C11.3.2 approval-safe handoff
Use a human-approved row export with `review_status=approved` as input to `make_audit_input.py`, BEFORE applying batch or channel caps. Raw `insights.py` discovery outputs and their scores/recurrence are unchanged and are not an approved-only analysis. Missing, blank, rejected or unknown review status is excluded by default. Explicit `--allow-unapproved` is an exploratory compatibility bypass only; its warning is not relevance approval and its output must not enter a production handoff. Do not change scoring or demand thresholds to rescue a topic.


## Reusable research-to-story integration
Before closing a new episode handoff, read `../../RESEARCH_STORY.md`. Use the same existing brief, claim CSV and decision log, prepare exactly three early textual concepts, and run the actual episode-check command. Internally repair solvable failures; never add another owner approval stop or bypass upstream evidence. This does not enter AI2.
