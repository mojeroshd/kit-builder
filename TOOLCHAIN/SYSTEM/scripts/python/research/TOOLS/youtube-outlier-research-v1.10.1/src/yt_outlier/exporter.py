from __future__ import annotations

import csv
import json
import re
from datetime import datetime
from pathlib import Path

from .db import Database
from .csvsafe import SafeDictWriter
from .pipeline import age_days

FIELDS = [
    "search_queries",
    "best_search_position",
    "search_order",
    "search_duration_passes",
    "topic_relevance",
    "review_status",
    "relevance_reason",
    "reviewed_at",
    "video_title",
    "video_url",
    "video_id",
    "channel_name",
    "channel_url",
    "channel_id",
    "subscriber_count",
    "publication_date",
    "metadata_observed_at",
    "scoring_observed_at",
    "video_age_days",
    "duration_seconds",
    "duration_minutes",
    "views",
    "views_per_day",
    "likes",
    "comments",
    "comments_per_1000_views",
    "title_length",
    "title_has_number",
    "title_has_question",
    "title_has_colon",
    "title_starts_how_or_why",
    "detected_language",
    "language_detection_source",
    "language_confidence",
    "channel_baseline",
    "outlier_score",
    "score_method",
    "score_reliable",
    "baseline_sample_size",
    "duration_match_method",
    "raw_model_slope",
    "used_model_slope",
    "slope_clamp_direction",
    "model_log_mad",
    "opportunity_score",
    "opportunity_score_version",
    "opportunity_relative_component",
    "opportunity_demand_component",
    "opportunity_quality_component",
    "opportunity_uncertainty_component",
    "opportunity_age_component",
    "opportunity_cross_channel_component",
    "opportunity_recurrence_channels",
    "opportunity_channel_concentration",
    "opportunity_channel_repeat_count",
    "opportunity_subscriber_context_factor",
    "thumbnail_url",
    "first_seen_at",
    "last_updated_at",
    "warning_flags",
]


def rows_for_export(
    db: Database,
    run_id: int,
    qualified_only: bool = True,
    review_status: str | None = None,
) -> list[dict]:
    where_parts = ["rv.run_id=?"]
    params: list[object] = [run_id]
    if qualified_only:
        where_parts.append("rv.state='qualified'")
    if review_status and review_status != "any":
        where_parts.append("COALESCE(rr.review_status,'unreviewed')=?")
        params.append(review_status)
    where = " AND ".join(where_parts)
    with db.connect() as con:
        rows = con.execute(
            f"""SELECT v.*,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.title ELSE v.title END export_title,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.channel_id ELSE v.channel_id END export_channel_id,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.channel_name ELSE c.name END export_channel_name,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.subscriber_count ELSE c.subscriber_count END export_subscriber_count,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.publication_date ELSE v.publication_date END export_publication_date,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.duration_seconds ELSE v.duration_seconds END export_duration_seconds,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.views ELSE v.views END export_views,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.likes ELSE v.likes END export_likes,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.comments ELSE v.comments END export_comments,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.thumbnail_url ELSE v.thumbnail_url END export_thumbnail_url,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.detected_language ELSE v.detected_language END export_detected_language,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.language_detection_source ELSE v.language_detection_source END export_language_detection_source,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.language_confidence ELSE v.language_confidence END export_language_confidence,
          ro.observed_at metadata_observed_at,c.url channel_url,
          s.computed_at scoring_observed_at,s.outlier_score,s.expected_views,s.score_method,s.score_reliable,s.baseline_sample_size,
          s.duration_match_method,s.raw_model_slope,s.used_model_slope,s.slope_clamp_direction,s.model_log_mad,s.warning_flags,
          o.opportunity_score,o.opportunity_score_version,o.relative_component,o.demand_component,o.quality_component,
          o.uncertainty_component,o.age_component opportunity_age_component,o.cross_channel_component,o.recurrence_channels,
          o.channel_concentration,o.channel_repeat_count,o.subscriber_context_factor,
          rr.topic_relevance,rr.review_status,rr.relevance_reason,rr.reviewed_at,
          (SELECT GROUP_CONCAT(DISTINCT sm.query) FROM search_matches sm WHERE sm.run_id=rv.run_id AND sm.video_id=v.video_id) search_queries,
          (SELECT MIN(sm.best_position) FROM search_matches sm WHERE sm.run_id=rv.run_id AND sm.video_id=v.video_id) best_search_position,
          (SELECT GROUP_CONCAT(DISTINCT sm.search_order) FROM search_matches sm WHERE sm.run_id=rv.run_id AND sm.video_id=v.video_id) search_order,
          (SELECT GROUP_CONCAT(DISTINCT sm.duration_pass) FROM search_matches sm WHERE sm.run_id=rv.run_id AND sm.video_id=v.video_id) search_duration_passes
          FROM run_videos rv JOIN videos v USING(video_id)
          LEFT JOIN run_video_observations ro ON ro.run_id=rv.run_id AND ro.video_id=rv.video_id
          LEFT JOIN channels c ON c.channel_id=COALESCE(ro.channel_id,v.channel_id)
          LEFT JOIN scores s ON s.run_id=rv.run_id AND s.video_id=rv.video_id
          LEFT JOIN opportunity_scores o ON o.run_id=rv.run_id AND o.video_id=rv.video_id
          LEFT JOIN relevance_reviews rr ON rr.run_id=rv.run_id AND rr.video_id=rv.video_id
          WHERE {where} ORDER BY s.outlier_score DESC""",
            params,
        ).fetchall()
    out = []
    for r in rows:
        title = r["export_title"] or ""
        observation_time = r["scoring_observed_at"] or r["metadata_observed_at"]
        observed = (
            datetime.fromisoformat(observation_time) if observation_time else None
        )
        a = (
            age_days(r["export_publication_date"], observed)
            if r["export_publication_date"]
            else None
        )
        out.append(
            {
                "search_queries": r["search_queries"],
                "best_search_position": r["best_search_position"],
                "search_order": r["search_order"],
                "search_duration_passes": r["search_duration_passes"],
                "topic_relevance": r["topic_relevance"],
                "review_status": r["review_status"] or "unreviewed",
                "relevance_reason": r["relevance_reason"],
                "reviewed_at": r["reviewed_at"],
                "video_title": r["export_title"],
                "video_url": r["url"],
                "video_id": r["video_id"],
                "channel_name": r["export_channel_name"],
                "channel_url": r["channel_url"],
                "channel_id": r["export_channel_id"],
                "subscriber_count": r["export_subscriber_count"],
                "publication_date": r["export_publication_date"],
                "metadata_observed_at": r["metadata_observed_at"],
                "scoring_observed_at": r["scoring_observed_at"],
                "video_age_days": round(a, 3) if a is not None else None,
                "duration_seconds": r["export_duration_seconds"],
                "duration_minutes": round(r["export_duration_seconds"] / 60, 2)
                if r["export_duration_seconds"] is not None
                else None,
                "views": r["export_views"],
                "views_per_day": round(r["export_views"] / a, 3)
                if r["export_views"] is not None and a and a > 0
                else None,
                "likes": r["export_likes"],
                "comments": r["export_comments"],
                "comments_per_1000_views": round(
                    1000 * r["export_comments"] / r["export_views"], 3
                )
                if r["export_comments"] is not None and r["export_views"]
                else None,
                "title_length": len(title),
                "title_has_number": bool(re.search(r"\d", title)),
                "title_has_question": "?" in title or "؟" in title,
                "title_has_colon": ":" in title or "：" in title,
                "title_starts_how_or_why": bool(
                    re.match(r"^\s*(how|why|چطور|چگونه|چرا)\b", title, re.I)
                ),
                "detected_language": r["export_detected_language"],
                "language_detection_source": r["export_language_detection_source"],
                "language_confidence": r["export_language_confidence"],
                "channel_baseline": round(r["expected_views"], 3)
                if r["expected_views"] is not None
                else None,
                "outlier_score": round(r["outlier_score"], 4)
                if r["outlier_score"] is not None
                else None,
                "score_method": r["score_method"],
                "score_reliable": bool(r["score_reliable"])
                if r["score_reliable"] is not None
                else None,
                "baseline_sample_size": r["baseline_sample_size"],
                "duration_match_method": r["duration_match_method"],
                "raw_model_slope": r["raw_model_slope"],
                "used_model_slope": r["used_model_slope"],
                "slope_clamp_direction": r["slope_clamp_direction"],
                "model_log_mad": r["model_log_mad"],
                "opportunity_score": r["opportunity_score"],
                "opportunity_score_version": r["opportunity_score_version"],
                "opportunity_relative_component": r["relative_component"],
                "opportunity_demand_component": r["demand_component"],
                "opportunity_quality_component": r["quality_component"],
                "opportunity_uncertainty_component": r["uncertainty_component"],
                "opportunity_age_component": r["opportunity_age_component"],
                "opportunity_cross_channel_component": r["cross_channel_component"],
                "opportunity_recurrence_channels": r["recurrence_channels"],
                "opportunity_channel_concentration": r["channel_concentration"],
                "opportunity_channel_repeat_count": r["channel_repeat_count"],
                "opportunity_subscriber_context_factor": r["subscriber_context_factor"],
                "thumbnail_url": r["export_thumbnail_url"],
                "first_seen_at": r["first_seen_at"],
                "last_updated_at": r["last_updated_at"],
                "warning_flags": ";".join(json.loads(r["warning_flags"] or "[]")),
            }
        )
    return out


def export(
    db: Database,
    run_id: int,
    outdir: str,
    fmt: str = "both",
    qualified_only: bool = True,
    review_status: str | None = None,
) -> list[Path]:
    rows = rows_for_export(db, run_id, qualified_only, review_status)
    p = Path(outdir)
    p.mkdir(parents=True, exist_ok=True)
    made = []
    stem = f"youtube_outliers_run_{run_id}"
    if fmt in ("csv", "both"):
        path = p / f"{stem}.csv"
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            w = SafeDictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
        made.append(path)
    if fmt in ("json", "both"):
        path = p / f"{stem}.json"
        path.write_text(
            json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        made.append(path)
    return made
