import json
from datetime import datetime, timedelta, timezone

import pytest
import typer

from yt_outlier.api import YouTubeAPI
from yt_outlier.cli import quota_guard
from yt_outlier.config import ConfigError, load_config
from yt_outlier.db import Database, now_iso
from yt_outlier.exporter import rows_for_export
from yt_outlier.pipeline import Pipeline
from yt_outlier.quota import SAFE_QUOTA_COSTS


class GoodResponse:
    ok = True
    status_code = 200
    content = b"{}"
    text = ""
    headers = {}

    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data


class BadJsonResponse(GoodResponse):
    def json(self):
        raise ValueError("bad json")


class Session:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = 0

    def get(self, *a, **k):
        self.calls += 1
        return self.responses.pop(0)


def api_cfg():
    return {
        "api_profile": "p",
        "api_key_env": "YOUTUBE_API_KEY",
        "cache": {
            "search_ttl_hours": 1,
            "metadata_ttl_hours": 1,
            "channel_ttl_hours": 1,
            "playlist_ttl_hours": 1,
            "captions_ttl_hours": 1,
        },
        "quota": {
            "search_daily_limit": 100,
            "search_safety_reserve": 5,
            "general_daily_limit": 10000,
            "general_daily_budget": 9000,
            "general_safety_reserve": 1000,
            "costs": dict(SAFE_QUOTA_COSTS),
        },
        "runtime": {
            "max_retries": 1,
            "backoff_base_seconds": 0,
            "request_timeout_seconds": 1,
        },
    }


def test_corrupt_cache_is_evicted_and_refetched(tmp_path, monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "secret")
    db = Database(str(tmp_path / "c.db"))
    db.init()
    session = Session([GoodResponse({"items": [{"id": "x"}]})])
    api = YouTubeAPI(db, api_cfg(), session)
    params = {"part": "snippet,contentDetails,statistics", "id": "x"}
    key = api._cache_key("videos", params)
    t = now_iso()
    with db.tx() as con:
        con.execute(
            "INSERT INTO api_cache VALUES(?,?,?,?,?,'2999-01-01T00:00:00+00:00')",
            (key, "videos", json.dumps(params), "{broken", t),
        )
    assert (
        api.videos(["x"])["items"][0]["id"] == "x"
        and session.calls == 1
        and api.stats["cache_hits"] == 0
    )


def test_malformed_success_json_is_retried_without_caching_corruption(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("YOUTUBE_API_KEY", "secret")
    db = Database(str(tmp_path / "j.db"))
    db.init()
    session = Session([BadJsonResponse({}), GoodResponse({"items": []})])
    api = YouTubeAPI(db, api_cfg(), session)
    api.videos(["x"])
    assert session.calls == 2
    with db.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM api_cache").fetchone()[0] == 1


def test_ctrl_c_pauses_run_and_preserves_resume_command(tmp_path, capsys):
    db = Database(str(tmp_path / "k.db"))
    db.init()
    rid = db.create_run({"api_profile": "p"})

    def interrupt():
        raise KeyboardInterrupt()

    with pytest.raises(typer.Exit):
        quota_guard(db, rid, interrupt, "C:/tool/config.yaml")
    assert (
        db.run(rid)["status"] == "paused"
        and f"--resume {rid}" in capsys.readouterr().err
    )


def test_run_snapshot_prevents_later_metadata_from_changing_old_export(tmp_path):
    db = Database(str(tmp_path / "s.db"))
    db.init()
    rid = db.create_run({"api_profile": "p"})
    t = now_iso()
    pub = (datetime.now(timezone.utc) - timedelta(days=10)).isoformat()
    with db.tx() as con:
        con.execute(
            "INSERT INTO videos(video_id,title,publication_date,duration_seconds,views,url,first_seen_at,last_updated_at) VALUES('v','new title',?,600,9999,'https://youtube/v',?,?)",
            (pub, t, t),
        )
        con.execute("INSERT INTO run_videos VALUES(?,'v','qualified',NULL)", (rid,))
        con.execute(
            """INSERT INTO run_video_observations(run_id,video_id,observed_at,title,publication_date,duration_seconds,views,detected_language,language_detection_source,language_confidence)
   VALUES(?,'v',?,'old title',?,600,100,'en','defaultAudioLanguage',1.0)""",
            (rid, t, pub),
        )
        con.execute(
            """INSERT INTO scores(run_id,video_id,outlier_score,baseline_sample_size,score_method,score_reliable,warning_flags,computed_at)
   VALUES(?,'v',4,6,'test',1,'[]',?)""",
            (rid, t),
        )
    row = rows_for_export(db, rid)[0]
    assert (
        row["video_title"] == "old title"
        and row["views"] == 100
        and row["metadata_observed_at"] == t
        and row["scoring_observed_at"] == t
    )


def test_run_snapshot_preserves_observed_nulls_instead_of_using_new_global_values(
    tmp_path,
):
    db = Database(str(tmp_path / "null-snapshot.db"))
    db.init()
    rid = db.create_run({"api_profile": "p"})
    t = now_iso()
    pub = (datetime.now(timezone.utc) - timedelta(days=10)).isoformat()
    with db.tx() as con:
        con.execute(
            """INSERT INTO channels(channel_id,name,subscriber_count,url,first_seen_at,last_updated_at)
               VALUES('c','new channel',9999,'https://youtube/c',?,?)""",
            (t, t),
        )
        con.execute(
            """INSERT INTO videos(video_id,title,channel_id,publication_date,duration_seconds,views,likes,comments,url,first_seen_at,last_updated_at)
               VALUES('v','new title','c',?,600,9999,90,10,'https://youtube/v',?,?)""",
            (pub, t, t),
        )
        con.execute("INSERT INTO run_videos VALUES(?,'v','qualified',NULL)", (rid,))
        con.execute(
            """INSERT INTO run_video_observations(
               run_id,video_id,observed_at,title,channel_id,channel_name,subscriber_count,
               publication_date,duration_seconds,views,likes,comments)
               VALUES(?,'v',?,'old title','c','old channel',NULL,?,600,100,NULL,NULL)""",
            (rid, t, pub),
        )
        con.execute(
            """INSERT INTO scores(run_id,video_id,outlier_score,baseline_sample_size,
               score_method,score_reliable,warning_flags,computed_at)
               VALUES(?,'v',4,6,'test',1,'[]',?)""",
            (rid, t),
        )
    row = rows_for_export(db, rid)[0]
    assert row["subscriber_count"] is None
    assert row["likes"] is None
    assert row["comments"] is None


def test_direct_secret_fields_are_rejected_in_yaml(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("api_key: AIzaFakeShouldNeverBeHere\n")
    with pytest.raises(ConfigError, match="forbidden"):
        load_config(p)
    p.write_text("notes: AIza123456789012345678901234567890123\n")
    with pytest.raises(ConfigError, match="Possible Google API key"):
        load_config(p)


def video_item(vid, days, views, channel="c"):
    return {
        "id": vid,
        "snippet": {
            "title": vid,
            "description": "Detailed English finance description.",
            "channelId": channel,
            "publishedAt": (
                datetime.now(timezone.utc) - timedelta(days=days)
            ).isoformat(),
            "defaultAudioLanguage": "en",
            "liveBroadcastContent": "none",
        },
        "contentDetails": {"duration": "PT10M"},
        "statistics": {"viewCount": str(views)},
    }


def test_missing_channel_metadata_creates_safe_placeholder(tmp_path):
    cfg = load_config("config.example.yaml")
    cfg["database_path"] = str(tmp_path / "missing.db")
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)

    class API:
        stats = {}

        def channels(self, ids):
            return {"items": []}

    p = Pipeline(db, API(), cfg, rid)
    p._upsert_videos([video_item("v", 10, 1000, "missing")])
    with db.connect() as con:
        channel = con.execute(
            "SELECT * FROM channels WHERE channel_id='missing'"
        ).fetchone()
        video = con.execute("SELECT * FROM videos WHERE video_id='v'").fetchone()
    assert (
        channel["hidden_subscriber_count"] == 1
        and channel["subscriber_count"] is None
        and video["channel_id"] == "missing"
    )


def test_scoring_reuses_one_channel_baseline_within_run(tmp_path):
    cfg = load_config("config.example.yaml")
    cfg["database_path"] = str(tmp_path / "reuse.db")
    cfg["queries"] = ["finance"]
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    t = now_iso()
    baselines = {
        f"b{i}": video_item(f"b{i}", d, d * 100)
        for i, d in enumerate([20, 30, 45, 70, 100, 160, 220])
    }

    class API:
        stats = {}

        def __init__(self):
            self.playlist_calls = 0
            self.video_calls = 0
            self.channel_calls = 0

        def playlist_items(self, *a, **k):
            self.playlist_calls += 1
            return {"items": [{"contentDetails": {"videoId": x}} for x in baselines]}

        def videos(self, ids):
            self.video_calls += 1
            return {"items": [baselines[x] for x in ids], "_skipped": []}

        def channels(self, ids):
            self.channel_calls += 1
            return {
                "items": [
                    {
                        "id": "c",
                        "snippet": {"title": "Channel"},
                        "statistics": {
                            "subscriberCount": "10000",
                            "hiddenSubscriberCount": False,
                        },
                        "contentDetails": {"relatedPlaylists": {"uploads": "up"}},
                    }
                ]
            }

    api = API()
    with db.tx() as con:
        con.execute(
            "INSERT INTO channels(channel_id,name,subscriber_count,hidden_subscriber_count,uploads_playlist_id,url,first_seen_at,last_updated_at) VALUES('c','Channel',10000,0,'up','https://youtube/c',?,?)",
            (t, t),
        )
        for vid, days in [("t1", 10), ("t2", 12)]:
            pub = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
            con.execute(
                """INSERT INTO videos(video_id,title,description,channel_id,publication_date,duration_seconds,views,live_broadcast_content,detected_language,language_detection_source,language_confidence,url,first_seen_at,last_updated_at)
    VALUES(?,?,?,'c',?,600,20000,'none','en','defaultAudioLanguage',1.0,?,?,?)""",
                (vid, vid, "English finance", pub, f"https://youtube/{vid}", t, t),
            )
            con.execute(
                "INSERT INTO run_videos VALUES(?,?,'discovered',NULL)", (rid, vid)
            )
    Pipeline(db, api, cfg, rid).score()
    assert api.playlist_calls == 1 and api.video_calls == 1 and api.channel_calls == 1
