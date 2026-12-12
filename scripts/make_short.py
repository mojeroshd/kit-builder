#!/usr/bin/env python3
"""Cut one vertical Short (1080x1920, 25-40s) from a film.

Owner Shorts rule (2026-12-10): daily Short, hook in the
first two seconds, no CTA ending. This is the producer the
upload lane (`youtube_upload.py shorts`) was missing: it
takes the exact film bytes, a start offset at the hook, and
writes a center-cropped 9:16 MP4. Captions stay a Studio
step (related video + location have no API either).
"""
import argparse
import subprocess
import sys
from pathlib import Path


def build_command(src, out, start, duration):
    if not 25 <= duration <= 40:
        raise ValueError(
            f"Short duration {duration}s outside 25-40s "
            "(owner Shorts rule)")
    if start < 0:
        raise ValueError("start offset must be >= 0")
    # Center-crop to 9:16, scale to 1080x1920, keep audio.
    vf = ("crop='min(iw,ih*9/16)':ih,"
          "scale=1080:1920:flags=lanczos,setsar=1")
    return ["ffmpeg", "-y", "-ss", str(start), "-i", str(src),
            "-t", str(duration), "-vf", vf,
            "-c:v", "libx264", "-preset", "medium",
            "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", str(out)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("film", help="source film (exact bytes)")
    ap.add_argument("out", help="output Short .mp4")
    ap.add_argument("--start", type=float, required=True,
                    help="hook start offset in seconds")
    ap.add_argument("--duration", type=float, default=35.0,
                    help="25-40 seconds (default 35)")
    a = ap.parse_args(argv)
    src, out = Path(a.film), Path(a.out)
    if not src.is_file():
        print(f"film not found: {src}", file=sys.stderr)
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        cmd = build_command(src, out, a.start, a.duration)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    proc = subprocess.run(cmd, capture_output=True,
                          text=True)
    if proc.returncode != 0:
        print(proc.stderr[-2000:], file=sys.stderr)
        return proc.returncode
    print(f"short -> {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
