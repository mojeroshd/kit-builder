#!/usr/bin/env python3
"""Render the lab screening probe stills from the frozen pilot:
for every shot, three frames (start +12f, mid, final -13f, the
extract_stills convention) via the Remotion CLI's still command
on the segment compositions. Resumable: existing stills are
skipped — DELETE a shot's stills before re-rendering it.
Output: runtime/lab-screen/scenes/stills2/<shot_id>__<label>.png
The two pending-chart-template shots are absent from data.json
and are never rendered here.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path.home() / "workspace/studio-work"
PILOT = ROOT / "front-projects/lab-screen-2026-12/06_FROZEN_PILOT"
OUT = ROOT / "runtime/lab-screen/scenes/stills2"
REMOTION = PILOT / "node_modules/.bin/remotion"


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    data = json.loads((PILOT / "src/data.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    for seg in data["segments"]:
        for w in seg["shots"]:
            sid = w["shot"]["shot_id"]
            dur = w["durFrames"]
            probes = {"start": w["from"] + 12,
                      "mid": w["from"] + dur // 2,
                      "final": w["from"] + dur - 13}
            for label, frame in probes.items():
                dst = OUT / f"{sid}__{label}.png"
                if dst.exists() or (only and sid != only):
                    continue
                jobs.append((seg["id"], frame, dst))
    print(f"{len(jobs)} stills to render", flush=True)
    done = 0
    for seg_id, frame, dst in jobs:
        r = subprocess.run(
            [str(REMOTION), "still", seg_id, "--frame", str(frame),
             "--output", str(dst), "--log", "error"],
            cwd=PILOT, capture_output=True, text=True)
        if r.returncode != 0 or not dst.exists():
            print(f"FAIL {dst.name}: {r.stderr[-400:]}", flush=True)
            return 1
        done += 1
        if done % 25 == 0:
            print(f"{done}/{len(jobs)}", flush=True)
    print(f"done: {done} stills in {OUT}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
