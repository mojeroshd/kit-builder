#!/usr/bin/env python3
"""FROZEN FORMAT — determinism spot-check at the join
(stability build, 2026-11-24; shora #4 item 5).

The preflight stills and the full render are produced by the
same library in different processes, possibly on different
machines. If they disagree, something in the pipeline is not
deterministic — a font that loaded in one process and not the
other (the E7 SegD fallback case), a different library sync, a
different asset. That is an INFRASTRUCTURE bug, never a
creative difference, and it fails the join.

For every probe in the preflight record (each shot's key
still, showing the shot's held end state at frame_in_shot),
extract that frame from the joined segment files
(segments.json, as render_chunks.py writes it) and compare
with the golden_diff metric: a pixel counts as changed when
its max channel delta exceeds 8; a probe fails when more than
--threshold-pct (default 0.5%) of its pixels changed.

Usage:
  python3 tools/determinism_check.py --segments segments.json \
      --preflight-record preflight-record.json \
      --stills-dir DIR [--threshold-pct 0.5]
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


def extract_frame(video: Path, t_s: float, out: Path) -> bool:
    r = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-ss", f"{t_s:.3f}",
         "-i", str(video), "-frames:v", "1", "-y", str(out)],
        capture_output=True, text=True)
    return r.returncode == 0 and out.exists()


def changed_pct(a_path: Path, b_path: Path):
    ia = Image.open(a_path).convert("RGB")
    ib = Image.open(b_path).convert("RGB")
    if ia.size != ib.size:
        return None, f"size differs: still {ia.size} vs render {ib.size}"
    da = np.asarray(ia).astype(np.int16)
    db = np.asarray(ib).astype(np.int16)
    delta = np.abs(da - db).max(axis=2)
    return float((delta > 8).mean() * 100), None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--segments", required=True)
    ap.add_argument("--preflight-record", required=True)
    ap.add_argument("--stills-dir", required=True)
    ap.add_argument("--threshold-pct", type=float, default=0.5)
    a = ap.parse_args()

    segments = json.loads(Path(a.segments).read_text())
    record = json.loads(Path(a.preflight_record).read_text())
    stills_dir = Path(a.stills_dir)

    seg_of = {}
    for seg in segments:
        for s in seg["shots"]:
            seg_of[s["shot_id"]] = (Path(seg["video"]),
                                    s["start_frame"], seg["fps"])

    fails = []
    checked = 0
    with tempfile.TemporaryDirectory() as td:
        for probe in record["probes"]:
            sid = probe["shot_id"]
            if sid not in seg_of:
                fails.append(f"{sid}: not present in segments.json")
                continue
            video, start_frame, fps = seg_of[sid]
            still = stills_dir / probe["key_still"]
            if not still.exists():
                fails.append(f"{sid}: key still missing: {still}")
                continue
            t_s = (start_frame + probe["frame_in_shot"]) / fps
            frame_png = Path(td) / f"{sid}.png"
            if not extract_frame(video, t_s, frame_png):
                fails.append(f"{sid}: could not extract frame "
                             f"{start_frame + probe['frame_in_shot']} "
                             f"from {video}")
                continue
            pct, err = changed_pct(still, frame_png)
            checked += 1
            if err:
                fails.append(f"{sid}: {err}")
            elif pct > a.threshold_pct:
                fails.append(
                    f"{sid}: {pct:.3f}% of pixels differ from the "
                    f"preflight still (threshold "
                    f"{a.threshold_pct}%) — the render does not "
                    f"reproduce the preflight; treat as an "
                    f"infrastructure bug (font load, library "
                    f"sync, or asset drift), not a creative "
                    f"difference")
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
