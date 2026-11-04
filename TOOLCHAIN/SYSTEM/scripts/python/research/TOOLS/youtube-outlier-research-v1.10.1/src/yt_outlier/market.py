"""Additive market signals (v1.10.0).

Nothing in this module changes outlier_score, Opportunity Score 1.0, scoring,
baselines, filters, or the shared diversified recommendation list. It reads the
data a completed run already stored and spends zero API quota.
"""

from __future__ import annotations

import csv
import math
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

from .db import Database
from .csvsafe import SafeDictWriter

DAYS_PER_MONTH = 30.4375
FINAL_REVIEW = {"approved", "rejected"}
MONETIZATION_FIELDS = [
    "query",
    "estimated_rpm_range",
    "audience_country",
    "affiliate_or_product_fit",
    "notes",
]


def _parse(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(UTC)
    except ValueError:
        return None


def wilson_interval(successes: int, n: int, z: float = 1.959963984540054):
    """95% Wilson score interval for a binomial proportion."""
    if n <= 0:
        return None, None
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def _load_run_rows(db: Database, run_id: int) -> tuple[list[dict], dict]:
    with db.connect() as con:
        rows = [
            dict(r)
            for r in con.execute(
                """SELECT rv.state,rv.exclusion_reason,v.video_id,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.title ELSE v.title END title,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.channel_id ELSE v.channel_id END channel_id,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.channel_name ELSE c.name END channel_name,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.views ELSE v.views END views,
          CASE WHEN ro.run_id IS NOT NULL THEN ro.publication_date ELSE v.publication_date END publication_date,
          ro.observed_at metadata_observed_at, v.last_updated_at video_updated_at,
          c.channel_published_at, c.channel_video_count,
          rr.review_status
          FROM run_videos rv JOIN videos v USING(video_id)
          LEFT JOIN run_video_observations ro ON ro.run_id=rv.run_id AND ro.video_id=rv.video_id
          LEFT JOIN channels c ON c.channel_id=COALESCE(ro.channel_id,v.channel_id)
          LEFT JOIN relevance_reviews rr ON rr.run_id=rv.run_id AND rr.video_id=rv.video_id
          WHERE rv.run_id=?""",
                (run_id,),
            )
        ]
        vq = defaultdict(set)
        for r in con.execute(
            "SELECT DISTINCT video_id,query FROM search_matches WHERE run_id=?",
            (run_id,),
        ):
            vq[r["video_id"]].add(r["query"])
    enriched = []
    for r in rows:
        published = _parse(r["publication_date"])
        if r["views"] is None or published is None:
            continue
        observed = (
            _parse(r["metadata_observed_at"])
            or _parse(r["video_updated_at"])
            or datetime.now(UTC)
        )
        age = max((observed - published).total_seconds() / 86400, 0.25)
        r["views_per_day"] = r["views"] / age
        r["queries"] = sorted(vq.get(r["video_id"], ()))
        r["url"] = f"https://www.youtube.com/watch?v={r['video_id']}"
        enriched.append(r)
    return enriched, vq


def _coverage(rows: list[dict]) -> float | None:
    if not rows:
        return None
    return sum((r["review_status"] or "") in FINAL_REVIEW for r in rows) / len(rows)


def _scoped(rows: list[dict], scope: str) -> list[dict]:
    if scope == "approved_only":
        return [r for r in rows if r["review_status"] == "approved"]
    return list(rows)


def resolve_scope(rows: list[dict], requested: str) -> tuple[str, list[str]]:
    """auto -> approved_only only when every row has a final human review."""
    if requested in {"approved_only", "all_enriched"}:
        flags = []
        if requested == "all_enriched":
            flags.append("topic_contamination_possible")
        return requested, flags
    if rows and all((r["review_status"] or "") in FINAL_REVIEW for r in rows):
        return "approved_only", []
    return "all_enriched", ["topic_contamination_possible", "relevance_review_incomplete"]


def _concentration(rows: list[dict], top_n: list[int], min_channels: int) -> dict:
    views = Counter()
    vpd = Counter()
    count = Counter()
    for r in rows:
        cid = r["channel_id"] or f"unknown:{r['video_id']}"
        views[cid] += r["views"]
        vpd[cid] += r["views_per_day"]
        count[cid] += 1
    total_v = sum(views.values())
    total_d = sum(vpd.values())
    out = {"n_videos": len(rows), "n_independent_channels": len(views)}
    sv = sorted(views.values(), reverse=True)
    sd = sorted(vpd.values(), reverse=True)
    for n in top_n:
        out[f"top{n}_channel_view_share"] = (
            round(sum(sv[:n]) / total_v, 4) if total_v else None
        )
        out[f"top{n}_channel_vpd_share"] = (
            round(sum(sd[:n]) / total_d, 4) if total_d else None
        )
    out["top1_channel_video_count_share"] = (
        round(max(count.values()) / len(rows), 4) if rows else None
    )
    out["meaningful"] = len(views) >= min_channels
    out["note"] = (
        ""
        if out["meaningful"]
        else f"not_meaningful: fewer than {min_channels} independent channels"
    )
    return out


def _newcomer(rows: list[dict], ncfg: dict) -> tuple[dict, list[dict]]:
    floor = float(ncfg["min_views_per_day"])
    max_months = float(ncfg["max_channel_age_months"])
    candidates = [r for r in rows if r["views_per_day"] >= floor]
    known, unknown, hits = [], 0, []
    for r in candidates:
        ch = _parse(r["channel_published_at"])
        pub = _parse(r["publication_date"])
        if ch is None or pub is None:
            unknown += 1
            continue
        months = max((pub - ch).total_seconds() / 86400 / DAYS_PER_MONTH, 0.0)
        known.append(r)
        if months <= max_months:
            hits.append({**r, "channel_age_months_at_publish": round(months, 2)})
    n = len(known)
    lo, hi = wilson_interval(len(hits), n)
    sufficient = n >= int(ncfg["min_sample"])
    return (
        {
            "candidate_videos_at_or_above_floor": len(candidates),
            "known_channel_age": n,
            "unknown_channel_age_excluded": unknown,
            "newcomer_videos": len(hits),
            "newcomer_entry_rate": round(len(hits) / n, 4) if n else None,
            "wilson95_low": round(lo, 4) if lo is not None else None,
            "wilson95_high": round(hi, 4) if hi is not None else None,
            "sufficient_sample": sufficient,
            "note": "" if sufficient else f"insufficient_sample: fewer than {ncfg['min_sample']} videos with known channel age",
        },
        hits,
    )


def load_monetization(path: str | Path | None, queries: list[str]) -> tuple[dict, list[str]]:
    """Operator-supplied monetization notes. Never fetched or inferred."""
    if not path:
        return {}, []
    p = Path(path)
    if not p.exists():
        return {}, [f"monetization_input_csv not found: {p}"]
    with p.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = set(MONETIZATION_FIELDS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(
                f"Missing monetization columns: {', '.join(sorted(missing))}"
            )
        rows = list(reader)
    out, warnings = {}, []
    known = set(queries)
    for row in rows:
        q = (row.get("query") or "").strip()
        if not q:
            continue
        if q in out:
            raise ValueError(f"Duplicate monetization row for query: {q}")
        if q not in known:
            warnings.append(f"monetization row ignored; query not in this run: {q}")
            continue
        out[q] = {k: (row.get(k) or "").strip() for k in MONETIZATION_FIELDS}
    return out, warnings


def compute_market_signals(db: Database, run_id: int, cfg: dict, summary: dict) -> dict:
    mc = cfg["market"]
    rows, _ = _load_run_rows(db, run_id)
    queries = list(cfg["queries"])
    by_query = {q: [r for r in rows if q in r["queries"]] for q in queries}
    top_n = [int(x) for x in mc["concentration"]["top_n"]]
    min_ch = int(mc["concentration"]["min_independent_channels"])
    floor = float(mc["newcomer"]["min_views_per_day"])

    concentration, newcomer, newcomer_videos = [], [], []
    groups = [("run", "")] + [("query", q) for q in queries]
    selected = {}
    for level, q in groups:
        population = rows if level == "run" else by_query[q]
        auto_scope, auto_flags = resolve_scope(population, mc["relevance_scope"])
        nc_population = [r for r in population if r["views_per_day"] >= floor]
        nc_scope, nc_flags = resolve_scope(nc_population, mc["relevance_scope"])
        for scope in ("all_enriched", "approved_only"):
            subset = _scoped(population, scope)
            c = _concentration(subset, top_n, min_ch)
            concentration.append(
                {
                    "level": level,
                    "query": q,
                    "scope": scope,
                    "selected_scope": scope == auto_scope,
                    "review_coverage": _coverage(population),
                    **c,
                    "flags": ";".join(auto_flags if scope == auto_scope else []),
                }
            )
            stats, hits = _newcomer(_scoped(population, scope), mc["newcomer"])
            newcomer.append(
                {
                    "level": level,
                    "query": q,
                    "scope": scope,
                    "selected_scope": scope == nc_scope,
                    "review_coverage": _coverage(nc_population),
                    **stats,
                    "flags": ";".join(nc_flags if scope == nc_scope else []),
                }
            )
            if level == "run" and scope == "all_enriched":
                newcomer_videos = [
                    {
                        "video_id": h["video_id"],
                        "title": h["title"],
                        "channel_name": h["channel_name"],
                        "channel_id": h["channel_id"],
                        "channel_published_at": h["channel_published_at"],
                        "publication_date": h["publication_date"],
                        "channel_age_months_at_publish": h["channel_age_months_at_publish"],
                        "views_per_day": round(h["views_per_day"], 2),
                        "review_status": h["review_status"] or "unreviewed",
                        "queries": ";".join(h["queries"]),
                        "url": h["url"],
                    }
                    for h in sorted(hits, key=lambda x: -x["views_per_day"])
                ]
        selected[(level, q)] = (auto_scope, nc_scope)

    pq = mc["per_query_recommendations"]
    recs_by_query = []
    if pq["enabled"]:
        limit, per = int(pq["limit"]), int(pq["max_per_channel"])
        query_of = {r["video_id"]: set(r["queries"]) for r in rows}
        eligible = sorted(
            [
                o
                for o in summary.get("opportunities", [])
                if o.get("state") == "qualified" and o.get("score_reliable") == 1
            ],
            key=lambda x: x["opportunity_score"],
            reverse=True,
        )
        for q in queries:
            counts = Counter()
            rank = 0
            for o in eligible:
                if q not in query_of.get(o["video_id"], set()):
                    continue
                if counts[o["channel_id"]] >= per:
                    continue
                counts[o["channel_id"]] += 1
                rank += 1
                recs_by_query.append(
                    {
                        "query": q,
                        "rank": rank,
                        "video_id": o["video_id"],
                        "title": o["title"],
                        "channel_name": o["channel_name"],
                        "channel_id": o["channel_id"],
                        "opportunity_score": o["opportunity_score"],
                        "outlier_score": o["outlier_score"],
                        "views_per_day": round(o["views_per_day"], 2),
                        "url": f"https://www.youtube.com/watch?v={o['video_id']}",
                    }
                )
                if rank >= limit:
                    break

    monetization, mon_warnings = load_monetization(mc.get("monetization_input_csv"), queries)
    conc_idx = {(c["level"], c["query"], c["scope"]): c for c in concentration}
    new_idx = {(n["level"], n["query"], n["scope"]): n for n in newcomer}
    rec_counts = Counter(r["query"] for r in recs_by_query)
    qsignals = []
    for q in queries:
        cs, ns = selected[("query", q)]
        c, n = conc_idx[("query", q, cs)], new_idx[("query", q, ns)]
        m = monetization.get(q, {})
        qsignals.append(
            {
                "query": q,
                "concentration_scope": cs,
                "n_videos": c["n_videos"],
                "n_independent_channels": c["n_independent_channels"],
                "top3_channel_view_share": c.get("top3_channel_view_share"),
                "top3_channel_vpd_share": c.get("top3_channel_vpd_share"),
                "concentration_meaningful": c["meaningful"],
                "newcomer_scope": ns,
                "newcomer_known_channel_age": n["known_channel_age"],
                "newcomer_entry_rate": n["newcomer_entry_rate"],
                "newcomer_wilson95_low": n["wilson95_low"],
                "newcomer_wilson95_high": n["wilson95_high"],
                "newcomer_sufficient_sample": n["sufficient_sample"],
                "per_query_recommendations": rec_counts.get(q, 0),
                "estimated_rpm_range": m.get("estimated_rpm_range", ""),
                "audience_country": m.get("audience_country", ""),
                "affiliate_or_product_fit": m.get("affiliate_or_product_fit", ""),
                "monetization_notes": m.get("notes", ""),
                "monetization_source": "operator_supplied" if m else "not_provided",
                "flags": ";".join(
                    sorted(set(filter(None, (c["flags"] + ";" + n["flags"]).split(";"))))
                ),
            }
        )
    return {
        "market_signals_version": str(mc["version"]),
        "part_of_opportunity_score": False,
        "relevance_scope_requested": mc["relevance_scope"],
        "concentration": concentration,
        "newcomer_entry_rate": newcomer,
        "newcomer_videos": newcomer_videos,
        "recommendations_by_query": recs_by_query,
        "query_market_signals": qsignals,
        "warnings": mon_warnings,
        "limitations": [
            "Computed on every enriched run video before subscriber/view/duration filters; the max_subscribers search filter itself is not undone, so concentration can be understated.",
            "Channel creation date is not niche-entry date; repurposed or renamed channels look older than their niche presence.",
            "Videos whose channel creation date is unknown are excluded from newcomer rates and counted separately.",
            "Raw (all_enriched) rows may include off-topic videos until relevance review covers them; use relevance-template --market-candidates.",
            "Monetization fields are operator-supplied notes, never fetched or inferred.",
            "These signals are descriptive and are not part of Opportunity Score.",
        ],
    }


def _write_csv(path: Path, rows: list[dict], fields: list[str] | None = None) -> Path:
    fields = fields or (list(rows[0].keys()) if rows else ["empty"])
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = SafeDictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return path


def _pct(x):
    return "n/a" if x is None else f"{x:.0%}"


def write_market_outputs(signals: dict, outdir: Path) -> tuple[list[str], list[Path]]:
    paths = [
        _write_csv(outdir / "niche_concentration.csv", signals["concentration"]),
        _write_csv(outdir / "newcomer_entry_rate.csv", signals["newcomer_entry_rate"]),
        _write_csv(
            outdir / "newcomer_videos.csv",
            signals["newcomer_videos"],
            [
                "video_id", "title", "channel_name", "channel_id", "channel_published_at",
                "publication_date", "channel_age_months_at_publish", "views_per_day",
                "review_status", "queries", "url",
            ],
        ),
        _write_csv(
            outdir / "recommendations_by_query.csv",
            signals["recommendations_by_query"],
            [
                "query", "rank", "video_id", "title", "channel_name", "channel_id",
                "opportunity_score", "outlier_score", "views_per_day", "url",
            ],
        ),
        _write_csv(outdir / "query_market_signals.csv", signals["query_market_signals"]),
    ]
    run_c = next(
        c for c in signals["concentration"] if c["level"] == "run" and c["selected_scope"]
    )
    run_n = next(
        n for n in signals["newcomer_entry_rate"] if n["level"] == "run" and n["selected_scope"]
    )
    lines = [
        "",
        "## Market signals (v1.10, additive; not part of Opportunity Score)",
        f"- Concentration ({run_c['scope']}, {run_c['n_videos']} videos, {run_c['n_independent_channels']} channels): "
        f"top-1/3 channel share of views {_pct(run_c.get('top1_channel_view_share'))}/{_pct(run_c.get('top3_channel_view_share'))}; "
        f"of views/day {_pct(run_c.get('top1_channel_vpd_share'))}/{_pct(run_c.get('top3_channel_vpd_share'))}"
        + ("" if run_c["meaningful"] else " — not meaningful (too few independent channels)")
        + (f" — {run_c['flags']}" if run_c["flags"] else ""),
        f"- Newcomer entry rate ({run_n['scope']}): {run_n['newcomer_videos']}/{run_n['known_channel_age']} "
        f"= {_pct(run_n['newcomer_entry_rate'])} (95% CI {_pct(run_n['wilson95_low'])}–{_pct(run_n['wilson95_high'])}); "
        f"{run_n['unknown_channel_age_excluded']} unknown channel age excluded"
        + ("" if run_n["sufficient_sample"] else " — insufficient sample")
        + (f" — {run_n['flags']}" if run_n["flags"] else ""),
        "- Per-query view: see recommendations_by_query.csv and query_market_signals.csv.",
    ] + [f"- Warning: {w}" for w in signals["warnings"]]
    return lines, paths
