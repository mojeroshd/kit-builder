#!/usr/bin/env python3
"""E13 Gate 4 samples: the seven high-risk shots rendered as MOTION
from the frozen pilot's segment compositions, muxed with the sealed
narration master's matching windows, concatenated into
e13-samples.mp4 plus a smaller review encode. Also writes the
excerpt map (sample time -> episode time -> shots present) BEFORE
any video cold review is read, per the joined-sample triage rule.

Shots (episode order; full shot each — behaviour is the point):
  E13_05 KineticStatement  SegA frames 1237-1368  ep 41.240-45.620
         (reframed newspaper front page, cold-review fix round)
  E13_09 NumberCard        SegA frames 2162-2595  ep 72.060-86.542
         (counter counts to $760,000,000 and holds)
  E13_20 MapShot           SegB frames 0-406      ep 191.384-204.964
         (path-less districts map, seed-drift camera)
  E13_33 AnimatedLineChart SegB frames 3972-4247  ep 323.788-332.988
         (Series A draw-on + held final, 2.76 s hold)
  E13_35 QuoteCard         SegB frames 4414-4854  ep 338.528-353.208
         (the episode's one quote card, asset-less)
  E13_45 AnimatedLineChart SegC frames 1455-1803  ep 438.124-449.743
         (Series B draw-on + revaluation break + held final, 3.49 s)
  E13_53 PhotoFull         SegC frames 3241-3303  ep 497.663-499.744
         (Fort Knox hero window, ~2.1 s)
Total: 2102 frames = 70.07 s.

Audio: narration ONLY. The samples carry the sealed narration master
(runtime/e13/voice/narration_master.wav, sha256 c813ef59…); the music
bed is scored and mixed at the full-render stage, not at sample time.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path.home() / "workspace/studio-work"
PILOT = ROOT / "front-projects/e13-eo-6102/06_FROZEN_PILOT"
WORK = ROOT / "runtime/e13/scenes/sample"
WORK.mkdir(parents=True, exist_ok=True)
REMOTION = PILOT / "node_modules/.bin/remotion"
NARRATION = ROOT / "runtime/e13/voice/narration_master.wav"
SHOTLIST = ROOT / "kit-wt-e13/docs/ledger/task/e13-eo-6102/shotlist.json"
FPS = 30

# (name, shot_id, segment, first_frame, last_frame) — frames are
# segment-local, from the frozen pilot's src/data.json.
EXCERPTS = [
    ("s05-newspaper", "E13_05", "SegA", 1237, 1368),
    ("s09-numbercard", "E13_09", "SegA", 2162, 2595),
    ("s20-mapshot", "E13_20", "SegB", 0, 406),
    ("s33-chart-price", "E13_33", "SegB", 3972, 4247),
    ("s35-quotecard", "E13_35", "SegB", 4414, 4854),
    ("s45-chart-stock", "E13_45", "SegC", 1455, 1803),
    ("s53-fortknox", "E13_53", "SegC", 3241, 3303),
]


def run(cmd, **kw):
    subprocess.run(cmd, check=True, capture_output=True, text=True,
                   stdin=subprocess.DEVNULL, **kw)


def main():
    if not NARRATION.exists():
        raise SystemExit("narration_master.wav missing")
    shotlist = json.loads(SHOTLIST.read_text())
    digest = hashlib.sha256(NARRATION.read_bytes()).hexdigest()
    if digest != shotlist["master_sha256"]:
        raise SystemExit(f"narration master sha mismatch: {digest} != "
                         f"{shotlist['master_sha256']}")
    shots = {s["shot_id"]: s for s in shotlist["shots"]}

    # ---- excerpt map first (before any review exists) ----
    lines = ["# E13 samples — excerpt map (built from the sealed shotlist BEFORE any video review)",
             "",
             "Sample file: e13-samples.mp4 = the seven high-risk shots in episode order, "
             "each shown whole. A timed cold-review finding naming content absent from "
             "this map is rejected outright.", ""]
    offset = 0.0
    plan = []
    for name, sid, seg, f0, f1 in EXCERPTS:
        s = shots[sid]
        dur = (f1 - f0 + 1) / FPS
        lines.append(f"## {sid} ({s['template']}): sample {offset:.2f}-{offset + dur:.2f}s "
                     f"= episode {s['start']:.2f}-{s['end']:.2f}s")
        lines.append(f"- sample {offset:6.2f}-{offset + dur:6.2f}s :: {sid} ({s['template']}) "
                     f"episode {s['start']:.2f}-{s['end']:.2f}s, {seg} frames {f0}-{f1}")
        lines.append("")
        plan.append((name, sid, seg, f0, f1, s["start"], dur))
        offset += dur
    (WORK / "excerpt-map.md").write_text("\n".join(lines))
    print(f"excerpt map written; total {offset:.2f}s", flush=True)

    parts = []
    for name, sid, seg, f0, f1, t0, dur in plan:
        vid = WORK / f"sample-{name}-video.mp4"
        aud = WORK / f"sample-{name}-audio.wav"
        out = WORK / f"sample-{name}.mp4"
        if not vid.exists():
            run([str(REMOTION), "render", seg, str(vid),
                 "--frames", f"{f0}-{f1}", "--log", "error"], cwd=PILOT)
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0}", "-t", f"{dur}",
             "-i", str(NARRATION), "-ac", "1", "-ar", "48000",
             "-c:a", "pcm_s16le", str(aud)])
        run(["ffmpeg", "-y", "-v", "error", "-i", str(vid), "-i", str(aud),
             "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
             "-b:a", "160k", "-shortest", str(out)])
        parts.append(out)
        print(name, sid, "done", flush=True)

    concat = WORK / "concat.txt"
    concat.write_text("".join(f"file '{p}'\n" for p in parts))
    samples = WORK / "e13-samples.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(concat), "-c", "copy", str(samples)])
    review = WORK / "e13-samples-review.mp4"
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
