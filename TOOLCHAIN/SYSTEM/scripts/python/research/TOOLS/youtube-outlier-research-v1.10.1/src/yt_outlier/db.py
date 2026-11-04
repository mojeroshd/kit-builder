from __future__ import annotations

import json
import logging
import os
import socket
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)
SCHEMA_VERSION = "1.10.0"


def now_iso() -> str:
    return datetime.now(UTC).isoformat()


class _ClosingConnection(sqlite3.Connection):
    """`with db.connect() as con` commits/rolls back AND closes (plain sqlite3 leaks the handle)."""

    def __exit__(self, exc_type, exc, tb):  # type: ignore[override]
        try:
            return super().__exit__(exc_type, exc, tb)
        finally:
            self.close()


class Database:
    def __init__(self, path: str):
        self.path = str(Path(path).expanduser())
        schema = Path(__file__).with_name("schema.sql")
        if not schema.exists():
            schema = Path(__file__).resolve().parents[2] / "schema.sql"
        self.schema_path = schema
        self.last_backup_path: str | None = None

    def connect(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.path, timeout=30, factory=_ClosingConnection)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        con.execute("PRAGMA journal_mode=WAL")
        return con

    def pending_migrations(self) -> list[str]:
        p = Path(self.path)
        if not p.exists() or p.stat().st_size == 0:
            return []
        pending = []
        con = sqlite3.connect(self.path)
        try:
            tables = {
                r[0]
                for r in con.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }

            def cols(table):
                return (
                    {r[1] for r in con.execute(f"PRAGMA table_info({table})")}
                    if table in tables
                    else set()
                )

            if "quota_usage" in tables and "api_profile" not in cols("quota_usage"):
                pending.append("quota_profile_scope")
            if "runs" in tables and "api_profile" not in cols("runs"):
                pending.append("run_profile")
            if "search_matches" in tables and "run_id" not in cols("search_matches"):
                pending.append("run_scoped_search")
            if "opportunity_scores" not in tables:
                pending.append("insights_tables")
            if "server_quota_exhaustions" not in tables:
                pending.append("server_quota_state")
            if "run_video_observations" not in tables:
                pending.append("run_metadata_snapshots")
            if "relevance_reviews" not in tables:
                pending.append("relevance_reviews")
            if "channels" in tables and "channel_published_at" not in cols("channels"):
                pending.append("channel_profile_fields")
            if (
                "schema_meta" not in tables
                or not con.execute(
                    "SELECT 1 FROM schema_meta WHERE key='schema_version' AND value=?",
                    (SCHEMA_VERSION,),
                ).fetchone()
            ):
                pending.append("schema_version")
        finally:
            con.close()
        return pending

    def _backup_before_migration(self, pending: list[str]) -> None:
        if not pending:
            return
        self.last_backup_path = self.backup_database("migration")

    def backup_database(self, label: str = "manual") -> str:
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
        dest = f"{self.path}.backup-{label}-{stamp}"
        source = sqlite3.connect(self.path)
        target = sqlite3.connect(dest)
        try:
            source.backup(target)
        finally:
            source.close()
            target.close()
        verify = sqlite3.connect(dest)
        try:
            integrity = verify.execute("PRAGMA integrity_check").fetchone()[0]
        except sqlite3.DatabaseError as exc:
            integrity = f"database error: {exc}"
        finally:
            verify.close()
        if integrity != "ok":
            Path(dest).unlink(missing_ok=True)
            raise RuntimeError(f"Backup integrity check failed: {integrity}")
        if not Path(dest).exists() or Path(dest).stat().st_size == 0:
            raise RuntimeError("Backup verification failed: empty backup")
        self.last_backup_path = dest
        log.warning("Created and verified database backup: %s", dest)
        return dest

    def init(self) -> None:
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        pending = self.pending_migrations()
        self._backup_before_migration(pending)
        p = Path(self.path)
        if not p.exists() or p.stat().st_size == 0:
            # auto_vacuum only takes effect before the first table exists (and before WAL is enabled)
            fresh = sqlite3.connect(self.path)
            try:
                fresh.execute("PRAGMA auto_vacuum=INCREMENTAL")
                fresh.executescript(
                    "\n".join(
                        line
                        for line in self.schema_path.read_text().splitlines()
                        if not line.strip().upper().startswith("PRAGMA JOURNAL_MODE")
                    )
                )
                fresh.commit()
            finally:
                fresh.close()
        with self.connect() as con:
            con.executescript(self.schema_path.read_text())
        self._migrate_runs_status()
        self._migrate_quota_buckets()
        self._migrate_quota_profiles()
        self._migrate_score_audit_fields()
        self._migrate_run_progress_fields()
        self._migrate_run_profiles()
        self._migrate_search_matches_run_scope()
        self._migrate_channel_profile_fields()
        with self.connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO schema_meta(key,value) VALUES('schema_version',?)",
                (SCHEMA_VERSION,),
            )

    def _migrate_runs_status(self) -> None:
        """Add quota_paused to databases created by versions before 1.1."""
        con = self.connect()
        try:
            sql = con.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name='runs'"
            ).fetchone()[0]
            if "quota_paused" in sql:
                return
            con.execute("PRAGMA foreign_keys=OFF")
            con.executescript("""
            BEGIN;
            CREATE TABLE runs_new (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
              status TEXT NOT NULL CHECK(status IN ('created','running','paused','quota_paused','cancelled','completed','failed')),
              stage TEXT NOT NULL DEFAULT 'created', config_json TEXT NOT NULL,
              message TEXT, discovered_count INTEGER NOT NULL DEFAULT 0,
              enriched_count INTEGER NOT NULL DEFAULT 0, scored_count INTEGER NOT NULL DEFAULT 0
            );
            INSERT INTO runs_new SELECT * FROM runs;
            DROP TABLE runs;
            ALTER TABLE runs_new RENAME TO runs;
            COMMIT;
            """)
        finally:
            con.close()

    def _migrate_quota_buckets(self) -> None:
        """Convert the legacy single ledger into independent search/general buckets."""
        con = self.connect()
        try:
            cols = {r[1] for r in con.execute("PRAGMA table_info(quota_usage)")}
            if "bucket" in cols:
                return
            con.execute("PRAGMA foreign_keys=OFF")
            con.executescript("""
            BEGIN;
            CREATE TABLE quota_usage_new (
              usage_date TEXT NOT NULL,
              bucket TEXT NOT NULL CHECK(bucket IN ('search','general')),
              endpoint TEXT NOT NULL,
              estimated_units INTEGER NOT NULL DEFAULT 0,
              actual_units INTEGER NOT NULL DEFAULT 0,
              request_count INTEGER NOT NULL DEFAULT 0,
              PRIMARY KEY(usage_date,bucket,endpoint)
            );
            INSERT INTO quota_usage_new(usage_date,bucket,endpoint,estimated_units,actual_units,request_count)
            SELECT usage_date,
                   CASE WHEN endpoint='search.list' THEN 'search' ELSE 'general' END,
                   endpoint,
                   CASE WHEN endpoint='search.list' THEN request_count ELSE estimated_units END,
                   CASE WHEN endpoint='search.list' THEN request_count ELSE actual_units END,
                   request_count
            FROM quota_usage;
            DROP TABLE quota_usage;
            ALTER TABLE quota_usage_new RENAME TO quota_usage;
            COMMIT;
            """)
        finally:
            con.close()

    def _migrate_quota_profiles(self) -> None:
        con = self.connect()
        try:
            cols = {r[1] for r in con.execute("PRAGMA table_info(quota_usage)")}
            if "api_profile" in cols:
                return
            con.execute("PRAGMA foreign_keys=OFF")
            con.executescript("""
            BEGIN;
            CREATE TABLE quota_usage_profiled(
              api_profile TEXT NOT NULL,usage_date TEXT NOT NULL,bucket TEXT NOT NULL CHECK(bucket IN ('search','general')),
              endpoint TEXT NOT NULL,estimated_units INTEGER NOT NULL DEFAULT 0,actual_units INTEGER NOT NULL DEFAULT 0,
              request_count INTEGER NOT NULL DEFAULT 0,PRIMARY KEY(api_profile,usage_date,bucket,endpoint));
            INSERT INTO quota_usage_profiled SELECT 'legacy-default',usage_date,bucket,endpoint,estimated_units,actual_units,request_count FROM quota_usage;
            DROP TABLE quota_usage;ALTER TABLE quota_usage_profiled RENAME TO quota_usage;COMMIT;
            """)
        finally:
            con.close()

    def _migrate_search_matches_run_scope(self) -> None:
        """Scope attribution by run; migrate only legacy rows with one unambiguous run."""
        con = self.connect()
        try:
            cols = {r[1] for r in con.execute("PRAGMA table_info(search_matches)")}
            if "run_id" in cols:
                con.execute(
                    "CREATE INDEX IF NOT EXISTS idx_search_matches_run_video ON search_matches(run_id,video_id)"
                )
                return
            con.execute("PRAGMA foreign_keys=OFF")
            con.executescript("""
            BEGIN;
            CREATE TABLE legacy_search_matches_v1 AS SELECT * FROM search_matches;
            DROP TABLE search_matches;
            DROP INDEX IF EXISTS idx_search_video;
            CREATE TABLE search_matches (
              run_id INTEGER NOT NULL, video_id TEXT NOT NULL, query TEXT NOT NULL, search_order TEXT NOT NULL,
              duration_pass TEXT NOT NULL, best_position INTEGER NOT NULL,
              first_seen_at TEXT NOT NULL, last_seen_at TEXT NOT NULL, region_code TEXT NOT NULL,
              PRIMARY KEY(run_id,video_id,query,search_order,duration_pass),
              FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE,
              FOREIGN KEY(video_id) REFERENCES videos(video_id) ON DELETE CASCADE
            );
            INSERT INTO search_matches(run_id,video_id,query,search_order,duration_pass,best_position,first_seen_at,last_seen_at,region_code)
            SELECT one_run.run_id,l.video_id,l.query,l.search_order,l.duration_pass,l.best_position,l.first_seen_at,l.last_seen_at,l.region_code
            FROM legacy_search_matches_v1 l
            JOIN (
              SELECT video_id,MIN(run_id) run_id
              FROM run_videos GROUP BY video_id HAVING COUNT(DISTINCT run_id)=1
            ) one_run ON one_run.video_id=l.video_id;
            CREATE INDEX idx_search_video ON search_matches(video_id);
            CREATE INDEX idx_search_matches_run_video ON search_matches(run_id,video_id);
            COMMIT;
            """)
            legacy_count = int(
                con.execute("SELECT COUNT(*) FROM legacy_search_matches_v1").fetchone()[
                    0
                ]
            )
            copied_count = int(
                con.execute("SELECT COUNT(*) FROM search_matches").fetchone()[0]
            )
            log.warning(
                "Migrated legacy search attribution: copied_unambiguous=%d archived_total=%d omitted_ambiguous=%d",
                copied_count,
                legacy_count,
                legacy_count - copied_count,
            )
        finally:
            con.close()

    def _migrate_run_progress_fields(self) -> None:
        """Add durable scoring progress fields without rebuilding existing runs."""
        with self.connect() as con:
            cols = {r[1] for r in con.execute("PRAGMA table_info(runs)")}
            additions = {
                "score_processed_count": "INTEGER NOT NULL DEFAULT 0",
                "score_total_count": "INTEGER NOT NULL DEFAULT 0",
                "score_current_video_id": "TEXT",
            }
            for name, kind in additions.items():
                if name not in cols:
                    con.execute(f"ALTER TABLE runs ADD COLUMN {name} {kind}")

    def _migrate_channel_profile_fields(self) -> None:
        """v1.10: add channel creation date / video count and backfill from stored raw_json."""
        with self.connect() as con:
            cols = {r[1] for r in con.execute("PRAGMA table_info(channels)")}
            for name, kind in {
                "channel_published_at": "TEXT",
                "channel_video_count": "INTEGER",
            }.items():
                if name not in cols:
                    con.execute(f"ALTER TABLE channels ADD COLUMN {name} {kind}")
            con.execute("""UPDATE channels SET
                channel_published_at=COALESCE(channel_published_at,json_extract(raw_json,'$.snippet.publishedAt')),
                channel_video_count=COALESCE(channel_video_count,CAST(json_extract(raw_json,'$.statistics.videoCount') AS INTEGER))
                WHERE (channel_published_at IS NULL OR channel_video_count IS NULL)
                  AND raw_json IS NOT NULL AND json_valid(raw_json)""")

    def _migrate_run_profiles(self) -> None:
        with self.connect() as con:
            cols = {r[1] for r in con.execute("PRAGMA table_info(runs)")}
            if "api_profile" not in cols:
                con.execute(
                    "ALTER TABLE runs ADD COLUMN api_profile TEXT NOT NULL DEFAULT 'legacy-default'"
                )

    def _migrate_score_audit_fields(self) -> None:
        """Add raw/used slope audit fields once, for databases created before they existed.

        The legacy "clamped -> unreliable" demotion only runs when the columns are being
        added for the first time and never touches completed runs, so user choices such
        as `include_fallback_scores` survive later `init()` calls.
        """
        with self.connect() as con:
            cols = {r[1] for r in con.execute("PRAGMA table_info(scores)")}
            additions = {
                "raw_model_slope": "REAL",
                "used_model_slope": "REAL",
                "slope_clamp_direction": "TEXT",
                "model_log_mad": "REAL",
            }
            legacy = any(name not in cols for name in additions)
            for name, kind in additions.items():
                if name not in cols:
                    con.execute(f"ALTER TABLE scores ADD COLUMN {name} {kind}")
            if not legacy:
                return
            con.execute("""UPDATE scores SET
                raw_model_slope=COALESCE(raw_model_slope,model_slope),
                used_model_slope=COALESCE(used_model_slope,model_slope),
                model_log_mad=COALESCE(model_log_mad,model_mad_log),
                slope_clamp_direction=CASE
                  WHEN slope_clamp_direction IS NULL AND warning_flags LIKE '%age_curve_slope_clamped%' THEN 'legacy_unknown'
                  ELSE slope_clamp_direction END""")
            closed_runs = "SELECT id FROM runs WHERE status IN ('completed','cancelled')"
            con.execute(
                f"""UPDATE scores SET score_reliable=0
                WHERE warning_flags LIKE '%age_curve_slope_clamped%' AND run_id NOT IN ({closed_runs})"""
            )
            con.execute(
                f"""UPDATE run_videos SET state='scored',exclusion_reason='clamped_model_unreliable'
                WHERE state='qualified' AND run_id NOT IN ({closed_runs}) AND EXISTS(
                  SELECT 1 FROM scores s WHERE s.run_id=run_videos.run_id AND s.video_id=run_videos.video_id
                    AND s.warning_flags LIKE '%age_curve_slope_clamped%')"""
            )

    def repair_missing_language_metadata(self, min_chars: int = 30) -> int:
        """Recover language fields erased by baseline enrichment in versions before 1.3."""
        from .language import detect_language

        repaired = 0
        with self.connect() as con:
            rows = con.execute("""SELECT video_id,title,description,default_language,default_audio_language
                FROM videos WHERE detected_language IS NULL OR language_detection_source IS NULL
                   OR language_detection_source='unknown'""").fetchall()
            for row in rows:
                lang, source, confidence = detect_language(dict(row), None, min_chars)
                if lang is not None:
                    con.execute(
                        "UPDATE videos SET detected_language=?,language_detection_source=?,language_confidence=? WHERE video_id=?",
                        (lang, source, confidence, row["video_id"]),
                    )
                    repaired += 1
        return repaired

    @contextmanager
    def tx(self) -> Iterator[sqlite3.Connection]:
        with self.connect() as con:
            yield con
            con.commit()

    def create_run(self, cfg: dict) -> int:
        t = now_iso()
        with self.tx() as con:
            cur = con.execute(
                "INSERT INTO runs(created_at,updated_at,status,config_json,api_profile) VALUES(?,?,?,?,?)",
                (
                    t,
                    t,
                    "created",
                    json.dumps(cfg),
                    cfg.get("api_profile", "legacy-default"),
                ),
            )
            return int(cur.lastrowid)

    def set_run(self, run_id: int, **fields: Any) -> None:
        fields["updated_at"] = now_iso()
        keys = list(fields)
        with self.tx() as con:
            con.execute(
                f"UPDATE runs SET {','.join(f'{k}=?' for k in keys)} WHERE id=?",
                [*[fields[k] for k in keys], run_id],
            )

    def run(self, run_id: int):
        with self.connect() as con:
            return con.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone()

    def control_check(self, run_id: int) -> str:
        row = self.run(run_id)
        if not row:
            raise ValueError(f"Run {run_id} not found")
        return row["status"]

    def heartbeat_and_run_status(self, run_id: int) -> str:
        with self.tx() as con:
            con.execute(
                "UPDATE run_locks SET heartbeat_at=? WHERE lock_name='research' AND pid=?",
                (now_iso(), os.getpid()),
            )
            row = con.execute(
                "SELECT status FROM runs WHERE id=?", (run_id,)
            ).fetchone()
            if not row:
                raise ValueError(f"Run {run_id} not found")
            return row["status"]

    def score_checkpoint(
        self,
        run_id: int,
        processed: int,
        total: int,
        current_video_id: str | None,
        message: str,
    ) -> None:
        t = now_iso()
        with self.tx() as con:
            con.execute(
                "UPDATE run_locks SET heartbeat_at=? WHERE lock_name='research' AND pid=?",
                (t, os.getpid()),
            )
            con.execute(
                """UPDATE runs SET score_processed_count=?,score_total_count=?,score_current_video_id=?,
              message=?,updated_at=? WHERE id=?""",
                (processed, total, current_video_id, message, t, run_id),
            )

    def clear_cache(self) -> int:
        with self.tx() as con:
            n = con.execute("SELECT COUNT(*) FROM api_cache").fetchone()[0]
            con.execute("DELETE FROM api_cache")
            return n

    def record_server_quota_exhaustion(
        self,
        api_profile: str,
        bucket: str,
        endpoint: str,
        http_status: int,
        reasons: list[str],
        message: str,
        reset_at: str,
    ) -> None:
        from .quota import quota_usage_date

        with self.tx() as con:
            con.execute(
                """INSERT INTO server_quota_exhaustions(api_profile,quota_date,bucket,endpoint,http_status,reasons_json,message,reported_at,reset_at)
              VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(api_profile,quota_date,bucket) DO UPDATE SET
              endpoint=excluded.endpoint,http_status=excluded.http_status,reasons_json=excluded.reasons_json,
              message=excluded.message,reported_at=excluded.reported_at,reset_at=excluded.reset_at""",
                (
                    api_profile,
                    quota_usage_date(),
                    bucket,
                    endpoint,
                    http_status,
                    json.dumps(reasons),
                    message,
                    now_iso(),
                    reset_at,
                ),
            )

    def server_quota_exhaustions(
        self, api_profile: str, quota_date: str | None = None
    ) -> list[dict]:
        from .quota import quota_usage_date

        with self.connect() as con:
            return [
                dict(r)
                for r in con.execute(
                    "SELECT * FROM server_quota_exhaustions WHERE api_profile=? AND quota_date=? ORDER BY bucket",
                    (api_profile, quota_date or quota_usage_date()),
                )
            ]

    def server_bucket_exhaustion(self, api_profile: str, bucket: str):
        from .quota import quota_usage_date

        with self.connect() as con:
            return con.execute(
                "SELECT * FROM server_quota_exhaustions WHERE api_profile=? AND quota_date=? AND bucket=?",
                (api_profile, quota_usage_date(), bucket),
            ).fetchone()

    def database_size_bytes(self) -> int:
        return sum(
            Path(f"{self.path}{suffix}").stat().st_size
            for suffix in ("", "-wal", "-shm")
            if Path(f"{self.path}{suffix}").exists()
        )

    def cache_stats(self) -> dict:
        with self.connect() as con:
            row = con.execute(
                """SELECT COUNT(*) item_count,
                COALESCE(SUM(length(response_json)+length(params_json)),0) byte_count,
                COALESCE(SUM(CASE WHEN expires_at<=? THEN 1 ELSE 0 END),0) expired_count
                FROM api_cache""",
                (now_iso(),),
            ).fetchone()
        return dict(row)

    def maintain_cache(self, storage: dict) -> dict:
        before = self.cache_stats()
        deleted_expired = deleted_evicted = 0
        with self.tx() as con:
            if storage.get("delete_expired_cache", True):
                deleted_expired = con.execute(
                    "DELETE FROM api_cache WHERE expires_at<=?", (now_iso(),)
                ).rowcount
            limit = int(float(storage.get("max_cache_mb", 500)) * 1024 * 1024)
            current = int(
                con.execute(
                    "SELECT COALESCE(SUM(length(response_json)+length(params_json)),0) FROM api_cache"
                ).fetchone()[0]
            )
            if current > limit:
                for row in con.execute(
                    "SELECT cache_key,length(response_json)+length(params_json) bytes FROM api_cache ORDER BY fetched_at ASC"
                ).fetchall():
                    con.execute(
                        "DELETE FROM api_cache WHERE cache_key=?", (row["cache_key"],)
                    )
                    current -= int(row["bytes"] or 0)
                    deleted_evicted += 1
                    if current <= limit:
                        break
        return {
            "before": before,
            "after": self.cache_stats(),
            "deleted_expired": deleted_expired,
            "deleted_evicted": deleted_evicted,
        }

    def reclaim_space(self, full: bool = False) -> None:
        con = sqlite3.connect(self.path, isolation_level=None)
        try:
            if full:
                con.execute("VACUUM")
            elif con.execute("PRAGMA auto_vacuum").fetchone()[0] == 2:
                con.execute("PRAGMA incremental_vacuum(200)")
            con.execute("PRAGMA optimize")
        finally:
            con.close()

    def acquire_lock(
        self, api_profile: str, run_id: int | None, stale_minutes: int = 120
    ) -> None:
        con = self.connect()
        try:
            con.execute("BEGIN IMMEDIATE")
            row = con.execute(
                "SELECT * FROM run_locks WHERE lock_name='research'"
            ).fetchone()
            if row:
                heartbeat = datetime.fromisoformat(row["heartbeat_at"])
                stale = datetime.now(UTC) - heartbeat.astimezone(UTC) > timedelta(
                    minutes=stale_minutes
                )
                if not stale:
                    raise RuntimeError(
                        f"Another research run is active (run_id={row['run_id']}, profile={row['api_profile']})."
                    )
                con.execute("DELETE FROM run_locks WHERE lock_name='research'")
            t = now_iso()
            con.execute(
                "INSERT INTO run_locks(lock_name,run_id,api_profile,pid,hostname,acquired_at,heartbeat_at) VALUES('research',?,?,?,?,?,?)",
                (run_id, api_profile, os.getpid(), socket.gethostname(), t, t),
            )
            con.commit()
        except:
            con.rollback()
            raise
        finally:
            con.close()

    def update_lock_run(self, run_id: int) -> None:
        with self.tx() as con:
            con.execute(
                "UPDATE run_locks SET run_id=?,heartbeat_at=? WHERE lock_name='research' AND pid=?",
                (run_id, now_iso(), os.getpid()),
            )

    def heartbeat_lock(self) -> None:
        with self.tx() as con:
            con.execute(
                "UPDATE run_locks SET heartbeat_at=? WHERE lock_name='research' AND pid=?",
                (now_iso(), os.getpid()),
            )

    def release_lock(self) -> None:
        with self.tx() as con:
            con.execute(
                "DELETE FROM run_locks WHERE lock_name='research' AND pid=?",
                (os.getpid(),),
            )

    def active_locks(self) -> list[dict]:
        with self.connect() as con:
            return [dict(r) for r in con.execute("SELECT * FROM run_locks")]

    def cleanup_run(self, run_id: int) -> None:
        with self.tx() as con:
            row = con.execute(
                "SELECT status FROM runs WHERE id=?", (run_id,)
            ).fetchone()
            if not row or row["status"] != "completed":
                raise ValueError("Only completed runs can be cleaned up")
            for table in (
                "relevance_reviews",
                "opportunity_scores",
                "query_metrics",
                "scores",
                "baseline_samples",
                "video_failures",
                "search_matches",
                "run_video_observations",
                "run_videos",
            ):
                con.execute(f"DELETE FROM {table} WHERE run_id=?", (run_id,))
            con.execute("DELETE FROM runs WHERE id=?", (run_id,))
            con.execute("""DELETE FROM videos
                WHERE NOT EXISTS(SELECT 1 FROM run_videos rv WHERE rv.video_id=videos.video_id)
                  AND NOT EXISTS(SELECT 1 FROM baseline_samples b WHERE b.sample_video_id=videos.video_id OR b.target_video_id=videos.video_id)""")
            con.execute(
                "DELETE FROM channels WHERE NOT EXISTS(SELECT 1 FROM videos v WHERE v.channel_id=channels.channel_id)"
            )

    def clear_results(self) -> str:
        backup = self.backup_database("before-clear-results")
        with self.tx() as con:
            for table in (
                "relevance_reviews",
                "opportunity_scores",
                "query_metrics",
                "scores",
                "baseline_samples",
                "video_failures",
                "search_matches",
                "run_video_observations",
                "run_videos",
                "runs",
                "video_snapshots",
                "videos",
                "channels",
            ):
                con.execute(f"DELETE FROM {table}")
            if con.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='legacy_search_matches_v1'"
            ).fetchone():
                con.execute("DELETE FROM legacy_search_matches_v1")
        return backup
