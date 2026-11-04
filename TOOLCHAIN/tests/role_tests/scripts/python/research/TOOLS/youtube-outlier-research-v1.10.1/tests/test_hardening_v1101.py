"""Regression tests for the v1.10.1 audit fixes."""

import csv
import io
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from yt_outlier import cli
from yt_outlier.config import ConfigError, load_config
from yt_outlier.csvsafe import SafeDictWriter, neutralize
from yt_outlier.db import Database
from yt_outlier.pipeline import parse_duration
from yt_outlier.scoring import score_target, select_duration
from yt_outlier.tracking import track_run


def test_parse_duration_rejects_empty_components():
    assert parse_duration("PT10M") == 600
    assert parse_duration("P1DT1H") == 90000
    assert parse_duration("P") is None
    assert parse_duration("PT") is None
    assert parse_duration("P1DT") is None


def test_csv_formula_injection_is_neutralised():
    assert neutralize("=HYPERLINK(1)") == "'=HYPERLINK(1)"
    assert neutralize(" =HYPERLINK(1)") == "' =HYPERLINK(1)"
    assert neutralize("-5") == "-5"  # numbers stay numbers
    buf = io.StringIO()
    w = SafeDictWriter(buf, fieldnames=["t"])
    w.writeheader()
    w.writerow({"t": "@cmd"})
    assert "'@cmd" in buf.getvalue()


def test_zero_duration_target_is_skipped_without_division():
    result, selected = score_target({"duration_seconds": 0}, [], {}, 6)
    assert result.method == "invalid_target_duration"
    assert result.warnings == ["invalid_target_duration"]
    assert selected == []
    rows, method = select_duration([], 0, 6, {})
    assert rows == []
    assert method == "invalid_target_duration"


def _cfg(tmp_path, **patch):
    raw = yaml.safe_load(Path("config.example.yaml").read_text())
    raw["database_path"] = str(tmp_path / "t.db")
    for path, value in patch.items():
        section, key = path.split(".")
        raw[section][key] = value
    p = tmp_path / "c.yaml"
    p.write_text(yaml.safe_dump(raw, sort_keys=False))
    return p


@pytest.mark.parametrize(
    "patch",
    [
        {"search.results_per_page": 100},
        {"opportunity.outlier_score_cap": 1},
        {"baseline.max_uploads_to_scan": 0},
        {"filters.min_duration_minutes": 0},
    ],
)
def test_config_range_validation(tmp_path, patch):
    with pytest.raises(ConfigError):
        load_config(_cfg(tmp_path, **patch))


def test_both_example_configs_load_and_agree_on_slope_keys():
    a = load_config("config.example.yaml")
    b = load_config("config.ledger.example.yaml")
    for key in ("min_model_slope", "max_model_slope"):
        assert key in a["baseline"] and key in b["baseline"]
    assert a["quota"]["costs"]["search.list"] == b["quota"]["costs"]["search.list"] == 1
    assert a["quota"]["model"] == b["quota"]["model"] == "bucketed"


def test_summarize_command_exists_and_pause_cancel_validate(tmp_path):
    cfgp = _cfg(tmp_path)
    runner = CliRunner()
    assert "summarize" in runner.invoke(cli.app, ["--help"]).output
    res = runner.invoke(cli.app, ["pause", "99", "--config", str(cfgp)])
    assert res.exit_code != 0  # unknown run
    cfg = load_config(cfgp)
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    db.set_run(rid, status="completed")
    res = runner.invoke(cli.app, ["cancel", str(rid), "--config", str(cfgp)])
    assert res.exit_code != 0
    assert db.run(rid)["status"] == "completed"  # not overwritten


def test_doctor_does_not_create_database(tmp_path):
    from yt_outlier.workflow import doctor_report

    cfgp = _cfg(tmp_path)
    doctor_report(str(cfgp), offline=True)
    assert not (tmp_path / "t.db").exists()


class _API:
    def videos(self, ids, use_cache=False):
        return {"items": []}


def test_tracking_ignores_snapshots_minutes_apart(tmp_path):
    cfg = load_config(_cfg(tmp_path))
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    with db.tx() as con:
        con.execute(
            "INSERT INTO videos(video_id,title,url,first_seen_at,last_updated_at) VALUES('v','t','u','2026-01-01T00:00:00+00:00','2026-01-01T00:00:00+00:00')"
        )
        con.execute("INSERT INTO run_videos(run_id,video_id,state) VALUES(?,?,'qualified')", (rid, "v"))
        con.execute(
            "INSERT INTO scores(run_id,video_id,outlier_score,baseline_sample_size,score_method,score_reliable,computed_at) VALUES(?,?,5,8,'m',1,'2026-01-01T00:00:00+00:00')",
            (rid, "v"),
        )
        # three snapshots within 10 minutes: one real time point only
        for minute, views in ((0, 1000), (5, 1010), (10, 5000)):
            con.execute(
                "INSERT INTO video_snapshots(video_id,observed_at,views,likes,comments) VALUES('v',?,?,0,0)",
                (f"2026-01-01T00:{minute:02d}:00+00:00", views),
            )
    rows = track_run(db, _API(), cfg, rid)
    assert rows and rows[0]["snapshot_count_used"] == 1
    assert rows[0]["spike"] is False
