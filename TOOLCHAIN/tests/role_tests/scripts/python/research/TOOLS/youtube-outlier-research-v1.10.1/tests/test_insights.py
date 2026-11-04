from collections import Counter
from datetime import datetime, timedelta, timezone

from yt_outlier.config import load_config
from yt_outlier.db import Database, now_iso
from yt_outlier.insights import compute_insights


def iso(days):
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def test_opportunity_penalizes_low_demand_and_channel_dependence_and_builds_query_metrics(
    tmp_path,
):
    cfg = load_config("config.example.yaml")
    cfg["database_path"] = str(tmp_path / "i.db")
    cfg["research"]["max_recommendations_per_channel"] = 1
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    t = now_iso()
    channels = [
        ("c1", "Repeated", 1000),
        ("c2", "Independent A", 20000),
        ("c3", "Independent B", 30000),
    ]
    vids = [
        ("low", "c1", 100, 200, 20.0),
        ("repeat", "c1", 5000, 100, 5.0),
        ("strong", "c2", 100000, 100, 4.0),
        ("strong2", "c3", 80000, 90, 4.5),
    ]
    with db.tx() as con:
        for cid, name, subs in channels:
            con.execute(
                "INSERT INTO channels(channel_id,name,subscriber_count,hidden_subscriber_count,url,first_seen_at,last_updated_at) VALUES(?,?,?,0,?,?,?)",
                (cid, name, subs, f"https://youtube.com/{cid}", t, t),
            )
        for vid, cid, views, days, outlier in vids:
            con.execute(
                "INSERT INTO videos(video_id,title,channel_id,publication_date,duration_seconds,views,url,first_seen_at,last_updated_at) VALUES(?,?,?,?,600,?,?,?,?)",
                (
                    vid,
                    vid,
                    cid,
                    iso(days),
                    views,
                    f"https://youtube.com/watch?v={vid}",
                    t,
                    t,
                ),
            )
            con.execute(
                "INSERT INTO run_videos VALUES(?,?,'qualified',NULL)", (rid, vid)
            )
            con.execute(
                """INSERT INTO scores(run_id,video_id,outlier_score,expected_views,baseline_median_views,baseline_sample_size,score_method,score_reliable,duration_match_method,model_log_mad,warning_flags,computed_at)
    VALUES(?,?,?,?,?,10,'test',1,'ratio',.2,'[]',?)""",
                (rid, vid, outlier, views / outlier, views / outlier, t),
            )
        for vid, pos in [("low", 1), ("repeat", 2)]:
            con.execute(
                "INSERT INTO search_matches VALUES(?,?,?,?,?,?,?,?,?)",
                (rid, vid, "single-channel", "relevance", "medium", pos, t, t, "US"),
            )
        for vid, pos in [("strong", 1), ("strong2", 2)]:
            con.execute(
                "INSERT INTO search_matches VALUES(?,?,?,?,?,?,?,?,?)",
                (rid, vid, "diverse-query", "relevance", "long", pos, t, t, "US"),
            )
        con.execute(
            "INSERT INTO search_matches VALUES(?,?,?,?,?,?,?,?,?)",
            (rid, "strong", "overlap-query", "viewCount", "long", 3, t, t, "US"),
        )
    summary = compute_insights(db, rid, cfg)
    o = {x["video_id"]: x for x in summary["opportunities"]}
    q = {x["query"]: x for x in summary["query_metrics"]}
    assert (
        o["low"]["outlier_score"] == 20.0
        and o["low"]["opportunity_score"] < o["strong"]["opportunity_score"]
    )
    assert o["low"]["demand_component"] < o["strong"]["demand_component"]
    assert o["low"]["cross_channel_component"] < o["strong"]["cross_channel_component"]
    assert q["diverse-query"]["unique_qualifying_channels"] == 2
    assert q["overlap-query"]["duplicate_overlap_videos"] == 1
    assert q["diverse-query"]["evidence_score"] > q["single-channel"]["evidence_score"]
    counts = Counter(x["channel_id"] for x in summary["diversified_recommendations"])
    assert max(counts.values()) <= 1
    with db.connect() as con:
        row = con.execute(
            "SELECT opportunity_score_version,demand_component FROM opportunity_scores WHERE run_id=? AND video_id='low'",
            (rid,),
        ).fetchone()
    assert (
        row["opportunity_score_version"] == "1.0"
        and row["demand_component"] == o["low"]["demand_component"]
    )
