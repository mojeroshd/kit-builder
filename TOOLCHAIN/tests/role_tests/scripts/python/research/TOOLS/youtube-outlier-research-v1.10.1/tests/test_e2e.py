from datetime import datetime, timedelta, timezone

from yt_outlier.db import Database
from yt_outlier.exporter import rows_for_export
from yt_outlier.pipeline import Pipeline


def iso(days):
    return (
        (datetime.now(timezone.utc) - timedelta(days=days))
        .isoformat()
        .replace("+00:00", "Z")
    )


def item(vid, days, views, title=None):
    return {
        "id": vid,
        "snippet": {
            "title": title or vid,
            "description": "A detailed English finance investing explanation for ordinary investors.",
            "channelId": "c1",
            "publishedAt": iso(days),
            "defaultAudioLanguage": "en",
            "liveBroadcastContent": "none",
            "thumbnails": {"high": {"url": "https://img/" + vid}},
        },
        "contentDetails": {"duration": "PT10M"},
        "statistics": {"viewCount": str(views), "likeCount": "10", "commentCount": "2"},
    }


class FakeAPI:
    def __init__(self):
        self.all = {"target": item("target", 10, 12000, "Finance breakout")}
        for i, d in enumerate([20, 30, 45, 70, 100, 160, 220]):
            self.all[f"b{i}"] = item(f"b{i}", d, d * 100)

    def search(self, **kw):
        return {
            "items": [
                {"id": {"videoId": "target"}, "snippet": self.all["target"]["snippet"]}
            ]
        }

    def videos(self, ids):
        return {"items": [self.all[x] for x in ids if x in self.all]}

    def channels(self, ids):
        return {
            "items": [
                {
                    "id": "c1",
                    "snippet": {"title": "Small Finance Channel"},
                    "statistics": {
                        "subscriberCount": "12000",
                        "hiddenSubscriberCount": False,
                    },
                    "contentDetails": {"relatedPlaylists": {"uploads": "up1"}},
                }
            ]
        }

    def playlist_items(self, playlist_id, page_token=None):
        return {"items": [{"contentDetails": {"videoId": x}} for x in self.all]}


def config(dbpath):
    return {
        "database_path": str(dbpath),
        "queries": ["finance"],
        "search": {
            "region_code": "US",
            "relevance_language": "en",
            "published_within_days": 365,
            "orders": ["relevance"],
            "duration_passes": ["medium"],
            "pages_per_query": 1,
            "results_per_page": 50,
        },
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
        "language": {
            "enable_caption_language": False,
            "title_description_min_chars": 30,
            "confidence_threshold": 0.8,
        },
        "cache": {},
        "quota": {},
        "runtime": {},
        "export": {"directory": "exports"},
    }


def test_complete_mocked_pipeline(tmp_path):
    cfg = config(tmp_path / "test.db")
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    p = Pipeline(db, FakeAPI(), cfg, rid)
    p.run_all()
    rows = rows_for_export(db, rid)
    assert len(rows) == 1
    assert rows[0]["video_id"] == "target"
    assert rows[0]["outlier_score"] > 9
    assert rows[0]["baseline_sample_size"] >= 6
    # Regression: baseline enrichment re-fetches the target with detect=False, but must preserve language.
    assert rows[0]["detected_language"] == "en"
    assert rows[0]["language_detection_source"] == "defaultAudioLanguage"
    assert rows[0]["language_confidence"] == 1.0
    assert rows[0]["raw_model_slope"] is not None
    assert rows[0]["used_model_slope"] is not None
    assert rows[0]["slope_clamp_direction"] is None
