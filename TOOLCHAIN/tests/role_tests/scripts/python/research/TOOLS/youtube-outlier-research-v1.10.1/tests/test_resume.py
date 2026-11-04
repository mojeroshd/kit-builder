import pytest

from yt_outlier.api import QuotaBudgetExceeded, YouTubeAPI
from yt_outlier.db import Database
from yt_outlier.pipeline import Pipeline
from yt_outlier.quota import SAFE_QUOTA_COSTS


class Response:
    status_code = 200
    ok = True
    content = b"{}"
    text = ""

    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data


class Session:
    def __init__(self):
        self.calls = 0
        self.responses = [
            Response({"items": [], "nextPageToken": "page2"}),
            Response({"items": []}),
        ]

    def get(self, *a, **k):
        self.calls += 1
        return self.responses.pop(0)


def config(path):
    return {
        "database_path": str(path),
        "queries": ["finance"],
        "search": {
            "region_code": "US",
            "relevance_language": "en",
            "published_within_days": 365,
            "orders": ["relevance"],
            "duration_passes": ["medium"],
            "pages_per_query": 2,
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
        "cache": {
            "search_ttl_hours": 24,
            "metadata_ttl_hours": 24,
            "channel_ttl_hours": 72,
            "playlist_ttl_hours": 12,
            "captions_ttl_hours": 168,
        },
        "quota": {
            "search_daily_limit": 2,
            "search_safety_reserve": 1,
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
        "export": {"directory": "exports"},
    }


def test_resume_same_run_uses_completed_page_cache(tmp_path, monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "secret")
    cfg = config(tmp_path / "r.db")
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    session = Session()
    p = Pipeline(db, YouTubeAPI(db, cfg, session), cfg, rid)
    with pytest.raises(QuotaBudgetExceeded):
        p.run_all()
    assert db.run(rid)["status"] == "quota_paused"
    assert session.calls == 1
    # Simulate the next quota period without changing the run or deleting cache/results.
    with db.tx() as con:
        con.execute("UPDATE quota_usage SET usage_date='2000-01-01'")
    db.set_run(rid, status="running")
    p.run_all()
    assert db.run(rid)["status"] == "completed"
    assert session.calls == 2
    with db.connect() as con:
        assert (
            con.execute(
                "SELECT COUNT(*) FROM api_cache WHERE endpoint='search'"
            ).fetchone()[0]
            == 2
        )


def test_server_quota_pause_resumes_same_run_without_repeating_completed_page(
    tmp_path, monkeypatch
):
    class R:
        content = b"{}"
        text = ""

        def __init__(self, status, data):
            self.status_code = status
            self.ok = status < 400
            self.data = data

        def json(self):
            return self.data

    class S:
        def __init__(self):
            self.calls = 0
            self.responses = [
                R(200, {"items": [], "nextPageToken": "p2"}),
                R(
                    429,
                    {
                        "error": {
                            "message": "Quota exceeded for quota metric 'Search Queries' and limit 'Search Queries per day'",
                            "errors": [{"reason": "rateLimitExceeded"}],
                        }
                    },
                ),
                R(200, {"items": []}),
            ]

        def get(self, *a, **k):
            self.calls += 1
            return self.responses.pop(0)

    monkeypatch.setenv("YOUTUBE_API_KEY", "secret")
    cfg = config(tmp_path / "server.db")
    cfg["quota"]["search_daily_limit"] = 100
    cfg["quota"]["search_safety_reserve"] = 5
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    session = S()
    p = Pipeline(db, YouTubeAPI(db, cfg, session), cfg, rid)
    with pytest.raises(QuotaBudgetExceeded):
        p.run_all()
    assert db.run(rid)["status"] == "quota_paused" and session.calls == 2
    with db.tx() as con:
        con.execute("DELETE FROM server_quota_exhaustions")
        con.execute("UPDATE quota_usage SET usage_date='2000-01-01'")
    db.set_run(rid, status="running")
    p.run_all()
    assert db.run(rid)["status"] == "completed" and session.calls == 3
    with db.connect() as con:
        assert (
            con.execute(
                "SELECT COUNT(*) FROM api_cache WHERE endpoint='search'"
            ).fetchone()[0]
            == 2
        )
