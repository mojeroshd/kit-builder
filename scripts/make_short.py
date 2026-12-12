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
import json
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
    # Crop to 9:16 without stretch: crop the long axis
    # whichever it is, then scale to 1080x1920.
    vf = ("crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',"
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
    # Probe the OUTPUT (red-team: requested duration was
    # trusted; 2s/empty/silent Shorts exited 0).
    err = probe_short(out)
    if err:
        print(f"short refused: {err}", file=sys.stderr)
        out.unlink(missing_ok=True)
        return 2
    print(f"short -> {out} ({out.stat().st_size} bytes)")
    return 0


def probe_short(path):
    """None if path is a real 25-40s 1080x1920 Short
    with audio; else the refusal reason."""
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format",
         "json", "-show_format", "-show_streams",
         str(path)], capture_output=True, text=True)
    if r.returncode != 0:
        return "ffprobe cannot read output"
    try:
        doc = json.loads(r.stdout)
    except ValueError:
        return "ffprobe output unreadable"
    streams = doc.get("streams") or []
    video = [s for s in streams
             if s.get("codec_type") == "video"]
    audio = [s for s in streams
             if s.get("codec_type") == "audio"]
    if not video:
        return "no video stream (empty output)"
    if not audio:
        return "no audio stream"
    v = video[0]
    if (v.get("width"), v.get("height")) != (1080, 1920):
        return (f"dimensions {v.get('width')}x"
                f"{v.get('height')}, not 1080x1920")
    try:
        dur = float((doc.get("format") or {})
                    .get("duration"))
    except (TypeError, ValueError):
        return "no duration in output"
    if not 25 <= dur <= 40.5:
        return f"output duration {dur:.1f}s outside 25-40s"
    return None


if __name__ == "__main__":
    raise SystemExit(main())
