#!/usr/bin/env python3
"""E14 Gate 4 samples — the D12 MEASURED deliverable (stage entries
dated >= 2026-12-04): three 20-second excerpts (beginning, middle,
end) at 960x540, 30 fps, 60 s total, muxed with the sealed
narration master's matching windows. The scene_sample record
declares the file by SHA-256 with its resolution/fps/frames/
duration/episode duration and the three excerpt windows; the gate
probes the file against the declaration.

Windows (episode time):
  beginning  0.00-20.00        SegA frames 0-599
  middle     centred on CHART A (S34 DualLineChart2, ep
             221.905-250.117): a 600-frame window centred on the
             shot's segment placement
  end        the last 600 content frames, ending at S75's end
             (ep 645.05; the EndCard is not sampled)

The excerpt map is written BEFORE any review is read (the
joined-sample triage rule). Audio: narration ONLY — the music bed
is mixed at the full-render stage (E13 precedent).
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path.home() / "workspace/studio-work"
PILOT = ROOT / "front-projects/e14-panic-1893/06_FROZEN_PILOT"
WORK = ROOT / "runtime/e14/samples"
WORK.mkdir(parents=True, exist_ok=True)
REMOTION = PILOT / "node_modules/.bin/remotion"
NARRATION = ROOT / "runtime/e14/voice/narration_master.wav"
SHOTLIST = ROOT / "kit-wt-e14/docs/ledger/task/e14-panic-1893/shotlist.json"
DATA = PILOT / "src/data.json"
FPS = 30
WIN = 600  # frames per excerpt


def run(cmd, **kw):
    subprocess.run(cmd, check=True, capture_output=True, text=True,
                   stdin=subprocess.DEVNULL, **kw)


def main():
    shotlist = json.loads(SHOTLIST.read_text())
    digest = hashlib.sha256(NARRATION.read_bytes()).hexdigest()
    if digest != shotlist["master_sha256"]:
        raise SystemExit(f"narration master sha mismatch: {digest} != "
                         f"{shotlist['master_sha256']}")
    data = json.loads(DATA.read_text())
    shots = {s["shot_id"]: s for s in shotlist["shots"]}
    place = {}   # shot_id -> (seg_id, seg_start, from, durFrames)
    for seg in data["segments"]:
        for w in seg["shots"]:
            place[w["shot"]["shot_id"]] = (seg["id"], seg["start"],
                                            w["from"], w["durFrames"])

    def window_for(shot_id, mode):
        seg_id, seg_start, frm, dur = place[shot_id]
        if mode == "centre":
            f0 = frm + max(0, (dur - WIN) // 2)
        elif mode == "end":
            f0 = frm + dur - WIN
        else:
            raise ValueError(mode)
        return seg_id, seg_start, f0, f0 + WIN - 1

    plan = [("beginning", "SegA", 0.0, 0, WIN - 1)]
    seg_id, seg_start, f0, f1 = window_for("E14_35", "centre")
    plan.append(("middle", seg_id, seg_start, f0, f1))
    seg_id, seg_start, f0, f1 = window_for("E14_75", "end")
    plan.append(("end", seg_id, seg_start, f0, f1))

    # ---- excerpt map first (before any review exists) ----
    lines = ["# E14 samples — excerpt map (built from the sealed "
             "shotlist BEFORE any video review)",
             "",
             "Sample file: e14-samples.mp4 = three 20 s excerpts "
             "(beginning, middle, end) at 960x540, 30 fps, 60 s "
             "total, narration only (the music bed is mixed at "
             "Gate 5). A timed cold-review finding naming content "
             "absent from this map is rejected outright.", ""]
    offset = 0.0
    resolved = []
    for name, seg_id, seg_start, f0, f1 in plan:
        t0 = seg_start + f0 / FPS
        t1 = seg_start + (f1 + 1) / FPS
        present = [s for s in shotlist["shots"]
                   if s["start"] < t1 - 1e-9 and s["end"] > t0 + 1e-9]
        lines.append(f"## {name}: sample {offset:.2f}-{offset + 20:.2f}s "
                     f"= episode {t0:.3f}-{t1:.3f}s ({seg_id} frames "
                     f"{f0}-{f1})")
        for s in present:
            lines.append(f"- {s['shot_id']} ({s['template']}) episode "
                         f"{s['start']:.2f}-{s['end']:.2f}s")
        lines.append("")
        resolved.append((name, seg_id, t0, f0, f1))
        offset += 20.0
    (WORK / "excerpt-map.md").write_text("\n".join(lines))
    print("excerpt map written", flush=True)

    parts = []
    for name, seg_id, t0, f0, f1 in resolved:
        vid = WORK / f"sample-{name}-video.mp4"
        aud = WORK / f"sample-{name}-audio.wav"
        out = WORK / f"sample-{name}.mp4"
        if not vid.exists():
            run([str(REMOTION), "render", seg_id, str(vid),
                 "--frames", f"{f0}-{f1}", "--log", "error"], cwd=PILOT)
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}",
             "-t", "20.0", "-i", str(NARRATION), "-ac", "1",
             "-ar", "48000", "-c:a", "pcm_s16le", str(aud)])
        run(["ffmpeg", "-y", "-v", "error", "-i", str(vid),
             "-i", str(aud), "-map", "0:v:0", "-map", "1:a:0",
             "-vf", "scale=960:540", "-c:v", "libx264", "-crf", "20",
             "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
             "-movflags", "+faststart", str(out)])
        parts.append(out)
        print(name, "done", flush=True)

    concat = WORK / "concat.txt"
    concat.write_text("".join(f"file '{p}'\n" for p in parts))
    samples = WORK / "e14-samples.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(concat), "-c", "copy", str(samples)])
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate,nb_frames",
         "-show_entries", "format=duration,size", "-of", "json",
         str(samples)], capture_output=True, text=True).stdout
    print(probe, flush=True)
    print("sha256:", hashlib.sha256(samples.read_bytes()).hexdigest(),
          "size:", samples.stat().st_size, flush=True)
    print("SAMPLES DONE", flush=True)


if __name__ == "__main__":
    sys.exit(main())
