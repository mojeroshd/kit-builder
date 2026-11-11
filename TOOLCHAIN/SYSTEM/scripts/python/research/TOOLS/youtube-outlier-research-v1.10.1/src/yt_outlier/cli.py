from __future__ import annotations

import json
import logging
import os
import time
import traceback
import webbrowser
from contextlib import contextmanager
from pathlib import Path

import typer
import yaml
from dotenv import load_dotenv

from .api import QuotaBudgetExceeded, YouTubeAPI, redact_secrets
from .config import UniqueKeyLoader, load_config
from .db import Database
from .exporter import export as do_export
from .exporter import rows_for_export
from .pipeline import Pipeline
from .quota import quota_usage_date
from .relevance import import_reviews, review_status_counts, write_review_template
from .workflow import (
    archive_run,
    doctor_report,
    finalize_outputs,
    quota_estimate_with_usage,
    run_output_dir,
)

app = typer.Typer(
    no_args_is_help=True, help="Safe official-API YouTube outlier research"
)
log = logging.getLogger(__name__)
DEBUG_MODE = False


@app.callback()
def global_options(
    debug: bool = typer.Option(
        False, "--debug", help="Show full tracebacks for diagnostics."
    ),
):
    global DEBUG_MODE
    DEBUG_MODE = debug


def setup(config: str, maintain: bool = True):
    load_dotenv(Path(config).resolve().parent / ".env")
    load_dotenv()
    cfg = load_config(config)
    logging.basicConfig(
        level=getattr(logging, str(cfg["runtime"].get("log_level", "INFO")).upper()),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    db = Database(cfg["database_path"])
    db.init()
    db.repair_missing_language_metadata(
        int(cfg["language"]["title_description_min_chars"])
    )
    if maintain:
        stats = db.maintain_cache(cfg["storage"])
        if stats["deleted_expired"] or stats["deleted_evicted"]:
            log.info("Cache maintenance: %s", stats)
        if cfg["storage"].get("auto_vacuum", True):
            db.reclaim_space(False)
    return cfg, db


def engine(config: str, run_id: int):
    cfg, db = setup(config)
    return cfg, db, Pipeline(db, YouTubeAPI(db, cfg), cfg, run_id)


@contextmanager
def exclusive(db, cfg, run_id=None):
    """Every command that spends quota or mutates a run takes the same lock as `research`."""
    try:
        db.acquire_lock(
            cfg["api_profile"], run_id, int(cfg["storage"]["stale_lock_minutes"])
        )
    except RuntimeError as exc:
        raise typer.BadParameter(str(exc)) from exc
    try:
        yield
    finally:
        db.release_lock()


def require_run(db, cfg, run_id):
    row = db.run(run_id)
    if not row:
        raise typer.BadParameter(f"Run {run_id} not found")
    if row["api_profile"] != cfg["api_profile"]:
        raise typer.BadParameter(
            f"Run {run_id} belongs to API profile {row['api_profile']}, not {cfg['api_profile']}"
        )
    return row


def quota_guard(db, run_id, fn, config_path="config.yaml"):
    try:
        return fn()
    except KeyboardInterrupt:
        resume = f'yt-outlier research --config "{config_path}" --resume {run_id}'
        db.set_run(
            run_id, status="paused", message=f"Interrupted safely. Resume: {resume}"
        )
        typer.echo(
            "\nInterrupted safely; completed checkpoints were preserved.", err=True
        )
        typer.echo(f"Resume: {resume}", err=True)
        raise typer.Exit(130)
    except QuotaBudgetExceeded as exc:
        resume = f'yt-outlier research --config "{config_path}" --resume {run_id}'
        db.set_run(run_id, status="quota_paused", message=f"{exc} Resume: {resume}")
        typer.echo(str(exc), err=True)
        typer.echo(f"Resume after reset: {resume}", err=True)
        raise typer.Exit(2)


def show_estimate(x):
    typer.echo(f"API profile: {x['api_profile']}")
    typer.echo(
        f"Planning assumptions: expected videos={x['assumptions']['expected_videos']}, baseline candidates={x['assumptions']['baseline_candidates']}"
    )
    typer.echo(
        f"Search calls: {x['estimated_search_calls']} estimated / {x['available_search_calls_after_usage']} available"
    )
    typer.echo(
        f"General quota: {x['estimated_general_quota_units']} estimated / {x['available_general_units_after_usage']} available"
    )
    typer.echo(
        f"Daily pool ({'search.list counted at 100 units' if x['quota_model'] == 'shared_pool' else 'search.list in its own bucket'}): {x['estimated_pool_units']} estimated / {x['available_pool_units_after_usage']} available"
    )
    for exhausted in x.get("server_exhausted_buckets", []):
        typer.echo(
            f"SERVER EXHAUSTED: {exhausted['bucket']} bucket until {exhausted['reset_at']} ({exhausted['http_status']})"
        )
    typer.echo(f"Safe to complete: {'YES' if x['can_safely_complete'] else 'NO'}")


@app.command()
def research(
    config: str = typer.Option("config.yaml", "--config", "-c"),
    yes: bool = typer.Option(False, "--yes"),
    resume_run: int | None = typer.Option(None, "--resume"),
    allow_multiday: bool = typer.Option(
        False,
        "--allow-multiday",
        help="Start/continue even if the whole estimate does not fit today's quota; the run pauses itself and can be resumed after the Pacific-time reset.",
    ),
    expected_videos: int | None = None,
    baseline_candidates: int | None = None,
):
    """Validate, estimate, run every stage, export, and write a report."""
    cfg, db = setup(config)
    profile = cfg["api_profile"]
    if not os.getenv(cfg["api_key_env"]):
        raise typer.BadParameter(
            f"{cfg['api_key_env']} is missing. Add it to .env, then run doctor."
        )
    try:
        out = Path(cfg["export"]["directory"])
        out.mkdir(parents=True, exist_ok=True)
        probe = out / ".write-test"
        probe.write_text("ok")
        probe.unlink()
    except Exception as exc:
        raise typer.BadParameter(f"Export directory is not writable: {exc}") from exc
    ev = (
        expected_videos
        if expected_videos is not None
        else int(cfg["research"]["expected_videos_for_estimate"])
    )
    bc = (
        baseline_candidates
        if baseline_candidates is not None
        else int(cfg["research"]["baseline_candidates_for_estimate"])
    )
    estimate = quota_estimate_with_usage(db, cfg, ev, bc)
    show_estimate(estimate)
    multiday = (allow_multiday or resume_run is not None) and estimate["can_make_progress"]
    if multiday and not estimate["can_safely_complete"]:
        typer.echo(
            "NOTE: the full estimate exceeds today's remaining quota; running as a multi-day job "
            "(it will pause at the budget and can be resumed after the quota reset).",
            err=True,
        )
    if not estimate["can_safely_complete"] and not multiday:
        raise typer.BadParameter(
            "Estimated work does not fit today's remaining quota (see quota.model in the config). "
            "Reduce pages/queries/estimation assumptions, or pass --allow-multiday to start anyway "
            "(the run pauses itself when quota runs out; continue with `resume`)."
        )
    if not yes and not typer.confirm("Start this research run?"):
        raise typer.Abort()
    stale = int(cfg["storage"]["stale_lock_minutes"])
    db.acquire_lock(profile, resume_run, stale)
    run_id = None
    started = time.monotonic()
    try:
        if resume_run is None:
            with db.connect() as con:
                active = con.execute(
                    "SELECT id,status FROM runs WHERE api_profile=? AND status IN ('created','running','paused','quota_paused','failed') ORDER BY id DESC LIMIT 1",
                    (profile,),
                ).fetchone()
            if active:
                raise typer.BadParameter(
                    f"Run {active['id']} is unfinished ({active['status']}). Use --resume {active['id']} instead of creating a duplicate."
                )
            run_id = db.create_run(cfg)
            db.update_lock_run(run_id)
        else:
            run_id = resume_run
            row = db.run(run_id)
            if not row:
                raise typer.BadParameter(f"Run {run_id} not found")
            if row["api_profile"] != profile:
                raise typer.BadParameter(
                    f"Run {run_id} belongs to API profile {row['api_profile']}, not {profile}"
                )
            db.set_run(run_id, status="running", message="Research resume requested")
            db.update_lock_run(run_id)
        typer.echo(f"Run {run_id} started. Profile={profile}")
        api = YouTubeAPI(db, cfg)
        pipeline = Pipeline(db, api, cfg, run_id)
        quota_guard(db, run_id, pipeline.run_all, config)
        paths = finalize_outputs(db, run_id, cfg, run_output_dir(cfg, run_id))
        elapsed = time.monotonic() - started
        typer.echo(
            f"Run {run_id} completed in {elapsed:.1f}s; API requests={api.stats['api_requests']}; cache hits={api.stats['cache_hits']}"
        )
        for path in paths:
            typer.echo(f"Output: {path.resolve()}")
    except typer.Exit:
        raise
    except Exception:
        if run_id is not None:
            typer.echo(
                f"Run {run_id} stopped. Completed checkpoints are preserved.", err=True
            )
            typer.echo(
                f'Resume: yt-outlier research --config "{config}" --resume {run_id}',
                err=True,
            )
        raise
    finally:
        db.release_lock()


@app.command()
def doctor(
    config: str = typer.Option("config.yaml", "--config", "-c"),
    offline: bool = typer.Option(False, "--offline"),
):
    """Check setup and print beginner-friendly fixes."""
    load_dotenv(Path(config).resolve().parent / ".env")
    load_dotenv()
    report, blocking = doctor_report(config, offline)
    typer.echo(f"API profile: {report.get('api_profile', 'unknown')}")
    for c in report["checks"]:
        typer.echo(f"[{'OK' if c['ok'] else 'FIX'}] {c['check']}: {c['detail']}")
        if not c["ok"] and c.get("fix"):
            typer.echo(f"      Fix: {c['fix']}")
    if blocking:
        raise typer.Exit(1)


@app.command()
def archive(
    run_id: int,
    config: str = typer.Option("config.yaml", "--config", "-c"),
    cleanup: bool = typer.Option(False, "--cleanup"),
    yes: bool = typer.Option(False, "--yes"),
):
    """Create and verify a complete ZIP; optionally clean archived records."""
    cfg, db = setup(config)
    if (
        cleanup
        and not yes
        and not typer.confirm(
            "Archive, verify, then remove this completed run from SQLite?"
        )
    ):
        raise typer.Abort()
    db.acquire_lock(
        cfg["api_profile"], run_id, int(cfg["storage"]["stale_lock_minutes"])
    )
    try:
        result = archive_run(db, run_id, cfg, cleanup)
        typer.echo(json.dumps(result, indent=2))
    finally:
        db.release_lock()


@app.command()
def discover(config: str = typer.Option("config.yaml", "--config", "-c")):
    cfg, db = setup(config)
    with exclusive(db, cfg):
        rid = db.create_run(cfg)
        db.update_lock_run(rid)
        p = Pipeline(db, YouTubeAPI(db, cfg), cfg, rid)
        n = quota_guard(db, rid, p.discover, config)
    typer.echo(f"run_id={rid} discovered={n}")


@app.command()
def enrich(run_id: int, config: str = typer.Option("config.yaml", "--config", "-c")):
    cfg, db = setup(config)
    require_run(db, cfg, run_id)
    with exclusive(db, cfg, run_id):
        p = Pipeline(db, YouTubeAPI(db, cfg), cfg, run_id)
        typer.echo(f"enriched={quota_guard(db, run_id, p.enrich, config)}")


@app.command()
def score(run_id: int, config: str = typer.Option("config.yaml", "--config", "-c")):
    cfg, db = setup(config)
    require_run(db, cfg, run_id)
    with exclusive(db, cfg, run_id):
        p = Pipeline(db, YouTubeAPI(db, cfg), cfg, run_id)
        typer.echo(f"qualified={quota_guard(db, run_id, p.score, config)}")


def _finish(cfg, db, run_id):
    paths = finalize_outputs(db, run_id, cfg, run_output_dir(cfg, run_id))
    for path in paths:
        typer.echo(f"Output: {path.resolve()}")


@app.command("run-all")
def run_all(
    config: str = typer.Option("config.yaml", "--config", "-c"),
    run_id: int | None = typer.Option(None, "--run-id"),
):
    """Run every stage and write exports (same as `research --yes`, without the estimate)."""
    cfg, db = setup(config)
    if run_id:
        require_run(db, cfg, run_id)
    with exclusive(db, cfg, run_id):
        rid = run_id or db.create_run(cfg)
        db.update_lock_run(rid)
        if run_id:
            db.set_run(rid, status="running")
        p = Pipeline(db, YouTubeAPI(db, cfg), cfg, rid)
        quota_guard(db, rid, p.run_all, config)
        _finish(cfg, db, rid)
    typer.echo(f"run_id={rid} completed")


@app.command("dry-run")
def dry_run(
    config: str = typer.Option("config.yaml", "--config", "-c"),
    expected_videos: int | None = None,
    baseline_candidates: int | None = None,
):
    cfg, db = setup(config)
    result = quota_estimate_with_usage(db, cfg, expected_videos, baseline_candidates)
    show_estimate(result)
    typer.echo(json.dumps(result, indent=2))


@app.command()
def export(
    run_id: int,
    config: str = typer.Option("config.yaml", "--config", "-c"),
    format: str = typer.Option("both", "--format"),
    all_scored: bool = False,
    review_status: str = typer.Option(
        "any",
        "--review-status",
        help="Filter by any, approved, rejected, needs_review, or unreviewed.",
    ),
):
    cfg, db = setup(config)
    allowed = {"any", "approved", "rejected", "needs_review", "unreviewed"}
    if review_status not in allowed:
        raise typer.BadParameter(
            "review-status must be any, approved, rejected, needs_review, or unreviewed"
        )
    if format == "ids-only":
        for row in rows_for_export(
            db, run_id, not all_scored, review_status=review_status
        ):
            typer.echo(row["video_id"])
        return
    if format not in {"csv", "json", "both"}:
        raise typer.BadParameter("format must be csv, json, both, or ids-only")
    for p in do_export(
        db,
        run_id,
        cfg["export"]["directory"],
        format,
        not all_scored,
        review_status=review_status,
    ):
        typer.echo(str(p))


@app.command("relevance-template")
def relevance_template(
    run_id: int,
    config: str = typer.Option("config.yaml", "--config", "-c"),
    output: str | None = typer.Option(None, "--output", "-o"),
    all_scored: bool = typer.Option(False, "--all-scored"),
    market_candidates: bool = typer.Option(
        False,
        "--market-candidates",
        help="Include every enriched video at/above market.newcomer.min_views_per_day, even filter-excluded ones.",
    ),
):
    """Create a CSV for human topic-relevance review; scores are unchanged."""
    cfg, db = setup(config)
    name = (
        f"relevance_review_market_candidates_run_{run_id}.csv"
        if market_candidates
        else f"relevance_review_run_{run_id}.csv"
    )
    path = output or str(Path(cfg["export"]["directory"]) / name)
    floor = (
        float(cfg["market"]["newcomer"]["min_views_per_day"])
        if market_candidates
        else None
    )
    typer.echo(str(write_review_template(db, run_id, path, not all_scored, floor)))


@app.command("import-relevance")
def import_relevance(
    run_id: int,
    input_file: str,
    config: str = typer.Option("config.yaml", "--config", "-c"),
):
    """Import validated human relevance decisions for one run."""
    _, db = setup(config)
    try:
        count = import_reviews(db, run_id, input_file)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(f"Imported {count} relevance reviews for run {run_id}.")


@app.command("relevance-status")
def relevance_status(
    run_id: int,
    config: str = typer.Option("config.yaml", "--config", "-c"),
    all_scored: bool = typer.Option(False, "--all-scored"),
):
    """Show whether a run is ready for human-approved niche comparison."""
    _, db = setup(config)
    typer.echo(
        json.dumps(
            review_status_counts(db, run_id, qualified_only=not all_scored), indent=2
        )
    )


@app.command()
def track(
    run_id: int,
    config: str = typer.Option("config.yaml", "--config", "-c"),
    all_scored: bool = typer.Option(False, "--all-scored"),
):
    """Refresh views and report measured velocity/acceleration from snapshots."""
    from .tracking import track_run

    cfg, db = setup(config)
    require_run(db, cfg, run_id)
    with exclusive(db, cfg, run_id):
        rows = track_run(
            db,
            YouTubeAPI(db, cfg),
            cfg,
            run_id,
            qualified_only=not all_scored,
        )
    output = Path(cfg["export"]["directory"])
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"youtube_tracking_run_{run_id}.json"
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    typer.echo(str(path))


@app.command()
def status(
    config: str = typer.Option("config.yaml", "--config", "-c"),
    run_id: int | None = None,
):
    cfg, db = setup(config)
    profile = cfg["api_profile"]
    with db.connect() as con:
        runs = con.execute(
            "SELECT id,api_profile,created_at,updated_at,status,stage,message,discovered_count,enriched_count,scored_count,score_processed_count,score_total_count,score_current_video_id FROM runs "
            + ("WHERE id=?" if run_id else "ORDER BY id DESC LIMIT 10"),
            ((run_id,) if run_id else ()),
        ).fetchall()
        quota = con.execute(
            "SELECT api_profile,usage_date,bucket,endpoint,estimated_units,actual_units,request_count FROM quota_usage WHERE api_profile=? AND usage_date=?",
            (profile, quota_usage_date()),
        ).fetchall()
    typer.echo(
        json.dumps(
            {
                "active_api_profile": profile,
                "runs": [dict(x) for x in runs],
                "quota": [dict(x) for x in quota],
                "server_quota_exhaustions": db.server_quota_exhaustions(profile),
                "locks": db.active_locks(),
            },
            indent=2,
        )
    )


def _transition(db, cfg, run_id, allowed, status, message):
    row = require_run(db, cfg, run_id)
    if row["status"] not in allowed:
        raise typer.BadParameter(
            f"Run {run_id} is '{row['status']}'; this command only applies to: {', '.join(sorted(allowed))}"
        )
    db.set_run(run_id, status=status, message=message)


@app.command()
def pause(run_id: int, config: str = typer.Option("config.yaml", "--config", "-c")):
    """Ask a running run to stop at its next checkpoint."""
    cfg, db = setup(config)
    _transition(db, cfg, run_id, {"created", "running"}, "paused", "Pause requested")
    typer.echo("Pause requested")


@app.command()
def resume(run_id: int, config: str = typer.Option("config.yaml", "--config", "-c")):
    """Continue an unfinished run and write the same exports as `research`."""
    cfg, db = setup(config)
    row = require_run(db, cfg, run_id)
    if row["status"] == "completed":
        raise typer.BadParameter(f"Run {run_id} is already completed")
    if row["status"] == "cancelled":
        raise typer.BadParameter(f"Run {run_id} was cancelled and cannot be resumed")
    with exclusive(db, cfg, run_id):
        db.set_run(run_id, status="running", message=None)
        p = Pipeline(db, YouTubeAPI(db, cfg), cfg, run_id)
        quota_guard(db, run_id, p.run_all, config)
        _finish(cfg, db, run_id)
    typer.echo("Run resumed and completed")


@app.command()
def cancel(run_id: int, config: str = typer.Option("config.yaml", "--config", "-c")):
    """Cancel an unfinished run (completed runs cannot be cancelled)."""
    cfg, db = setup(config)
    _transition(
        db,
        cfg,
        run_id,
        {"created", "running", "paused", "quota_paused", "failed"},
        "cancelled",
        "Cancel requested",
    )
    typer.echo("Cancel requested")


@app.command()
def summarize(
    run_id: int,
    config: str = typer.Option("config.yaml", "--config", "-c"),
):
    """Regenerate exports, review templates and the market-signal files for a finished run (zero quota)."""
    cfg, db = setup(config)
    row = require_run(db, cfg, run_id)
    if row["status"] != "completed":
        raise typer.BadParameter(
            f"Run {run_id} is '{row['status']}'; summarize needs a completed run"
        )
    _finish(cfg, db, run_id)


@app.command("clear-cache")
def clear_cache(
    config: str = typer.Option("config.yaml", "--config", "-c"), yes: bool = False
):
    _, db = setup(config)
    if not yes and not typer.confirm("Delete cached API responses only?"):
        raise typer.Abort()
    typer.echo(f"deleted_cache_entries={db.clear_cache()}")


@app.command("clear-results")
def clear_results(
    config: str = typer.Option("config.yaml", "--config", "-c"), yes: bool = False
):
    _, db = setup(config)
    if not yes and not typer.confirm(
        "Delete collected research results (cache and quota remain)?"
    ):
        raise typer.Abort()
    backup = db.clear_results()
    typer.echo(f"Research results cleared. Verified backup: {backup}")


@app.command("list-results")
def list_results(
    run_id: int,
    config: str = typer.Option("config.yaml", "--config", "-c"),
    limit: int = 20,
    min_score: float | None = None,
    language: str | None = None,
    sort_by: str = "opportunity_score",
    descending: bool = True,
):
    _, db = setup(config)
    rows = rows_for_export(db, run_id)
    if min_score is not None:
        rows = [
            r
            for r in rows
            if r["outlier_score"] is not None and r["outlier_score"] >= min_score
        ]
    if language:
        rows = [r for r in rows if r["detected_language"] == language]
    if sort_by not in {
        "opportunity_score",
        "outlier_score",
        "views",
        "subscriber_count",
        "publication_date",
        "video_age_days",
    }:
        raise typer.BadParameter("unsupported sort field")
    rows.sort(
        key=lambda r: (r.get(sort_by) is not None, r.get(sort_by)), reverse=descending
    )
    for r in rows[:limit]:
        typer.echo(
            f"opp={r.get('opportunity_score') or 0:>6} outlier={r['outlier_score']:>7}  {r['video_title']}  {r['video_url']}"
        )


@app.command("open-result")
def open_result(
    video_id: str,
    config: str = typer.Option("config.yaml", "--config", "-c"),
    channel: bool = False,
):
    _, db = setup(config)
    with db.connect() as con:
        row = con.execute(
            "SELECT v.url video_url,c.url channel_url FROM videos v LEFT JOIN channels c USING(channel_id) WHERE video_id=?",
            (video_id,),
        ).fetchone()
    if not row:
        raise typer.BadParameter("video_id not found")
    webbrowser.open(row["channel_url"] if channel else row["video_url"])


@app.command("import-keywords")
def import_keywords(
    file: Path, config: str = typer.Option("config.yaml", "--config", "-c")
):
    words = [
        x.strip()
        for x in file.read_text(encoding="utf-8").splitlines()
        if x.strip() and not x.lstrip().startswith("#")
    ]
    if not words:
        raise typer.BadParameter("keyword file is empty")
    p = Path(config)
    cfg = yaml.load(p.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    cfg["queries"] = list(dict.fromkeys(words))
    backup = p.with_name(p.name + ".bak")
    backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")  # keeps comments
    p.write_text(
        yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    typer.echo(f"imported={len(cfg['queries'])} (previous file kept as {backup.name})")


@app.command("topic-check")
def topic_check(
    topics_file: str = typer.Argument(..., help="CSV with columns topic, query, match[, exclude]"),
    config: str = typer.Option("config.yaml", "--config", "-c"),
    days: int = typer.Option(180, help="Recent-supply window in days"),
    out: str | None = typer.Option(None, help="Output folder (default: <export dir>/topic_check_<UTC stamp>)"),
    plan: bool = typer.Option(False, "--plan", help="Show the quota estimate only; no API calls"),
    yes: bool = typer.Option(False, "--yes", help="Skip the confirmation prompt"),
):
    """Demand + recent supply for named topics (3 searches per topic). Evidence for a human decision."""
    from . import topic_check as TC
    from .quota import search_call_cap, bucket_budget
    cfg, db = setup(config)
    try:
        topics = TC.read_topics(topics_file)
    except (OSError, TC.TopicFileError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    if days < 7 or days > 730:
        raise typer.BadParameter("--days must be between 7 and 730")
    est = TC.estimate(cfg, len(topics))
    typer.echo(f"API profile: {cfg['api_profile']}")
    typer.echo(f"Topics: {len(topics)} -> search calls {est['search_calls']} (daily cap {search_call_cap(cfg)}), "
               f"general units <= {est['general_units_max']} (budget {bucket_budget(cfg, 'general')}); cached responses cost 0")
    if plan:
        return
    if not yes and not typer.confirm("Spend this quota now?"):
        raise typer.Abort()
    with exclusive(db, cfg):
        api = YouTubeAPI(db, cfg)
        try:
            result = TC.run(api, cfg, topics, {"days": days})
        except QuotaBudgetExceeded as exc:
            typer.echo(str(exc), err=True)
            typer.echo("No report written. Completed searches are cached; rerun the same command after the reset.", err=True)
            raise typer.Exit(2)
    stamp = result["observed_at"].replace(":", "").replace("-", "")
    outdir = Path(out) if out else Path(cfg["export"]["directory"]) / f"topic_check_{stamp}"
    paths = TC.write_outputs(result, topics, outdir, {"api_requests": api.stats["api_requests"], "cache_hits": api.stats["cache_hits"]})
    for row in result["summary"]:
        typer.echo(f"{row['verdict']:<15} {row['topic']}  top10_median={row['top10_median_views']}  "
                   f"small_win_channels={row['small_win_channels']}  recent={row['recent_on_topic']}  "
                   f"recent_small_hit_channels={row['recent_small_hit_channels']}"
                   + (f"  TRUNCATED:{row['recent_truncated']}" if row['recent_truncated'] else ""))
    typer.echo(f"Expires: {result['expires_at']} (refresh or run purge-expired)")
    for p in paths:
        typer.echo(f"wrote {p}")


@app.command("topic-check-review")
def topic_check_review(
    review_input: str = typer.Argument(..., help="Captured relevance_review_input.json"),
    decisions: str = typer.Argument(..., help="JSON array of bound candidate decisions"),
    out: str = typer.Option(..., "--out", help="New output directory; never overwrites capture"),
):
    """Finalize primary-subject reviews offline without requesting provider data."""
    from . import topic_check as TC
    try:
        result = json.loads(Path(review_input).read_text(encoding="utf-8"))
        review = json.loads(Path(decisions).read_text(encoding="utf-8"))
        if not isinstance(review, list):
            raise ValueError("Expected a JSON array of candidate decisions")
        reviewed = TC.finalize_reviews(result, review)
        topics = result.get("review_topics", [])
        if not topics:
            raise ValueError("Captured review input lacks topic definitions")
        target = Path(out)
        target.mkdir(parents=True, exist_ok=False)
        paths = TC.write_outputs(reviewed, topics, target, {"offline_review": True})
        (target / "relevance_decisions.json").write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    for row in reviewed["summary"]:
        typer.echo(f"{row['verdict']} {row['topic']}: {row['alltime_on_topic']} all-time, {row['recent_on_topic']} recent")
    for path in paths:
        typer.echo(f"wrote {path}")


@app.command("purge-expired")
def purge_expired(
    config: str = typer.Option("config.yaml", "--config", "-c"),
    days: int = typer.Option(30, help="Retention window in days"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show the plan only"),
    yes: bool = typer.Option(False, "--yes", help="Skip the confirmation prompt"),
):
    """Delete stored YouTube API data older than the retention window (one plan, shown, then executed)."""
    from . import retention as R
    if days < 1 or days > 30:
        raise typer.BadParameter("--days must be between 1 and 30")
    cfg, db = setup(config)
    with exclusive(db, cfg):
        p = R.plan(db, cfg, days)
        typer.echo(f"Cutoff: {p['cutoff']}")
        typer.echo(f"runs={len(p['runs'])} videos={len(p['videos'])} video_snapshots={p['video_snapshots']} "
                   f"channels(old)={p['channels_older_than_cutoff']} api_cache={p['api_cache']} folders={len(p['folders'])}")
        for f in p["folders"]:
            typer.echo(f"folder: {f}")
        for w in p["warnings"]:
            typer.echo(f"WARNING: {w}")
        if dry_run:
            return
        if not yes and not typer.confirm("Delete exactly this plan?"):
            raise typer.Abort()
        typer.echo(f"deleted={R.execute(db, p)}")


def _safe_error_text(exc: Exception) -> str:
    text = redact_secrets(exc)
    for value in os.environ.values():
        if len(value) >= 12 and value in text:
            text = text.replace(value, "<redacted>")
    return text.replace("\n", " ")[:1000]


def main():
    try:
        app()
    except KeyboardInterrupt:
        typer.echo("Interrupted.", err=True)
        raise SystemExit(130)
    except Exception as exc:
        if DEBUG_MODE or os.getenv("YT_OUTLIER_DEBUG") == "1":
            typer.echo(redact_secrets(traceback.format_exc()), err=True)
            raise SystemExit(1)
        typer.echo(f"Error: {_safe_error_text(exc)}", err=True)
        typer.echo(
            "Run again with --debug only if detailed diagnostics are needed.", err=True
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
