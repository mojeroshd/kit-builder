# Version 1.10.1

- No schema change (schema version stays 1.10.0). Fresh databases now create the file with `auto_vacuum=INCREMENTAL` before any table exists; existing databases keep their mode (run `VACUUM` once after `PRAGMA auto_vacuum=INCREMENTAL` if you want space reclaim).
- Score-audit backfill (`raw_model_slope`, `used_model_slope`, `model_log_mad`, legacy clamp demotion) runs **once**, only when those columns are first added, and never touches completed/cancelled runs. Earlier versions re-ran it on every command.
- Quota model: `search.list` is 100 units in the shared pool. `quota.costs.search.list` must be >= 100; configs that still say `1` are rejected with a hint. Ledger rows written by 1.10.0 for the current day count search calls as 1 unit (harmless; resets with the Pacific day).
- Named-column inserts everywhere; no data rewrite.

# Version 1.10

- Adds nullable `channels.channel_published_at` and `channels.channel_video_count`.
- Backfills both from `channels.raw_json` (`$.snippet.publishedAt`, `$.statistics.videoCount`) only where currently NULL and only for valid JSON; placeholder rows stay NULL.
- Pending migration name: `channel_profile_fields`. A verified backup is created first, as in earlier versions.
- No score, query metric, recommendation, quota ledger, or review row is rewritten. Rollback: restore the printed `.backup-migration-*` file; do not open a 1.10 database with an older executable.

# Version 1.9

- Adds `relevance_reviews`, keyed by `(run_id, video_id)`.
- Existing scores, query metrics and exports are not rewritten.
- Missing reviews export as `review_status=unreviewed`.
- Startup creates a verified database backup before upgrading an existing database.

# Migration notes

## 1.7.0

- Creates a verified database backup before migration and adds the additive `run_video_observations` table.
- New runs freeze the metadata actually used for scoring and reporting. This prevents later API refreshes from changing old exports while retaining the shared `videos` and `channels` cache-like research tables.
- Existing runs, scores, query attribution, archives, quota history, API cache, failures, and locks are not rewritten. Pre-1.7 runs have no recoverable historical observation, so they use current metadata and receive an explicit report limitation rather than fabricated values.
- `clear-results` now creates and verifies a separate rollback backup before deleting research records.
- No quota ledger is reset or merged. No API profile is renamed.

Rollback: stop all runs, keep the automatically printed `.backup-migration-*` or `.backup-clear-results-*` file, and restore it by replacing the inactive database with a copy of that backup. Do not open a 1.7-migrated database with an older executable; restore the backup first. Archive ZIPs remain independent recovery copies of completed outputs.

## 1.6.1

- Adds `server_quota_exhaustions`, keyed by API profile, Pacific quota date, and bucket.
- The table is additive; existing ledgers, runs, cache, scores, and exports are unchanged.
- A normal automatic pre-migration backup is created. Old exhaustion rows remain as audit history and stop affecting preflight automatically when the Pacific quota date changes.

## 1.6.0

- Creates an automatic SQLite backup before any pending migration.
- Adds `api_profile` to runs and quota ledger keys. Existing usage is preserved under `legacy-default`; nothing is reset.
- Adds schema metadata, research locks, archive records, Opportunity Score rows, and query metrics.
- Keeps the v1.5 run-scoped search migration. Ambiguous legacy attribution remains archived and is never assigned to a run.
- Existing videos, channels, scores, snapshots, cache, quota history, completed runs, and resumable state are preserved.
- Adds bounded cache maintenance and archive-aware cleanup. Active/paused/resumable runs are never removed by archive cleanup.

To resume a pre-1.6 run, set `api_profile: legacy-default` for that operation. Use a meaningful project profile for new runs.
