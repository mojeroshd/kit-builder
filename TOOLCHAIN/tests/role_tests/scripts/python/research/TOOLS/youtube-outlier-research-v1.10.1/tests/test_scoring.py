from yt_outlier.scoring import score_target


def cfg():
    return {
        "initial_duration_ratio_min": 0.67,
        "initial_duration_ratio_max": 1.5,
        "expanded_duration_ratio_min": 0.5,
        "expanded_duration_ratio_max": 2.0,
        "max_comparable_videos": 30,
        "min_age_span_ratio": 2.0,
    }


def test_robust_age_curve_detects_outlier():
    samples = []
    for i, age in enumerate([20, 30, 45, 70, 100, 160, 220]):
        samples.append(
            {
                "video_id": str(i),
                "duration_seconds": 600 + i,
                "views": age * 100,
                "age_days": age,
                "published_ts": i,
            }
        )
    target = {"duration_seconds": 620, "views": 12000, "age_days": 10}
    result, chosen = score_target(target, samples, cfg(), 6)
    assert result.reliable
    assert result.method == "robust_log_age_curve_theil_sen"
    assert 9 < result.score < 13
    assert len(chosen) == 7


def test_insufficient_baseline_is_not_reliable():
    result, _ = score_target(
        {"duration_seconds": 600, "views": 1000, "age_days": 10}, [], cfg(), 6
    )
    assert not result.reliable and result.score is None
    assert "insufficient_baseline" in result.warnings


def _slope_samples(power):
    out = []
    for i, age in enumerate([10, 20, 40, 80, 160, 320]):
        out.append(
            {
                "video_id": str(i),
                "duration_seconds": 600,
                "views": max(1, int(1000 * (age**power))),
                "age_days": age,
                "published_ts": i,
            }
        )
    return out


def test_negative_raw_slope_is_clamped_and_unreliable():
    result, _ = score_target(
        {"duration_seconds": 600, "views": 5000, "age_days": 30},
        _slope_samples(-1),
        cfg(),
        6,
    )
    assert result.raw_slope < 0
    assert result.used_slope == 0
    assert result.slope_clamp_direction == "lower"
    assert not result.reliable
    assert "clamped_model_unreliable" in result.warnings


def test_excessive_raw_slope_is_clamped_and_unreliable():
    result, _ = score_target(
        {"duration_seconds": 600, "views": 5000, "age_days": 30},
        _slope_samples(2),
        cfg(),
        6,
    )
    assert result.raw_slope > 1.5
    assert result.used_slope == 1.5
    assert result.slope_clamp_direction == "upper"
    assert not result.reliable
    assert "clamped_model_unreliable" in result.warnings
