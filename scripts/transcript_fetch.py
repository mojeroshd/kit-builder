#!/usr/bin/env python3
"""Competitor transcript into packet/transcripts/ + typed SHA-256 manifest: yt-dlp -> Innertube/timedtext -> owner file."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt_revival as R


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video-id", required=True)
    ap.add_argument("--packet", required=True)
    ap.add_argument("--owner-file")
    a = ap.parse_args()
    try:
        doc = R.transcript_entry(a.video_id, Path(a.packet), Path(a.owner_file) if a.owner_file else None)
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(doc, indent=2, ensure_ascii=False)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
