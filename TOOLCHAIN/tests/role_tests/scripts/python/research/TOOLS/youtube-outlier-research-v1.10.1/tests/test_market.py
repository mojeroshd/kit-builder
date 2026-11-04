"""v1.10.0 additive market signals. All tests are offline/mocked: zero API quota."""

import csv
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

from yt_outlier.config import ConfigError, load_config
from yt_outlier.db import SCHEMA_VERSION, Database, now_iso
from yt_outlier.insights import compute_insights, write_summary
from yt_outlier.market import compute_market_signals, resolve_scope, wilson_interval
from yt_outlier.relevance import write_review_template
from yt_outlier.workflow import doctor_report, shared_profile_database_conflicts

NOW = datetime.now(timezone.utc)


def iso(days):
    return (NOW - timedelta(days=days)).isoformat()


def make_db(tmp_path, videos, channels, matches, reviews=(), cfg_over=None):
    cfg = load_config("config.example.yaml")
    cfg["database_path"] = str(tmp_path / "m.db")
    cfg["queries"] = sorted({q for _, q in matches})
    for k, v in (cfg_over or {}).items():
        cfg["market"][k] = v
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    t = now_iso()
    with db.tx() as con:
        for cid, ch_days in channels.items():
            con.execute(
                "INSERT INTO channels(channel_id,name,subscriber_count,hidden_subscriber_count,url,first_seen_at,last_updated_at,channel_published_at) VALUES(?,?,1000,0,?,?,?,?)",
                (cid, cid, f"https://youtube.com/{cid}", t, t, iso(ch_days) if ch_days is not None else None),
            )
        for vid, cid, views, days, state, outlier in videos:
            con.execute(
                "INSERT INTO videos(video_id,title,channel_id,publication_date,duration_seconds,views,url,first_seen_at,last_updated_at) VALUES(?,?,?,?,600,?,?,?,?)",
                (vid, vid, cid, iso(days), views, f"https://youtube.com/watch?v={vid}", t, t),
            )
            con.execute("INSERT INTO run_videos VALUES(?,?,?,NULL)", (rid, vid, state))
            if outlier is not None:
                con.execute(
                    """INSERT INTO scores(run_id,video_id,outlier_score,expected_views,baseline_median_views,baseline_sample_size,score_method,score_reliable,duration_match_method,model_log_mad,warning_flags,computed_at)
                    VALUES(?,?,?,?,?,10,'test',1,'ratio',.2,'[]',?)""",
                    (rid, vid, outlier, views / outlier, views / outlier, t),
                )
        for vid, q in matches:
            con.execute(
                "INSERT INTO search_matches VALUES(?,?,?,?,?,?,?,?,?)",
                (rid, vid, q, "relevance", "long", 1, t, t, "US"),
            )
        for vid, status in reviews:
            con.execute(
                "INSERT INTO relevance_reviews VALUES(?,?,?,?,?,?)",
                (rid, vid, "relevant" if status == "approved" else "irrelevant", status, "", t),
            )
    return cfg, db, rid


def test_wilson_interval_known_value():
    lo, hi = wilson_interval(3, 10)
    assert lo == pytest.approx(0.1078, abs=1e-4)
    assert hi == pytest.approx(0.6032, abs=1e-4)
    assert wilson_interval(0, 0) == (None, None)


def test_migration_backs_up_and_backfills_channel_profile_fields(tmp_path):
    path = tmp_path / "legacy.db"
    con = sqlite3.connect(path)
    con.execute(
        "CREATE TABLE channels(channel_id TEXT PRIMARY KEY,name TEXT,subscriber_count INTEGER,hidden_subscriber_count INTEGER NOT NULL DEFAULT 0,uploads_playlist_id TEXT,url TEXT NOT NULL,raw_json TEXT,first_seen_at TEXT NOT NULL,last_updated_at TEXT NOT NULL)"
    )
    raw = {"snippet": {"publishedAt": "2025-01-02T00:00:00Z"}, "statistics": {"videoCount": "42"}}
    con.execute("INSERT INTO channels VALUES('c1','A',1,0,NULL,'u',?,'t','t')", (json.dumps(raw),))
    con.execute("INSERT INTO channels VALUES('c2','B',1,0,NULL,'u','{}','t','t')")
    con.execute("INSERT INTO channels VALUES('c3','C',1,0,NULL,'u','not json','t','t')")
    con.commit()
    con.close()
    db = Database(str(path))
    assert "channel_profile_fields" in db.pending_migrations()
    db.init()
    assert db.last_backup_path and Path(db.last_backup_path).exists()
    with db.connect() as con:
        rows = {r["channel_id"]: (r["channel_published_at"], r["channel_video_count"]) for r in con.execute("SELECT * FROM channels")}
        version = con.execute("SELECT value FROM schema_meta WHERE key='schema_version'").fetchone()[0]
    assert rows == {"c1": ("2025-01-02T00:00:00Z", 42), "c2": (None, None), "c3": (None, None)}
    assert version == SCHEMA_VERSION == "1.10.0"
    assert db.pending_migrations() == []


def test_concentration_uses_unfiltered_rows_and_flags_too_few_channels(tmp_path):
    videos = [
        ("a1", "big", 90000, 30, "excluded", None),  # excluded by filters, still counted
        ("a2", "big", 10000, 30, "qualified", 4.0),
        ("b1", "small", 1000, 30, "scored", None),
    ]
    matches = [(v[0], "q") for v in videos]
    cfg, db, rid = make_db(tmp_path, videos, {"big": 400, "small": 400}, matches)
    sig = compute_market_signals(db, rid, cfg, compute_insights(db, rid, cfg))
    run = next(c for c in sig["concentration"] if c["level"] == "run" and c["scope"] == "all_enriched")
    assert run["n_videos"] == 3 and run["n_independent_channels"] == 2
    assert run["top1_channel_view_share"] == pytest.approx(100000 / 101000, abs=1e-4)
    assert run["top3_channel_view_share"] == 1.0
    assert run["top1_channel_video_count_share"] == pytest.approx(2 / 3, abs=1e-4)
    assert run["meaningful"] is False and "not_meaningful" in run["note"]
    assert run["selected_scope"] is True and "topic_contamination_possible" in run["flags"]


def test_newcomer_rate_floor_unknown_age_and_insufficient_sample(tmp_path):
    channels = {"new": 100, "old": 2000, "unk": None}
    videos = [
        ("n1", "new", 30 * 1000, 30, "excluded", None),  # 1000 vpd, newcomer
        ("o1", "old", 30 * 900, 30, "qualified", 4.0),  # 900 vpd, old channel
        ("u1", "unk", 30 * 800, 30, "scored", None),  # unknown channel age
        ("low", "new", 30 * 10, 30, "excluded", None),  # below floor
    ]
    cfg, db, rid = make_db(tmp_path, videos, channels, [(v[0], "q") for v in videos])
    sig = compute_market_signals(db, rid, cfg, compute_insights(db, rid, cfg))
    run = next(n for n in sig["newcomer_entry_rate"] if n["level"] == "run" and n["scope"] == "all_enriched")
    assert run["candidate_videos_at_or_above_floor"] == 3
    assert run["unknown_channel_age_excluded"] == 1
    assert run["known_channel_age"] == 2 and run["newcomer_videos"] == 1
    assert run["newcomer_entry_rate"] == 0.5
    assert run["sufficient_sample"] is False
    assert [v["video_id"] for v in sig["newcomer_videos"]] == ["n1"]
    assert sig["newcomer_videos"][0]["url"].endswith("n1")


def test_auto_scope_selects_approved_only_only_with_complete_review():
    rows = [{"review_status": "approved"}, {"review_status": "rejected"}]
    assert resolve_scope(rows, "auto") == ("approved_only", [])
    scope, flags = resolve_scope(rows + [{"review_status": "needs_review"}], "auto")
    assert scope == "all_enriched" and "topic_contamination_possible" in flags
    assert resolve_scope([{"review_status": None}], "approved_only")[0] == "approved_only"


def test_approved_only_scope_drops_rejected_rows(tmp_path):
    videos = [
        ("r1", "c1", 30 * 1000, 30, "qualified", 4.0),
        ("x1", "c2", 30 * 5000, 30, "excluded", None),
    ]
    cfg, db, rid = make_db(
        tmp_path, videos, {"c1": 100, "c2": 100}, [(v[0], "q") for v in videos],
        reviews=[("r1", "approved"), ("x1", "rejected")],
    )
    sig = compute_market_signals(db, rid, cfg, compute_insights(db, rid, cfg))
    sel = next(c for c in sig["concentration"] if c["level"] == "run" and c["selected_scope"])
    assert sel["scope"] == "approved_only" and sel["n_videos"] == 1 and sel["flags"] == ""


def test_per_query_recommendations_keep_shared_list_unchanged(tmp_path):
    videos = [(f"e{i}", f"ce{i}", 100000 - i * 1000, 60, "qualified", 6.0) for i in range(6)]
    videos += [("h1", "ch1", 2000, 60, "qualified", 3.5), ("h2", "ch1", 1900, 60, "qualified", 3.4)]
    matches = [(v[0], "early") for v in videos[:6]] + [("h1", "health"), ("h2", "health")]
    channels = {v[1]: 400 for v in videos}
    cfg, db, rid = make_db(tmp_path, videos, channels, matches)
    before = [o["video_id"] for o in compute_insights(db, rid, cfg)["diversified_recommendations"]]
    summary, paths = write_summary(db, rid, cfg, tmp_path / "out")
    assert [o["video_id"] for o in summary["diversified_recommendations"]] == before
    with (tmp_path / "out" / "recommendations_by_query.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    health = [r["video_id"] for r in rows if r["query"] == "health"]
    early = [r for r in rows if r["query"] == "early"]
    assert health == ["h1"]  # max_per_channel=1, not crowded out by "early"
    assert len(early) == 5  # limit
    names = {p.name for p in paths}
    assert {"niche_concentration.csv", "newcomer_entry_rate.csv", "newcomer_videos.csv",
            "recommendations_by_query.csv", "query_market_signals.csv"} <= names
    md = (tmp_path / "out" / "research_summary.md").read_text(encoding="utf-8")
    assert "Market signals (v1.10, additive; not part of Opportunity Score)" in md
    assert "saturation" not in md.lower()
    data = json.loads((tmp_path / "out" / "research_summary.json").read_text(encoding="utf-8"))
    assert data["market_signals"]["part_of_opportunity_score"] is False


def test_opportunity_scores_identical_with_market_section(tmp_path):
    videos = [("a", "c1", 50000, 60, "qualified", 5.0), ("b", "c2", 3000, 60, "excluded", None)]
    cfg, db, rid = make_db(tmp_path, videos, {"c1": 400, "c2": 400}, [("a", "q"), ("b", "q")])
    s1 = compute_insights(db, rid, cfg)
    cfg["market"]["newcomer"]["min_views_per_day"] = 1
    s2, _ = write_summary(db, rid, cfg, tmp_path / "o")
    key = lambda s: [(o["video_id"], o["opportunity_score"]) for o in s["opportunities"]]
    assert key(s1) == key(s2)
    assert s1["query_metrics"][0]["evidence_score"] == s2["query_metrics"][0]["evidence_score"]


def test_monetization_csv_joined_and_validated(tmp_path):
    videos = [("a", "c1", 50000, 60, "qualified", 5.0)]
    mon = tmp_path / "mon.csv"
    mon.write_text(
        "query,estimated_rpm_range,audience_country,affiliate_or_product_fit,notes\n"
        "q,$15-$30,US,freight/logistics,operator estimate\nother,$1,US,,\n",
        encoding="utf-8",
    )
    cfg, db, rid = make_db(tmp_path, videos, {"c1": 400}, [("a", "q")],
                           cfg_over={"monetization_input_csv": str(mon)})
    sig = compute_market_signals(db, rid, cfg, compute_insights(db, rid, cfg))
    row = sig["query_market_signals"][0]
    assert row["estimated_rpm_range"] == "$15-$30"
    assert row["monetization_source"] == "operator_supplied"
    assert any("other" in w for w in sig["warnings"])
    mon.write_text("query,notes\nq,x\n", encoding="utf-8")
    with pytest.raises(ValueError):
        compute_market_signals(db, rid, cfg, compute_insights(db, rid, cfg))


def test_market_candidates_template_includes_filter_excluded_rows(tmp_path):
    videos = [
        ("q1", "c1", 30 * 1000, 30, "qualified", 4.0),
        ("x1", "c2", 30 * 2000, 30, "excluded", None),
        ("lo", "c2", 30 * 10, 30, "excluded", None),
    ]
    cfg, db, rid = make_db(tmp_path, videos, {"c1": 100, "c2": 100}, [(v[0], "q") for v in videos])
    default = write_review_template(db, rid, tmp_path / "d.csv", True)
    market = write_review_template(db, rid, tmp_path / "m.csv", False, 500)
    read = lambda p: {r["video_id"] for r in csv.DictReader(p.open(encoding="utf-8-sig"))}
    assert read(default) == {"q1"}
    assert read(market) == {"q1", "x1"}


def test_doctor_warns_when_same_profile_uses_different_database(tmp_path, monkeypatch):
    base = yaml.safe_load(open("config.example.yaml", encoding="utf-8"))
    a = dict(base, api_profile="proj-a", database_path=str(tmp_path / "a.db"))
    b = dict(base, api_profile="proj-a", database_path=str(tmp_path / "b.db"))
    c = dict(base, api_profile="proj-c", database_path=str(tmp_path / "c.db"))
    for name, data in {"a.yaml": a, "b.yml": b, "c.yaml": c}.items():
        (tmp_path / name).write_text(yaml.safe_dump(data), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    cfg = load_config(tmp_path / "a.yaml")
    conflicts = shared_profile_database_conflicts(str(tmp_path / "a.yaml"), cfg)
    assert len(conflicts) == 1 and conflicts[0].startswith("b.yml")
    report, _ = doctor_report(str(tmp_path / "a.yaml"), offline=True)
    check = next(x for x in report["checks"] if x["check"] == "Shared API profile database")
    assert check["ok"] is False


@pytest.mark.parametrize(
    "market, message",
    [
        ({"relevance_scope": "everything"}, "relevance_scope"),
        ({"concentration": {"top_n": [1, 5]}}, "top_n"),
        ({"newcomer": {"min_sample": 0}}, "min_sample"),
        ({"per_query_recommendations": {"enabled": "yes"}}, "enabled"),
    ],
)
def test_market_config_validation(tmp_path, market, message):
    base = yaml.safe_load(open("config.example.yaml", encoding="utf-8"))
    base["market"] = market
    p = tmp_path / "c.yaml"
    p.write_text(yaml.safe_dump(base), encoding="utf-8")
    with pytest.raises(ConfigError, match=message):
        load_config(p)


def test_partial_market_config_fills_nested_defaults(tmp_path):
    base = yaml.safe_load(open("config.example.yaml", encoding="utf-8"))
    base["market"] = {"newcomer": {"min_views_per_day": 200}}
    p = tmp_path / "c.yaml"
    p.write_text(yaml.safe_dump(base), encoding="utf-8")
    cfg = load_config(p)
    assert cfg["market"]["newcomer"] == {"min_views_per_day": 200, "max_channel_age_months": 18, "min_sample": 20}
    assert cfg["market"]["concentration"]["top_n"] == [1, 3, 5]


def test_channel_upsert_stores_profile_fields_without_extra_calls(tmp_path):
    from yt_outlier.pipeline import Pipeline

    cfg = load_config("config.example.yaml")
    cfg["database_path"] = str(tmp_path / "p.db")
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    p = Pipeline(db, object(), cfg, rid)
    item = {"id": "c1", "snippet": {"title": "A", "publishedAt": "2024-05-01T00:00:00Z"},
            "statistics": {"subscriberCount": "10", "videoCount": "7"},
            "contentDetails": {"relatedPlaylists": {"uploads": "UU1"}}}
    p._upsert_channels([item])
    p._upsert_channels([{**item, "snippet": {"title": "A2"}, "statistics": {"subscriberCount": "11"}}])
    with db.connect() as con:
        r = con.execute("SELECT * FROM channels WHERE channel_id='c1'").fetchone()
    assert r["name"] == "A2" and r["subscriber_count"] == 11
    assert r["channel_published_at"] == "2024-05-01T00:00:00Z" and r["channel_video_count"] == 7


def test_ledger_profile_config_loads():
    cfg = load_config("config.ledger.example.yaml")
    assert "financial history explained" in cfg["queries"]
    assert "how a country went bankrupt" in cfg["queries"]
    assert cfg["api_profile"] == load_config("config.example.yaml")["api_profile"]
