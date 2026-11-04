import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import typer
import yaml
from typer.testing import CliRunner

from yt_outlier import cli
from yt_outlier.config import load_config
from yt_outlier.db import Database, now_iso
from yt_outlier.workflow import archive_run, doctor_report


def make_config(tmp_path):
    raw = yaml.safe_load(Path("config.example.yaml").read_text())
    raw["database_path"] = str(tmp_path / "tool.db")
    raw["export"]["directory"] = str(tmp_path / "exports")
    raw["queries"] = ["finance"]
    raw["search"].update(
        {"orders": ["relevance"], "duration_passes": ["medium"], "pages_per_query": 1}
    )
    p = tmp_path / "config.yaml"
    p.write_text(yaml.safe_dump(raw, sort_keys=False))
    return p


def iso(days):
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def item(vid, days, views):
    return {
        "id": vid,
        "snippet": {
            "title": vid,
            "description": "Detailed English finance education for investors.",
            "channelId": "c",
            "publishedAt": iso(days),
            "defaultAudioLanguage": "en",
            "liveBroadcastContent": "none",
        },
        "contentDetails": {"duration": "PT10M"},
        "statistics": {"viewCount": str(views)},
    }


class FakeAPI:
    def __init__(self, db, cfg):
        self.stats = {"api_requests": 0, "cache_hits": 0}
        self.all = {"target": item("target", 10, 20000)}
        for i, d in enumerate([20, 30, 45, 70, 100, 160, 220]):
            self.all[f"b{i}"] = item(f"b{i}", d, d * 100)

    def search(self, **kw):
        return {
            "items": [
                {"id": {"videoId": "target"}, "snippet": self.all["target"]["snippet"]}
            ]
        }

    def videos(self, ids):
        return {"items": [self.all[x] for x in ids if x in self.all], "_skipped": []}

    def channels(self, ids):
        return {
            "items": [
                {
                    "id": "c",
                    "snippet": {"title": "Channel"},
                    "statistics": {
                        "subscriberCount": "10000",
                        "hiddenSubscriberCount": False,
                    },
                    "contentDetails": {"relatedPlaylists": {"uploads": "up"}},
                }
            ]
        }

    def playlist_items(self, *a, **k):
        return {"items": [{"contentDetails": {"videoId": x}} for x in self.all]}


def test_one_command_research_creates_one_run_and_all_outputs(tmp_path, monkeypatch):
    config = make_config(tmp_path)
    monkeypatch.setenv("YOUTUBE_API_KEY", "secret")
    monkeypatch.setattr(cli, "YouTubeAPI", FakeAPI)
    result = CliRunner().invoke(
        cli.app,
        [
            "research",
            "--config",
            str(config),
            "--yes",
            "--expected-videos",
            "0",
            "--baseline-candidates",
            "0",
        ],
    )
    assert result.exit_code == 0, result.output
    db = Database(str(tmp_path / "tool.db"))
    db.init()
    with db.connect() as con:
        runs = con.execute("SELECT id,status FROM runs").fetchall()
        quota_rows = con.execute("SELECT COUNT(*) FROM quota_usage").fetchone()[0]
    assert len(runs) == 1 and runs[0]["status"] == "completed" and quota_rows == 0
    out = tmp_path / "exports" / f"run_{runs[0]['id']}"
    assert {p.name for p in out.iterdir()} >= {
        "youtube_outliers_run_1.csv",
        "youtube_outliers_run_1.json",
        "research_summary.md",
        "research_summary.json",
    }


def test_concurrent_lock_is_rejected_and_stale_lock_replaced(tmp_path):
    db = Database(str(tmp_path / "lock.db"))
    db.init()
    db.acquire_lock("p", None, 120)
    with pytest.raises(RuntimeError, match="Another research run"):
        db.acquire_lock("p", None, 120)
    with db.tx() as con:
        con.execute("UPDATE run_locks SET heartbeat_at='2000-01-01T00:00:00+00:00'")
    db.acquire_lock("p", 7, 1)
    assert db.active_locks()[0]["run_id"] == 7
    db.release_lock()


def test_archive_must_verify_before_cleanup_then_cleans_safely(tmp_path, monkeypatch):
    config = make_config(tmp_path)
    cfg = load_config(config)
    db = Database(cfg["database_path"])
    db.init()
    rid = db.create_run(cfg)
    db.set_run(rid, status="completed", stage="completed")
    original = zipfile.ZipFile.testzip
    monkeypatch.setattr(zipfile.ZipFile, "testzip", lambda self: "bad.txt")
    with pytest.raises(RuntimeError, match="verification failed"):
        archive_run(db, rid, cfg, True)
    assert db.run(rid) is not None
    monkeypatch.setattr(zipfile.ZipFile, "testzip", original)
    result = archive_run(db, rid, cfg, True)
    assert (
        result["verified"]
        and result["cleanup"]
        and Path(result["archive_path"]).exists()
        and db.run(rid) is None
    )
    with zipfile.ZipFile(result["archive_path"]) as z:
        assert z.testzip() is None


def test_doctor_success_and_duplicate_yaml_failure(tmp_path, monkeypatch):
    config = make_config(tmp_path)
    monkeypatch.setenv("YOUTUBE_API_KEY", "secret")
    report, blocking = doctor_report(str(config), offline=True)
    assert blocking == 0 and report["api_profile"] == "personal-youtube-project"
    bad = tmp_path / "bad.yaml"
    bad.write_text("database_path: a\ndatabase_path: b\n")
    report, blocking = doctor_report(str(bad), offline=True)
    assert blocking > 0 and any(
        "Duplicate YAML key" in c["detail"] for c in report["checks"]
    )


def test_cache_expiry_eviction_and_compaction(tmp_path):
    db = Database(str(tmp_path / "cache.db"))
    db.init()
    t = now_iso()
    with db.tx() as con:
        con.execute(
            "INSERT INTO api_cache VALUES('expired','videos','{}',?,?,'2000-01-01T00:00:00+00:00')",
            ("x" * 200000, t),
        )
        con.execute(
            "INSERT INTO api_cache VALUES('fresh','videos','{}',?,?,?)",
            ("y" * 200000, t, "2999-01-01T00:00:00+00:00"),
        )
    stats = db.maintain_cache({"delete_expired_cache": True, "max_cache_mb": 0.1})
    db.reclaim_space(full=True)
    assert (
        stats["deleted_expired"] == 1
        and stats["deleted_evicted"] >= 1
        and stats["after"]["item_count"] == 0
    )
    with db.connect() as con:
        assert con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert con.execute("PRAGMA freelist_count").fetchone()[0] == 0


def test_server_exhaustion_blocks_dry_run_doctor_and_research(tmp_path, monkeypatch):
    config = make_config(tmp_path)
    cfg = load_config(config)
    db = Database(cfg["database_path"])
    db.init()
    monkeypatch.setenv("YOUTUBE_API_KEY", "secret")
    from yt_outlier.quota import expected_reset_time
    from yt_outlier.workflow import quota_estimate_with_usage

    db.record_server_quota_exhaustion(
        cfg["api_profile"],
        "search",
        "search.list",
        429,
        ["rateLimitExceeded"],
        "Search Queries per day quota exceeded",
        expected_reset_time(),
    )
    estimate = quota_estimate_with_usage(db, cfg, 0, 0)
    assert (
        estimate["available_search_calls_after_usage"] == 0
        and not estimate["can_safely_complete"]
        and estimate["server_exhausted_buckets"][0]["bucket"] == "search"
    )
    report, blocking = doctor_report(str(config), offline=True)
    assert blocking > 0 and any(
        c["check"] == "Quota state" and not c["ok"] for c in report["checks"]
    )
    result = CliRunner().invoke(
        cli.app,
        [
            "research",
            "--config",
            str(config),
            "--yes",
            "--expected-videos",
            "0",
            "--baseline-candidates",
            "0",
        ],
    )
    assert result.exit_code != 0 and "SERVER EXHAUSTED: search bucket" in result.output
    with db.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM runs").fetchone()[0] == 0


def test_quota_guard_prints_exact_resume_command_and_pauses_run(tmp_path, capsys):
    db = Database(str(tmp_path / "guard.db"))
    db.init()
    rid = db.create_run({"api_profile": "legacy-default"})
    from yt_outlier.api import QuotaBudgetExceeded

    def fail():
        raise QuotaBudgetExceeded(
            "Server quota exhausted", "search", "2026-10-03T00:00:00-07:00", True
        )

    with pytest.raises(typer.Exit):
        cli.quota_guard(db, rid, fail, r"C:\Users\Me\config.yaml")
    text = capsys.readouterr().err
    assert (
        f'yt-outlier research --config "C:\\Users\\Me\\config.yaml" --resume {rid}'
        in text
    )
    assert db.run(rid)["status"] == "quota_paused"
