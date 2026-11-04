import csv
from pathlib import Path

import pytest

from yt_outlier.db import Database, now_iso
from yt_outlier.exporter import rows_for_export
from yt_outlier.relevance import (
    import_reviews,
    review_status_counts,
    write_review_template,
)


def seeded_db(tmp_path):
    db = Database(str(tmp_path / "review.db"))
    db.init()
    with db.tx() as con:
        t = now_iso()
        con.execute(
            "INSERT INTO runs(id,created_at,updated_at,status,config_json,api_profile) VALUES(1,?,?, 'completed','{}','p')",
            (t, t),
        )
        con.execute(
            "INSERT INTO channels(channel_id,name,url,first_seen_at,last_updated_at) VALUES('c','Channel','https://youtube.com/channel/c',?,?)",
            (t, t),
        )
        for vid, title in [("aaaaaaaaaaa", "Relevant finance title"), ("bbbbbbbbbbb", "Unrelated entertainment")]:
            con.execute(
                "INSERT INTO videos(video_id,title,channel_id,url,first_seen_at,last_updated_at) VALUES(?,?,?,?,?,?)",
                (vid, title, "c", f"https://youtube.com/watch?v={vid}", t, t),
            )
            con.execute(
                "INSERT INTO run_videos(run_id,video_id,state) VALUES(1,?,'qualified')",
                (vid,),
            )
            con.execute(
                "INSERT INTO scores(run_id,video_id,outlier_score,baseline_sample_size,score_method,score_reliable,computed_at) VALUES(1,?,5,8,'test',1,?)",
                (vid, t),
            )
    return db


def test_review_template_import_status_and_approved_export(tmp_path):
    db = seeded_db(tmp_path)
    path = write_review_template(db, 1, tmp_path / "review.csv")
    rows = list(csv.DictReader(path.open(encoding="utf-8-sig")))
    assert len(rows) == 2 and all(r["review_status"] == "" for r in rows)
    rows[0].update(topic_relevance="relevant", review_status="approved", relevance_reason="Direct match")
    rows[1].update(topic_relevance="irrelevant", review_status="rejected", relevance_reason="Entertainment false positive")
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    assert import_reviews(db, 1, path) == 2
    status = review_status_counts(db, 1)
    assert status == {"run_id": 1, "scope": "qualified", "approved": 1, "rejected": 1, "needs_review": 0, "unreviewed": 0, "total": 2, "comparison_ready": True}
    approved = rows_for_export(db, 1, review_status="approved")
    assert len(approved) == 1
    assert approved[0]["topic_relevance"] == "relevant"
    assert approved[0]["review_status"] == "approved"


def test_invalid_approved_irrelevant_row_is_rejected(tmp_path):
    db = seeded_db(tmp_path)
    path = tmp_path / "bad.csv"
    path.write_text("video_id,video_title,search_queries,topic_relevance,review_status,relevance_reason\naaaaaaaaaaa,x,q,irrelevant,approved,no\n")
    with pytest.raises(ValueError, match="must have topic_relevance=relevant"):
        import_reviews(db, 1, path)
