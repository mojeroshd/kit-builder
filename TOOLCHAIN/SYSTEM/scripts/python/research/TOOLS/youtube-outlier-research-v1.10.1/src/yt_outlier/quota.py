from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

# Two quota models (config `quota.model`):
# - "bucketed" (current Google docs, developers.google.com/youtube/v3/determine_quota_cost, checked
#   2026-10-13): "The search.list and videos.insert methods have their own quota buckets. Each of
#   these methods has a default daily limit of 100 per day. The quota cost is 1 per call." Other
#   endpoints share 10,000 units/day, so search.list does NOT draw from the general pool.
# - "shared_pool" (legacy, more conservative; default when `quota.model` is absent so old configs
#   keep their behaviour): search.list = 100 units from the same 10,000-unit pool.
QUOTA_SCHEMA_VERSION = "quota-model-v2"
QUOTA_MODELS = ("bucketed", "shared_pool")
SAFE_QUOTA_COSTS: dict[str, int] = {
    "search.list": 100,
    "videos.list": 1,
    "channels.list": 1,
    "playlistItems.list": 1,
    "commentThreads.list": 1,
    "comments.list": 1,
    "captions.list": 50,
}
SAFE_QUOTA_COSTS_BUCKETED: dict[str, int] = {**SAFE_QUOTA_COSTS, "search.list": 1}
SEARCH_ENDPOINTS = {"search.list"}
GENERAL_ENDPOINTS = set(SAFE_QUOTA_COSTS) - SEARCH_ENDPOINTS


class QuotaConfigError(ValueError):
    pass


def quota_model(cfg: dict) -> str:
    quota = cfg.get("quota")
    if not isinstance(quota, dict):
        raise QuotaConfigError("Missing quota configuration")
    model = quota.get("model", "shared_pool")
    if model not in QUOTA_MODELS:
        raise QuotaConfigError(f"Unknown quota.model {model!r}; use one of {', '.join(QUOTA_MODELS)}")
    return model


def validate_quota_config(cfg: dict) -> dict[str, int]:
    model = quota_model(cfg)
    quota = cfg["quota"]
    minimums = SAFE_QUOTA_COSTS_BUCKETED if model == "bucketed" else SAFE_QUOTA_COSTS
    configured = quota.get("costs") or {}
    # New endpoint uses the official default; older configurations remain valid.
    configured = {"commentThreads.list": SAFE_QUOTA_COSTS["commentThreads.list"],
                  "comments.list": SAFE_QUOTA_COSTS["comments.list"], **configured}
    missing = sorted(set(SAFE_QUOTA_COSTS) - set(configured))
    if missing:
        raise QuotaConfigError(f"Missing required quota cost(s): {', '.join(missing)}")
    unknown = sorted(set(configured) - set(SAFE_QUOTA_COSTS))
    if unknown:
        raise QuotaConfigError(f"Unknown quota endpoint cost(s): {', '.join(unknown)}")
    merged = {}
    for endpoint, official in minimums.items():
        try:
            cost = int(configured[endpoint])
        except (TypeError, ValueError) as exc:
            raise QuotaConfigError(
                f"Quota cost for {endpoint} must be an integer"
            ) from exc
        if cost < official:
            hint = (
                " (search.list costs 100 units in the shared_pool model; use quota.model: bucketed for the 1-per-call search bucket; legacy shared daily pool)"
                if endpoint == "search.list"
                else ""
            )
            raise QuotaConfigError(
                f"Suspiciously low quota cost for {endpoint}: {cost}; safe minimum is {official}{hint}"
            )
        merged[endpoint] = cost
    search_limit = int(quota.get("search_daily_limit", 0))
    search_reserve = int(quota.get("search_safety_reserve", 0))
    general_limit = int(quota.get("general_daily_limit", 0))
    general_budget = int(quota.get("general_daily_budget", 0))
    general_reserve = int(quota.get("general_safety_reserve", 0))
    if (
        search_limit <= 0
        or general_limit <= 0
        or general_budget <= 0
        or search_reserve < 0
        or general_reserve < 0
    ):
        raise QuotaConfigError(
            "Quota limits/budget must be positive and safety reserves cannot be negative"
        )
    if search_reserve >= search_limit:
        raise QuotaConfigError(
            "search_safety_reserve must be lower than search_daily_limit"
        )
    if general_budget > general_limit - general_reserve:
        raise QuotaConfigError(
            f"general_daily_budget ({general_budget}) exceeds general_daily_limit - general_safety_reserve ({general_limit - general_reserve})"
        )
    quota["costs"] = merged
    return merged


def endpoint_cost(cfg: dict, method: str) -> int:
    costs = validate_quota_config(cfg)
    if method not in SAFE_QUOTA_COSTS:
        raise QuotaConfigError(
            f"No validated built-in quota cost for required endpoint: {method}"
        )
    return costs[method]


def endpoint_bucket(method: str) -> str:
    if method in SEARCH_ENDPOINTS:
        return "search"
    if method in GENERAL_ENDPOINTS:
        return "general"
    raise QuotaConfigError(f"No validated quota bucket for required endpoint: {method}")


def search_in_pool(cfg: dict) -> bool:
    """True when search.list units are drawn from the general pool (legacy shared_pool model)."""
    return quota_model(cfg) == "shared_pool"


def pool_budget(cfg: dict) -> int:
    """Pool units per day: all endpoints (shared_pool) or non-search endpoints only (bucketed)."""
    validate_quota_config(cfg)
    q = cfg["quota"]
    return int(q["general_daily_limit"]) - int(q["general_safety_reserve"])


def search_call_cap(cfg: dict) -> int:
    q = cfg["quota"]
    return int(q["search_daily_limit"]) - int(q["search_safety_reserve"])


def bucket_budget(cfg: dict, bucket: str) -> int:
    """Per-bucket cap in *units*. The shared pool (`pool_budget`) is enforced on top."""
    costs = validate_quota_config(cfg)
    q = cfg["quota"]
    if bucket == "search":
        return search_call_cap(cfg) * costs["search.list"]
    if bucket == "general":
        return int(q["general_daily_budget"])
    raise QuotaConfigError(f"Unknown quota bucket: {bucket}")


def quota_usage_date(now: datetime | None = None) -> str:
    now = now or datetime.now(UTC)
    return now.astimezone(ZoneInfo("America/Los_Angeles")).date().isoformat()


def expected_reset_time(now: datetime | None = None) -> str:
    now = now or datetime.now(UTC)
    pacific = now.astimezone(ZoneInfo("America/Los_Angeles"))
    reset = datetime.combine(
        pacific.date() + timedelta(days=1),
        datetime.min.time(),
        tzinfo=ZoneInfo("America/Los_Angeles"),
    )
    return reset.isoformat()


def estimate_quota(
    cfg: dict,
    expected_videos: int | None = None,
    baseline_candidates: int | None = None,
) -> dict:
    costs = validate_quota_config(cfg)
    s, b = cfg["search"], cfg["baseline"]
    search_requests = (
        len(cfg["queries"])
        * len(s["orders"])
        * len(s["duration_passes"])
        * int(s["pages_per_query"])
    )
    max_discovered = search_requests * min(50, int(s["results_per_page"]))
    candidates = (
        max_discovered if expected_videos is None else max(0, int(expected_videos))
    )
    targets = (
        candidates if baseline_candidates is None else max(0, int(baseline_candidates))
    )
    enrichment_requests = {
        "videos.list": math.ceil(candidates / 50),
        "channels.list": math.ceil(candidates / 50),
    }
    uploads = int(b["max_uploads_to_scan"])
    baseline_requests = {
        "playlistItems.list": targets * math.ceil(uploads / 50),
        "videos.list": targets * math.ceil(uploads / 50),
        "channels.list": targets,
    }
    caption_requests = (
        candidates if cfg.get("language", {}).get("enable_caption_language") else 0
    )
    enrichment = sum(enrichment_requests[k] * costs[k] for k in enrichment_requests)
    baseline = sum(baseline_requests[k] * costs[k] for k in baseline_requests)
    captions = caption_requests * costs["captions.list"]
    general = enrichment + baseline + captions
    search_available = search_call_cap(cfg)
    search_units = search_requests * costs["search.list"]
    general_available = bucket_budget(cfg, "general")
    pool = pool_budget(cfg)
    pool_units = (search_units if search_in_pool(cfg) else 0) + general
    return {
        "quota_schema_version": QUOTA_SCHEMA_VERSION,
        "quota_model": quota_model(cfg),
        "assumptions": {
            "search_requests": search_requests,
            "maximum_discovered_videos": max_discovered,
            "expected_videos": candidates,
            "baseline_candidates": targets,
        },
        "request_counts": {
            "search.list": search_requests,
            **{f"enrichment.{k}": v for k, v in enrichment_requests.items()},
            **{f"baseline.{k}": v for k, v in baseline_requests.items()},
            "captions.list": caption_requests,
        },
        "endpoint_quota": {
            "search.search.list_calls": search_requests,
            "search.search.list_units": search_units,
            "enrichment.videos.list": enrichment_requests["videos.list"]
            * costs["videos.list"],
            "enrichment.channels.list": enrichment_requests["channels.list"]
            * costs["channels.list"],
            "baseline.playlistItems.list": baseline_requests["playlistItems.list"]
            * costs["playlistItems.list"],
            "baseline.videos.list": baseline_requests["videos.list"]
            * costs["videos.list"],
            "baseline.channels.list": baseline_requests["channels.list"]
            * costs["channels.list"],
            "captions.list": captions,
        },
        "estimated_search_calls": search_requests,
        "estimated_search_quota_units": search_units,
        "estimated_total_quota_units": search_units + general,
        "estimated_pool_units": pool_units,
        "available_pool_units": pool,
        "remaining_estimated_pool_units": pool - pool_units,
        "available_search_calls": search_available,
        "remaining_estimated_search_calls": search_available - search_requests,
        "estimated_enrichment_general_units": enrichment,
        "estimated_baseline_general_units": baseline,
        "estimated_caption_general_units": captions,
        "estimated_general_quota_units": general,
        "available_general_quota_units": general_available,
        "remaining_estimated_general_units": general_available - general,
        "search_daily_limit": int(cfg["quota"]["search_daily_limit"]),
        "search_safety_reserve": int(cfg["quota"]["search_safety_reserve"]),
        "general_daily_limit": int(cfg["quota"]["general_daily_limit"]),
        "general_daily_budget": int(cfg["quota"]["general_daily_budget"]),
        "general_safety_reserve": int(cfg["quota"]["general_safety_reserve"]),
        "can_safely_complete_search": search_requests <= search_available,
        "can_safely_complete_general": general <= general_available,
        "can_safely_complete_pool": pool_units <= pool,
        "can_safely_complete": search_requests <= search_available
        and general <= general_available
        and pool_units <= pool,
    }
