from __future__ import annotations

import hashlib
import importlib
import json
import os
import platform
import shutil
import sys
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

from .api import YouTubeAPI
from .config import load_config, sanitized_config
from .db import SCHEMA_VERSION, Database, now_iso
from .exporter import export as export_rows
from .insights import write_summary
from .quota import endpoint_cost, estimate_quota, quota_usage_date, search_in_pool
from .relevance import write_review_template


def quota_estimate_with_usage(
    db: Database, cfg: dict, expected_videos=None, baseline_candidates=None
) -> dict:
    result = estimate_quota(cfg, expected_videos, baseline_candidates)
    profile = cfg["api_profile"]
    with db.connect() as con:
        usage_rows = list(con.execute(
                """SELECT bucket,COALESCE(SUM(actual_units),0) used,COALESCE(SUM(request_count),0) calls FROM quota_usage
          WHERE api_profile=? AND usage_date=? GROUP BY bucket""",
                (profile, quota_usage_date()),
            ))
        spent = {r["bucket"]: int(r["used"]) for r in usage_rows}
        search_calls_recorded = sum(int(r["calls"]) for r in usage_rows if r["bucket"] == "search")
    exhausted = db.server_quota_exhaustions(profile)
    exhausted_by_bucket = {row["bucket"]: row for row in exhausted}
    search_units_spent = spent.get("search", 0)
    search_cost = endpoint_cost(cfg, "search.list")
    search_spent = search_calls_recorded  # calls (request_count), model-independent
    general_spent = spent.get("general", 0)
    in_pool = search_in_pool(cfg)
    pool_after = max(
        0,
        int(result["available_pool_units"])
        - (search_spent * search_cost if in_pool else 0)
        - general_spent,
    )
    sa = max(0, int(result["available_search_calls"]) - search_spent)
    ga = max(0, int(result["available_general_quota_units"]) - general_spent)
    if "search" in exhausted_by_bucket:
        sa = 0
    if "general" in exhausted_by_bucket:
        ga = 0
    search_units_est = int(result["estimated_search_quota_units"]) if in_pool else 0
    general_est = int(result["estimated_general_quota_units"])
    result.update(
        {
            "api_profile": profile,
            "search_calls_already_recorded_today": search_spent,
            "general_units_already_recorded_today": general_spent,
            "available_search_calls_after_usage": sa,
            "available_general_units_after_usage": ga,
            "available_pool_units_after_usage": pool_after,
            "remaining_estimated_search_calls": sa
            - int(result["estimated_search_calls"]),
            "remaining_estimated_general_units": ga - general_est,
            "remaining_estimated_pool_units": pool_after - search_units_est - general_est,
            "can_safely_complete_search": int(result["estimated_search_calls"]) <= sa
            and "search" not in exhausted_by_bucket,
            "can_safely_complete_general": general_est <= ga
            and "general" not in exhausted_by_bucket,
            "can_safely_complete_pool": search_units_est + general_est <= pool_after,
            # Multi-day runs: anything may proceed as long as the server has not reported
            # exhaustion and some pool remains today; the pipeline pauses itself (quota_paused).
            "can_make_progress": not exhausted_by_bucket and pool_after > 0,
        }
    )
    result["server_exhausted_buckets"] = [
        {
            "bucket": row["bucket"],
            "endpoint": row["endpoint"],
            "http_status": row["http_status"],
            "reset_at": row["reset_at"],
            "message": row["message"],
        }
        for row in exhausted
    ]
    result["can_safely_complete"] = (
        result["can_safely_complete_search"]
        and result["can_safely_complete_general"]
        and result["can_safely_complete_pool"]
    )
    return result


def run_output_dir(cfg: dict, run_id: int) -> Path:
    return Path(cfg["export"]["directory"]) / f"run_{run_id}"


def finalize_outputs(
    db: Database, run_id: int, cfg: dict, outdir: Path | None = None
) -> list[Path]:
    outdir = outdir or run_output_dir(cfg, run_id)
    outdir.mkdir(parents=True, exist_ok=True)
    paths = export_rows(db, run_id, str(outdir), "both", True)
    review_path = write_review_template(
        db, run_id, outdir / f"relevance_review_run_{run_id}.csv", True
    )
    market_review_path = write_review_template(
        db,
        run_id,
        outdir / f"relevance_review_market_candidates_run_{run_id}.csv",
        False,
        float(cfg["market"]["newcomer"]["min_views_per_day"]),
    )
    _, summary_paths = write_summary(db, run_id, cfg, outdir)
    return paths + [review_path, market_review_path] + summary_paths


def shared_profile_database_conflicts(config_path: str, cfg: dict) -> list[str]:
    """Non-blocking v1.10 check: other YAML configs with the same api_profile but a
    different database_path would split quota accounting for one Google Cloud project."""
    me = Path(config_path).resolve()
    mine = str(Path(cfg["database_path"]).expanduser().resolve())
    seen, out = set(), []
    for folder in {me.parent, Path.cwd().resolve()}:
        for other in sorted(list(folder.glob("*.yaml")) + list(folder.glob("*.yml"))):
            other = other.resolve()
            if other == me or other in seen:
                continue
            seen.add(other)
            try:
                raw = yaml.safe_load(other.read_text(encoding="utf-8")) or {}
            except Exception:
                continue
            if not isinstance(raw, dict) or "database_path" not in raw:
                continue
            if str(raw.get("api_profile", "legacy-default")).strip() != cfg["api_profile"]:
                continue
            theirs = str(Path(str(raw["database_path"])).expanduser().resolve())
            if theirs != mine:
                out.append(f"{other.name} -> {raw['database_path']}")
    return out


def doctor_report(config_path: str, offline: bool = False) -> tuple[dict, int]:
    checks = []
    blocking = 0

    def add(name, ok, detail, fix=None, block=True):
        nonlocal blocking
        checks.append({"check": name, "ok": bool(ok), "detail": detail, "fix": fix})
        if not ok and block:
            blocking += 1

    add(
        "Python",
        sys.version_info >= (3, 11),
        platform.python_version(),
        "Install Python 3.11 or newer from python.org",
    )
    for module in ("requests", "typer", "yaml", "dotenv", "langdetect"):
        try:
            importlib.import_module(module)
            add(f"Dependency {module}", True, "installed")
        except Exception:
            add(
                f"Dependency {module}",
                False,
                "missing",
                'Run: py -m pip install -e ".[test]"',
            )
    try:
        cfg = load_config(config_path)
        add("Configuration", True, "valid (duplicate YAML keys are rejected by the loader)")
    except Exception as exc:
        add(
            "Configuration",
            False,
            str(exc),
            "Fix config.yaml using config.example.yaml",
        )
        return {"checks": checks}, blocking
    profile = cfg["api_profile"]
    env_name = cfg["api_key_env"]
    shared = shared_profile_database_conflicts(config_path, cfg)
    add(
        "Shared API profile database",
        not shared,
        "one database per api_profile"
        if not shared
        else "same api_profile uses different databases in: " + "; ".join(shared),
        "Use one database_path per api_profile (one Google Cloud project) so quota usage is counted in one place",
        False,
    )
    add(
        "API profile",
        profile != "legacy-default",
        profile,
        "Set a meaningful api_profile for this Google Cloud project",
        False,
    )
    env_candidates = [Path(".env"), Path(config_path).resolve().parent / ".env"]
    env_exists = any(x.exists() for x in env_candidates)
    add(
        ".env file",
        env_exists,
        "found" if env_exists else "not found (environment variables may still work)",
        "Copy .env.example to .env",
        False,
    )
    key_present = bool(os.getenv(env_name))
    add(
        "API key",
        key_present,
        f"{env_name} is {'set' if key_present else 'missing'}",
        f"Put {env_name}=... in .env; do not paste it into YAML",
    )
    try:
        ZoneInfo("America/Los_Angeles")
        add("Timezone data", True, "Pacific timezone available")
    except Exception as exc:
        add("Timezone data", False, str(exc), "Run: py -m pip install tzdata")
    db = Database(cfg["database_path"])
    pending = db.pending_migrations()  # read-only: doctor never creates/migrates the database
    db_file = Path(db.path)
    if not db_file.exists() or db_file.stat().st_size == 0:
        add(
            "Database",
            True,
            f"{db.path} does not exist yet; the first research command creates it",
        )
        db_ready = False
    elif pending:
        add(
            "Database",
            True,
            f"pending migrations {pending}; the next command applies them after a verified backup",
        )
        db_ready = False
    else:
        db_ready = True
        try:
            with db.connect() as con:
                integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
            add("Database access", True, f"opened {db.path}; schema {SCHEMA_VERSION}")
            add(
                "Database integrity",
                integrity == "ok",
                integrity,
                "Restore the automatic .backup file if integrity is not ok",
            )
        except Exception as exc:
            add(
                "Database",
                False,
                str(exc),
                "Check file permissions or restore the latest backup",
            )
            return {"api_profile": profile, "checks": checks}, blocking
    if db_ready:
        stale_minutes = int(cfg["storage"]["stale_lock_minutes"])
        locks = db.active_locks()
        now = datetime.now(UTC)
        active = []
        stale = []
        for lock in locks:
            age = (
                now - datetime.fromisoformat(lock["heartbeat_at"]).astimezone(UTC)
            ).total_seconds() / 60
            (stale if age > stale_minutes else active).append({**lock, "age_minutes": age})
        add(
            "Run lock",
            not active,
            "no active lock" if not active else f"active lock: {active}",
            "Wait for the run or use cancel after confirming it stopped",
        )
        add(
            "Stale locks",
            not stale,
            "none" if not stale else str(stale),
            "A new research command will replace stale locks",
            False,
        )
        q = quota_estimate_with_usage(db, cfg, 0, 0)
        exhausted_text = (
            "; server exhausted="
            + ", ".join(
                f"{x['bucket']} until {x['reset_at']}"
                for x in q["server_exhausted_buckets"]
            )
            if q["server_exhausted_buckets"]
            else ""
        )
        add(
            "Quota state",
            q["available_search_calls_after_usage"] > 0
            and q["available_general_units_after_usage"] > 0,
            f"profile={profile}; search available={q['available_search_calls_after_usage']}; general available={q['available_general_units_after_usage']}{exhausted_text}",
            "Wait for the listed Pacific Time reset, then resume the same run",
        )
    out = Path(cfg["export"]["directory"])
    try:
        out.mkdir(parents=True, exist_ok=True)
        probe = out / ".write-test"
        probe.write_text("ok")
        probe.unlink()
        add("Export directory", True, str(out.resolve()))
    except Exception as exc:
        add("Export directory", False, str(exc), "Choose a writable export.directory")
    Path(db.path).resolve().parent.mkdir(parents=True, exist_ok=True)
    disk = shutil.disk_usage(Path(db.path).resolve().parent)
    add(
        "Disk space",
        disk.free > 100 * 1024 * 1024,
        f"{disk.free / 1024 / 1024:.0f} MB free",
        "Free at least 100 MB",
    )
    if db_ready:
        cache = db.cache_stats()
        add(
            "Cache",
            True,
            f"{cache['item_count']} items; {cache['byte_count'] / 1024 / 1024:.1f} MB; {cache['expired_count']} expired",
            block=False,
        )
    if not offline and key_present and db_ready:
        try:
            api = YouTubeAPI(db, cfg)
            api.videos(["dQw4w9WgXcQ"])
            add(
                "YouTube API connectivity",
                True,
                "videos.list succeeded (1 general unit or cache hit)",
            )
        except Exception as exc:
            add(
                "YouTube API connectivity",
                False,
                str(exc),
                "Check API enablement, key restrictions, profile, and quota",
            )
    else:
        add(
            "YouTube API connectivity",
            True,
            "skipped (--offline or key unavailable)",
            block=False,
        )
    return {
        "api_profile": profile,
        "schema_version": SCHEMA_VERSION,
        "database_size_mb": db.database_size_bytes() / 1024 / 1024,
        "checks": checks,
    }, blocking


def archive_run(db: Database, run_id: int, cfg: dict, cleanup: bool = False) -> dict:
    row = db.run(run_id)
    if not row:
        raise ValueError(f"Run {run_id} not found")
    if row["status"] != "completed":
        raise ValueError("Archive requires a successfully completed run")
    stored = json.loads(row["config_json"])
    run_cfg = dict(cfg)
    run_cfg.update(stored)
    for key in ("research", "opportunity", "storage", "export"):
        run_cfg.setdefault(key, cfg[key])
    run_cfg["api_profile"] = row["api_profile"]
    root = Path(cfg["export"]["directory"])
    stage = root / f"archive_run_{run_id}_files"
    stage.mkdir(parents=True, exist_ok=True)
    outputs = finalize_outputs(db, run_id, run_cfg, stage)
    cp = stage / "config.sanitized.yaml"
    cp.write_text(
        yaml.safe_dump(sanitized_config(run_cfg), sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    outputs.append(cp)
    archive_dir = root / "archives"
    archive_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    zp = archive_dir / f"youtube_outlier_run_{run_id}_{stamp}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for path in outputs:
            z.write(path, path.name)
    with zipfile.ZipFile(zp) as z:
        bad = z.testzip()
        names = set(z.namelist())
        required = {
            "research_summary.md",
            "research_summary.json",
            "config.sanitized.yaml",
        }
        if bad or not required.issubset(names):
            raise RuntimeError(
                f"Archive verification failed: bad={bad}, missing={sorted(required - names)}"
            )
    digest = hashlib.sha256(zp.read_bytes()).hexdigest()
    before = db.database_size_bytes()
    with db.tx() as con:
        con.execute(
            "INSERT OR REPLACE INTO archive_records(run_id,api_profile,archive_path,sha256,created_at,cleaned_up) VALUES(?,?,?,?,?,0)",
            (run_id, row["api_profile"], str(zp.resolve()), digest, now_iso()),
        )
    cleaned = False
    maintenance = None
    if cleanup:
        db.backup_database("archive-cleanup")  # cleanup deletes raw run data irreversibly
        db.cleanup_run(run_id)
        maintenance = db.maintain_cache(cfg["storage"])
        if cfg["storage"].get("auto_vacuum", True):
            db.reclaim_space(full=True)
        with db.tx() as con:
            con.execute(
                "UPDATE archive_records SET cleaned_up=1 WHERE run_id=?", (run_id,)
            )
        cleaned = True
        shutil.rmtree(stage, ignore_errors=True)
    after = db.database_size_bytes()
    return {
        "run_id": run_id,
        "api_profile": row["api_profile"],
        "archive_path": str(zp.resolve()),
        "sha256": digest,
        "verified": True,
        "cleanup": cleaned,
        "database_size_before_mb": before / 1024 / 1024,
        "database_size_after_mb": after / 1024 / 1024,
        "tests": maintenance,
        "output_paths": [str(x.resolve()) for x in outputs]
        if not cleanup
        else [str(zp.resolve())],
    }
