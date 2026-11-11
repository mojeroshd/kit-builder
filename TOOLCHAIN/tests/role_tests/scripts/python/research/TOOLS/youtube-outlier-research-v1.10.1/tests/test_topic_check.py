"""topic-check and purge-expired (offline: fake API objects / fake HTTP session; no network)."""
import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from yt_outlier import cli
from yt_outlier import retention as R
from yt_outlier import topic_check as TC
from yt_outlier.db import Database

NOW = datetime(2026, 10, 20, tzinfo=UTC)


def iso(days):
    return (NOW - timedelta(days=days)).isoformat().replace("+00:00", "Z")


def vid(v, title, days, views, ch, minutes=15, lang="en", live="none"):
    return {"id": v, "snippet": {"title": title, "description": "", "channelId": ch, "channelTitle": ch,
                                 "publishedAt": iso(days), "defaultAudioLanguage": lang, "liveBroadcastContent": live},
            "contentDetails": {"duration": f"PT{minutes}M"}, "statistics": {"viewCount": str(views)}}


class FakeAPI:
    def __init__(self, demand, recent, subs, full_long=False):
        self.demand, self.recent, self.subs, self.full_long = demand, recent, subs, full_long
        self.calls = []
        self.all = {x["id"]: x for x in demand + recent}

    def search(self, **kw):
        self.calls.append(kw)
        items = self.demand if kw["order"] == "viewCount" else [x for x in self.recent if kw["videoDuration"] == "long"]
        data = {"items": [{"id": {"videoId": x["id"]}} for x in items]}
        if self.full_long and kw["order"] == "date" and kw["videoDuration"] == "long":
            data = {"items": [{"id": {"videoId": f"f{i}"}} for i in range(50)], "nextPageToken": "x"}
        return data

    def videos(self, ids):
        return {"items": [self.all[i] for i in ids if i in self.all]}

    def channels(self, ids):
        return {"items": [{"id": c, "statistics": {"subscriberCount": str(self.subs.get(c, 1_000_000))}} for c in ids]}


def reviewed_run(*args, **kwargs):
    pending = TC.run(*args, **kwargs)
    seen = {}
    for row in pending["videos"]:
        if row.get("candidate"):
            seen[(row["topic"], row["video_id"])] = {"topic": row["topic"], "video_id": row["video_id"],
                "metadata_sha256": TC.review_metadata_sha(row), "on_topic": True,
                "reason": "Synthetic fixture title is the tested topic."}
    return TC.finalize_reviews(pending, list(seen.values()))


CFG = {"search": {"region_code": "US", "relevance_language": "en"}, "language": {"confidence_threshold": 0.8}}


def topics(tmp_path, rows):
    p = tmp_path / "topics.csv"
    p.write_text("topic,query,match,exclude\n" + "\n".join(rows) + "\n", encoding="utf-8")
    return TC.read_topics(p)


def interstate(tmp_path):
    return topics(tmp_path, ['Interstate,who paid for the interstate highway system,interstate|highway,game|football'])


def big_demand(n=12, prefix="d"):
    return [vid(f"{prefix}{i}", f"How the Interstate Highway was paid for {i}", 900, 2_000_000 - i, f"big{i % 6}") for i in range(n)]


def test_matching_is_explicit_groups_and_excludes(tmp_path):
    t = topics(tmp_path, ['T,q,interstate|highway; 1956|eisenhower,football'])[0]
    assert TC.on_topic("Eisenhower and the Interstates", t)[0]
    assert TC.on_topic("Highway act of 1956", t)[0]
    assert not TC.on_topic("Interstate highway history", t)[0]          # group 2 missing
    assert not TC.on_topic("Interstate 1956 football", t)[0]            # excluded
    assert not TC.on_topic("Superhighwayman 1956", t)[0]               # word boundary


def test_topic_file_errors(tmp_path):
    with pytest.raises(TC.TopicFileError):
        topics(tmp_path, ["T,q,"])
    with pytest.raises(TC.TopicFileError):
        topics(tmp_path, ["T,q,a", "t,q2,b"])
    p = tmp_path / "bad.csv"
    p.write_text("topic,query\nT,q\n")
    with pytest.raises(TC.TopicFileError):
        TC.read_topics(p)


def test_open_when_small_channel_won(tmp_path):
    demand = big_demand() + [vid("w1", "The Interstate Highway money trail", 200, 300_000, "small1")]
    api = FakeAPI(demand, [], {"small1": 5_000})
    r = reviewed_run(api, CFG, interstate(tmp_path), now=NOW)
    row = r["summary"][0]
    assert row["verdict"] == "OPEN" and row["small_win_channels"] == 1
    assert len(api.calls) == 3 and {c["order"] for c in api.calls} == {"viewCount", "date"}
    assert all(c["publishedAfter"] == iso(180).replace(".000000", "") for c in api.calls if c["order"] == "date")


def test_incumbent_held_thin_insufficient(tmp_path):
    t = interstate(tmp_path)
    assert reviewed_run(FakeAPI(big_demand(), [], {}), CFG, t, now=NOW)["summary"][0]["verdict"] == "INCUMBENT-HELD"
    low = [vid(f"d{i}", f"Interstate highway {i}", 900, 50_000, f"c{i}") for i in range(10)]
    assert reviewed_run(FakeAPI(low, [], {}), CFG, t, now=NOW)["summary"][0]["verdict"] == "THIN"
    few = big_demand(3)
    assert reviewed_run(FakeAPI(few, [], {}), CFG, t, now=NOW)["summary"][0]["verdict"] == "INSUFFICIENT"


def test_crowded_when_many_recent_versions_and_no_small_hit(tmp_path):
    recent = [vid(f"r{i}", f"Interstate highway story {i}", 40, 1_000, f"s{i}") for i in range(12)]
    subs = {f"s{i}": 2_000 for i in range(12)}
    row = reviewed_run(FakeAPI(big_demand(), recent, subs), CFG, interstate(tmp_path), now=NOW)["summary"][0]
    assert row["verdict"] == "CROWDED" and row["recent_on_topic"] == 12 and row["recent_small_hit_channels"] == 0


def test_filters_short_live_foreign_offtopic(tmp_path):
    demand = big_demand() + [vid("s", "Interstate highway short", 100, 900_000, "x", minutes=3),
                             vid("l", "Interstate highway live", 100, 900_000, "x", live="live"),
                             vid("f", "Interstate highway film", 100, 900_000, "x", lang="de"),
                             vid("o", "Some other road", 100, 900_000, "x")]
    r = reviewed_run(FakeAPI(demand, [], {}), CFG, interstate(tmp_path), now=NOW)
    reasons = {v["video_id"]: v["reason"] for v in r["videos"]}
    assert reasons["s"].startswith("shorter") and reasons["l"].startswith("live")
    assert reasons["f"] == "language de" and reasons["o"].startswith("no match")
    assert r["summary"][0]["alltime_on_topic"] == 12


def test_truncation_is_flagged(tmp_path):
    row = reviewed_run(FakeAPI(big_demand(), [], {}, full_long=True), CFG, interstate(tmp_path), now=NOW)["summary"][0]
    assert row["recent_truncated"] == "long"


def test_outputs_and_manifest_expiry(tmp_path):
    t = interstate(tmp_path)
    r = reviewed_run(FakeAPI(big_demand(), [], {}), CFG, t, now=NOW)
    paths = TC.write_outputs(r, t, tmp_path / "out")
    m = json.loads((tmp_path / "out" / "manifest.json").read_text())
    assert m["expires_at"] == (NOW + timedelta(days=30)).isoformat().replace("+00:00", "Z")
    assert {p.name for p in paths} == {"topic_check.csv", "topic_check_videos.csv", "manifest.json"}


def test_formula_cells_are_neutralised(tmp_path):
    t = interstate(tmp_path)
    demand = big_demand() + [vid("x", "=HYPERLINK(1) Interstate highway", 100, 900_000, "c")]
    TC.write_outputs(reviewed_run(FakeAPI(demand, [], {}), CFG, t, now=NOW), t, tmp_path / "o")
    assert "'=HYPERLINK" in (tmp_path / "o" / "topic_check_videos.csv").read_text()


# ---------- CLI ----------

def write_config(tmp_path):
    base = yaml.safe_load((Path(__file__).resolve().parents[1] / "config.ledger.example.yaml").read_text())
    base["database_path"] = str(tmp_path / "t.db")
    base["export"] = {"directory": str(tmp_path / "exports")}
    p = tmp_path / "config.yaml"
    p.write_text(yaml.safe_dump(base))
    return p


def test_cli_plan_spends_nothing(tmp_path, monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "fake-key-for-tests")
    cfgp = write_config(tmp_path)
    (tmp_path / "topics.csv").write_text("topic,query,match\nA,q a,a\nB,q b,b\n")
    called = []
    monkeypatch.setattr(cli, "YouTubeAPI", lambda *a, **k: called.append(1))
    res = CliRunner().invoke(cli.app, ["topic-check", str(tmp_path / "topics.csv"), "-c", str(cfgp), "--plan"])
    assert res.exit_code == 0, res.output
    assert "search calls 6" in res.output and not called


def test_cli_run_writes_report(tmp_path, monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "fake-key-for-tests")
    cfgp = write_config(tmp_path)
    (tmp_path / "topics.csv").write_text("topic,query,match\nInterstate,q,interstate|highway\n")
    fake = FakeAPI(big_demand(), [], {})
    fake.stats = {"api_requests": 3, "cache_hits": 0}
    monkeypatch.setattr(cli, "YouTubeAPI", lambda *a, **k: fake)
    res = CliRunner().invoke(cli.app, ["topic-check", str(tmp_path / "topics.csv"), "-c", str(cfgp), "--yes",
                                       "--out", str(tmp_path / "exports" / "topic_check_x")])
    assert res.exit_code == 0, res.output
    assert "INSUFFICIENT" in res.output
    capture = tmp_path / "exports" / "topic_check_x"
    assert (capture / "manifest.json").exists()
    pending = json.loads((capture / "relevance_review_input.json").read_text())
    decisions = [{"topic": row["topic"], "video_id": row["video_id"], "metadata_sha256": TC.review_metadata_sha(row),
                  "on_topic": True, "reason": "Synthetic interstate funding history."}
                 for row in pending["videos"] if row.get("candidate")]
    decision_path = tmp_path / "decisions.json"
    decision_path.write_text(json.dumps(decisions))
    reviewed = CliRunner().invoke(cli.app, ["topic-check-review", str(capture / "relevance_review_input.json"),
                                           str(decision_path), "--out", str(tmp_path / "reviewed")])
    assert reviewed.exit_code == 0, reviewed.output
    assert "INCUMBENT-HELD" in reviewed.output


# ---------- retention ----------

def seed(db, old, fresh):
    with db.tx() as con:
        for rid, t in ((1, old), (2, fresh)):
            con.execute("INSERT INTO runs(id,created_at,updated_at,status,config_json) VALUES(?,?,?,?,?)", (rid, t, t, "completed", "{}"))
        for cid, vid_, rid, t in (("cold", "vold", 1, old), ("cnew", "vnew", 2, fresh)):
            con.execute("INSERT INTO channels(channel_id,url,first_seen_at,last_updated_at) VALUES(?,?,?,?)", (cid, "u", t, t))
            con.execute("INSERT INTO videos(video_id,channel_id,url,first_seen_at,last_updated_at) VALUES(?,?,?,?,?)", (vid_, cid, "u", t, t))
            con.execute("INSERT INTO run_videos(run_id,video_id) VALUES(?,?)", (rid, vid_))
            con.execute("INSERT INTO run_video_observations(run_id,video_id,observed_at) VALUES(?,?,?)", (rid, vid_, t))
            con.execute("INSERT INTO video_snapshots(video_id,observed_at,views) VALUES(?,?,1)", (vid_, t))
        con.execute("INSERT INTO api_cache VALUES('k1','search','{}','{}',?,?)", (old, old))
        con.execute("INSERT INTO api_cache VALUES('k2','search','{}','{}',?,?)", (fresh, fresh))


def test_purge_plan_then_execute(tmp_path):
    db = Database(str(tmp_path / "r.db")); db.init()
    now = datetime.now(UTC)
    seed(db, (now - timedelta(days=40)).isoformat(), (now - timedelta(days=2)).isoformat())
    exp = tmp_path / "exports"
    (exp / "topic_check_old").mkdir(parents=True)
    (exp / "topic_check_old" / "manifest.json").write_text(json.dumps({"expires_at": (now - timedelta(days=1)).isoformat()}))
    (exp / "topic_check_new").mkdir()
    (exp / "topic_check_new" / "manifest.json").write_text(json.dumps({"expires_at": (now + timedelta(days=5)).isoformat()}))
    (exp / "run_1").mkdir()
    Path(str(tmp_path / "r.db") + ".backup-x").write_text("x")
    cfg = {"export": {"directory": str(exp)}}
    p = R.plan(db, cfg, 30)
    assert p["runs"] == [1] and p["videos"] == ["vold"] and p["api_cache"] == 1
    assert sorted(Path(f).name for f in p["folders"]) == ["run_1", "topic_check_old"]
    assert any("backup not deleted" in w for w in p["warnings"])
    R.execute(db, p)
    with db.connect() as con:
        assert [r[0] for r in con.execute("SELECT id FROM runs")] == [2]
        assert [r[0] for r in con.execute("SELECT video_id FROM videos")] == ["vnew"]
        assert [r[0] for r in con.execute("SELECT channel_id FROM channels")] == ["cnew"]
        assert [r[0] for r in con.execute("SELECT cache_key FROM api_cache")] == ["k2"]
        assert con.execute("SELECT COUNT(*) FROM video_snapshots").fetchone()[0] == 1
    assert not (exp / "topic_check_old").exists() and (exp / "topic_check_new").exists() and not (exp / "run_1").exists()
    assert Path(str(tmp_path / "r.db") + ".backup-x").exists()


def test_purge_keeps_old_video_used_by_fresh_run(tmp_path):
    db = Database(str(tmp_path / "r.db")); db.init()
    now = datetime.now(UTC)
    old, fresh = (now - timedelta(days=40)).isoformat(), (now - timedelta(days=2)).isoformat()
    seed(db, old, fresh)
    with db.tx() as con:
        con.execute("INSERT INTO run_videos(run_id,video_id) VALUES(2,'vold')")
    p = R.plan(db, {"export": {"directory": str(tmp_path / "none")}}, 30)
    assert p["videos"] == []


def test_purge_skips_symlinked_folder(tmp_path):
    db = Database(str(tmp_path / "r.db")); db.init()
    outside = tmp_path / "outside"; outside.mkdir()
    (outside / "manifest.json").write_text("{}")
    exp = tmp_path / "exports"; exp.mkdir()
    os.symlink(outside, exp / "topic_check_link")
    p = R.plan(db, {"export": {"directory": str(exp)}}, 30)
    assert not p["folders"] and outside.exists()


def test_cli_purge_dry_run_deletes_nothing(tmp_path, monkeypatch):
    cfgp = write_config(tmp_path)
    exp = tmp_path / "exports" / "topic_check_old"; exp.mkdir(parents=True)
    (exp / "manifest.json").write_text(json.dumps({"expires_at": "2000-01-01T00:00:00Z"}))
    res = CliRunner().invoke(cli.app, ["purge-expired", "-c", str(cfgp), "--dry-run"])
    assert res.exit_code == 0, res.output
    assert "folders=1" in res.output and exp.exists()
    res = CliRunner().invoke(cli.app, ["purge-expired", "-c", str(cfgp), "--days", "31", "--dry-run"])
    assert res.exit_code != 0


def test_expiry_counts_from_oldest_cached_source(tmp_path):
    cfg = {**CFG, "cache": {"search_ttl_hours": 24, "metadata_ttl_hours": 24, "channel_ttl_hours": 72}}
    r = reviewed_run(FakeAPI(big_demand(), [], {}), cfg, interstate(tmp_path), now=NOW)
    assert r["expires_at"] == (NOW - timedelta(hours=72) + timedelta(days=30)).isoformat().replace("+00:00", "Z")


def _db_with_run(tmp_path, age_days, now):
    db = Database(str(tmp_path / f"b{age_days}.db")); db.init()
    t = (now - timedelta(days=age_days)).isoformat()
    with db.tx() as con:
        con.execute("INSERT INTO runs(id,created_at,updated_at,status,config_json) VALUES(1,?,?,'completed','{}')", (t, t))
        con.execute("INSERT INTO channels(channel_id,url,first_seen_at,last_updated_at) VALUES('c','u',?,?)", (t, t))
        con.execute("INSERT INTO videos(video_id,channel_id,url,first_seen_at,last_updated_at) VALUES('v','c','u',?,?)", (t, t))
        con.execute("INSERT INTO run_videos(run_id,video_id) VALUES(1,'v')")
        con.execute("INSERT INTO run_video_observations(run_id,video_id,observed_at) VALUES(1,'v',?)", (t,))
    return db


@pytest.mark.parametrize("age,expired", [(29, False), (29.99, False), (30.01, True), (31, True)])
def test_purge_boundaries(tmp_path, age, expired):
    now = datetime.now(UTC)
    db = _db_with_run(tmp_path, age, now)
    p = R.plan(db, {"export": {"directory": str(tmp_path / "none")}}, 30, now=now)
    assert (p["runs"] == [1]) is expired and (p["videos"] == ["v"]) is expired


def test_repeated_purge_is_a_noop(tmp_path):
    now = datetime.now(UTC)
    db = _db_with_run(tmp_path, 40, now)
    cfg = {"export": {"directory": str(tmp_path / "none")}}
    R.execute(db, R.plan(db, cfg, 30, now=now))
    again = R.plan(db, cfg, 30, now=now)
    assert again["runs"] == [] and again["videos"] == [] and again["api_cache"] == 0
    assert R.execute(db, again) == {"runs": 0, "videos": 0, "channels": 0, "folders": 0}


def test_failed_purge_rolls_back_database(tmp_path, monkeypatch):
    now = datetime.now(UTC)
    db = _db_with_run(tmp_path, 40, now)
    p = R.plan(db, {"export": {"directory": str(tmp_path / "none")}}, 30, now=now)
    p["runs"] = [1, "boom"]
    real = db.tx

    from contextlib import contextmanager

    @contextmanager
    def failing_tx():
        with real() as con:
            yield con
            raise RuntimeError("disk full")
    monkeypatch.setattr(db, "tx", failing_tx)
    with pytest.raises(RuntimeError):
        R.execute(db, p)
    with db.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM runs").fetchone()[0] == 1
