"""30-day retention for stored YouTube API data (ported from ytlab `purge`).

One plan is computed and shown; the same plan is executed. Deletes ONLY:
- runs whose newest observation is older than the cutoff (not 'running'), with their run-scoped rows;
- videos/snapshots/channels last refreshed before the cutoff and no longer used by a kept run;
- API cache entries fetched before the cutoff;
- topic-check and comment-check output folders whose manifest `expires_at` has passed, and export folders of purged runs,
  only when they resolve INSIDE the configured export directory (no symlinks followed).
Database backups (`*.backup-*`) and run archives are never deleted here; they are listed as warnings.
Quota history is kept (it holds no YouTube content).
"""
from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

RUN_TABLES = ("relevance_reviews", "opportunity_scores", "query_metrics", "scores", "baseline_samples",
              "video_failures", "search_matches", "run_video_observations", "run_videos")


def _inside(path: Path, root: Path) -> bool:
    try:
        return not path.is_symlink() and path.resolve().is_relative_to(root.resolve())
    except OSError:
        return False


def plan(db, cfg: dict, days: int = 30, now: datetime | None = None) -> dict:
    now = now or datetime.now(UTC)
    cutoff = (now - timedelta(days=days)).isoformat()
    with db.connect() as con:
        runs = [dict(r) for r in con.execute(
            """SELECT r.id, r.status, COALESCE((SELECT MAX(observed_at) FROM run_video_observations o WHERE o.run_id=r.id),
                      r.updated_at) last_seen FROM runs r""")]
        expired_runs = [r["id"] for r in runs if r["last_seen"] < cutoff and r["status"] != "running"]
        kept = [r["id"] for r in runs if r["id"] not in expired_runs] or [-1]
        marks = ",".join("?" * len(kept))
        videos = [r[0] for r in con.execute(
            f"""SELECT video_id FROM videos v WHERE last_updated_at < ?
                AND NOT EXISTS(SELECT 1 FROM run_videos rv WHERE rv.video_id=v.video_id AND rv.run_id IN ({marks}))
                AND NOT EXISTS(SELECT 1 FROM baseline_samples b WHERE b.run_id IN ({marks})
                               AND (b.sample_video_id=v.video_id OR b.target_video_id=v.video_id))""",
            (cutoff, *kept, *kept))]
        snapshots = con.execute("SELECT COUNT(*) FROM video_snapshots WHERE observed_at < ?", (cutoff,)).fetchone()[0]
        cache = con.execute("SELECT COUNT(*) FROM api_cache WHERE fetched_at < ?", (cutoff,)).fetchone()[0]
        old_channels = con.execute("SELECT COUNT(*) FROM channels WHERE last_updated_at < ?", (cutoff,)).fetchone()[0]
    export_root = Path(cfg["export"]["directory"])
    folders, warnings = [], []
    if export_root.is_dir():
        manifests = list(export_root.glob("topic_check*/**/manifest.json")) + list(export_root.glob("comment_check*/**/manifest.json"))
        for manifest in sorted(manifests):
            try:
                expires = json.loads(manifest.read_text(encoding="utf-8")).get("expires_at") or ""
            except (OSError, ValueError):
                expires = ""
            if not expires or expires.replace("Z", "+00:00") <= now.isoformat():
                (folders if _inside(manifest.parent, export_root) else warnings).append(str(manifest.parent))
        for rid in expired_runs:
            d = export_root / f"run_{rid}"
            if d.exists():
                (folders if _inside(d, export_root) else warnings).append(str(d))
    db_path = Path(db.path)
    warnings += [f"backup not deleted (contains API data): {p}" for p in sorted(db_path.parent.glob(db_path.name + ".backup-*"))]
    with db.connect() as con:
        warnings += [f"archive not deleted (contains API data): {r[0]}" for r in con.execute(
            "SELECT archive_path FROM archive_records WHERE cleaned_up=0")]
    return {"cutoff": cutoff, "days": days, "runs": expired_runs, "videos": videos, "video_snapshots": snapshots,
            "channels_older_than_cutoff": old_channels, "api_cache": cache, "folders": folders, "warnings": warnings}


def execute(db, p: dict) -> dict:
    cutoff = p["cutoff"]
    with db.tx() as con:
        for rid in p["runs"]:
            for table in RUN_TABLES:
                con.execute(f"DELETE FROM {table} WHERE run_id=?", (rid,))
            con.execute("DELETE FROM runs WHERE id=?", (rid,))
        for i in range(0, len(p["videos"]), 500):
            part = p["videos"][i:i + 500]
            marks = ",".join("?" * len(part))
            for table in ("relevance_reviews", "search_matches", "run_videos", "video_snapshots"):
                con.execute(f"DELETE FROM {table} WHERE video_id IN ({marks})", part)
            if con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='legacy_search_matches_v1'").fetchone():
                con.execute(f"DELETE FROM legacy_search_matches_v1 WHERE video_id IN ({marks})", part)
            con.execute(f"DELETE FROM videos WHERE video_id IN ({marks})", part)
        con.execute("DELETE FROM video_snapshots WHERE observed_at < ?", (cutoff,))
        channels = con.execute(
            "DELETE FROM channels WHERE last_updated_at < ? AND NOT EXISTS(SELECT 1 FROM videos v WHERE v.channel_id=channels.channel_id)",
            (cutoff,)).rowcount
        con.execute("DELETE FROM api_cache WHERE fetched_at < ?", (cutoff,))
    for folder in p["folders"]:
        shutil.rmtree(folder, ignore_errors=False)
    db.reclaim_space(True)
    return {"runs": len(p["runs"]), "videos": len(p["videos"]), "channels": channels, "folders": len(p["folders"])}
