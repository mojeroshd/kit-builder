import pytest

from yt_outlier.api import QuotaBudgetExceeded, YouTubeAPI
from yt_outlier.db import Database
from yt_outlier.quota import SAFE_QUOTA_COSTS


class Response:
    def __init__(self, status=200, data=None):
        self.status_code = status
        self.ok = status < 400
        self._data = data or {"items": []}
        self.content = b"{}"
        self.text = "error"

    def json(self):
        return self._data


class Session:
    def __init__(self, responses=None):
        self.calls = 0
        self.responses = list(responses or [Response()])

    def get(self, *a, **k):
        self.calls += 1
        return self.responses.pop(0)


def cfg(search_limit=100, search_reserve=5, general_budget=9000, retries=0):
    return {
        "cache": {
            "search_ttl_hours": 1,
            "metadata_ttl_hours": 1,
            "channel_ttl_hours": 1,
            "playlist_ttl_hours": 1,
            "captions_ttl_hours": 1,
        },
        "quota": {
            "search_daily_limit": search_limit,
            "search_safety_reserve": search_reserve,
            "general_daily_limit": 10000,
            "general_daily_budget": general_budget,
            "general_safety_reserve": 1000,
            "costs": dict(SAFE_QUOTA_COSTS),
        },
        "runtime": {
            "max_retries": retries,
            "backoff_base_seconds": 0,
            "request_timeout_seconds": 1,
        },
    }


def make(tmp_path, monkeypatch, responses=None, **kw):
    monkeypatch.setenv("YOUTUBE_API_KEY", "secret")
    db = Database(str(tmp_path / "x.db"))
    db.init()
    sess = Session(responses)
    return db, sess, YouTubeAPI(db, cfg(**kw), sess)


def test_uncached_search_records_one_call_and_cache_adds_zero(tmp_path, monkeypatch):
    db, sess, api = make(
        tmp_path, monkeypatch, responses=[Response(data={"items": []})]
    )
    params = {"part": "snippet", "q": "finance", "type": "video"}
    api.search(**params)
    api.search(**params)
    assert sess.calls == 1
    with db.connect() as con:
        row = con.execute(
            "SELECT bucket,actual_units,request_count FROM quota_usage WHERE endpoint='search.list'"
        ).fetchone()
    assert tuple(row) == ("search", 100, 1)  # search.list = 100 units


def test_search_bucket_stops_independently(tmp_path, monkeypatch):
    db, sess, api = make(
        tmp_path, monkeypatch, responses=[Response()], search_limit=2, search_reserve=1
    )
    api.search(part="snippet", q="one", type="video")
    with pytest.raises(QuotaBudgetExceeded, match="search bucket"):
        api.search(part="snippet", q="two", type="video")
    assert sess.calls == 1


def test_general_bucket_is_independent_from_search(tmp_path, monkeypatch):
    db, sess, api = make(
        tmp_path,
        monkeypatch,
        responses=[Response(), Response()],
        search_limit=2,
        search_reserve=1,
        general_budget=1,
    )
    api.search(part="snippet", q="one", type="video")
    api.videos(["a"])
    with pytest.raises(QuotaBudgetExceeded, match="general bucket"):
        api.videos(["b"])
    assert sess.calls == 2
    with db.connect() as con:
        rows = {
            r["bucket"]: r["used"]
            for r in con.execute(
                "SELECT bucket,SUM(actual_units) used FROM quota_usage GROUP BY bucket"
            )
        }
    assert rows == {"general": 1, "search": 100}


def test_search_retries_consume_another_call(tmp_path, monkeypatch):
    db, sess, api = make(
        tmp_path,
        monkeypatch,
        responses=[Response(500, {"error": {"message": "temporary"}}), Response()],
        search_limit=3,
        search_reserve=0,
        retries=1,
    )
    api.search(part="snippet", q="x", type="video")
    with db.connect() as con:
        row = con.execute(
            "SELECT actual_units,request_count FROM quota_usage WHERE endpoint='search.list'"
        ).fetchone()
    assert tuple(row) == (200, 2)


def test_videos_403_batch_is_split_bad_id_recorded_and_params_are_public(
    tmp_path, monkeypatch, caplog
):
    error = {
        "error": {
            "message": "The request cannot access user rating information. This error may occur because the request is not properly authorized to use the myRating parameter.",
            "errors": [{"reason": "forbidden"}],
        }
    }
    db, sess, api = make(
        tmp_path,
        monkeypatch,
        responses=[
            Response(403, error),
            Response(200, {"items": [{"id": "good"}]}),
            Response(403, error),
        ],
    )
    captured = []
    original = sess.get

    def recording_get(*args, **kwargs):
        captured.append(dict(kwargs.get("params", {})))
        return original(*args, **kwargs)

    sess.get = recording_get
    from yt_outlier.pipeline import Pipeline

    rid = db.create_run(api.cfg)
    pipeline = Pipeline(db, api, api.cfg, rid)
    with caplog.at_level("ERROR"):
        items = pipeline._fetch_video_items(
            ["good", "bad"], "baseline", "channel", "target"
        )
    assert [x["id"] for x in items] == ["good"]
    assert sess.calls == 3
    assert all("myRating" not in params for params in captured)
    assert all(
        params["part"] == "snippet,contentDetails,statistics" for params in captured
    )
    assert "myRating_present=false" in caplog.text
    assert (
        "batch_size=2" in caplog.text and "good" in caplog.text and "bad" in caplog.text
    )
    assert "secret" not in caplog.text
    with db.connect() as con:
        failure = con.execute(
            "SELECT * FROM video_failures WHERE run_id=? AND video_id='bad'", (rid,)
        ).fetchone()
    assert (
        failure["status_code"] == 403
        and failure["reason"] == "forbidden"
        and failure["stage"] == "baseline"
    )


def test_myrating_parameter_is_rejected_before_network(tmp_path, monkeypatch):
    db, sess, api = make(tmp_path, monkeypatch)
    from yt_outlier.api import YouTubeAPIError

    with pytest.raises(YouTubeAPIError, match="myRating is forbidden"):
        api.request("videos", {"part": "snippet", "id": "x", "myRating": "like"})
    assert sess.calls == 0


def test_project_wide_video_403_is_not_recursively_split(tmp_path, monkeypatch):
    error = {
        "error": {
            "message": "YouTube Data API has not been used in project.",
            "errors": [{"reason": "accessNotConfigured"}],
        }
    }
    db, sess, api = make(
        tmp_path,
        monkeypatch,
        responses=[Response(403, error)],
    )
    from yt_outlier.api import YouTubeAPIError

    with pytest.raises(YouTubeAPIError, match="not been used"):
        api.videos(["one", "two", "three"])
    assert sess.calls == 1


@pytest.mark.parametrize("reason", ["quotaExceeded", "dailyLimitExceeded"])
def test_403_quota_exhaustion_is_not_retried_and_records_general_bucket(
    tmp_path, monkeypatch, reason
):
    error = {
        "error": {
            "message": "Daily quota exceeded for this project",
            "errors": [{"reason": reason}],
        }
    }
    db, sess, api = make(
        tmp_path, monkeypatch, responses=[Response(403, error)], retries=5
    )
    with pytest.raises(QuotaBudgetExceeded) as caught:
        api.channels(["channel"])
    assert (
        caught.value.bucket == "general"
        and caught.value.server_reported
        and sess.calls == 1
    )
    with db.connect() as con:
        row = con.execute("SELECT * FROM server_quota_exhaustions").fetchone()
    assert (
        row["bucket"] == "general"
        and row["http_status"] == 403
        and reason in row["reasons_json"]
    )


def test_429_search_quota_metric_is_not_retried_and_blocks_future_network_calls(
    tmp_path, monkeypatch
):
    error = {
        "error": {
            "message": "Quota exceeded for quota metric 'Search Queries' and limit 'Search Queries per day'",
            "errors": [{"reason": "rateLimitExceeded"}],
        }
    }
    db, sess, api = make(
        tmp_path, monkeypatch, responses=[Response(429, error)], retries=5
    )
    with pytest.raises(QuotaBudgetExceeded) as caught:
        api.search(part="snippet", q="one", type="video")
    assert (
        caught.value.bucket == "search"
        and caught.value.server_reported
        and sess.calls == 1
    )
    with db.connect() as con:
        row = con.execute("SELECT * FROM server_quota_exhaustions").fetchone()
    assert (
        row["bucket"] == "search"
        and row["http_status"] == 429
        and "Search Queries" in row["message"]
    )
    with pytest.raises(QuotaBudgetExceeded) as second:
        api.search(part="snippet", q="two", type="video")
    assert second.value.bucket == "search" and sess.calls == 1


def test_search_counts_against_shared_pool(tmp_path, monkeypatch):
    # pool = 10000 - 9900 reserve = 100 units: a single search fits, a second does not
    db, sess, api = make(tmp_path, monkeypatch, responses=[Response(), Response()])
    api.cfg["quota"]["general_safety_reserve"] = 9900
    api.cfg["quota"]["general_daily_budget"] = 100
    api.search(part="snippet", q="one", type="video")
    with pytest.raises(QuotaBudgetExceeded, match="shared"):
        api.videos(["a"])
    assert sess.calls == 1


def test_secret_redaction():
    from yt_outlier.api import redact_secrets

    text = "HTTPSConnectionPool: /youtube/v3/videos?id=1&key=AIzaSyABC123_x-y&part=snippet"
    out = redact_secrets(text)
    assert "AIzaSy" not in out and "key=REDACTED" in out


def test_403_rate_limit_is_retried(tmp_path, monkeypatch):
    monkeypatch.setattr("yt_outlier.api.time.sleep", lambda *_: None)
    limited = Response(
        403, {"error": {"message": "slow down", "errors": [{"reason": "rateLimitExceeded"}]}}
    )
    db, sess, api = make(
        tmp_path, monkeypatch, responses=[limited, Response()], retries=1
    )
    api.videos(["a"])
    assert sess.calls == 2


def test_videos_are_chunked_by_50(tmp_path, monkeypatch):
    db, sess, api = make(
        tmp_path, monkeypatch, responses=[Response(), Response(), Response()]
    )
    api.videos([f"id{i}" for i in range(120)])
    assert sess.calls == 3
