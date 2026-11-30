#!/usr/bin/env python3
"""Extract per-shot probe stills from rendered segment/chunk mp4s.

Adapted from E9's extractor: for every shot, three frames selected
BY FRAME NUMBER (select='eq(n,...)'), named <shot_id>__<label>.png —
start (+12f), mid, final (-13f). Works on whole segments (SegX.mp4)
or on frame-range chunks (SegX-<a>-<b>.mp4).

Usage: extract_stills.py <mp4-dir> <out-dir>
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PILOT = Path.home() / "workspace/studio-work/front-projects/e12-jekyll-island/06_FROZEN_PILOT"


def main():
    src_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    chunks = {}  # (seg_id, a, b) -> path
    for p in sorted(src_dir.glob("*.mp4")):
        m = re.match(r"(Seg\w+)-(\d+)-(\d+)\.mp4", p.name)
        if m:
            chunks[(m.group(1), int(m.group(2)), int(m.group(3)))] = p
            continue
        m = re.match(r"(Seg\w+)\.mp4", p.name)
        if m:
            import subprocess as sp
            n = sp.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-count_frames", "-show_entries", "stream=nb_read_frames",
                        "-of", "csv=p=0", str(p)], capture_output=True, text=True)
            chunks[(m.group(1), 0, int(n.stdout.strip()))] = p
    if not chunks:
        print("no segments/chunks in", src_dir)
        return 1

    data = json.loads((PILOT / "src/data.json").read_text())
    by_chunk = {}
    missing = {}
    for seg in data["segments"]:
        for w in seg["shots"]:
            sid = w["shot"]["shot_id"]
            dur = w["durFrames"]
            probes = {"start": w["from"] + 12, "mid": w["from"] + dur // 2,
                      "final": w["from"] + dur - 13}
            for label, local in probes.items():
                hit = None
                for (csid, a, b), p in chunks.items():
                    if csid == seg["id"] and a <= local < b:
                        hit = (p, local - a)
                        break
                if hit is None:
                    missing.setdefault(sid, []).append(label)
                    continue
                by_chunk.setdefault(hit[0], []).append((hit[1], f"{sid}__{label}.png"))

    out_dir.mkdir(parents=True, exist_ok=True)
    n = 0
    for src, probes in sorted(by_chunk.items()):
        probes.sort()
        sel = "+".join(f"eq(n,{f})" for f, _ in probes)
        with tempfile.TemporaryDirectory(dir="/tmp") as td:
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(src),
                 "-vf", f"select='{sel}'", "-vsync", "0",
                 str(Path(td) / "p%03d.png")],
                check=True, stdin=subprocess.DEVNULL)
            files = sorted(Path(td).glob("p*.png"))
            if len(files) != len(probes):
                print(f"WARNING {src.name}: got {len(files)} frames for {len(probes)} probes")
            for (frame, name), f in zip(probes, files):
                subprocess.run(["cp", str(f), str(out_dir / name)], check=True)
                n += 1
    print(f"extracted {n} stills")
    if missing:
        print("MISSING probes:", json.dumps(missing, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
