#!/usr/bin/env python3
"""Standing comment-mining route: top comments for one video via commentThreads.list (1 quota unit). See docs/CAPABILITIES.md."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt_revival as R


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video-id", required=True)
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--out", required=True)
    ap.add_argument("--state-dir")
    a = ap.parse_args()
    try:
        doc = R.comments_entry(a.video_id, Path(a.out), a.limit, a.state_dir)
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(doc, indent=2, ensure_ascii=False)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
