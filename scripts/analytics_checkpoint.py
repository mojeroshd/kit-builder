#!/usr/bin/env python3
"""Read-only YouTube Analytics pull for a day-7/14/30 checkpoint; records the scope blocker plainly if refused."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt_revival as R


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video-id", required=True)
    ap.add_argument("--checkpoint-day", type=int, required=True, choices=[7, 14, 30])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    try:
        doc = R.analytics_entry(a.video_id, Path(a.out), a.checkpoint_day)
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(doc, indent=2, ensure_ascii=False)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
