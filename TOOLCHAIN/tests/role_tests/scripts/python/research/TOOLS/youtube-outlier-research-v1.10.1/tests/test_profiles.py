import sqlite3

from yt_outlier.api import YouTubeAPI
from yt_outlier.db import Database
from yt_outlier.quota import SAFE_QUOTA_COSTS


class Response:
    ok = True
    status_code = 200
    content = b"{}"
    text = ""

    def __init__(self, vid):
        self.vid = vid

    def json(self):
        return {"items": [{"id": self.vid}]}


class Session:
    def __init__(self, vid):
        self.response = Response(vid)
        self.calls = 0

    def get(self, *a, **k):
        self.calls += 1
        return self.response


def cfg(profile):
    return {
        "api_profile": profile,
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
            "max_retries": 0,
            "backoff_base_seconds": 0,
            "request_timeout_seconds": 1,
        },
    }


def test_quota_ledgers_are_isolated_by_api_profile(tmp_path, monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "secret")
    db = Database(str(tmp_path / "p.db"))
    db.init()
    YouTubeAPI(db, cfg("project-a"), Session("a")).videos(["a"])
    YouTubeAPI(db, cfg("project-b"), Session("b")).videos(["b"])
    with db.connect() as con:
        rows = [
            tuple(r)
            for r in con.execute(
                "SELECT api_profile,actual_units FROM quota_usage ORDER BY api_profile"
            )
        ]
    assert rows == [("project-a", 1), ("project-b", 1)]


def test_v15_quota_rows_migrate_to_legacy_profile_without_reset(tmp_path):
    db = Database(str(tmp_path / "legacy.db"))
    db.init()
    con = sqlite3.connect(db.path)
    con.execute("PRAGMA foreign_keys=OFF")
    con.executescript("""
 DROP TABLE quota_usage;
 CREATE TABLE quota_usage(usage_date TEXT NOT NULL,bucket TEXT NOT NULL,endpoint TEXT NOT NULL,estimated_units INTEGER NOT NULL,actual_units INTEGER NOT NULL,request_count INTEGER NOT NULL,PRIMARY KEY(usage_date,bucket,endpoint));
 INSERT INTO quota_usage VALUES('2026-01-01','general','videos.list',7,7,7);
 """)
    con.commit()
    con.close()
    db._migrate_quota_profiles()
    with db.connect() as con:
        row = con.execute("SELECT * FROM quota_usage").fetchone()
    assert (
        row["api_profile"] == "legacy-default"
        and row["actual_units"] == 7
        and row["request_count"] == 7
    )


def test_pending_upgrade_creates_backup_before_migration(tmp_path):
    db = Database(str(tmp_path / "upgrade.db"))
    db.init()
    with db.tx() as con:
        con.execute("DELETE FROM schema_meta WHERE key='schema_version'")
        con.execute(
            "INSERT INTO quota_usage VALUES('legacy-default','2026-01-02','general','videos.list',3,3,3)"
        )
    assert "schema_version" in db.pending_migrations()
    db.init()
    assert (
        db.last_backup_path and __import__("pathlib").Path(db.last_backup_path).exists()
    )
    with db.connect() as con:
        assert (
            con.execute(
                "SELECT actual_units FROM quota_usage WHERE api_profile='legacy-default'"
            ).fetchone()[0]
            == 3
        )
