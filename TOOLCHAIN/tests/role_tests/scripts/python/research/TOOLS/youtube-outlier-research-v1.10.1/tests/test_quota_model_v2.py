"""Audit-1 B12: bucketed quota model (search.list has its own 100-calls/day bucket, cost 1)."""
import copy
import pytest
from yt_outlier.quota import (
    QUOTA_SCHEMA_VERSION, QuotaConfigError, SAFE_QUOTA_COSTS_BUCKETED,
    estimate_quota, pool_budget, validate_quota_config,
)
from test_quota import base_cfg


def bucketed():
    cfg = base_cfg()
    cfg["quota"]["model"] = "bucketed"
    cfg["quota"]["costs"] = dict(SAFE_QUOTA_COSTS_BUCKETED)
    return cfg


def test_bucketed_search_does_not_consume_general_pool():
    r = estimate_quota(bucketed(), expected_videos=0, baseline_candidates=0)
    assert r["quota_model"] == "bucketed" and r["quota_schema_version"] == QUOTA_SCHEMA_VERSION
    assert r["estimated_search_calls"] == 40
    assert r["estimated_search_quota_units"] == 40
    assert r["estimated_pool_units"] == 0
    assert r["can_safely_complete"]


def test_bucketed_search_call_cap_still_enforced():
    cfg = bucketed()
    cfg["queries"] = cfg["queries"] * 5  # 200 search calls > 95 cap
    r = estimate_quota(cfg, 0, 0)
    assert not r["can_safely_complete_search"] and not r["can_safely_complete"]
    assert r["can_safely_complete_pool"]


def test_shared_pool_is_default_and_counts_search():
    cfg = base_cfg()
    assert "model" not in cfg["quota"]
    r = estimate_quota(cfg, 0, 0)
    assert r["quota_model"] == "shared_pool"
    assert r["estimated_pool_units"] == r["estimated_search_quota_units"] == 4000
    assert pool_budget(cfg) == 9000


def test_shared_pool_still_rejects_cost_one():
    cfg = base_cfg()
    cfg["quota"]["costs"]["search.list"] = 1
    with pytest.raises(QuotaConfigError):
        validate_quota_config(cfg)


def test_unknown_model_rejected():
    cfg = bucketed()
    cfg["quota"]["model"] = "unlimited"
    with pytest.raises(QuotaConfigError):
        validate_quota_config(cfg)


def test_bucketed_rejects_zero_search_cost():
    cfg = bucketed()
    cfg["quota"]["costs"]["search.list"] = 0
    with pytest.raises(QuotaConfigError):
        validate_quota_config(cfg)


def test_mixed_models_same_day_cannot_reopen_search_cap(tmp_path, monkeypatch):
    """Audit-2 N4: 95 bucketed calls then a switch to shared_pool must not allow more search calls."""
    from yt_outlier.api import QuotaBudgetExceeded, YouTubeAPI
    from yt_outlier.db import Database
    from test_api import Session, cfg as api_cfg
    monkeypatch.setenv("YOUTUBE_API_KEY", "synthetic-test-key")
    db = Database(str(tmp_path / "q.db")); db.init()
    b = api_cfg(); b["api_profile"] = "same"; b["quota"]["model"] = "bucketed"
    b["quota"]["costs"] = dict(SAFE_QUOTA_COSTS_BUCKETED)
    api = YouTubeAPI(db, b, Session())
    cap = b["quota"]["search_daily_limit"] - b["quota"]["search_safety_reserve"]
    for _ in range(cap):
        api._reserve("search.list", "search", 1)
    legacy = api_cfg(); legacy["api_profile"] = "same"
    old = YouTubeAPI(db, legacy, Session())
    with pytest.raises(QuotaBudgetExceeded):
        old._reserve("search.list", "search", 100)
    with pytest.raises(QuotaBudgetExceeded):
        api._reserve("search.list", "search", 1)
