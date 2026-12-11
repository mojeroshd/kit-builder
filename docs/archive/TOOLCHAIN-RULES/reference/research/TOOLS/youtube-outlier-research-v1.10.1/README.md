# YouTube Outlier Research Tool

A local, auditable Python CLI using only the official YouTube Data API v3—no scraping or InnerTube.

## High-value discovery and follow-up

Version 1.10.1 keeps the 1.8 discovery and tracking features, the human
topic-relevance gate, and the 1.10 market signals.

Hand candidates to the Content Audit collector **only** through the diversified,
reviewed recommendation list (never straight from `export --format ids-only`):

```bash
# 1. review relevance (see below), then use the diversified recommendations file
python ../Universal_System-v1.3.2/make_audit_input.py exports/run_1/diversified_recommendations.csv --output videos.txt --limit 12 --max-per-channel 1
# 2. read videos.txt, then run the collector with the file (IDs may start with "-", so never pass them as arguments)
yt-audit collect --input videos.txt --output ./audit_output
yt-outlier track 1
```

See `Outlier-to-Audit-Handoff-v1.1.2.md` for the editorial gate.

## Human topic-relevance gate

YouTube Search can return a high-scoring video that is unrelated to the intended
query. Scores remain raw and auditable; relevance is a separate human decision.
Every completed run now includes `relevance_review_run_<RUN_ID>.csv`.

1. Open that CSV and fill `topic_relevance`, `review_status`, and
   `relevance_reason`.
2. Use `relevant + approved` only for a clean match. Rejected or uncertain rows
   require a short reason.
3. Import and verify the decisions, then export approved rows for comparison:

```bash
yt-outlier import-relevance RUN_ID relevance_review_run_RUN_ID.csv --config config.yaml
yt-outlier relevance-status RUN_ID --config config.yaml
yt-outlier export RUN_ID --review-status approved --format both --config config.yaml
```

Allowed topic values are `relevant`, `irrelevant`, and `uncertain`. Allowed
review states are `approved`, `rejected`, and `needs_review`; rows not imported
remain `unreviewed`. `comparison_ready` becomes true only when no qualified row
is unreviewed or still needs review. Raw reports remain unchanged and clearly
warn that they are not a niche decision until this gate is complete.

To discover from known channels without spending search calls, set
`discovery.seed_channels_file` in the config. Put one `UC...` channel ID (or
canonical `/channel/UC...` URL) on each line. Channel and upload caps keep
general-quota use and database growth bounded.

## Windows beginner quick start

Open **PowerShell** in the extracted project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -e ".[test]"
Copy-Item .env.example .env
Copy-Item config.ledger.example.yaml config.yaml
notepad .env
notepad config.yaml
yt-outlier doctor --config config.yaml
yt-outlier research --config config.yaml
yt-outlier archive RUN_ID --config config.yaml --cleanup
```

For **Command Prompt (CMD)** use `.venv\Scripts\activate.bat`, `copy .env.example .env`, and `copy config.ledger.example.yaml config.yaml`; the three `yt-outlier` commands are identical.

In `config.yaml`, set a memorable `api_profile` for the **Google Cloud project**, such as `my-research-project`. Quota belongs to a Google Cloud project—not a Gmail account and not an individual API key. Multiple keys from one project must use the same profile; different projects must use different profiles.

`research` validates configuration, estimates quota (search calls and the daily unit pool, per `quota.model`) before any request, asks for confirmation, prevents concurrent/duplicate runs, executes all stages, and writes CSV, JSON, `research_summary.md`, and `research_summary.json`. Use `--yes` for unattended confirmation, `--resume RUN_ID` to resume explicitly, and `--allow-multiday` when the whole estimate does not fit today's quota (the run pauses itself and `resume` finishes it after the Pacific-time reset; `resume` finalises exports just like `research`).

Pressing `Ctrl+C` pauses the run at its latest durable checkpoint and prints the exact resume command. Normal errors are intentionally short; add the global `--debug` option for a traceback, for example `yt-outlier --debug research --config config.yaml`.

## Architecture

- **CLI:** Typer commands for discovery, enrichment, scoring, inspection, export, pause/resume/cancel, and data maintenance.
- **API client:** direct HTTPS calls to official Data API v3 endpoints with persistent response caching, retries, budget preflight, and secret-safe logs.
- **SQLite:** separate tables for API cache, durable research records, search matches, metadata snapshots, baseline audit rows, scores, quota, and run history.
- **Pipeline:** resumable `discover → enrich → score → export` stages. Another terminal can request pause/cancel; the running process stops at the next API/page boundary.
- **Language:** explicit API metadata first, optionally authorized caption-track metadata, then deterministic title/description detection.
- **No Java:** a second runtime would not improve this workflow enough to justify its operational complexity.

## Run-scoped search attribution

Every search match is keyed by `run_id`, `video_id`, query, order, and duration pass. Exports correlate attribution to both the requested run and video, so a video rediscovered under different queries in later runs cannot inherit earlier metadata. Exported attribution fields are `search_queries`, `best_search_position`, `search_order`, and `search_duration_passes`.

Version 1.5 migrates the legacy global table automatically:

- if a legacy video belongs to exactly one run, its attribution is safely assigned to that run;
- if the video belongs to zero or multiple runs, no attribution is guessed or copied;
- all original legacy rows are retained in `legacy_search_matches_v1` for audit but are never used by exports;
- videos, channels, scores, runs, API cache, and quota history are untouched.

`clear-results` deletes both new run-scoped matches and the archived legacy attribution while continuing to preserve API cache and quota history.

## API project profiles

`api_profile` is a non-secret quota-accounting identifier. The API key remains only in `.env` or the environment variable named by `api_key_env`; keys and OAuth tokens are never persisted or logged. The quota ledger key is `(api_profile, Pacific quota date, bucket, endpoint)`. API response cache can be shared across profiles because public metadata is project-independent, while quota accounting is always isolated.

Version 1.6 migrates all existing quota rows to `legacy-default` without resetting usage. Existing runs also receive that profile. To resume an old run, temporarily select `api_profile: legacy-default`; new projects should use explicit names.

## Opportunity Score 1.0

The original channel-relative `outlier_score` is unchanged. Opportunity Score is a separate 0–100 deterministic ranking intended to suppress tiny-baseline artifacts.

Each component is normalized to `[0,1]` and exported:

- **Relative breakout:** `log(max(outlier_score,1)) / log(outlier_score_cap)`.
- **Absolute demand:** `log1p(views_per_day) / log1p(demand_vpd_cap)`.
- **Quality:** zero for unreliable scores; otherwise the geometric mean of baseline sample sufficiency and `1 - log_MAD / uncertainty_cap`.
- **Age:** full credit inside the configured useful-age window and a documented linear penalty outside it.
- **Cross-channel evidence:** combines independent qualifying-channel recurrence, query-level channel diversity, and a `1/sqrt(repeated qualified videos from this channel)` dependence penalty.
- **Subscriber context:** exported as `1.0` and not weighted. Subscribers remain a filter/context field because absolute demand and channel-relative performance already capture the justified signal.

The final formula is a weighted geometric mean, which prevents a huge relative score from hiding negligible demand:

```text
opportunity_score = 100 × exp(Σ(weight_i × ln(max(component_i, 0.001))) / Σ(weight_i))
```

Default weights are relative `0.25`, demand `0.30`, quality `0.20`, cross-channel `0.15`, and age `0.10`. Demand gets the largest weight because real viewing velocity is the main protection against weak-channel artifacts; relative breakout remains the next strongest signal. All caps, thresholds, and weights are configurable. `opportunity_score_version` makes future formulas distinguishable. This is a screening score, not a forecast.

## Topic check and 30-day retention (v1.10.1 + ported from ytlab)

`topic-check` answers two questions for a short list of named topics before an Episode Pack:
has the topic shown real demand (all-time), and how crowded is it right now (recent window)?

```bash
cp topics.example.csv topics.csv        # one row per topic; edit it
yt-outlier topic-check topics.csv --config config.yaml --plan     # quota estimate only, no API calls
yt-outlier topic-check topics.csv --config config.yaml --days 180 # 3 search calls per topic + videos/channels lookups
```

`topics.csv` columns: `topic`, `query` (what a viewer would type), `match` (required title terms: `;` separates
groups that must ALL match, `|` separates alternatives; whole words, plural allowed), `exclude` (optional, `|`).
Matching is explicit; nothing is guessed. Videos shorter than 8 minutes, live/upcoming, or with
non-English language METADATA are not counted (a weak title-only language guess never drops a video).

Output folder `exports/topic_check_<UTC stamp>/`: `topic_check.csv` (one row per topic, numbers + verdict),
`topic_check_videos.csv` (every video with `eligible` and `reason`, check the matching by eye) and
`manifest.json` (`observed_at`, `expires_at` = 30 days after the OLDEST possible source observation, i.e. report time minus the longest cache TTL; options, quota). Verdict (heuristic, in this order):
`INSUFFICIENT` (<5 on-topic all-time results or <3 channels) · `THIN` (median views of the top-10 on-topic
results < 200k) · `CROWDED` (>=10 recent on-topic versions and no small-channel hit) · `OPEN` (a channel under
100k subscribers got >=100k views in the last 24 months, or >=2 small channels reached >=100 lifetime views/day
recently) · `INCUMBENT-HELD` (demand exists, but only big channels win). `recent_truncated` = the recent page
was full (50), so recent counts are lower bounds. Counts are observed results in a capped sample, not market
totals; the verdict is evidence for a human decision, not a forecast or approval.

`purge-expired` applies the 30-day rule to stored API data:

```bash
yt-outlier purge-expired --config config.yaml --dry-run   # show the plan
yt-outlier purge-expired --config config.yaml             # execute exactly that plan (asks first)
```

It deletes runs whose newest observation is older than the cutoff (with their rows), videos/snapshots/channels
not refreshed since the cutoff and not used by a kept run, old API cache entries, expired `topic_check*`
folders and the export folders of purged runs (only inside the export directory; symlinks are not followed).
Database backups and run archives are never deleted by this command; they are printed as warnings.

## Market signals (v1.10, additive; not part of Opportunity Score)

`yt-outlier summarize RUN_ID` (completed runs only) and every finished run now also write five descriptive files. They spend **zero** API quota, read only data the run already stored, and never change `outlier_score`, Opportunity Score 1.0, baselines, filters, query evidence, or the shared diversified list.

| File | Plain-language meaning |
|---|---|
| `niche_concentration.csv` | How much of a topic's views (and views/day) go to its biggest 1, 3, and 5 channels. High share = a few channels own the attention. Per run and per query. |
| `newcomer_entry_rate.csv` | Of the videos with real demand (views/day ≥ `market.newcomer.min_views_per_day`), what share came from channels that were at most `max_channel_age_months` old when the video was published. Includes a 95% Wilson interval. |
| `newcomer_videos.csv` | The actual newcomer videos, with links, so the rate can be checked by eye. |
| `recommendations_by_query.csv` | Top Opportunity-Score videos **per query** (default 5, max 1 per channel), so one large query cannot crowd every other wedge out of the shared list. |
| `query_market_signals.csv` | One row per query joining the signals above plus optional operator-supplied monetization notes. |

How populations are chosen:

- Computed on **every enriched run video** (views and publish date known), including videos later excluded by subscriber/view/duration filters. The search-time `max_subscribers` filter is not undone, so very large channels may still be missing and concentration can be understated.
- `market.relevance_scope: auto` uses `approved_only` only when **every** row in that population has a final human review (`approved` or `rejected`). Otherwise it uses `all_enriched` and flags `topic_contamination_possible`. Both scopes are always written, with sample size and review coverage.
- Normal relevance templates cover qualified rows only. To review the rows market signals use, run `relevance-template RUN_ID --market-candidates` (every finished run also writes `relevance_review_market_candidates_run_<RUN_ID>.csv`).
- Concentration is labelled `not meaningful` below `min_independent_channels` (default 10). Newcomer rate is labelled `insufficient sample` below `min_sample` (default 20) videos with a known channel age; unknown channel ages are excluded and counted.

Limitations: channel creation date is not the date a channel entered the topic (renamed or repurposed channels look old); these are descriptive signals, not forecasts; monetization fields (`market.monetization_input_csv`: `query,estimated_rpm_range,audience_country,affiliate_or_product_fit,notes`) are operator estimates and are never fetched or inferred.

One Google Cloud project should use **one** `api_profile` and **one** `database_path`. `doctor` warns (non-blocking) when another `*.yaml`/`*.yml` in the config folder or current folder uses the same `api_profile` with a different database. `config.ledger.example.yaml` is the active Time And Ledger profile (financial / economic history; same `api_profile` and database as `config.example.yaml`). Retired operator run configs are omitted. The CLI default `--config config.yaml` exists only after the operator copies the active Ledger profile; no live execution is implied.

## Query evidence and deterministic reports

Per run-scoped query, the tool calculates discovered matches, unique videos, reliable outliers, high-opportunity videos, qualifying channels, qualification rate, medians, positions, duration-pass coverage, overlap, concentration, and a transparent evidence score. Query evidence is the equal-weight geometric mean of capped qualification rate (`rate / 0.25`), median Opportunity Score, independent-channel count (`channels / recurrence_channel_cap`), and sample confidence (`unique videos / 20`). This prevents raw result volume from dominating. Exact query strings are deterministic topic groups. Results are always flagged as bounded by configured search pages; ambiguous legacy attribution is never guessed.

Diversified recommendations are greedily selected by Opportunity Score with a configurable per-channel cap. The Markdown/JSON report highlights strong evidence, weak absolute demand, single-channel domination, independent-channel repetition, limitations, and a next research step without any external AI service.

## Scoring method

The primary score is:

`outlier_score = target_current_views / expected_channel_views_at_target_age`

For each target, the tool:

1. Reads recent uploads from the channel's official uploads playlist.
2. Excludes the target, livestreams/upcoming videos, missing metrics, and—by default—anything published after the target. This avoids look-ahead bias in the baseline membership.
3. Selects duration-comparable videos in a 0.67×–1.5× band. If that cannot provide the configured minimum, it expands to 0.5×–2×. Within the band it prefers nearest log-duration distance and limits the sample count.
4. Fits a robust cross-sectional age curve:

   `log(views) = intercept + slope × log(age_days)`

   The slope is the Theil–Sen median of pairwise slopes, the intercept is a median, and the residual spread is reported as log-MAD. The accepted slope range defaults to `[0, 1.5]`. If the raw slope falls outside it, the model is clamped only to produce an auditable estimate, but the score is downgraded to unreliable and excluded by reliable-only mode. This resists a single viral upload and estimates cumulative views **at the target's present age**; it is not a lifetime-view forecast.
5. Marks the score reliable only when sample size and age-span requirements pass and no slope clamp was required. If age spread is inadequate, a median views/day proxy can be computed, but it is marked unreliable and excluded by the default configuration.

The database retains every selected baseline row, its current age/views, duration ratio, publication ordering, expected views, raw slope, used slope, clamp direction, log-MAD, warnings, and method. This makes each score manually auditable.

### Important limitation

The public API supplies current cumulative counters, not arbitrary historical view curves. The robust age curve therefore compares prior uploads observed now at different ages. Re-running over time stores snapshots for future research, but the tool does not fabricate past observations or “final lifetime views.” This is intentionally conservative and favors false negatives.

Version 1.7 freezes the metadata used by each run in `run_video_observations`. Later API refreshes can no longer change an old run's exported views, language, counts, age, or Opportunity Score inputs. Missing values remain missing rather than being filled from newer global metadata. Runs created before 1.7 fall back to current metadata because no historical snapshot exists and are explicitly flagged in their summary.

## Setup

Prerequisites: Python 3.11+ and a Google Cloud project with YouTube Data API v3 enabled.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[test]"
# On Windows, the platform marker installs tzdata automatically for ZoneInfo.
cp .env.example .env
cp config.example.yaml config.yaml
```

Put the restricted API key in `.env`. Do not commit `.env`. Edit `config.yaml`; all research thresholds and quota costs are configurable. Costs cannot be omitted or configured below the built-in safe minimums.

## Usage

```bash
yt-outlier doctor --config config.yaml
yt-outlier research --config config.yaml
yt-outlier status --config config.yaml
yt-outlier list-results 1 --min-score 4 --sort-by views
yt-outlier export 1 --format both
```

Stage-by-stage and control commands:

```bash
yt-outlier discover
# use the printed run_id
yt-outlier enrich RUN_ID
yt-outlier score RUN_ID
yt-outlier export RUN_ID

yt-outlier pause RUN_ID           # issue from another terminal
yt-outlier resume RUN_ID
yt-outlier cancel RUN_ID
yt-outlier run-all --run-id RUN_ID # resume from the stored stage
yt-outlier open-result VIDEO_ID
yt-outlier open-result VIDEO_ID --channel
yt-outlier import-keywords keywords.txt
yt-outlier clear-cache --yes
yt-outlier clear-results --yes
```

`clear-cache` preserves research results. `clear-results` preserves the API cache and quota ledger. Search matches are isolated per run and retain first/last seen timestamps and best position per query/order/duration pass.

## Language handling

Signal order:

1. `defaultAudioLanguage`
2. `defaultLanguage`
3. caption-track language metadata, only when `enable_caption_language: true` and an authorized `YOUTUBE_OAUTH_TOKEN` is supplied
4. title + description detection

Baseline enrichment never overwrites previously detected target-language fields when it runs with language detection disabled. On upgrade, erased legacy language fields are reconstructed from stored `defaultAudioLanguage`, `defaultLanguage`, or title/description metadata when possible.

Unknown-language behavior is `include`, `exclude`, or `warn`. Caption lookup is disabled by default because `captions.list` requires OAuth, is comparatively expensive, and may be forbidden for videos the credential cannot manage. Failures are warnings, never fabricated metadata. The API's caption listing returns track metadata, not caption text: <https://developers.google.com/youtube/v3/docs/captions/list>.

## Quota accounting

Two models, chosen by `quota.model` (schema `quota-model-v2`, reported in every estimate):

- **`bucketed` (shipped examples; matches the current official page):** "The search.list and videos.insert methods have their own quota buckets. Each of these methods has a default daily limit of 100 per day. The quota cost is 1 per call." and "a default quota allocation of 100 search.list calls, 100 videos.insert calls, and 10,000 units per day combined for all other endpoints" ([quota calculator](https://developers.google.com/youtube/v3/determine_quota_cost), checked 2026-10-13). Search calls are capped by `search_daily_limit - search_safety_reserve` (100 − 5 = 95 calls) and do **not** consume the 10,000-unit pool; the pool ceiling `general_daily_limit - general_safety_reserve` covers the other endpoints.
- **`shared_pool` (legacy; default when `model` is absent):** `search.list` = 100 units drawn from the same pool as everything else. More conservative; keep it only when an owner-supplied screenshot of the relevant quota setting or an actual provider response supports that interpretation. Never open or sign in to the console; if this distinction is necessary and no valid evidence exists, request one redacted screenshot.

```yaml
quota:
  model: bucketed             # or shared_pool (legacy)
  search_daily_limit: 100     # search CALLS per day (own bucket in the bucketed model)
  search_safety_reserve: 5
  general_daily_limit: 10000  # units for all other endpoints
  general_daily_budget: 9000
  general_safety_reserve: 1000
  costs:
    search.list: 1            # bucketed minimum 1; shared_pool minimum 100
    videos.list: 1
    channels.list: 1
    playlistItems.list: 1
    captions.list: 50
```

Every real network attempt—including retries and failed/invalid requests—is recorded before sending, atomically (one transaction checks the budgets and writes the ledger, so two processes cannot both overspend). Cache hits consume nothing. Search windows are day-aligned and anchored to the run's creation day so retries and resumes hit the cache instead of re-spending a search call. Missing, unknown, non-integer, or suspiciously low costs (for example `search.list: 1` under `shared_pool`) and unknown models fail before network access.

Server responses are authoritative. HTTP 403 or 429 responses carrying `quotaExceeded`, `dailyLimitExceeded`, or a Search Queries quota-metric exhaustion message are never retried. The affected `(api_profile, Pacific date, bucket)` is persisted in `server_quota_exhaustions`, its available capacity becomes zero in `doctor`, `dry-run`, and `research`, and the run becomes `quota_paused` even when the local ledger underestimated shared project usage. After the printed Pacific reset, resume exactly with:

```powershell
yt-outlier research --config "config.yaml" --resume RUN_ID
```

Completed discovery pages come from cache, so resume only makes network requests for unfinished pages.

The ledger uses the Pacific Time quota date. The local ledger is an estimate, not verified provider quota. Never access Google Cloud Console; when an account setting is indispensable and no valid evidence exists, request one redacted screenshot. Official source: [YouTube Data API quota calculator](https://developers.google.com/youtube/v3/determine_quota_cost).

### Dry-run estimator

`dry-run` never contacts YouTube and does not require an API key. It reports:

- estimated and available search calls and the shared-pool units they use;
- estimated enrichment, baseline, caption, and total general units;
- search/general usage already recorded in the current quota period;
- remaining capacity in each bucket;
- whether the soft caps and the shared pool can safely complete the run (`can_safely_complete`); `can_make_progress` says whether a multi-day start is possible.

```bash
yt-outlier dry-run --config config.yaml
# Use realistic candidate assumptions instead of the worst-case result-slot count:
yt-outlier dry-run --expected-videos 250 --baseline-candidates 80
```

The default candidate estimate is deliberately conservative: every search result slot is treated as a unique video. Enrichment assumes 50 IDs per metadata batch. Baseline estimation includes uploads-playlist pages, metadata batches, and one uncached channel request per baseline target.

Example search calculation:

```text
5 queries
× 2 search orders
× 2 duration passes
× 2 pages
= 40 search calls = 4,000 units of the 9,000-unit local pool
```

Those 4,000 units are subtracted from what is left for enrichment and baselines.

### Quota pause, migration, and reset

If either local preflight or the API reports exhaustion, committed progress is preserved, the run becomes `quota_paused`, no key rotation is attempted, and the CLI prints the expected next midnight in `America/Los_Angeles`. After reset, use `yt-outlier resume RUN_ID` or `yt-outlier run-all --run-id RUN_ID`. The same run ID and completed-page cache are reused.

On startup, databases from earlier versions are migrated automatically. Migrations are version-gated and run once: a legacy clamped score is downgraded only while its audit columns are first being added, and completed runs are never rewritten. Ledger rows written by 1.10.0 count search calls as 1 unit each; they only affect the day of the upgrade.

Pagination uses `nextPageToken`; the official pagination guide is <https://developers.google.com/youtube/v3/guides/implementation/pagination>.


## Resilient video metadata batches

`videos.list` sends only `part=snippet,contentDetails,statistics` plus `id`; `status` and `myRating` are never sent. An internal allowlist rejects hidden or unexpected video parameters before network access.

An item-level batch 403 is not blindly retried. The client logs the endpoint, HTTP status, API reason, batch size, video IDs, and sanitized parameters, then recursively splits only errors that can plausibly belong to one video. Project-wide credential/API-enable errors fail immediately instead of wasting quota through recursive requests. A failing singleton or an ID omitted from a successful response is recorded in `video_failures` and skipped without discarding valid videos. Previously isolated failures are not requested repeatedly during the same run. API keys and authorization headers are never logged.

Scoring commits each completed target independently. `status` exposes `score_processed_count`, `score_total_count`, and `score_current_video_id`; resuming a failed or quota-paused scoring stage selects only unfinished `run_videos` rows.

Uploads and metadata for targets on the same channel are fetched once and reused during that scoring run. If `baseline.max_uploads_to_scan` truncates the uploads playlist, the score carries `baseline_upload_scan_truncated` so incomplete coverage cannot look silent.

## Safe archive and storage lifecycle

`yt-outlier archive RUN_ID --cleanup` first regenerates CSV, JSON, both summaries, and a sanitized YAML snapshot; writes a timestamped ZIP; reopens it and validates every member; then—and only then—removes that completed run. Paused, failed, or active runs cannot be cleaned. Archive SHA-256 and metadata remain in SQLite. Quota history, cache policy, schema metadata, and resumable runs are preserved.

Cache maintenance follows explicit `storage` settings: expired entries are removed, oldest entries are evicted only above `max_cache_mb`, and SQLite receives incremental maintenance. Full `VACUUM` runs after verified archive cleanup when enabled. JSON responses remain uncompressed because SQLite page compression would add complexity and reduce inspectability; bounded eviction gives the safer trade-off.

Automatic backups named `database.backup-TIMESTAMP` are created before migrations and verified with SQLite `integrity_check`. `clear-results` also creates and verifies a rollback backup before deleting research tables, then prints its path. `doctor` reports pending/applied migrations, integrity, locks, quota, cache, disk space, permissions, and schema version. Use `--offline` to skip its one-unit cached-safe connectivity check.

## Cache, retries, and security

- Cache TTLs are endpoint-specific and configurable.
- Corrupt or malformed cache entries are discarded and safely refetched.
- Temporary network errors, non-quota HTTP 429, and HTTP 5xx use bounded exponential backoff plus jitter and honor `Retry-After`.
- Quota exhaustion stops safely; missing/hidden metrics stay `NULL`, never zero.
- API keys are read only from environment/`.env`, never written to SQLite, exports, or logs.
- YAML fields that look like embedded API keys or tokens are rejected; `api_key_env` must name an environment variable.
- Restrict the API key by API and, where practical for your local environment, by application/IP.

## Tests and end-to-end check

All tests use fake/mocked API responses and spend no quota.

```bash
py -m pytest -q
py -m pytest -q tests/test_e2e.py   # small end-to-end pipeline check
```

The E2E test creates a temporary SQLite database, discovers one target, enriches it, builds a seven-video prior baseline, scores it, and validates export rows.

## Files

- `src/yt_outlier/`: application modules
- `schema.sql`: readable SQLite schema (also packaged with the application)
- `config.example.yaml`, `config.ledger.example.yaml`: editable profiles. Only storage/profile/schema settings must stay in sync
  (`api_profile`, `database_path`, `quota` model and costs, slope keys). The rest differs on purpose:

  | Profile | Purpose | Queries × orders × duration passes × pages | Search calls (est.) | max_subscribers |
  |---|---|---|---|---|
  | `config.example.yaml` | generic starter, wider ordering | 5 × 2 × 2 × 2 | ~40 | 300,000 |
  | `config.ledger.example.yaml` | active Time And Ledger profile, more angles, one ordering | 10 × 1 × 2 × 1 | ~20 | 500,000 |

  Both use `max_age_days: 365`, `min_views: 1000` and a subscriber cap, so neither is a census of large (>1M)
  channels and neither implements the Deep Research outlier rule (100k views, 30 days–36 months); the score is a
  discovery / relative-outlier signal.
- `.env.example`: secret template
- `tests/`: unit and mocked E2E tests
- `MIGRATIONS.md`: backward-compatible migration behavior
Current per-item toolchain scope is in role-root `BACKLOG_STATUS.json`; historical release changelogs are omitted.
- `tzdata`: installed automatically on Windows so Pacific Time quota resets work on fresh systems

## Validation checklist

- [ ] API key is restricted and `.env` is ignored by Git.
- [ ] `pytest -q` passes locally.
- [ ] Search region/language, dates, duration passes, order, and page count match the research goal.
- [ ] `dry-run` fits inside the remaining search-call cap, the general budget and the shared daily pool.
- [ ] Current official per-method costs are verified before a real run.
- [ ] A small `run-all` completes and `status` shows expected quota use.
- [ ] Unknown language, hidden subscribers, missing counts, and live/upcoming videos are excluded or warned as configured.
- [ ] A qualified row has at least the minimum baseline count, `score_reliable=true`, and no slope clamp.
- [ ] Exported language still matches the pre-scoring language metadata.
- [ ] Baseline rows in SQLite are all prior uploads and duration-comparable.
- [ ] CSV and JSON contain no credentials and open correctly.
- [ ] Search attribution in an export belongs only to that export’s run, including duration passes.
- [ ] Outliers are treated as research evidence—not automatic proof of a viable niche.
