from __future__ import annotations

import math
import statistics
from dataclasses import dataclass


@dataclass
class ScoreResult:
    score: float | None
    expected: float | None
    median_views: float | None
    n: int
    method: str
    reliable: bool
    duration_method: str
    raw_slope: float | None
    used_slope: float | None
    slope_clamp_direction: str | None
    model_log_mad: float | None
    warnings: list[str]


def _median(xs):
    return statistics.median(xs) if xs else None


def _mad(xs):
    m = _median(xs)
    return _median([abs(x - m) for x in xs]) if m is not None else None


def select_duration(
    samples: list[dict], target_duration: int, minimum: int, cfg: dict
) -> tuple[list[dict], str]:
    try:
        valid_target = math.isfinite(float(target_duration)) and float(target_duration) > 0
    except (TypeError, ValueError):
        valid_target = False
    if not valid_target:
        return [], "invalid_target_duration"

    def inside(s, lo, hi):
        return lo <= s["duration_seconds"] / target_duration <= hi

    chosen = [
        s
        for s in samples
        if inside(
            s, cfg["initial_duration_ratio_min"], cfg["initial_duration_ratio_max"]
        )
    ]
    method = f"ratio_{cfg['initial_duration_ratio_min']:.2f}_{cfg['initial_duration_ratio_max']:.2f}"
    if len(chosen) < minimum:
        chosen = [
            s
            for s in samples
            if inside(
                s,
                cfg["expanded_duration_ratio_min"],
                cfg["expanded_duration_ratio_max"],
            )
        ]
        method = f"expanded_ratio_{cfg['expanded_duration_ratio_min']:.2f}_{cfg['expanded_duration_ratio_max']:.2f}"
    chosen.sort(
        key=lambda s: (
            abs(math.log(max(s["duration_seconds"], 1) / target_duration)),
            -s["published_ts"],
        )
    )
    return chosen[: int(cfg["max_comparable_videos"])], method


def score_target(
    target: dict, samples: list[dict], cfg: dict, minimum: int
) -> tuple[ScoreResult, list[dict]]:
    try:
        target_duration = float(target.get("duration_seconds"))
    except (TypeError, ValueError):
        target_duration = 0.0
    if not math.isfinite(target_duration) or target_duration <= 0:
        return ScoreResult(
            None, None, None, 0, "invalid_target_duration", False,
            "invalid_target_duration", None, None, None, None, ["invalid_target_duration"],
        ), []
    chosen, duration_method = select_duration(
        samples, target_duration, minimum, cfg
    )
    warnings = []
    n = len(chosen)
    empty = (None, None, None, None)
    if n < minimum:
        warnings.append("insufficient_baseline")
        return ScoreResult(
            None,
            None,
            _median([x["views"] for x in chosen]),
            n,
            "insufficient_baseline",
            False,
            duration_method,
            *empty,
            warnings,
        ), chosen
    xs = [math.log(max(s["age_days"], 0.25)) for s in chosen]
    ys = [math.log(max(s["views"], 1)) for s in chosen]
    slopes = [
        (ys[j] - ys[i]) / (xs[j] - xs[i])
        for i in range(n)
        for j in range(i + 1, n)
        if abs(xs[j] - xs[i]) > 1e-9
    ]
    age_span = max(s["age_days"] for s in chosen) / max(
        min(s["age_days"] for s in chosen), 0.25
    )
    if not slopes or age_span < float(cfg["min_age_span_ratio"]):
        rates = [s["views"] / max(s["age_days"], 0.25) for s in chosen]
        expected = _median(rates) * target["age_days"]
        warnings.extend(["limited_age_spread", "linear_views_per_day_proxy"])
        return ScoreResult(
            target["views"] / expected if expected else None,
            expected,
            _median([s["views"] for s in chosen]),
            n,
            "median_views_per_day_proxy",
            False,
            duration_method,
            *empty,
            warnings,
        ), chosen
    raw_slope = float(_median(slopes))
    lower = float(cfg.get("min_model_slope", 0.0))
    upper = float(cfg.get("max_model_slope", 1.5))
    if lower >= upper:
        raise ValueError("min_model_slope must be below max_model_slope")
    used_slope = min(upper, max(lower, raw_slope))
    clamp_direction = None
    if raw_slope < lower:
        clamp_direction = "lower"
    elif raw_slope > upper:
        clamp_direction = "upper"
    reliable = clamp_direction is None
    if clamp_direction:
        warnings.extend(
            [
                "age_curve_slope_clamped",
                f"model_slope_clamped_{clamp_direction}",
                "clamped_model_unreliable",
            ]
        )
    intercept = _median([y - used_slope * x for x, y in zip(xs, ys)])
    residuals = [y - (intercept + used_slope * x) for x, y in zip(xs, ys)]
    mad = _mad(residuals)
    expected = math.exp(
        intercept + used_slope * math.log(max(target["age_days"], 0.25))
    )
    score = target["views"] / expected if expected > 0 else None
    method = "robust_log_age_curve_theil_sen" + (
        "_clamped_unreliable" if clamp_direction else ""
    )
    return ScoreResult(
        score,
        expected,
        _median([s["views"] for s in chosen]),
        n,
        method,
        reliable,
        duration_method,
        raw_slope,
        used_slope,
        clamp_direction,
        mad,
        warnings,
    ), chosen
