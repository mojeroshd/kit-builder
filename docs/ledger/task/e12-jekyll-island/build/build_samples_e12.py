#!/usr/bin/env python3
"""E12 Gate 4 samples: three 20 s excerpts (begin / middle / end)
rendered from the frozen pilot's segment compositions, muxed with
the mastered mix's matching windows, concatenated into
e12-samples.mp4 plus a smaller review encode. Also writes the
excerpt map (sample time -> episode time -> shots present) BEFORE
any video cold review is read, per the joined-sample triage rule.

Windows (episode time):
  begin  0.00-20.00    SegA frames 0-599
  middle 230.10-250.10 SegB frames 999-1599 (BarChart draw + hold)
  end    577.62-597.62 SegC frames 5412-6011 (Echo close + EndCard)
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path.home() / "workspace/studio-work"
PILOT = ROOT / "front-projects/e12-jekyll-island/06_FROZEN_PILOT"
WORK = ROOT / "runtime/e12/scenes/sample"
WORK.mkdir(parents=True, exist_ok=True)
REMOTION = PILOT / "node_modules/.bin/remotion"
MIX = ROOT / "runtime/e12/scenes/audio-work/mix-mastered.wav"
SHOTLIST = ROOT / "kit-wt-e12/docs/ledger/task/e12-jekyll-island/shotlist.json"

EXCERPTS = [
    ("begin", "SegA", 0, 599, 0.00),
    ("middle", "SegB", 999, 1599, 230.10),
    ("end", "SegC", 5412, 6011, 577.62),
]
DUR = 20.0


def run(cmd, **kw):
    subprocess.run(cmd, check=True, capture_output=True, text=True,
                   stdin=subprocess.DEVNULL, **kw)


def main():
    if not MIX.exists():
        raise SystemExit("mix-mastered.wav missing — run build_audio_e12.py first")
    shots = json.loads(SHOTLIST.read_text())["shots"]

    # ---- excerpt map first (before any review exists) ----
    lines = ["# E12 samples — excerpt map (built from the sealed shotlist BEFORE any video review)",
             "", "Sample file: e12-samples.mp4 = begin (0:00-0:20) + middle (0:20-0:40) + end (0:40-1:00).",
             "A timed cold-review finding naming content absent from this map is rejected outright.", ""]
    offset = 0.0
    for name, seg, f0, f1, t0 in EXCERPTS:
        t1 = t0 + DUR
        lines.append(f"## {name}: sample {offset:.1f}-{offset + DUR:.1f}s = episode {t0:.2f}-{t1:.2f}s")
        for s in shots:
            if s["end"] > t0 and s["start"] < t1:
                a = max(s["start"], t0) - t0 + offset
                b = min(s["end"], t1) - t0 + offset
                lines.append(f"- sample {a:5.2f}-{b:5.2f}s :: {s['shot_id']} ({s['template']}) "
                             f"episode {s['start']:.2f}-{s['end']:.2f}s")
        lines.append("")
        offset += DUR
    (ROOT / "runtime/e12/cold-review/excerpt-map.md").write_text("\n".join(lines))
    print("excerpt map written", flush=True)

    parts = []
    for name, seg, f0, f1, t0 in EXCERPTS:
        vid = WORK / f"sample-{name}-video.mp4"
        aud = WORK / f"sample-{name}-audio.wav"
        out = WORK / f"sample-{name}.mp4"
        if not vid.exists():
            run([str(REMOTION), "render", seg, str(vid),
                 "--frames", f"{f0}-{f1}", "--log", "error"], cwd=PILOT)
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0}", "-t", f"{DUR}",
             "-i", str(MIX), "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(aud)])
        run(["ffmpeg", "-y", "-v", "error", "-i", str(vid), "-i", str(aud),
             "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
             "-b:a", "160k", "-shortest", str(out)])
        parts.append(out)
        print(name, "done", flush=True)

    concat = WORK / "concat.txt"
    concat.write_text("".join(f"file '{p}'\n" for p in parts))
    samples = WORK / "e12-samples.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(concat), "-c", "copy", str(samples)])
    review = WORK / "e12-samples-review.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(samples),
         "-c:v", "libx264", "-crf", "28", "-preset", "medium",
         "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(review)])
    for p in (samples, review):
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration,size", "-of", "csv=p=0", str(p)],
                           capture_output=True, text=True).stdout.strip()
        print(p.name, d, flush=True)
    print("SAMPLES DONE", flush=True)


if __name__ == "__main__":
    sys.exit(main())
