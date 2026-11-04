from yt_outlier.db import Database, now_iso
from yt_outlier.pipeline import Pipeline


class NoCallAPI:
    def playlist_items(self, *a, **k):
        raise AssertionError("completed target was restarted")


def test_scoring_resume_skips_completed_targets_and_checkpoints_pending(tmp_path):
    cfg = {
        "filters": {
            "min_duration_minutes": 8,
            "max_duration_minutes": 30,
            "min_age_days": 7,
            "max_age_days": 365,
            "min_views": 1000,
            "min_subscribers": 1000,
            "max_subscribers": 300000,
            "require_english": True,
            "unknown_language": "exclude",
            "min_outlier_score": 3,
            "reliable_only": True,
            "min_reliable_baseline": 6,
            "include_fallback_scores": False,
        },
        "baseline": {
            "max_uploads_to_scan": 100,
            "max_comparable_videos": 30,
            "initial_duration_ratio_min": 0.67,
            "initial_duration_ratio_max": 1.5,
            "expanded_duration_ratio_min": 0.5,
            "expanded_duration_ratio_max": 2.0,
            "min_age_span_ratio": 2.0,
            "prefer_before_target": True,
        },
        "language": {"confidence_threshold": 0.8},
    }
    db = Database(str(tmp_path / "resume.db"))
    db.init()
    rid = db.create_run(cfg)
    t = now_iso()
    with db.tx() as con:
        con.execute(
            "INSERT INTO channels(channel_id,name,subscriber_count,hidden_subscriber_count,uploads_playlist_id,url,first_seen_at,last_updated_at) VALUES('c','Channel',10000,0,NULL,'https://youtube.com/c',?,?)",
            (t, t),
        )
        for vid, state in [("done", "scored"), ("pending", "discovered")]:
            con.execute(
                """INSERT INTO videos(video_id,title,description,channel_id,publication_date,duration_seconds,views,
    live_broadcast_content,detected_language,language_detection_source,language_confidence,url,first_seen_at,last_updated_at)
    VALUES(?,?,?,?,'2026-01-01T00:00:00Z',600,5000,'none','en','defaultAudioLanguage',1.0,?,?,?)""",
                (
                    vid,
                    vid,
                    "English finance description",
                    "c",
                    f"https://youtube.com/watch?v={vid}",
                    t,
                    t,
                ),
            )
            con.execute(
                "INSERT INTO run_videos(run_id,video_id,state) VALUES(?,?,?)",
                (rid, vid, state),
            )
    p = Pipeline(db, NoCallAPI(), cfg, rid)
    p.score()
    with db.connect() as con:
        states = {
            r["video_id"]: r["state"]
            for r in con.execute(
                "SELECT video_id,state FROM run_videos WHERE run_id=?", (rid,)
            )
        }
        run = con.execute(
            "SELECT score_processed_count,score_total_count,score_current_video_id FROM runs WHERE id=?",
            (rid,),
        ).fetchone()
    assert states == {"done": "scored", "pending": "excluded"}
    assert tuple(run) == (2, 2, None)
