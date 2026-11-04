from __future__ import annotations

import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

from .db import Database, now_iso
from .csvsafe import SafeDictWriter


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, float(x)))


def median(xs):
    return statistics.median(xs) if xs else None


def geometric(parts: dict, weights: dict) -> float:
    total = sum(float(weights[k]) for k in parts)
    return math.exp(
        sum(
            float(weights[k]) * math.log(max(0.001, float(v))) for k, v in parts.items()
        )
        / total
    )


def age_days(value, at=None):
    observed = at or datetime.now(UTC)
    if isinstance(observed, str):
        observed = datetime.fromisoformat(observed.replace("Z", "+00:00")).astimezone(
            UTC
        )
    return max(
        0.0,
        (
            observed
            - datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)
        ).total_seconds()
        / 86400,
    )


def compute_insights(db: Database, run_id: int, cfg: dict) -> dict:
    oc = cfg["opportunity"]
    version = str(oc["version"])
    weights = oc["weights"]
    with db.connect() as con:
        videos = [
            dict(r)
            for r in con.execute(
                """SELECT rv.state,v.video_id,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.title ELSE v.title END title,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.channel_id ELSE v.channel_id END channel_id,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.views ELSE v.views END views,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.publication_date ELSE v.publication_date END publication_date,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.channel_name ELSE c.name END channel_name,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.subscriber_count ELSE c.subscriber_count END subscriber_count,
          ro.observed_at metadata_observed_at,
          s.outlier_score,s.score_reliable,s.baseline_sample_size,s.model_log_mad,s.computed_at score_computed_at
          FROM run_videos rv JOIN videos v USING(video_id)
          LEFT JOIN run_video_observations ro ON ro.run_id=rv.run_id AND ro.video_id=rv.video_id
          LEFT JOIN channels c ON c.channel_id=COALESCE(ro.channel_id,v.channel_id)
          LEFT JOIN scores s ON s.run_id=rv.run_id AND s.video_id=rv.video_id WHERE rv.run_id=?""",
                (run_id,),
            )
        ]
        matches = [
            dict(r)
            for r in con.execute(
                "SELECT * FROM search_matches WHERE run_id=?", (run_id,)
            )
        ]
        legacy_ambiguous = bool(
            con.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='legacy_search_matches_v1'"
            ).fetchone()
            and con.execute("SELECT 1 FROM legacy_search_matches_v1 LIMIT 1").fetchone()
        )
    by_video = {v["video_id"]: v for v in videos}
    queries = defaultdict(list)
    video_queries = defaultdict(set)
    for m in matches:
        queries[m["query"]].append(m)
        video_queries[m["video_id"]].add(m["query"])
    qualified = {
        v["video_id"]
        for v in videos
        if v["state"] == "qualified" and v["score_reliable"] == 1
    }
    q_channels = {}
    q_channel_counts = {}
    for q, ms in queries.items():
        ids = {m["video_id"] for m in ms if m["video_id"] in qualified}
        counts = Counter(
            by_video[i]["channel_id"]
            for i in ids
            if i in by_video and by_video[i]["channel_id"]
        )
        q_channels[q] = set(counts)
        q_channel_counts[q] = counts
    channel_repeat = Counter(
        by_video[i]["channel_id"]
        for i in qualified
        if by_video.get(i, {}).get("channel_id")
    )
    opportunities = []
    for v in videos:
        if (
            v["outlier_score"] is None
            or not v["publication_date"]
            or v["views"] is None
        ):
            continue
        age = max(
            age_days(
                v["publication_date"],
                v["score_computed_at"] or v["metadata_observed_at"],
            ),
            0.25,
        )
        vpd = v["views"] / age
        relative = clamp(
            math.log(max(float(v["outlier_score"]), 1.0))
            / math.log(float(oc["outlier_score_cap"]))
        )
        demand = clamp(
            math.log1p(max(vpd, 0)) / math.log1p(float(oc["demand_vpd_cap"]))
        )
        sample = clamp(
            (v["baseline_sample_size"] or 0) / float(oc["quality_sample_target"])
        )
        uncertainty = (
            clamp(
                1 - (float(v["model_log_mad"]) / float(oc["uncertainty_log_mad_cap"]))
            )
            if v["model_log_mad"] is not None
            else 0.5
        )
        quality = math.sqrt(sample * uncertainty) if v["score_reliable"] == 1 else 0.0
        amin = float(oc["age_full_credit_min_days"])
        amax = float(oc["age_full_credit_max_days"])
        outer = float(oc["age_outer_max_days"])
        if amin <= age <= amax:
            age_component = 1.0
        elif age < amin:
            age_component = clamp(0.5 + 0.5 * age / amin)
        else:
            age_component = clamp(1 - (age - amax) / max(outer - amax, 1) * 0.5, 0.5, 1)
        cross_options = []
        for q in video_queries[v["video_id"]]:
            counts = q_channel_counts.get(q, {})
            total = sum(counts.values())
            unique = len(counts)
            concentration = max(counts.values()) / total if total else 1.0
            recurrence = clamp(unique / float(oc["recurrence_channel_cap"]))
            diversity = clamp(1 - concentration)
            cross_options.append(
                (
                    math.sqrt(max(0.05, recurrence) * max(0.05, diversity)),
                    unique,
                    concentration,
                    q,
                )
            )
        cross, recurrence_channels, concentration, best_query = max(
            cross_options, default=(0.05, 0, 1.0, None)
        )
        repeats = max(1, channel_repeat.get(v["channel_id"], 1))
        cross *= 1 / math.sqrt(repeats)
        parts = {
            "relative": relative,
            "demand": demand,
            "quality": quality,
            "cross_channel": cross,
            "age": age_component,
        }
        score = 0.0 if quality == 0 else round(100 * geometric(parts, weights), 2)
        row = {
            **v,
            "video_age_days": age,
            "views_per_day": vpd,
            "opportunity_score": score,
            "opportunity_score_version": version,
            "relative_component": relative,
            "demand_component": demand,
            "quality_component": quality,
            "uncertainty_component": uncertainty,
            "age_component": age_component,
            "cross_channel_component": cross,
            "recurrence_channels": recurrence_channels,
            "channel_concentration": concentration,
            "channel_repeat_count": repeats,
            "subscriber_context_factor": 1.0,
            "best_evidence_query": best_query,
        }
        opportunities.append(row)
    with db.tx() as con:
        con.execute("DELETE FROM opportunity_scores WHERE run_id=?", (run_id,))
        for o in opportunities:
            con.execute(
                """INSERT INTO opportunity_scores(run_id,video_id,opportunity_score,opportunity_score_version,relative_component,demand_component,quality_component,uncertainty_component,age_component,cross_channel_component,recurrence_channels,channel_concentration,channel_repeat_count,subscriber_context_factor,computed_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    run_id,
                    o["video_id"],
                    o["opportunity_score"],
                    version,
                    o["relative_component"],
                    o["demand_component"],
                    o["quality_component"],
                    o["uncertainty_component"],
                    o["age_component"],
                    o["cross_channel_component"],
                    o["recurrence_channels"],
                    o["channel_concentration"],
                    o["channel_repeat_count"],
                    1.0,
                    now_iso(),
                ),
            )
    opp_by_id = {o["video_id"]: o for o in opportunities}
    all_query_ids = {q: {m["video_id"] for m in ms} for q, ms in queries.items()}
    qmetrics = []
    for q, ms in queries.items():
        ids = all_query_ids[q]
        qual = [i for i in ids if i in qualified]
        high = [
            i
            for i in qual
            if opp_by_id.get(i, {}).get("opportunity_score", 0)
            >= float(oc["high_opportunity_threshold"])
        ]
        channels = {
            by_video[i]["channel_id"]
            for i in qual
            if i in by_video and by_video[i]["channel_id"]
        }
        overlap = {
            i
            for i in ids
            if sum(i in other for oq, other in all_query_ids.items() if oq != q) > 0
        }
        vpds = [opp_by_id[i]["views_per_day"] for i in qual if i in opp_by_id]
        outs = [
            by_video[i]["outlier_score"]
            for i in qual
            if by_video[i]["outlier_score"] is not None
        ]
        opps = [opp_by_id[i]["opportunity_score"] for i in qual if i in opp_by_id]
        positions = [int(m["best_position"]) for m in ms]
        rate = len(qual) / len(ids) if ids else 0
        concentration = (
            max(q_channel_counts[q].values()) / sum(q_channel_counts[q].values())
            if q_channel_counts[q]
            else 1.0
        )
        evidence_parts = [
            clamp(rate / 0.25),
            clamp((median(opps) or 0) / 100),
            clamp(len(channels) / float(oc["recurrence_channel_cap"])),
            clamp(len(ids) / 20),
        ]
        evidence = round(
            100 * math.prod(max(0.001, x) for x in evidence_parts) ** 0.25, 2
        )
        metric = {
            "query": q,
            "discovered_videos": len(ms),
            "unique_discovered_videos": len(ids),
            "qualified_reliable_outliers": len(qual),
            "high_opportunity_videos": len(high),
            "unique_qualifying_channels": len(channels),
            "qualification_rate": rate,
            "median_views_per_day": median(vpds),
            "median_outlier_score": median(outs),
            "median_opportunity_score": median(opps),
            "best_search_position": min(positions) if positions else None,
            "median_search_position": median(positions),
            "duration_pass_coverage": sorted({m["duration_pass"] for m in ms}),
            "duplicate_overlap_videos": len(overlap),
            "duplicate_overlap_rate": len(overlap) / len(ids) if ids else 0,
            "channel_concentration": concentration,
            "evidence_score": evidence,
            "results_may_be_incomplete": True,
            "limitations": ["bounded_by_configured_search_pages"]
            + (["legacy_attribution_may_be_incomplete"] if legacy_ambiguous else []),
        }
        qmetrics.append(metric)
    qmetrics.sort(
        key=lambda x: (
            x["evidence_score"],
            x["high_opportunity_videos"],
            x["unique_qualifying_channels"],
        ),
        reverse=True,
    )
    with db.tx() as con:
        con.execute("DELETE FROM query_metrics WHERE run_id=?", (run_id,))
        for rank, m in enumerate(qmetrics, 1):
            con.execute(
                "INSERT INTO query_metrics(run_id,query,metrics_json,evidence_score,rank_order,computed_at) VALUES(?,?,?,?,?,?)",
                (
                    run_id,
                    m["query"],
                    json.dumps(m),
                    m["evidence_score"],
                    rank,
                    now_iso(),
                ),
            )
    eligible = sorted(
        [o for o in opportunities if o["video_id"] in qualified],
        key=lambda x: x["opportunity_score"],
        reverse=True,
    )
    recs = []
    counts = Counter()
    limit = int(cfg["research"]["recommendation_limit"])
    per = int(cfg["research"]["max_recommendations_per_channel"])
    for o in eligible:
        if counts[o["channel_id"]] >= per:
            continue
        recs.append(o)
        counts[o["channel_id"]] += 1
        if len(recs) >= limit:
            break
    missing_snapshots = sum(v["metadata_observed_at"] is None for v in videos)
    return {
        "run_id": run_id,
        "api_profile": cfg["api_profile"],
        "opportunity_score_version": version,
        "counts": {
            "evaluated_videos": len(videos),
            "evaluated_channels": len(
                {v["channel_id"] for v in videos if v["channel_id"]}
            ),
            "reliable_outliers": len(qualified),
            "high_opportunities": sum(
                o["opportunity_score"] >= float(oc["high_opportunity_threshold"])
                for o in eligible
            ),
        },
        "query_metrics": qmetrics,
        "opportunities": sorted(
            opportunities, key=lambda x: x["opportunity_score"], reverse=True
        ),
        "diversified_recommendations": recs,
        "weak_absolute_demand": [
            o
            for o in eligible
            if o["outlier_score"] >= 3 and o["demand_component"] < 0.25
        ],
        "dominated_queries": [
            m
            for m in qmetrics
            if m["channel_concentration"] >= 0.7
            and m["qualified_reliable_outliers"] > 0
        ],
        "repeated_cross_channel_patterns": [
            m for m in qmetrics if m["unique_qualifying_channels"] >= 2
        ],
        "limitations": [
            "YouTube search is bounded by configured pages and API ranking.",
            "Current cumulative views are not historical view curves.",
            "Exact query strings are used as deterministic topic groups.",
            "Raw query metrics do not prove topic relevance. Complete the generated relevance review and use approved-only exports before comparing niches.",
        ]
        + (
            [
                f"{missing_snapshots} legacy videos lack run-scoped metadata snapshots; current metadata was used as fallback."
            ]
            if missing_snapshots
            else []
        )
        + (
            ["Legacy ambiguous search attribution was not assigned to any run."]
            if legacy_ambiguous
            else []
        ),
    }


def write_summary(
    db: Database, run_id: int, cfg: dict, outdir: str | Path
) -> tuple[dict, list[Path]]:
    summary = compute_insights(db, run_id, cfg)
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    jp = out / "research_summary.json"
    mp = out / "research_summary.md"
    jp.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, default=str), encoding="utf-8"
    )
    q = summary["query_metrics"][:5]
    recs = summary["diversified_recommendations"][:10]
    lines = [
        f"# YouTube Outlier Research Summary — Run {run_id}",
        "",
        f"**API profile:** `{summary['api_profile']}`",
        "",
        "## What was searched",
        ", ".join(cfg["queries"]),
        "",
        "## Results",
        f"- Evaluated videos: {summary['counts']['evaluated_videos']}",
        f"- Evaluated channels: {summary['counts']['evaluated_channels']}",
        f"- Reliable outliers: {summary['counts']['reliable_outliers']}",
        f"- High-opportunity videos: {summary['counts']['high_opportunities']}",
        "",
        "## Strongest query evidence",
    ]
    lines += [
        f"- **{m['query']}** — evidence {m['evidence_score']:.1f}/100; {m['qualified_reliable_outliers']} reliable outliers across {m['unique_qualifying_channels']} channels; median opportunity {m['median_opportunity_score'] or 0:.1f}."
        for m in q
    ] or ["- No query produced reliable evidence."]
    lines += ["", "## Top diversified opportunities"]
    lines += [
        f"- **{o['title']}** — opportunity {o['opportunity_score']:.1f}, outlier {o['outlier_score']:.2f}×, {o['views_per_day']:.0f} views/day, channel {o['channel_name']}."
        for o in recs
    ] or ["- None met the reliable criteria."]
    lines += ["", "## Weak absolute demand"]
    lines += [
        f"- **{o['title']}** — outlier {o['outlier_score']:.2f}× but only {o['views_per_day']:.1f} views/day."
        for o in summary["weak_absolute_demand"][:10]
    ] or ["- None among reliable qualified results."]
    lines += ["", "## Single-channel domination"]
    lines += [
        f"- **{m['query']}** — top-channel share {m['channel_concentration']:.0%}."
        for m in summary["dominated_queries"][:10]
    ] or ["- No qualifying query crossed the 70% concentration warning."]
    lines += ["", "## Patterns repeated across independent channels"]
    lines += [
        f"- **{m['query']}** — {m['unique_qualifying_channels']} qualifying channels."
        for m in summary["repeated_cross_channel_patterns"][:10]
    ] or ["- No repeated cross-channel pattern yet."]
    lines += ["", "## Important limitations"] + [
        f"- {x}" for x in summary["limitations"]
    ]
    next_step = (
        "Run a narrower follow-up search around the top query, then verify that evidence repeats across additional independent channels."
        if q
        else "Broaden or revise the search queries and run another bounded scan."
    )
    lines += [
        "",
        "## Recommended next research step",
        next_step,
        "",
        "Opportunity scores are deterministic screening aids, not forecasts or niche-selection decisions.",
    ]
    from .market import compute_market_signals, write_market_outputs

    signals = compute_market_signals(db, run_id, cfg, summary)
    market_lines, market_paths = write_market_outputs(signals, out)
    insert_at = lines.index("## Important limitations") - 1
    lines[insert_at:insert_at] = market_lines
    summary["market_signals"] = {
        k: signals[k]
        for k in (
            "market_signals_version",
            "part_of_opportunity_score",
            "relevance_scope_requested",
            "concentration",
            "newcomer_entry_rate",
            "query_market_signals",
            "warnings",
            "limitations",
        )
    }
    jp.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, default=str), encoding="utf-8"
    )
    mp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    qp = out / "query_metrics.csv"
    qfields = [
        "query",
        "evidence_score",
        "discovered_videos",
        "unique_discovered_videos",
        "qualified_reliable_outliers",
        "high_opportunity_videos",
        "unique_qualifying_channels",
        "qualification_rate",
        "median_views_per_day",
        "median_outlier_score",
        "median_opportunity_score",
        "best_search_position",
        "median_search_position",
        "duration_pass_coverage",
        "duplicate_overlap_videos",
        "duplicate_overlap_rate",
        "channel_concentration",
        "results_may_be_incomplete",
        "limitations",
    ]
    with qp.open("w", newline="", encoding="utf-8-sig") as f:
        w = SafeDictWriter(f, fieldnames=qfields)
        w.writeheader()
        for m in summary["query_metrics"]:
            row = {k: m.get(k) for k in qfields}
            row["duration_pass_coverage"] = ";".join(m["duration_pass_coverage"])
            row["limitations"] = ";".join(m["limitations"])
            w.writerow(row)
    rp = out / "diversified_recommendations.json"
    rp.write_text(
        json.dumps(
            summary["diversified_recommendations"],
            indent=2,
            ensure_ascii=False,
            default=str,
        ),
        encoding="utf-8",
    )
    rcp = out / "diversified_recommendations.csv"
    rfields = [
        "video_id",
        "title",
        "channel_name",
        "channel_id",
        "opportunity_score",
        "outlier_score",
        "views_per_day",
        "recurrence_channels",
        "channel_concentration",
        "best_evidence_query",
    ]
    with rcp.open("w", newline="", encoding="utf-8-sig") as f:
        w = SafeDictWriter(f, fieldnames=rfields)
        w.writeheader()
        w.writerows(
            {k: r.get(k) for k in rfields}
            for r in summary["diversified_recommendations"]
        )
    return summary, [mp, jp, qp, rp, rcp] + market_paths
