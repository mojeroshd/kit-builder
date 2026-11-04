from __future__ import annotations

import copy
import math
import re
from pathlib import Path
from typing import Any

import yaml

from .quota import validate_quota_config


class ConfigError(ValueError):
    pass


class UniqueKeyLoader(yaml.SafeLoader):
    pass


def _mapping(loader, node, deep=False):
    out = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in out:
            raise ConfigError(
                f"Duplicate YAML key '{key}' at line {key_node.start_mark.line + 1}"
            )
        out[key] = loader.construct_object(value_node, deep=deep)
    return out


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping
)

DEFAULTS = {
    "api_profile": "legacy-default",
    "api_key_env": "YOUTUBE_API_KEY",
    "storage": {
        "max_cache_mb": 500,
        "delete_expired_cache": True,
        "auto_vacuum": True,
        "stale_lock_minutes": 120,
    },
    "research": {
        "expected_videos_for_estimate": 250,
        "baseline_candidates_for_estimate": 100,
        "recommendation_limit": 20,
        "max_recommendations_per_channel": 2,
    },
    "discovery": {
        "seed_channels_file": None,
        "max_seed_channels": 100,
        "max_uploads_per_channel": 100,
    },
    "tracking": {"spike_ratio": 2.0, "min_interval_hours": 6},
    "market": {
        "version": "1.0",
        "relevance_scope": "auto",
        "concentration": {"min_independent_channels": 10, "top_n": [1, 3, 5]},
        "newcomer": {
            "min_views_per_day": 500,
            "max_channel_age_months": 18,
            "min_sample": 20,
        },
        "per_query_recommendations": {
            "enabled": True,
            "limit": 5,
            "max_per_channel": 1,
        },
        "monetization_input_csv": None,
    },
    "opportunity": {
        "version": "1.0",
        "high_opportunity_threshold": 60.0,
        "demand_vpd_cap": 10000.0,
        "outlier_score_cap": 10.0,
        "quality_sample_target": 12,
        "uncertainty_log_mad_cap": 1.0,
        "recurrence_channel_cap": 4,
        "age_full_credit_min_days": 14,
        "age_full_credit_max_days": 180,
        "age_outer_max_days": 365,
        "weights": {
            "relative": 0.25,
            "demand": 0.30,
            "quality": 0.20,
            "cross_channel": 0.15,
            "age": 0.10,
        },
    },
}


def _merge_defaults(cfg: dict) -> dict:
    out = copy.deepcopy(cfg)
    for key, value in DEFAULTS.items():
        if isinstance(value, dict):
            target = out.setdefault(key, {})
            for child, default in value.items():
                if isinstance(default, dict):
                    target.setdefault(child, copy.deepcopy(default))
                else:
                    target.setdefault(child, default)
        else:
            out.setdefault(key, value)
    return out


def load_config(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    if not p.exists():
        raise ConfigError(f"Config not found: {p}")
    try:
        raw = yaml.load(p.read_text(encoding="utf-8"), Loader=UniqueKeyLoader) or {}
    except ConfigError:
        raise
    except yaml.YAMLError as exc:
        raise ConfigError(f"Malformed YAML: {exc}") from exc
    if not isinstance(raw, dict):
        raise ConfigError("Config root must be a YAML mapping")
    forbidden = {
        "api_key",
        "youtube_api_key",
        "oauth_token",
        "access_token",
        "client_secret",
        "password",
    }

    def find_forbidden(value, path=""):
        if isinstance(value, str) and re.search(r"\bAIza[0-9A-Za-z_-]{20,}\b", value):
            raise ConfigError(
                f"Possible Google API key found in YAML at '{path or 'root'}'. Move it to .env."
            )
        if isinstance(value, list):
            for index, child in enumerate(value):
                find_forbidden(child, f"{path}[{index}]")
            return
        if not isinstance(value, dict):
            return
        for key, child in value.items():
            location = f"{path}.{key}".strip(".")
            if str(key).lower() in forbidden:
                raise ConfigError(
                    f"Secret-like field '{location}' is forbidden in YAML. Put secrets in .env and reference only an environment-variable name."
                )
            find_forbidden(child, location)

    find_forbidden(raw)
    cfg = _merge_defaults(raw)
    required = [
        "database_path",
        "queries",
        "search",
        "filters",
        "baseline",
        "cache",
        "quota",
    ]
    missing = [k for k in required if k not in cfg]
    if missing:
        raise ConfigError(f"Missing config sections: {', '.join(missing)}")
    if not isinstance(cfg["queries"], list) or not cfg["queries"]:
        raise ConfigError("At least one query is required")
    if len(cfg["queries"]) != len(set(str(x).strip() for x in cfg["queries"])):
        raise ConfigError("Duplicate queries are not allowed")
    try:
        min_duration = float(cfg["filters"]["min_duration_minutes"])
        max_duration = float(cfg["filters"]["max_duration_minutes"])
    except (TypeError, ValueError):
        raise ConfigError("duration filters must be numeric")
    if (not math.isfinite(min_duration) or not math.isfinite(max_duration)
            or min_duration <= 0 or max_duration <= min_duration):
        raise ConfigError("duration filters must be finite, min_duration_minutes > 0 and below max_duration_minutes")
    profile = str(cfg["api_profile"]).strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", profile):
        raise ConfigError(
            "api_profile must use 1-64 letters, numbers, dots, dashes, or underscores"
        )
    cfg["api_profile"] = profile
    env = str(cfg["api_key_env"]).strip()
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", env):
        raise ConfigError("api_key_env must be an environment-variable name")
    weights = cfg["opportunity"]["weights"]
    needed = {"relative", "demand", "quality", "cross_channel", "age"}
    if (
        set(weights) != needed
        or any(float(weights[k]) < 0 for k in needed)
        or sum(float(weights[k]) for k in needed) <= 0
    ):
        raise ConfigError(
            f"opportunity.weights must contain positive-use weights for {sorted(needed)}"
        )
    if float(cfg["storage"]["max_cache_mb"]) <= 0:
        raise ConfigError("storage.max_cache_mb must be positive")
    if int(cfg["discovery"]["max_seed_channels"]) < 0:
        raise ConfigError("discovery.max_seed_channels cannot be negative")
    if int(cfg["discovery"]["max_uploads_per_channel"]) < 1:
        raise ConfigError("discovery.max_uploads_per_channel must be positive")
    if float(cfg["tracking"]["spike_ratio"]) <= 1:
        raise ConfigError("tracking.spike_ratio must be greater than 1")
    if float(cfg["tracking"]["min_interval_hours"]) < 0:
        raise ConfigError("tracking.min_interval_hours cannot be negative")
    _validate_ranges(cfg)
    _validate_market(cfg)
    try:
        validate_quota_config(cfg)
    except ValueError as exc:
        raise ConfigError(str(exc)) from exc
    return cfg


def _validate_ranges(cfg: dict) -> None:
    """Fail early (with a clear message) on plausible-but-fatal config edits."""
    s = cfg["search"]
    rpp = int(s.get("results_per_page", 50))
    if not 1 <= rpp <= 50:
        raise ConfigError("search.results_per_page must be between 1 and 50 (API maximum)")
    if int(s.get("pages_per_query", 1)) < 1:
        raise ConfigError("search.pages_per_query must be at least 1")
    for key in ("orders", "duration_passes"):
        if not isinstance(s.get(key), list) or not s[key]:
            raise ConfigError(f"search.{key} must be a non-empty list")
    b = cfg["baseline"]
    if int(b["max_uploads_to_scan"]) < 1:
        raise ConfigError("baseline.max_uploads_to_scan must be positive")
    lo, hi = float(b.get("min_model_slope", 0.0)), float(b.get("max_model_slope", 1.5))
    if lo >= hi:
        raise ConfigError("baseline.min_model_slope must be below max_model_slope")
    o = cfg["opportunity"]
    if float(o["outlier_score_cap"]) <= 1:
        raise ConfigError("opportunity.outlier_score_cap must be greater than 1")
    for key in ("demand_vpd_cap", "uncertainty_log_mad_cap"):
        if float(o[key]) <= 0:
            raise ConfigError(f"opportunity.{key} must be positive")
    if float(o["age_full_credit_min_days"]) > float(o["age_full_credit_max_days"]):
        raise ConfigError("opportunity.age_full_credit_min_days must not exceed age_full_credit_max_days")


def _validate_market(cfg: dict) -> None:
    m = cfg["market"]
    if not isinstance(m, dict):
        raise ConfigError("market must be a mapping")
    for child in ("concentration", "newcomer", "per_query_recommendations"):
        given = m.get(child) or {}
        if not isinstance(given, dict):
            raise ConfigError(f"market.{child} must be a mapping")
        m[child] = {**DEFAULTS["market"][child], **given}
    if m["relevance_scope"] not in {"auto", "approved_only", "all_enriched"}:
        raise ConfigError(
            "market.relevance_scope must be auto, approved_only, or all_enriched"
        )
    c = m["concentration"]
    top_n = c["top_n"]
    if (
        not isinstance(top_n, list)
        or not top_n
        or any(not isinstance(x, int) or isinstance(x, bool) or x < 1 for x in top_n)
    ):
        raise ConfigError("market.concentration.top_n must be a list of positive integers")
    if 3 not in top_n:
        raise ConfigError("market.concentration.top_n must include 3 (used in query_market_signals.csv)")
    if int(c["min_independent_channels"]) < 1:
        raise ConfigError("market.concentration.min_independent_channels must be positive")
    n = m["newcomer"]
    if float(n["min_views_per_day"]) < 0:
        raise ConfigError("market.newcomer.min_views_per_day cannot be negative")
    if float(n["max_channel_age_months"]) <= 0:
        raise ConfigError("market.newcomer.max_channel_age_months must be positive")
    if int(n["min_sample"]) < 1:
        raise ConfigError("market.newcomer.min_sample must be positive")
    p = m["per_query_recommendations"]
    if not isinstance(p["enabled"], bool):
        raise ConfigError("market.per_query_recommendations.enabled must be true or false")
    if int(p["limit"]) < 1 or int(p["max_per_channel"]) < 1:
        raise ConfigError(
            "market.per_query_recommendations limit and max_per_channel must be positive"
        )
    path = m.get("monetization_input_csv")
    if path is not None and (not isinstance(path, str) or not path.strip()):
        raise ConfigError("market.monetization_input_csv must be a file path or null")


def sanitized_config(cfg: dict) -> dict:
    secret_words = ("key", "token", "secret", "password", "oauth")

    def clean(value):
        if isinstance(value, dict):
            return {
                k: (
                    "<redacted>"
                    if any(w in k.lower() for w in secret_words)
                    and k not in {"api_key_env"}
                    else clean(v)
                )
                for k, v in value.items()
            }
        if isinstance(value, list):
            return [clean(x) for x in value]
        if isinstance(value, str) and re.search(r"\bAIza[0-9A-Za-z_-]{20,}\b", value):
            return "<redacted>"
        return value

    return clean(copy.deepcopy(cfg))
