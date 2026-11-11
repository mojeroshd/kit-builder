"""Topic check: demand + recent supply for a short list of named topics (ported from ytlab validate/gapindex).

Per topic, three search.list calls (all-time by viewCount; recent by date for medium and long), then
videos.list / channels.list for statistics. On-topic matching is EXPLICIT: the operator writes the match
terms per topic; nothing is guessed. Results are written as CSV + manifest only (no new database tables);
the manifest carries an expiry date (observation + retention days) used by `purge-expired`.

Counts are observed results in a capped sample (one page = at most 50), not market totals.
The verdict is a transparent heuristic for a human decision, not a forecast.
"""
from __future__ import annotations

import csv
import copy
import hashlib
import json
import math
import re
import statistics
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .csvsafe import SafeDictWriter
from .language import detect_language
from .pipeline import parse_duration

SEARCHES_PER_TOPIC = 3
DEFAULTS = {
    "days": 180,             # recent-supply window
    "min_minutes": 8.0,      # long-form only
    "small_subs": 100_000,   # "small channel" = fewer subscribers than this
    "min_evidence": 5,       # INSUFFICIENT below this many on-topic all-time results ...
    "min_channels": 3,       # ... or fewer independent channels
    "demand_floor": 200_000, # THIN below this top-10 median only without small-channel proof
    "small_win_views": 100_000,
    "small_win_days": 730,
    "hit_vpd": 100.0,        # recent small-channel "hit" = lifetime views/day >= this (age >= 3 days)
    "crowded_n": 10,         # CROWDED = at least this many recent on-topic versions ...
    "retention_days": 30,
}
VERDICTS = ("INSUFFICIENT", "THIN", "CROWDED", "OPEN", "INCUMBENT-HELD")


class TopicFileError(ValueError):
    pass


def _term_regex(term: str) -> str:
    words = [re.escape(w) for w in term.strip().lower().split()]
    if not words:
        raise TopicFileError("empty match term")
    return r"(?<![a-z0-9])" + r"\s+".join(words) + r"(?:s|es|'s)?(?![a-z0-9])"


def compile_groups(spec: str) -> list[re.Pattern]:
    """'interstate|highway; 1956|eisenhower' -> every ';' group must match; '|' = alternatives."""
    groups = [g for g in (spec or "").split(";") if g.strip()]
    out = []
    for g in groups:
        alts = [a for a in g.split("|") if a.strip()]
        if not alts:
            raise TopicFileError(f"empty match group in {spec!r}")
        out.append(re.compile("|".join(_term_regex(a) for a in alts), re.I))
    return out


def read_topics(path: str | Path) -> list[dict]:
    """CSV columns: topic, query, match (required), exclude (optional)."""
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise TopicFileError("topic file has no rows")
    missing = {"topic", "query", "match"} - set(rows[0].keys() or [])
    if missing:
        raise TopicFileError(f"topic file needs columns topic, query, match (missing: {', '.join(sorted(missing))})")
    topics, seen = [], set()
    for i, r in enumerate(rows, start=2):
        topic, query, match = ((r.get(k, "") or "").strip() for k in ("topic", "query", "match"))
        if not topic or not query or not match:
            raise TopicFileError(f"line {i}: topic, query and match are all required")
        if topic.lower() in seen:
            raise TopicFileError(f"line {i}: duplicate topic {topic!r}")
        seen.add(topic.lower())
        exclude = (r.get("exclude", "") or "").strip()
        topics.append({"topic": topic, "query": query, "match": match, "exclude": exclude,
                       "_match": compile_groups(match),
                       "_exclude": compile_groups(exclude.replace(";", "|")) if exclude else []})
    return topics


def on_topic(title: str, topic: dict, description: str = "") -> tuple[bool, str]:
    t = (title or "").lower()
    for rx in topic["_exclude"]:
        if rx.search(t):
            return False, "excluded"
    lead = f"{title}\n{(description or '')[:300]}".lower()
    missed = [i + 1 for i, rx in enumerate(topic["_match"]) if not rx.search(lead)]
    return (not missed), ("" if not missed else f"no match for group {missed[0]}")


def estimate(cfg: dict, n_topics: int) -> dict:
    """Upper bound: 3 searches/topic; videos.list + channels.list in batches of 50 (<= 150 ids per topic)."""
    from .quota import endpoint_cost
    ids = n_topics * SEARCHES_PER_TOPIC * 50
    general = math.ceil(ids / 50) * (endpoint_cost(cfg, "videos.list") + endpoint_cost(cfg, "channels.list"))
    return {"search_calls": n_topics * SEARCHES_PER_TOPIC,
            "search_units": n_topics * SEARCHES_PER_TOPIC * endpoint_cost(cfg, "search.list"),
            "general_units_max": general}


def _iso(dt: datetime) -> str:
    return dt.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _median(xs):
    return statistics.median(xs) if xs else None


def _p75(xs):
    if not xs:
        return None
    xs = sorted(xs)
    k = 0.75 * (len(xs) - 1)
    lo, hi = math.floor(k), math.ceil(k)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def _search(api, cfg, query, order, duration, after=None):
    s = cfg["search"]
    params = dict(part="snippet", q=query, type="video", regionCode=s["region_code"],
                  relevanceLanguage=s["relevance_language"], videoDuration=duration, order=order, maxResults=50)
    if after:
        params["publishedAfter"] = after
    data = api.search(**params)
    ids = [it.get("id", {}).get("videoId") for it in data.get("items", [])]
    ids = [x for x in ids if x]
    return ids, bool(data.get("nextPageToken")) and len(ids) >= 50


def run(api, cfg: dict, topics: list[dict], opts: dict | None = None, now: datetime | None = None) -> dict:
    o = {**DEFAULTS, **(opts or {})}
    now = now or datetime.now(UTC)
    after = _iso(now - timedelta(days=int(o["days"])))
    lang = str(cfg["search"].get("relevance_language") or "en").lower()
    pulls = {}
    for t in topics:
        pulls[t["topic"]] = {
            "demand": _search(api, cfg, t["query"], "viewCount", "any"),
            "medium": _search(api, cfg, t["query"], "date", "medium", after),
            "long": _search(api, cfg, t["query"], "date", "long", after),
        }
    all_ids = list(dict.fromkeys(v for p in pulls.values() for ids, _ in p.values() for v in ids))
    vids = {}
    for it in api.videos(all_ids).get("items", []):
        sn, st, cd = it.get("snippet", {}), it.get("statistics", {}), it.get("contentDetails", {})
        vids[it["id"]] = {"video_id": it["id"], "title": sn.get("title") or "", "description": sn.get("description") or "",
                          "channel_id": sn.get("channelId"), "channel": sn.get("channelTitle") or "",
                          "published": sn.get("publishedAt"), "live": sn.get("liveBroadcastContent") or "none",
                          "default_language": sn.get("defaultLanguage"), "default_audio_language": sn.get("defaultAudioLanguage"),
                          "views": int(st["viewCount"]) if st.get("viewCount") is not None else None,
                          "duration": parse_duration(cd.get("duration"))}
    chans = list(dict.fromkeys(v["channel_id"] for v in vids.values() if v["channel_id"]))
    subs = {}
    for i in range(0, len(chans), 50):
        for it in api.channels(chans[i:i + 50]).get("items", []):
            st = it.get("statistics", {})
            subs[it["id"]] = None if st.get("hiddenSubscriberCount") or st.get("subscriberCount") is None else int(st["subscriberCount"])

    summary, rows = [], []
    for t in topics:
        p = pulls[t["topic"]]
        groups = {}
        for kind in ("demand", "recent"):
            ids = p["demand"][0] if kind == "demand" else list(dict.fromkeys(p["medium"][0] + p["long"][0]))
            kept = []
            for vid in ids:
                v = vids.get(vid)
                row = {"topic": t["topic"], "pass": kind, "video_id": vid, "url": f"https://www.youtube.com/watch?v={vid}"}
                if not v:
                    rows.append({**row, "eligible": False, "reason": "not returned by videos.list"}); continue
                age = max(0.0, (now - datetime.fromisoformat(v["published"].replace("Z", "+00:00"))).total_seconds() / 86400) if v["published"] else None
                s = subs.get(v["channel_id"])
                code, source, conf = detect_language(v, None)
                if source == "titleDescription" and (conf or 0) < float(cfg.get("language", {}).get("confidence_threshold", 0.8)):
                    code = None   # a weak text guess is "unknown", never a reason to drop a video
                ok, why = on_topic(v["title"], t, v["description"])
                candidate = ok
                if v["live"] != "none":
                    ok, why = False, "live/upcoming"
                elif v["duration"] is None or v["duration"] < o["min_minutes"] * 60:
                    ok, why = False, "shorter than min_minutes"
                elif code not in (None, lang):
                    ok, why = False, f"language {code}"
                elif v["views"] is None or age is None:
                    ok, why = False, "missing views/date"
                elif kind == "recent" and v["published"] < after:
                    ok, why = False, "outside window"
                vpd = None if (v["views"] is None or age is None) else round(v["views"] / max(age, 7.0), 1)
                rec = {**row, "title": v["title"], "channel": v["channel"], "channel_id": v["channel_id"], "subscribers": s,
                       "published": v["published"], "age_days": None if age is None else round(age, 1), "views": v["views"],
                       "life_vpd": vpd, "duration_min": None if v["duration"] is None else round(v["duration"] / 60, 1),
                       "language": code or "unknown", "eligible": ok, "reason": why,
                       "description": v["description"], "candidate": candidate, "candidate_eligible": ok, "candidate_reason": why}
                rows.append(rec)
                if ok:
                    kept.append(rec)
            groups[kind] = kept
        d, r = groups["demand"], groups["recent"]
        small = lambda x: x["subscribers"] is not None and x["subscribers"] < o["small_subs"]
        top10 = _median([x["views"] for x in sorted(d, key=lambda x: -x["views"])[:10]])
        wins = [x for x in d if x["views"] >= o["small_win_views"] and small(x) and x["age_days"] <= o["small_win_days"]]
        rs = [x for x in r if small(x) and x["age_days"] >= 3]
        hits = [x for x in rs if x["life_vpd"] >= o["hit_vpd"]]
        d_ch = len({x["channel_id"] for x in d})
        has_small_proof = bool({x["channel_id"] for x in wins} or len({x["channel_id"] for x in hits}) >= 2)
        if len(d) < o["min_evidence"] or d_ch < o["min_channels"]:
            verdict = "INSUFFICIENT"
        elif top10 < o["demand_floor"] and not has_small_proof:
            verdict = "THIN"
        elif len(r) >= o["crowded_n"] and not hits:
            verdict = "CROWDED"
        elif has_small_proof:
            verdict = "OPEN"
        else:
            verdict = "INCUMBENT-HELD"
        truncated = [k for k in ("medium", "long") if p[k][1]]
        leader = max(d, key=lambda x: x["views"]) if d else None
        summary.append({
            "topic": t["topic"], "verdict": verdict, "query": t["query"],
            "alltime_on_topic": len(d), "alltime_channels": d_ch, "top10_median_views": top10,
            "leader_views": leader["views"] if leader else None, "leader_title": (leader["title"][:80] if leader else ""),
            "small_wins_24m": len(wins), "small_win_channels": len({x["channel_id"] for x in wins}),
            "recent_window_days": int(o["days"]), "recent_on_topic": len(r),
            "recent_channels": len({x["channel_id"] for x in r}),
            "recent_median_life_vpd": _median([x["life_vpd"] for x in r]),
            "recent_small_channels": len({x["channel_id"] for x in rs}),
            "recent_small_p75_life_vpd": _p75([x["life_vpd"] for x in rs]),
            "recent_small_hit_channels": len({x["channel_id"] for x in hits}),
            "recent_truncated": ",".join(truncated),
            "unknown_subscribers": sum(1 for x in d + r if x["subscribers"] is None),
        })
    # Expiry follows the OLDEST possible source observation, not report time: a cached response can be up to
    # its cache TTL old, so the conservative source date is now - the longest TTL used here.
    c = cfg.get("cache", {})
    ttl_h = max(float(c.get(k, 0) or 0) for k in ("search_ttl_hours", "metadata_ttl_hours", "channel_ttl_hours")) if c else 0.0
    oldest = now - timedelta(hours=ttl_h)
    raw = {"summary": summary, "videos": rows, "published_after": after, "observed_at": _iso(now),
            "oldest_source_observation_bound": _iso(oldest),
            "expires_at": _iso(oldest + timedelta(days=int(o["retention_days"]))), "options": o,
            "review_topics": [{k:t.get(k, "") for k in ("topic", "query", "match", "exclude")} for t in topics]}
    return _review(raw, [], require_all=False)


def review_metadata_sha(row: dict) -> str:
    """Bind each judgment to its actual topic, video ID, title and captured description."""
    value = {k: row.get(k, "") for k in ("topic", "video_id", "title", "description")}
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def _review(result: dict, decisions: list[dict], require_all: bool) -> dict:
    result = copy.deepcopy(result)
    lookup = {}
    for d in decisions:
        key = (d.get("topic"), d.get("video_id"))
        if key in lookup or not isinstance(d.get("on_topic"), bool) or not isinstance(d.get("reason"), str) or not d["reason"].strip() or "\n" in d["reason"] or "\r" in d["reason"]:
            raise ValueError("Invalid or duplicate relevance decision")
        lookup[key] = d
    candidates = {(r["topic"], r["video_id"]) for r in result["videos"] if r.get("candidate")}
    if set(lookup) - candidates:
        raise ValueError("Relevance decision does not match a candidate")
    if require_all and set(lookup) != candidates:
        raise ValueError("Every keyword candidate needs a relevance decision")
    for row in result["videos"]:
        if not row.get("candidate"):
            continue
        decision = lookup.get((row["topic"], row["video_id"]))
        if decision and decision.get("metadata_sha256") != review_metadata_sha(row):
            raise ValueError("Relevance decision metadata changed")
        row["reviewed_on_topic"] = decision["on_topic"] if decision else None
        row["review_reason"] = decision["reason"].strip() if decision else ""
        row["eligible"] = bool(decision and decision["on_topic"] and row["candidate_eligible"])
        row["reason"] = row["candidate_reason"] if row["eligible"] or not row["candidate_eligible"] else ("off-topic: " + row["review_reason"] if decision else "relevance review pending")
    o = result["options"]
    for old in result["summary"]:
        topic = old["topic"]
        d = [r for r in result["videos"] if r["topic"] == topic and r["pass"] == "demand" and r.get("eligible")]
        r = [r for r in result["videos"] if r["topic"] == topic and r["pass"] == "recent" and r.get("eligible")]
        small = lambda x: x["subscribers"] is not None and x["subscribers"] < o["small_subs"]
        top10 = _median([x["views"] for x in sorted(d, key=lambda x: -x["views"])[:10]])
        wins = [x for x in d if x["views"] >= o["small_win_views"] and small(x) and x["age_days"] <= o["small_win_days"]]
        rs = [x for x in r if small(x) and x["age_days"] >= 3]
        hits = [x for x in rs if x["life_vpd"] >= o["hit_vpd"]]
        d_ch = len({x["channel_id"] for x in d})
        has_small_proof = bool({x["channel_id"] for x in wins} or len({x["channel_id"] for x in hits}) >= 2)
        pending = any(k[0] == topic and k not in lookup for k in candidates)
        if pending or len(d) < o["min_evidence"] or d_ch < o["min_channels"]:
            verdict = "INSUFFICIENT"
        elif top10 < o["demand_floor"] and not has_small_proof:
            verdict = "THIN"
        elif len(r) >= o["crowded_n"] and not hits:
            verdict = "CROWDED"
        elif has_small_proof:
            verdict = "OPEN"
        else:
            verdict = "INCUMBENT-HELD"
        leader = max(d, key=lambda x: x["views"]) if d else None
        old.update({"verdict": verdict, "alltime_on_topic": len(d), "alltime_channels": d_ch,
                    "top10_median_views": top10, "leader_views": leader["views"] if leader else None,
                    "leader_title": leader["title"][:80] if leader else "", "small_wins_24m": len(wins),
                    "small_win_channels": len({x["channel_id"] for x in wins}), "recent_on_topic": len(r),
                    "recent_channels": len({x["channel_id"] for x in r}),
                    "recent_median_life_vpd": _median([x["life_vpd"] for x in r]),
                    "recent_small_channels": len({x["channel_id"] for x in rs}),
                    "recent_small_p75_life_vpd": _p75([x["life_vpd"] for x in rs]),
                    "recent_small_hit_channels": len({x["channel_id"] for x in hits}),
                    "unknown_subscribers": sum(1 for x in d+r if x["subscribers"] is None),
                    "relevance_review": "PENDING" if pending else "COMPLETE"})
    result["review_status"] = "PENDING" if set(lookup) != candidates else "COMPLETE"
    return result


def finalize_reviews(result: dict, decisions: list[dict]) -> dict:
    """No provider calls: finalize only after every keyword candidate has a bound decision."""
    return _review(result, decisions, require_all=True)


def write_outputs(result: dict, topics: list[dict], outdir: Path, quota: dict | None = None) -> list[Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, data in (("topic_check.csv", result["summary"]), ("topic_check_videos.csv", result["videos"])):
        path = outdir / name
        fields = list(dict.fromkeys(k for r in data for k in r)) or ["topic"]
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = SafeDictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(data)
        paths.append(path)
    (outdir / "relevance_review_input.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    candidates = {}
    for row in result["videos"]:
        if row.get("candidate"):
            candidates[(row["topic"], row["video_id"])] = {"topic": row["topic"], "video_id": row["video_id"],
                "metadata_sha256": review_metadata_sha(row), "on_topic": row.get("reviewed_on_topic"),
                "reason": row.get("review_reason", "")}
    (outdir / "relevance_review_template.json").write_text(json.dumps(list(candidates.values()), ensure_ascii=False, indent=2), encoding="utf-8")
    manifest = {"review_status": result.get("review_status", "PENDING"), "tool": "yt-outlier topic-check", "observed_at": result["observed_at"],
                "oldest_source_observation_bound": result.get("oldest_source_observation_bound"),
                "expires_at": result["expires_at"],
                "published_after": result["published_after"], "options": result["options"], "quota": quota or {},
                "topics": [{k: t[k] for k in ("topic", "query", "match", "exclude")} for t in topics],
                "note": "Observed results in a capped sample (<=50 per search), not market totals. Verdict = heuristic for a "
                        "human decision. Delete or refresh by expires_at (yt-outlier purge-expired)."}
    path = outdir / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return paths + [path]

