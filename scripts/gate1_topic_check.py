#!/usr/bin/env python3
"""Gate-1 topic-check for ONE candidate on the yt_outlier quota transport (3 searches + stats). Evidence: docs/PER-VIDEO-CHECKLIST.md."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt_revival as R


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--topic", required=True)
    ap.add_argument("--query", required=True, help="exact target query")
    ap.add_argument("--match", required=True, help="on-topic terms, e.g. 'greenback'")
    ap.add_argument("--exclude", default="")
    ap.add_argument("--days", type=int, default=180)
    ap.add_argument("--out", required=True)
    ap.add_argument("--state-dir")
    a = ap.parse_args()
    try:
        doc = R.topic_check_entry(a.topic, a.query, a.match, Path(a.out), a.exclude, a.days, a.state_dir)
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(doc, indent=2, ensure_ascii=False)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
