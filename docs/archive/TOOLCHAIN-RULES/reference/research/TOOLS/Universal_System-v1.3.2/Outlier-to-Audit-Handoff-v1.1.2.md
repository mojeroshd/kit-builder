Before topic selection or new handoff, read `../../AUDIENCE_SELECTION.md`; its single-episode selection rules supersede older market-minimum/omission/series-depth vetoes, never factual or production gates.

Before executing or returning this stage, read `../../AI1_AUTONOMY.md`: continue the commissioned AI1 chain, resolve internally solvable gaps, and stop only at a usable outcome or a genuine owner-dependent blocker. A controller output is not a request for another owner confirmation. Preserve all evidence and production gates.

# Outlier-to-Audit Handoff

**Version:** YT-OUTLIER-AUDIT-HANDOFF-1.1.2  
**Purpose:** Create a reviewable `videos_batch_N.txt` (`videos.txt` for a single batch) from Outlier Tool diversified
recommendations without silently treating algorithmic ranking as final
editorial selection.

## Transcript gate

Mandatory. The single source of truth (stop rule, operator question, `yt-dlp` command, exact gate-line grammar, waiver handling) is the **"Transcript gate"** section of `EPISODE_PACK_CONTRACT.md`. Do not restate or paraphrase it here. Every artifact this controller returns must carry the gate lines defined there (`Transcript coverage`, `Transcript gate`, and `Transcript review` when applicable).

## Use

Input:

```text
diversified_recommendations.csv
```

Optional helper example for an explicitly warranted wider comparison: select only the smallest useful set within the existing budget. There is no mandatory 5–8-video initial batch for a single episode:

```text
python make_audit_input.py diversified_recommendations.csv --output videos_batch_1.txt --limit 8 --max-per-channel 1
```

Add another targeted batch only for a named decision-changing issue; the command below is an optional example, not an automatic expansion instruction. Pass prior review files so earlier video IDs and channel counts remain excluded:

```text
python make_audit_input.py diversified_recommendations.csv --output videos_batch_2.txt --limit 3 --max-per-channel 2 --prior-review videos_batch_1_review.csv
```

Score thresholds are optional and must not silently replace editorial review:

```text
python make_audit_input.py diversified_recommendations.csv --output videos_batch_1.txt --limit 8 --min-opportunity 60 --max-per-channel 1
```

The script:

- validates 11-character video IDs;
- preserves recommendation order;
- applies optional score and channel caps across current and prior batches;
- excludes video IDs already selected in supplied prior review files;
- removes duplicates;
- writes one video ID per line;
- writes a companion review CSV;
- never contacts YouTube;
- never changes the Outlier database.

## Required review

Before passing `videos.txt` to Content Audit Collector, confirm:

- target market and language;
- independent-channel diversity;
- no clearly irrelevant geography;
- no accidental Shorts/live streams when out of scope;
- useful spread of competitor answers and packaging;
- no single creator dominates;
- the chosen set is large enough for comparison but small enough for full
  audit.

Automation removes copying errors. It does not replace editorial selection.

## Bounded comparison and stopping
Use the smallest actual comparison that can support the intended assessment. Relevant owner-supplied or existing documented videos may enter with provenance/relevance checked even without an approved outlier export; the helper above is not the only intake. Do not relabel non-outliers or bypass native collector/transcript acceptance.

Log scope, actual source/editorial relationships, audience overlap unknowns and limitations in existing audit records. No fixed number of channels proves independent demand or global saturation. For MARKET_LED cite actual supported signals; for EDITORIAL_TEST a relevant direct/transferable lead with limited exact-angle confidence can suffice, together with supported payoff and bounded plan.

Stop once the next plausible observation would not change a material decision, factual claim or mandatory gate. No automatic expansion if a pattern does not recur three times. Add only targeted work with a stated material issue, expected decision impact and remaining cumulative budget. If resources/access end first, label BUDGET-LIMITED or BLOCKED as appropriate, not SATURATED or zero demand. A finished bounded audit is not a market census. A shared book is one factual origin, not automatic invalidation of each video's observed reception; audience/editorial independence still needs actual evidence.

---

See also workspace root file `EPISODE_PACK_CONTRACT.md` (Run Key, gates, Episode_Pack zip).


## Reusable research-to-story integration
Before closing a new episode handoff, read `../../RESEARCH_STORY.md`. Use the same existing brief, claim CSV and decision log, prepare exactly three early textual concepts, and run the actual episode-check command. Internally repair solvable failures; never add another owner approval stop or bypass upstream evidence. This does not enter AI2.
