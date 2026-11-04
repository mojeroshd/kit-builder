"""Audit-1 B4: shipped profiles must not carry dropped channel directions."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
DROPPED = ["court case", "lawsuit", "supreme court", "ai compan", "tech compan", "luxury",
           "salary", "net worth", "ranked", "billionaire", "supply chain", "logistics",
           "cyber", "hack", "corporate fraud", "company collapse", "explained like you're 5",
           "visualized", "data visualization", "housing market", "stock market"]


def _queries(p):
    return [q.lower() for q in (yaml.safe_load(p.read_text(encoding="utf-8")).get("queries") or [])]


def test_shipped_profiles_avoid_dropped_directions():
    for name in ["config.example.yaml", "config.ledger.example.yaml"]:
        for q in _queries(ROOT / name):
            hits = [d for d in DROPPED if d in q]
            assert not hits, f"{name}: query {q!r} hits dropped direction {hits}"


def test_no_live_default_config_shipped():
    # CLI default is config.yaml; it must not silently point at a retired profile.
    assert not (ROOT / "config.yaml").exists() or "RETIRED" not in (ROOT / "config.yaml").read_text(encoding="utf-8")
    for p in (ROOT / "archive" / "configs").glob("*.yaml"):
        assert p.read_text(encoding="utf-8").startswith("# RETIRED"), p
