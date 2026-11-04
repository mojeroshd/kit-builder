import sqlite3

from yt_outlier.db import Database


def test_legacy_quota_ledger_migrates_to_independent_buckets(tmp_path):
    path = tmp_path / "legacy.db"
    con = sqlite3.connect(path)
    con.execute(
        "CREATE TABLE quota_usage(usage_date TEXT NOT NULL,endpoint TEXT NOT NULL,estimated_units INTEGER NOT NULL DEFAULT 0,actual_units INTEGER NOT NULL DEFAULT 0,request_count INTEGER NOT NULL DEFAULT 0,PRIMARY KEY(usage_date,endpoint))"
    )
    con.execute("INSERT INTO quota_usage VALUES('2026-09-15','search.list',200,200,2)")
    con.execute("INSERT INTO quota_usage VALUES('2026-09-15','videos.list',3,3,3)")
    con.commit()
    con.close()
    db = Database(str(path))
    db.init()
    with db.connect() as con:
        rows = {
            r["endpoint"]: (r["bucket"], r["actual_units"], r["request_count"])
            for r in con.execute("SELECT * FROM quota_usage")
        }
    assert rows["search.list"] == ("search", 2, 2)
    assert rows["videos.list"] == ("general", 3, 3)


def test_legacy_clamped_score_is_downgraded_and_audit_fields_added(tmp_path):
    path = tmp_path / "legacy_scores.db"
    con = sqlite3.connect(path)
    con.execute("""CREATE TABLE scores(
  run_id INTEGER NOT NULL,video_id TEXT NOT NULL,outlier_score REAL,expected_views REAL,
  baseline_median_views REAL,baseline_sample_size INTEGER NOT NULL,score_method TEXT NOT NULL,
  score_reliable INTEGER NOT NULL,duration_match_method TEXT,model_slope REAL,model_mad_log REAL,
  warning_flags TEXT,computed_at TEXT NOT NULL,PRIMARY KEY(run_id,video_id))""")
    con.execute(
        "INSERT INTO scores VALUES(1,'v',4.2,1000,900,8,'robust_log_age_curve_theil_sen',1,'ratio',1.5,.3,'[\"age_curve_slope_clamped\"]','2026-01-01')"
    )
    con.commit()
    con.close()
    db = Database(str(path))
    db.init()
    with db.connect() as con:
        row = con.execute("SELECT * FROM scores WHERE video_id='v'").fetchone()
    assert row["score_reliable"] == 0
    assert row["used_model_slope"] == 1.5
    assert row["raw_model_slope"] == 1.5
    assert row["slope_clamp_direction"] == "legacy_unknown"
    assert row["model_log_mad"] == 0.3


def test_erased_language_is_recovered_from_stored_api_metadata(tmp_path):
    db = Database(str(tmp_path / "language.db"))
    db.init()
    with db.tx() as con:
        con.execute("""INSERT INTO videos(video_id,title,description,default_audio_language,detected_language,
   language_detection_source,language_confidence,url,first_seen_at,last_updated_at)
   VALUES('v','Finance lesson','A sufficiently detailed English finance description.','en',NULL,'unknown',NULL,
   'https://youtube.com/watch?v=v','2026-01-01','2026-01-01')""")
    db.init()
    db.repair_missing_language_metadata(30)
    with db.connect() as con:
        row = con.execute(
            "SELECT detected_language,language_detection_source,language_confidence FROM videos WHERE video_id='v'"
        ).fetchone()
    assert tuple(row) == ("en", "defaultAudioLanguage", 1.0)


def test_init_does_not_demote_user_kept_clamped_scores_again(tmp_path):
    db = Database(str(tmp_path / "keep.db"))
    db.init()
    run_id = db.create_run({"api_profile": "p"})
    with db.tx() as con:
        con.execute("UPDATE runs SET status='completed' WHERE id=?", (run_id,))
        con.execute(
            "INSERT INTO videos(video_id,title,url,first_seen_at,last_updated_at) VALUES('v','t','u','2026','2026')"
        )
        con.execute(
            "INSERT INTO run_videos(run_id,video_id,state) VALUES(?,?,'qualified')",
            (run_id, "v"),
        )
        con.execute(
            """INSERT INTO scores(run_id,video_id,outlier_score,baseline_sample_size,score_method,score_reliable,warning_flags,computed_at)
            VALUES(?,?,4.0,8,'m',1,'["age_curve_slope_clamped"]','2026')""",
            (run_id, "v"),
        )
    db.init()
    db.init()
    with db.connect() as con:
        assert con.execute("SELECT score_reliable FROM scores").fetchone()[0] == 1
        assert con.execute("SELECT state FROM run_videos").fetchone()[0] == "qualified"


def test_fresh_database_uses_incremental_auto_vacuum(tmp_path):
    path = tmp_path / "av.db"
    Database(str(path)).init()
    con = sqlite3.connect(path)
    try:
        assert con.execute("PRAGMA auto_vacuum").fetchone()[0] == 2
    finally:
        con.close()
