#!/usr/bin/env python3
"""Create a reviewable Content Audit videos.txt from Outlier recommendations."""

from __future__ import annotations

import argparse
import csv
import math
import os
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

OUTLIER_SRC = Path(__file__).resolve().parents[1] / "youtube-outlier-research-v1.10.1" / "src"
if OUTLIER_SRC.is_dir() and str(OUTLIER_SRC) not in sys.path:
    sys.path.insert(0, str(OUTLIER_SRC))
from yt_outlier.csvsafe import neutralize as _csv_safe

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
REQUIRED = {"video_id", "channel_id", "opportunity_score"}


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return parsed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("recommendations_csv", type=Path)
    parser.add_argument("--output", type=Path, default=Path("videos.txt"))
    parser.add_argument("--limit", type=positive_int)
    parser.add_argument("--min-opportunity", type=float)
    parser.add_argument("--max-per-channel", type=positive_int)
    parser.add_argument(
        "--allow-unapproved",
        action="store_true",
        help="Exploratory/legacy bypass only; warns and does not establish relevance approval.",
    )
    parser.add_argument(
        "--prior-review",
        type=Path,
        action="append",
        default=[],
        help=(
            "Review CSV from a prior batch. Repeat for multiple batches; "
            "previously selected IDs and channel counts are carried forward."
        ),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    with args.recommendations_csv.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        missing = sorted(REQUIRED - fields)
        if not args.allow_unapproved and "review_status" not in fields:
            raise SystemExit(
                "Missing review_status: export human-approved rows with "
                "--review-status approved. Exploratory legacy use requires "
                "explicit --allow-unapproved."
            )
        if missing:
            raise SystemExit(f"Missing required columns: {', '.join(missing)}")
        rows = list(reader)
    if args.allow_unapproved:
        print(
            "WARNING: --allow-unapproved bypasses relevance approval; "
            "output is exploratory, not an approved audit handoff.",
            file=sys.stderr,
        )
    def score_for_sort(row):
        try:
            score = float((row.get("opportunity_score") or "").strip())
            return score if math.isfinite(score) else float("-inf")
        except ValueError:
            return float("-inf")

    # --limit must mean "top N by opportunity", not "first N in an undocumented input order".
    rows.sort(key=score_for_sort, reverse=True)

    selected: list[dict[str, str]] = []
    seen: set[str] = set()
    prior_ids: set[str] = set()
    channels: Counter[str] = Counter()
    rejected: list[dict[str, str]] = []

    for prior_path in args.prior_review:
        with prior_path.open(newline="", encoding="utf-8-sig") as f:
            prior_reader = csv.DictReader(f)
            prior_fields = set(prior_reader.fieldnames or [])
            required_prior = {"video_id", "channel_id", "handoff_status"}
            missing_prior = sorted(required_prior - prior_fields)
            if missing_prior:
                raise SystemExit(
                    f"Missing required columns in {prior_path}: "
                    f"{', '.join(missing_prior)}"
                )
            for prior in prior_reader:
                if (prior.get("handoff_status") or "").strip() != "selected":
                    continue
                if not args.allow_unapproved:
                    status = (prior.get("review_status") or "").strip().lower()
                    relevance = (prior.get("topic_relevance") or "").strip().lower()
                    if status != "approved" or (
                        "topic_relevance" in prior_fields and relevance != "relevant"
                    ):
                        raise SystemExit(
                            f"Prior selected row in {prior_path} is not approved/relevant; "
                            "review prior evidence or use explicit exploratory --allow-unapproved."
                        )
                prior_video_id = (prior.get("video_id") or "").strip()
                prior_channel_id = (prior.get("channel_id") or "").strip()
                if VIDEO_ID.fullmatch(prior_video_id):
                    prior_ids.add(prior_video_id)
                    seen.add(prior_video_id)
                    channels[prior_channel_id] += 1

    for row in rows:
        video_id = (row.get("video_id") or "").strip()
        channel_id = (row.get("channel_id") or "").strip()
        reason = ""
        try:
            score = float((row.get("opportunity_score") or "").strip())
            if not math.isfinite(score):  # "nan"/"inf" parse as floats but are not scores
                raise ValueError("non-finite score")
        except ValueError:
            score = float("-inf")
            reason = "invalid_opportunity_score"

        if not reason and not VIDEO_ID.fullmatch(video_id):
            reason = "invalid_video_id"
        elif not reason and not args.allow_unapproved and (
            (row.get("review_status") or "").strip().lower() != "approved"
        ):
            reason = f"not_approved:{(row.get('review_status') or '').strip().lower() or 'unreviewed'}"
        elif not reason and not args.allow_unapproved and (
            "topic_relevance" in fields
            and (row.get("topic_relevance") or "").strip().lower() != "relevant"
        ):
            reason = "approved_but_not_relevant"
        elif not reason and not channel_id:
            # Without a channel the per-channel diversification cap cannot be enforced.
            reason = "missing_channel_id"
        elif not reason and video_id in prior_ids:
            reason = "already_selected_prior_batch"
        elif not reason and video_id in seen:
            reason = "duplicate_video_id"
        elif (
            not reason
            and args.min_opportunity is not None
            and score < args.min_opportunity
        ):
            reason = "below_min_opportunity"
        elif (
            not reason
            and args.max_per_channel is not None
            and channels[channel_id] >= args.max_per_channel
        ):
            reason = "channel_cap_reached"
        elif not reason and args.limit is not None and len(selected) >= args.limit:
            reason = "selection_limit_reached"

        if reason:
            rejected.append({**row, "handoff_status": "rejected", "reason": reason})
            continue

        seen.add(video_id)
        channels[channel_id] += 1
        selected.append({**row, "handoff_status": "selected", "reason": ""})

    if not selected:
        reasons = Counter(r["reason"] for r in rejected)
        print(
            "ERROR: no video selected; nothing was written. "
            f"rejected={len(rejected)} reasons={dict(reasons)}",
            file=sys.stderr,
        )
        return 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    review = args.output.with_name(f"{args.output.stem}_review.csv")
    base_fields = list(rows[0].keys()) if rows else list(reader.fieldnames or [])
    fieldnames = [f for f in base_fields if f not in ("handoff_status", "reason")]
    fieldnames += ["handoff_status", "reason"]

    def atomic_write(path: Path, write) -> None:
        fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", newline="", encoding="utf-8") as handle:
                write(handle)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    def write_review(handle) -> None:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in selected + rejected:
            writer.writerow({k: _csv_safe(v) for k, v in row.items()})

    atomic_write(review, write_review)
    atomic_write(
        args.output,
        lambda h: h.write("".join(f"{row['video_id'].strip()}\n" for row in selected)),
    )

    print(
        f"selected={len(selected)} rejected={len(rejected)} "
        f"videos={args.output} review={review}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())