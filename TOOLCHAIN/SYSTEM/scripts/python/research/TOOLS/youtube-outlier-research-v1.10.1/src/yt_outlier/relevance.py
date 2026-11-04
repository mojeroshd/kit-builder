from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

from .db import Database, now_iso
from .csvsafe import SafeDictWriter
from .exporter import rows_for_export

TOPIC_RELEVANCE = {"relevant", "irrelevant", "uncertain"}
REVIEW_STATUS = {"approved", "rejected", "needs_review"}
TEMPLATE_FIELDS = [
    "video_id",
    "video_title",
    "search_queries",
    "topic_relevance",
    "review_status",
    "relevance_reason",
]


def write_review_template(
    db: Database,
    run_id: int,
    output: str | Path,
    qualified_only: bool = True,
    market_candidates_min_vpd: float | None = None,
) -> Path:
    """Write a manual topic-relevance review sheet without changing scores.

    market_candidates_min_vpd (v1.10): include every enriched run video, including
    filter-excluded ones, whose views/day is at or above the floor. These are the
    rows the newcomer entry rate uses, so reviewing them lets scope=auto select
    approved_only.
    """
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    if market_candidates_min_vpd is not None:
        from .market import _load_run_rows

        enriched, _ = _load_run_rows(db, run_id)
        keep = {
            r["video_id"]
            for r in enriched
            if r["views_per_day"] >= float(market_candidates_min_vpd)
        }
        rows = [
            r
            for r in rows_for_export(db, run_id, qualified_only=False)
            if r["video_id"] in keep
        ]
    else:
        rows = rows_for_export(db, run_id, qualified_only=qualified_only)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = SafeDictWriter(f, fieldnames=TEMPLATE_FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "video_id": row["video_id"],
                    "video_title": row["video_title"],
                    "search_queries": row["search_queries"],
                    "topic_relevance": row.get("topic_relevance")
                    if row.get("review_status") != "unreviewed"
                    else "",
                    "review_status": row.get("review_status")
                    if row.get("review_status") != "unreviewed"
                    else "",
                    "relevance_reason": row.get("relevance_reason") or "",
                }
            )
    return path


def import_reviews(db: Database, run_id: int, input_path: str | Path) -> int:
    """Validate and upsert human topic-relevance decisions for one run."""
    path = Path(input_path)
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = set(TEMPLATE_FIELDS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing relevance review columns: {', '.join(sorted(missing))}")
        rows = list(reader)
    seen: set[str] = set()
    cleaned: list[tuple[str, str, str, str]] = []
    with db.connect() as con:
        valid_ids = {
            r[0]
            for r in con.execute(
                "SELECT video_id FROM run_videos WHERE run_id=?", (run_id,)
            )
        }
    if not valid_ids:
        raise ValueError(f"Run {run_id} has no videos")
    for line_no, row in enumerate(rows, start=2):
        video_id = (row.get("video_id") or "").strip()
        relevance = (row.get("topic_relevance") or "").strip().lower()
        status = (row.get("review_status") or "").strip().lower()
        reason = (row.get("relevance_reason") or "").strip()
        if not video_id and not relevance and not status and not reason:
            continue
        if video_id in seen:
            raise ValueError(f"Duplicate video_id at line {line_no}: {video_id}")
        seen.add(video_id)
        if video_id not in valid_ids:
            raise ValueError(f"Video at line {line_no} is not in run {run_id}: {video_id}")
        if relevance not in TOPIC_RELEVANCE:
            raise ValueError(
                f"Invalid topic_relevance at line {line_no}: {relevance!r}; "
                f"use {', '.join(sorted(TOPIC_RELEVANCE))}"
            )
        if status not in REVIEW_STATUS:
            raise ValueError(
                f"Invalid review_status at line {line_no}: {status!r}; "
                f"use {', '.join(sorted(REVIEW_STATUS))}"
            )
        if status == "approved" and relevance != "relevant":
            raise ValueError(
                f"Approved row at line {line_no} must have topic_relevance=relevant"
            )
        if status == "rejected" and relevance == "relevant":
            raise ValueError(
                f"Relevant row at line {line_no} cannot have review_status=rejected"
            )
        if status in {"rejected", "needs_review"} and not reason:
            raise ValueError(
                f"relevance_reason is required for {status} row at line {line_no}"
            )
        cleaned.append((video_id, relevance, status, reason))
    t = now_iso()
    with db.tx() as con:
        for video_id, relevance, status, reason in cleaned:
            con.execute(
                """INSERT INTO relevance_reviews(
                run_id,video_id,topic_relevance,review_status,relevance_reason,reviewed_at)
                VALUES(?,?,?,?,?,?)
                ON CONFLICT(run_id,video_id) DO UPDATE SET
                topic_relevance=excluded.topic_relevance,
                review_status=excluded.review_status,
                relevance_reason=excluded.relevance_reason,
                reviewed_at=excluded.reviewed_at""",
                (run_id, video_id, relevance, status, reason, t),
            )
    return len(cleaned)


def review_status_counts(db: Database, run_id: int, qualified_only: bool = True) -> dict:
    state = "AND rv.state='qualified'" if qualified_only else ""
    with db.connect() as con:
        rows = con.execute(
            f"""SELECT COALESCE(rr.review_status,'unreviewed') review_status,COUNT(*) item_count
            FROM run_videos rv
            LEFT JOIN relevance_reviews rr ON rr.run_id=rv.run_id AND rr.video_id=rv.video_id
            WHERE rv.run_id=? {state}
            GROUP BY COALESCE(rr.review_status,'unreviewed')""",
            (run_id,),
        ).fetchall()
    counts = Counter({r["review_status"]: int(r["item_count"]) for r in rows})
    return {
        "run_id": run_id,
        "scope": "qualified" if qualified_only else "all_scored",
        "approved": counts["approved"],
        "rejected": counts["rejected"],
        "needs_review": counts["needs_review"],
        "unreviewed": counts["unreviewed"],
        "total": sum(counts.values()),
        "comparison_ready": counts["unreviewed"] == 0 and counts["needs_review"] == 0,
    }
