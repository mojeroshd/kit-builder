import sqlite3

from yt_outlier.db import Database, now_iso
from yt_outlier.exporter import rows_for_export


def seed_shared_video(db):
    t = now_iso()
    with db.tx() as con:
        con.execute(
            "INSERT INTO videos(video_id,title,url,first_seen_at,last_updated_at) VALUES('shared','Shared video','https://youtube.com/watch?v=shared',?,?)",
            (t, t),
        )
    return t


def test_same_video_search_attribution_is_isolated_by_run_and_clear_results(tmp_path):
    db = Database(str(tmp_path / "isolated.db"))
    db.init()
    t = seed_shared_video(db)
    r1 = db.create_run({})
    r2 = db.create_run({})
    with db.tx() as con:
        con.execute(
            "INSERT INTO run_videos(run_id,video_id,state) VALUES(?,'shared','scored')",
            (r1,),
        )
        con.execute(
            "INSERT INTO run_videos(run_id,video_id,state) VALUES(?,'shared','scored')",
            (r2,),
        )
        con.execute(
            "INSERT INTO search_matches VALUES(?,?,?,?,?,?,?,?,?)",
            (r1, "shared", "query one", "relevance", "medium", 1, t, t, "US"),
        )
        con.execute(
            "INSERT INTO search_matches VALUES(?,?,?,?,?,?,?,?,?)",
            (r2, "shared", "query two", "viewCount", "long", 7, t, t, "US"),
        )
        con.execute("INSERT INTO api_cache VALUES('k','videos','{}','{}',?,?)", (t, t))
        con.execute(
            "INSERT INTO quota_usage VALUES('legacy-default','2026-01-01','general','videos.list',1,1,1)"
        )
    a = rows_for_export(db, r1, qualified_only=False)[0]
    b = rows_for_export(db, r2, qualified_only=False)[0]
    assert (
        a["search_queries"],
        a["best_search_position"],
        a["search_order"],
        a["search_duration_passes"],
    ) == ("query one", 1, "relevance", "medium")
    assert (
        b["search_queries"],
        b["best_search_position"],
        b["search_order"],
        b["search_duration_passes"],
    ) == ("query two", 7, "viewCount", "long")
    backup = db.clear_results()
    assert __import__("pathlib").Path(backup).exists()
    with db.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM search_matches").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM runs").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM videos").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM api_cache").fetchone()[0] == 1
        assert con.execute("SELECT COUNT(*) FROM quota_usage").fetchone()[0] == 1


def test_legacy_migration_copies_only_unambiguous_attribution(tmp_path):
    db = Database(str(tmp_path / "migration.db"))
    db.init()
    t = now_iso()
    r1 = db.create_run({})
    r2 = db.create_run({})
    with db.tx() as con:
        for vid in ("single", "ambiguous"):
            con.execute(
                "INSERT INTO videos(video_id,title,url,first_seen_at,last_updated_at) VALUES(?,?,?,?,?)",
                (vid, vid, f"https://youtube.com/watch?v={vid}", t, t),
            )
        con.execute("INSERT INTO run_videos VALUES(?,'single','scored',NULL)", (r1,))
        con.execute("INSERT INTO run_videos VALUES(?,'ambiguous','scored',NULL)", (r1,))
        con.execute("INSERT INTO run_videos VALUES(?,'ambiguous','scored',NULL)", (r2,))
        con.execute(
            "INSERT INTO channels(channel_id,name,hidden_subscriber_count,url,first_seen_at,last_updated_at) VALUES('c','Preserved channel',0,'https://youtube.com/c',?,?)",
            (t, t),
        )
        con.execute(
            """INSERT INTO scores(run_id,video_id,baseline_sample_size,score_method,score_reliable,warning_flags,computed_at)
   VALUES(?,'single',6,'test',1,'[]',?)""",
            (r1, t),
        )
        con.execute(
            "INSERT INTO api_cache VALUES('preserve','videos','{}','{}',?,?)", (t, t)
        )
        con.execute(
            "INSERT INTO quota_usage VALUES('legacy-default','2026-01-01','general','videos.list',1,1,1)"
        )
    con = sqlite3.connect(db.path)
    con.execute("PRAGMA foreign_keys=OFF")
    con.executescript("""
  DROP INDEX idx_search_matches_run_video;
  DROP INDEX idx_search_video;
  DROP TABLE search_matches;
  CREATE TABLE search_matches(
   video_id TEXT NOT NULL,query TEXT NOT NULL,search_order TEXT NOT NULL,duration_pass TEXT NOT NULL,
   best_position INTEGER NOT NULL,first_seen_at TEXT NOT NULL,last_seen_at TEXT NOT NULL,region_code TEXT NOT NULL,
   PRIMARY KEY(video_id,query,search_order,duration_pass));
 """)
    con.execute(
        "INSERT INTO search_matches VALUES('single','safe query','relevance','medium',2,?,?, 'US')",
        (t, t),
    )
    con.execute(
        "INSERT INTO search_matches VALUES('ambiguous','ambiguous query','relevance','long',3,?,?, 'US')",
        (t, t),
    )
    con.commit()
    con.close()
    db._migrate_search_matches_run_scope()
    with db.connect() as con:
        scoped = [
            tuple(r)
            for r in con.execute("SELECT run_id,video_id,query FROM search_matches")
        ]
        legacy = con.execute(
            "SELECT COUNT(*) FROM legacy_search_matches_v1"
        ).fetchone()[0]
        preserved = (
            con.execute("SELECT COUNT(*) FROM runs").fetchone()[0],
            con.execute("SELECT COUNT(*) FROM videos").fetchone()[0],
            con.execute("SELECT COUNT(*) FROM channels").fetchone()[0],
            con.execute("SELECT COUNT(*) FROM scores").fetchone()[0],
            con.execute(
                "SELECT COUNT(*) FROM api_cache WHERE cache_key='preserve'"
            ).fetchone()[0],
            con.execute(
                "SELECT COUNT(*) FROM quota_usage WHERE endpoint='videos.list'"
            ).fetchone()[0],
        )
    assert scoped == [(r1, "single", "safe query")]
    assert legacy == 2
    assert preserved == (2, 2, 1, 1, 1, 1)
    # The ambiguous row is archived for audit, never copied into either run.
    r1_rows = {r["video_id"]: r for r in rows_for_export(db, r1, qualified_only=False)}
    r2_rows = {r["video_id"]: r for r in rows_for_export(db, r2, qualified_only=False)}
    assert r1_rows["ambiguous"]["search_queries"] is None
    assert r2_rows["ambiguous"]["search_queries"] is None
    db.clear_results()
    with db.connect() as con:
        assert (
            con.execute("SELECT COUNT(*) FROM legacy_search_matches_v1").fetchone()[0]
            == 0
        )
