from __future__ import annotations

from datetime import datetime

from .api import YouTubeAPI
from .db import Database
from .exporter import rows_for_export
from .pipeline import Pipeline, chunks


def _rate(newer, older) -> float | None:
    if newer["views"] is None or older["views"] is None:
        return None
    days = (
        datetime.fromisoformat(newer["observed_at"])
        - datetime.fromisoformat(older["observed_at"])
    ).total_seconds() / 86400
    if days <= 0:
        return None
    rate = (newer["views"] - older["views"]) / days
    return rate if rate >= 0 else None  # a falling view count is a data glitch, not a signal


def track_run(
    db: Database,
    api: YouTubeAPI,
    cfg: dict,
    run_id: int,
    *,
    qualified_only: bool = True,
) -> list[dict]:
    candidates = rows_for_export(db, run_id, qualified_only)
    ids = [row["video_id"] for row in candidates]
    pipeline = Pipeline(db, api, cfg, run_id)
    for batch in chunks(ids):
        data = api.videos(batch, use_cache=False)
        pipeline._upsert_videos(
            data.get("items", []), detect=False, record_run_observation=False
        )

    output = []
    spike_ratio = float(cfg["tracking"]["spike_ratio"])
    min_gap = float(cfg["tracking"].get("min_interval_hours", 6)) * 3600
    with db.connect() as con:
        for candidate in candidates:
            recent = con.execute(
                """SELECT observed_at,views,likes,comments FROM video_snapshots
                WHERE video_id=? ORDER BY observed_at DESC LIMIT 50""",
                (candidate["video_id"],),
            ).fetchall()
            # Snapshots taken minutes apart (enrich/baseline/track in one run) are not
            # independent time points: keep only points >= min_interval_hours apart.
            snapshots = []
            for snap in recent:
                if not snapshots or (
                    datetime.fromisoformat(snapshots[-1]["observed_at"])
                    - datetime.fromisoformat(snap["observed_at"])
                ).total_seconds() >= min_gap:
                    snapshots.append(snap)
                if len(snapshots) == 3:
                    break
            latest_rate = (
                _rate(snapshots[0], snapshots[1]) if len(snapshots) >= 2 else None
            )
            previous_rate = (
                _rate(snapshots[1], snapshots[2]) if len(snapshots) >= 3 else None
            )
            acceleration = (
                latest_rate - previous_rate
                if latest_rate is not None and previous_rate is not None
                else None
            )
            ratio = (
                latest_rate / previous_rate
                if latest_rate is not None
                and previous_rate is not None
                and previous_rate > 0
                else None
            )
            output.append(
                {
                    "video_id": candidate["video_id"],
                    "video_title": candidate["video_title"],
                    "video_url": candidate["video_url"],
                    "snapshot_count_used": len(snapshots),
                    "latest_views_per_day": round(latest_rate, 3)
                    if latest_rate is not None
                    else None,
                    "previous_views_per_day": round(previous_rate, 3)
                    if previous_rate is not None
                    else None,
                    "views_per_day_acceleration": round(acceleration, 3)
                    if acceleration is not None
                    else None,
                    "velocity_ratio": round(ratio, 3) if ratio is not None else None,
                    "spike": bool(ratio is not None and ratio >= spike_ratio),
                }
            )
    return sorted(
        output,
        key=lambda row: (
            row["spike"],
            row["latest_views_per_day"] is not None,
            row["latest_views_per_day"] or 0,
        ),
        reverse=True,
    )