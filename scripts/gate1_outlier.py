#!/usr/bin/env python3
"""Discovery + outlier scoring for one query (1 search + videos + channels on the quota transport)."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt_revival as R


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--query", required=True)
    ap.add_argument("--max-results", type=int, default=25)
    ap.add_argument("--out", required=True)
    ap.add_argument("--state-dir")
    a = ap.parse_args()
    try:
        doc = R.outlier_entry(a.query, Path(a.out), a.max_results, a.state_dir)
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(doc, indent=2, ensure_ascii=False)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
