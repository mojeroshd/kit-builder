#!/usr/bin/env python3
"""FROZEN FORMAT — determinism spot-check at the join
(stability build, 2026-11-24; shora #4 item 5; extraction and
probe-frame fix, post-E8 fix build, 2026-11-24).

The preflight stills and the full render are produced by the
same library in different processes, possibly on different
machines. If they disagree, something in the pipeline is not
deterministic — a font that loaded in one process and not the
other (the E7 SegD fallback case), a different library sync, a
different asset. That is an INFRASTRUCTURE bug, never a
creative difference, and it fails the join.

For every probe in the preflight record (each shot's key
still), extract the frame the still actually shows from the
joined segment files (segments.json, as render_chunks.py
writes it) and compare with the golden_diff metric: a pixel
counts as changed when its max channel delta exceeds 8; a
probe fails when more than --threshold-pct (default 0.5%) of
its pixels changed. When the extracted frame's size differs
from the still's (the E8 run compared 1080p segments against
960x540 proxy stills), the frame is downscaled to the still's
size with PIL LANCZOS before comparison — the proven E8
corrected measurement did exactly this.

EXTRACTION — frame NUMBER, never timestamp seeking.
The shipped checker extracted with `ffmpeg -ss <t>`; on
edit-list-carrying MP4s under ffmpeg 8.1.2 that lands on
WRONG frames (E8 full-render record, determinism block:
measured on chunk SegF-001800-002699.mp4, `-ss 15.5667`
returns a frame from another shot while select='eq(n,467)'
returns the frame whose pts_time is exactly 15.566667).
This tool therefore decodes each segment once and selects
frames by number — ffmpeg select filter `eq(n\\,<N>)` over
decoded frames in presentation order, `-vsync 0`, the exact
method of the proven E8 scripts
(runtime/e8/frozen/build/extract_stills_full.py and
determinism_frames.py). Decoding applies the MP4 edit list,
so frame N is the Nth PRESENTED frame, 0-based, matching
segments.json start_frame arithmetic.

PROBE FRAME — the shot's key frame, not its crossfading
last frame. still_preflight.py binds frame_in_shot =
frames - 1 (the shot's LAST frame), but the key still itself
is extracted at dur - 13 frames: the host still extraction
takes its final probe 0.4 s before the shot's end
(E8 build/extract_stills.py: "final": from + dur - 13,
commented -0.4 s from the shot end). The last frame sits
inside the boundary transition (E8 record, frame-verified on
E8_22: chart fully opaque and matching the still at dur-13,
crossfading into the next shot's backdrop at dur-1), so a
last-frame comparison cannot pass on any shot, regardless of
render fidelity. When a probe's bound frame IS the shot's
last frame, this tool probes the key frame instead:
last - round(0.4 * fps) = dur - 13 at 30 fps. The 0.4 s
holdback is the still extraction's own convention, not a
renderer constant (no crossfade length exists in the render
code to read); override with --key-offset-frames or
--key-holdback-s when a future still extraction changes it.
Probes bound to any other frame keep their bound frame.

Usage:
  python3 tools/determinism_check.py --segments segments.json \
      --preflight-record preflight-record.json \
      --stills-dir DIR [--threshold-pct 0.5] \
      [--key-offset-frames N] [--key-holdback-s 0.4]
Exit 0 when every probe matches; 1 listing every mismatch.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image


def segment_frame_count(video: Path):
    """Presented frame count of a segment file (ffprobe)."""
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=nb_frames", "-of", "json",
         str(video)], capture_output=True, text=True)
    if r.returncode == 0:
        try:
            n = json.loads(r.stdout)["streams"][0].get("nb_frames")
            if n and n != "N/A":
                return int(n)
        except (ValueError, KeyError, IndexError):
            pass
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-count_frames", "-show_entries",
         "stream=nb_read_frames", "-of", "json", str(video)],
        capture_output=True, text=True)
    if r.returncode == 0:
        try:
            return int(json.loads(r.stdout)["streams"][0]
                       ["nb_read_frames"])
        except (ValueError, KeyError, IndexError):
            return None
    return None


def extract_frames(video: Path, frame_numbers, out_dir: Path):
    """Decode `video` once and write the wanted frames (by
    0-based presented frame number) as PNGs. Returns
    {frame_number: Path}. The proven E8 select method:
    select='eq(n\\,a)+eq(n\\,b)+...', -vsync 0, outputs in
    ascending frame order."""
    wanted = sorted(set(frame_numbers))
    if not wanted:
        return {}
    expr = "+".join(f"eq(n\\,{n})" for n in wanted)
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(video),
         "-vf", f"select='{expr}'", "-vsync", "0",
         str(out_dir / "%06d.png")],
        capture_output=True, text=True)
    got = sorted(out_dir.glob("*.png"))
    if r.returncode != 0 or len(got) != len(wanted):
        return {}
    return dict(zip(wanted, got))


def changed_pct(a_path: Path, b_path: Path, channel_delta=8):
    ia = Image.open(a_path).convert("RGB")
    ib = Image.open(b_path).convert("RGB")
    if ia.size != ib.size:
        ia = ia.resize(ib.size, Image.LANCZOS)
    da = np.asarray(ia).astype(np.int16)
    db = np.asarray(ib).astype(np.int16)
    delta = np.abs(da - db).max(axis=2)
    return float((delta > channel_delta).mean() * 100), None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--segments", required=True)
    ap.add_argument("--preflight-record", required=True)
    ap.add_argument("--stills-dir", required=True)
    ap.add_argument("--threshold-pct", type=float, default=None,
                    help="override for the spec's "
                         "diff_threshold_pct (default: the "
                         "deliverable spec binds)")
    ap.add_argument("--spec",
                    default=str(Path(__file__).resolve()
                                .parent.parent / "src"
                                / "deliverable-spec.json"))
    ap.add_argument("--key-offset-frames", type=int, default=None,
                    help="frames before the shot's last frame at "
                         "which the key still sits (default: "
                         "round(--key-holdback-s * fps))")
    ap.add_argument("--key-holdback-s", type=float, default=0.4,
                    help="the still extraction's holdback from "
                         "the shot end, in seconds (default 0.4: "
                         "dur - 13 frames at 30 fps)")
    a = ap.parse_args()
    # v2.11 Batch 13 (W5): the determinism pair lives in
    # the ONE deliverable spec; --threshold-pct overrides
    # explicitly, otherwise the spec value binds. Fail
    # closed on an unloadable spec.
    _spec = json.loads(Path(a.spec).read_text())
    if _spec.get("schema") != "tal-deliverable-spec":
        raise ValueError(f"{a.spec} is not a "
                         f"tal-deliverable-spec file")
    det_delta = _spec["determinism"]["channel_delta"]
    if a.threshold_pct is None:
        a.threshold_pct = float(
            _spec["determinism"]["diff_threshold_pct"])

    segments = json.loads(Path(a.segments).read_text())
    record = json.loads(Path(a.preflight_record).read_text())
    stills_dir = Path(a.stills_dir)

    # shot_id -> (video, start_frame, fps, shot_frames)
    seg_of = {}
    for seg in segments:
        shots = sorted(seg["shots"], key=lambda s: s["start_frame"])
        total = None
        for i, s in enumerate(shots):
            if i + 1 < len(shots):
                frames = shots[i + 1]["start_frame"] - s["start_frame"]
            else:
                if total is None:
                    total = segment_frame_count(Path(seg["video"]))
                frames = (total - s["start_frame"]
                          if total is not None else None)
            seg_of[s["shot_id"]] = (Path(seg["video"]),
                                    s["start_frame"], seg["fps"],
                                    frames)

    # Resolve every probe to the frame the key still shows.
    jobs = []  # (sid, video, abs_frame, still)
    fails = []
    for probe in record["probes"]:
        sid = probe["shot_id"]
        if sid not in seg_of:
            fails.append(f"{sid}: not present in segments.json")
            continue
        video, start_frame, fps, shot_frames = seg_of[sid]
        still = stills_dir / probe["key_still"]
        if not still.exists():
            fails.append(f"{sid}: key still missing: {still}")
            continue
        bound = probe["frame_in_shot"]
        probe_in_shot = bound
        if shot_frames is not None and bound >= shot_frames - 1:
            offset = (a.key_offset_frames if a.key_offset_frames
                      is not None
                      else int(round(a.key_holdback_s * fps)))
            probe_in_shot = max(0, bound - offset)
            print(f"NOTE {sid}: bound frame is the shot's last "
                  f"frame ({bound}); probing the key frame "
                  f"{probe_in_shot} instead (key still sits "
                  f"{offset} frames before the boundary "
                  f"crossfade)")
        jobs.append((sid, video, start_frame + probe_in_shot,
                     still))

    by_video = {}
    for sid, video, abs_frame, still in jobs:
        by_video.setdefault(video, {})[abs_frame] = (sid, still)

    checked = 0
    with tempfile.TemporaryDirectory() as td:
        for video, wanted in by_video.items():
            out_dir = Path(td) / video.stem
            out_dir.mkdir()
            extracted = extract_frames(video, wanted.keys(),
                                       out_dir)
            for abs_frame, (sid, still) in sorted(wanted.items()):
                frame_png = extracted.get(abs_frame)
                if frame_png is None:
                    fails.append(
                        f"{sid}: could not extract frame "
                        f"{abs_frame} from {video}")
                    continue
                pct, err = changed_pct(frame_png, still,
                                       det_delta)
                checked += 1
                if err:
                    fails.append(f"{sid}: {err}")
                elif pct > a.threshold_pct:
                    fails.append(
                        f"{sid}: {pct:.3f}% of pixels differ from "
                        f"the preflight still (threshold "
                        f"{a.threshold_pct}%) — the render does "
                        f"not reproduce the preflight; treat as "
                        f"an infrastructure bug (font load, "
                        f"library sync, or asset drift), not a "
                        f"creative difference")
                else:
                    print(f"OK {sid}: {pct:.3f}% pixels differ")
    if fails:
        print(f"DETERMINISM FAIL ({len(fails)}):")
        for f in fails:
            print("  -", f)
        return 1
    print(f"determinism OK: {checked} probes match their "
          f"preflight stills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
