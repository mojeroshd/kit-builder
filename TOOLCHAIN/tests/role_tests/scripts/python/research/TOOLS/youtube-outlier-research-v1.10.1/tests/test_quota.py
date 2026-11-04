import pytest

from yt_outlier.quota import (
    SAFE_QUOTA_COSTS,
    QuotaConfigError,
    estimate_quota,
    validate_quota_config,
)


def base_cfg():
    return {
        "queries": ["a", "b", "c", "d", "e"],
        "search": {
            "orders": ["relevance", "viewCount"],
            "duration_passes": ["medium", "long"],
            "pages_per_query": 2,
            "results_per_page": 50,
        },
        "baseline": {"max_uploads_to_scan": 100},
        "language": {"enable_caption_language": False},
        "quota": {
            "search_daily_limit": 100,
            "search_safety_reserve": 5,
            "general_daily_limit": 10000,
            "general_daily_budget": 9000,
            "general_safety_reserve": 1000,
            "costs": dict(SAFE_QUOTA_COSTS),
        },
    }


def test_estimator_reports_independent_buckets():
    result = estimate_quota(base_cfg(), expected_videos=0, baseline_candidates=0)
    assert result["estimated_search_calls"] == 40
    assert result["available_search_calls"] == 95
    assert result["remaining_estimated_search_calls"] == 55
    assert result["estimated_general_quota_units"] == 0
    assert result["available_general_quota_units"] == 9000
    assert result["can_safely_complete"]


def test_missing_cost_fails_validation():
    cfg = base_cfg()
    del cfg["quota"]["costs"]["search.list"]
    with pytest.raises(QuotaConfigError, match="Missing required"):
        validate_quota_config(cfg)


def test_legacy_one_unit_search_model_fails_validation():
    cfg = base_cfg()
    cfg["quota"]["costs"]["search.list"] = 1
    with pytest.raises(QuotaConfigError, match="shared daily pool"):
        validate_quota_config(cfg)


def test_search_cost_is_in_shared_pool_estimate():
    result = estimate_quota(base_cfg(), expected_videos=0, baseline_candidates=0)
    assert result["estimated_search_quota_units"] == 4000
    assert result["available_pool_units"] == 9000
    assert result["can_safely_complete"]
    big = base_cfg()
    big["search"]["pages_per_query"] = 12  # 240 calls -> 24000 units
    assert not estimate_quota(big, 0, 0)["can_safely_complete_pool"]


def test_suspiciously_low_general_cost_fails_validation():
    cfg = base_cfg()
    cfg["quota"]["costs"]["captions.list"] = 1
    with pytest.raises(QuotaConfigError, match="Suspiciously low"):
        validate_quota_config(cfg)


def test_general_budget_respects_reserve():
    cfg = base_cfg()
    cfg["quota"]["general_daily_budget"] = 9001
    with pytest.raises(QuotaConfigError, match="general_safety_reserve"):
        validate_quota_config(cfg)
