#!/usr/bin/env python3
"""E14 Gate 4 samples — the D12 MEASURED deliverable (stage entries
dated >= 2026-12-04): three ~20-second excerpts (beginning, middle,
end) at 960x540, 30 fps, ~60 s total, muxed with the sealed
narration master's matching windows. The scene_sample record
declares the file by SHA-256 with its resolution/fps/frames/
duration/episode duration and the three excerpt windows; the gate
probes the file against the declaration.

Windows (episode time) — RE-CUT 2026-12-04 (D12 cure; the first
cut's seal was refused: its middle window 226.012-246.012 did not
cover the episode midpoint and its end window ended at 645.045,
not at the episode end):
  beginning  ep 0.000-20.000      SegA frames 0-599 (as first cut)
  middle     ep 315.112-335.178   SegB frames 2936-3537 (602 fr):
             both edges snapped to cue boundaries — the start is
             E14_43's first frame = cue E14_059's start, the end
             is E14_45's last frame = cue E14_062's end — and the
             window covers the episode midpoint (325.775 s of
             651.55). No sentence is cut at either seam.
  end        ep 631.545-651.545   SegC frames 5884-6483 (600 fr):
             the segment's last 600 frames, ending at the episode
             end and including the silent EndCard (E14_76). No cue
             boundary falls inside the start range D12 leaves for
             this window (cue E14_116 spans 630.101-632.421), so
             the start edge is the frame-exact 631.545; the map
             below names the partial cue honestly. The narration
             master ends at 645.05; the window's remaining audio
             is silence (the EndCard is silent), padded in the cut.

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
CUES = ROOT / "runtime/e14/scenes/cues.json"
DATA = PILOT / "src/data.json"
FPS = 30

# (label, segment, first frame, last frame) — see docstring.
PLAN = [("beginning", "SegA", 0, 599),
        ("middle", "SegB", 2936, 3537),
        ("end", "SegC", 5884, 6483)]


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
    segs = {s["id"]: s for s in data["segments"]}
    cues = json.loads(CUES.read_text())["spans"]
    shots = {s["shot_id"]: s for s in shotlist["shots"]}

    resolved = []
    for name, seg_id, f0, f1 in PLAN:
        seg = segs[seg_id]
        t0 = seg["start"] + f0 / FPS
        t1 = seg["start"] + (f1 + 1) / FPS
        present = []
        for w in seg["shots"]:
            if w["from"] <= f1 and w["from"] + w["durFrames"] - 1 >= f0:
                present.append(w["shot"]["shot_id"])
        resolved.append((name, seg_id, f0, f1, t0, t1, present))

    # ---- excerpt map first (before any review exists) ----
    lines = ["# E14 samples — excerpt map (built from the sealed "
             "shotlist BEFORE any video review)",
             "",
             "Sample file: e14-samples.mp4 = three excerpts "
             "(beginning, middle, end) at 960x540, 30 fps, "
             "narration only (the music bed is mixed at Gate 5). "
             "A timed cold-review finding naming content absent "
             "from this map is rejected outright.", ""]
    offset = 0.0
    for name, seg_id, f0, f1, t0, t1, present in resolved:
        dur = (f1 - f0 + 1) / FPS
        lines.append(f"## {name}: sample {offset:.2f}-{offset + dur:.2f}s "
                     f"= episode {t0:.3f}-{t1:.3f}s ({seg_id} frames "
                     f"{f0}-{f1})")
        for sid in present:
            s = shots[sid]
            lines.append(f"- {sid} ({s['template']}) episode "
                         f"{s['start']:.2f}-{s['end']:.2f}s")
        for c in cues:
            if c["span_start"] < t1 - 1e-9 and c["span_end"] > t0 + 1e-9:
                whole = c["span_start"] >= t0 - 1 / FPS \
                    and c["span_end"] <= t1 + 1 / FPS
                overlap = min(c["span_end"], t1) \
                    - max(c["span_start"], t0)
                if whole:
                    tag = ""
                elif overlap < 1 / FPS:
                    tag = " (sub-frame edge touch only)"
                else:
                    tag = " (partial)"
                lines.append(f"  - cue {c['id']} episode "
                             f"{c['span_start']:.3f}-{c['span_end']:.3f}s"
                             + tag
                             + f": {c['text']}")
        lines.append("")
        offset += dur
    (WORK / "excerpt-map.md").write_text("\n".join(lines))
    print("excerpt map written", flush=True)

    parts = []
    for name, seg_id, f0, f1, t0, t1, present in resolved:
        dur = (f1 - f0 + 1) / FPS
        vid = WORK / f"sample-{name}-video.mp4"
        aud = WORK / f"sample-{name}-audio.wav"
        out = WORK / f"sample-{name}.mp4"
        if not vid.exists():
            run([str(REMOTION), "render", seg_id, str(vid),
                 "--frames", f"{f0}-{f1}", "--log", "error"], cwd=PILOT)
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}",
             "-i", str(NARRATION), "-af",
             f"apad=whole_dur={dur:.3f}", "-t", f"{dur:.3f}",
             "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le",
             str(aud)])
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
