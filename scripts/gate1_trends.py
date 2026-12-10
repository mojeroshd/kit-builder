#!/usr/bin/env python3
"""Google Trends direction for a query via the direct endpoint (no key); dated Gate-1 demand evidence."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt_revival as R


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--query", required=True)
    ap.add_argument("--geo", default="US")
    ap.add_argument("--timeframe", default="today 5-y")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    try:
        doc = R.trends_entry(a.query, Path(a.out), a.geo, a.timeframe)
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(doc, indent=2, ensure_ascii=False)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
