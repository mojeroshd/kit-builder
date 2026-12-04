#!/usr/bin/env python3
"""Independent luminance-oscillation flash scan (coordinator's own,
built 2026-11-29 after red-team F-1 proved the frozen checker
under-flags phase-offset strobing).

Mechanism (deliberately unlike the frozen checker): every grid
cell keeps its OWN luma series and its OWN zigzag state — no
shared baseline, nothing resets a neighbour. A cell flashes when
its luma swings >= AMP between successive extremes; a violation
is >= FLAShes in any 1-second window whose participating cells
cover >= AREA of the frame. Scene cuts are single swings, not
oscillations, so they cannot trip it.

Usage: flash_scan.py VIDEO   (thresholds are the constants below;
there are no CLI flags — an earlier docstring advertised flags that
did not exist; corrected 2026-11-30 after the Duck review.)
Exit 0 = PASS, 1 = FAIL (violation windows printed), 2 = ERROR
(undecodable / empty input — never reportable as PASS or FAIL).
Known limits (reviewed 2026-11-30 by Xingchi + Duck Opus): frame-
based timing (calibrated for this pipeline's 30 fps), gamma luma
not linear luminance, no red-flash channel, split-phase groups
each below AREA are not combined. It is a cover for the F-1 class
alongside the frozen checker, not a full Harding implementation.
"""
import subprocess, sys
import numpy as np

W, H = 64, 36          # decode size
GX, GY = 4, 3          # grid cells (large: texture bobbing averages out)
AMP = 0.10
FLASHES = 3
AREA = 0.25            # coherent flashing area needed per instant
PHASE = 2              # frames: completions this close count as one instant


def cell_series(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path,
           "-vf", f"scale={W}:{H},format=gray",
           "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    frame_bytes = W * H
    frames = []
    while True:
        buf = p.stdout.read(frame_bytes)
        if len(buf) < frame_bytes:
            break
        frames.append(np.frombuffer(buf, dtype=np.uint8).reshape(H, W).copy())
    rc = p.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg decode failed (rc={rc})")
    if not frames:
        raise RuntimeError("no frames decoded")
    v = np.stack(frames).astype(np.float32) / 255.0  # (n, H, W)
    n = v.shape[0]
    cells = np.empty((n, GY * GX), dtype=np.float32)
    ch, cw = H // GY, W // GX
    for gy in range(GY):
        for gx in range(GX):
            cells[:, gy * GX + gx] = v[:, gy * ch:(gy + 1) * ch,
                                       gx * cw:(gx + 1) * cw].mean(axis=(1, 2))
    return cells


def flash_times(series):
    """Zigzag extremes: return times (frame idx) at which a flash
    completes (two successive >=AMP swings in opposite directions
    share an extreme; each new extreme after the first pair
    completes one more flash)."""
    extremes = []  # (idx, value, kind) kind=+1 peak, -1 trough
    hi = lo = series[0]
    hi_i = lo_i = 0
    direction = 0
    for i, x in enumerate(series):
        if x > hi:
            hi, hi_i = x, i
        if x < lo:
            lo, lo_i = x, i
        if direction >= 0 and hi - x >= AMP:
            extremes.append((hi_i, hi, 1))
            direction = -1
            lo, lo_i = x, i
        elif direction <= 0 and x - lo >= AMP:
            extremes.append((lo_i, lo, -1))
            direction = 1
            hi, hi_i = x, i
    # a flash completes at every extreme from the 3rd onward
    # (extreme1->2 = transition, 2->3 = opposing transition = 1 flash)
    return [extremes[k][0] for k in range(2, len(extremes))]


def main():
    path = sys.argv[1]
    try:
        return run(path)
    except Exception as e:
        print(f"ERROR {path}: {e}")
        return 2


def run(path):
    rate = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate",
         "-of", "csv=p=0", path]).decode().strip()
    if "/" in rate:
        num, den = rate.split("/")
        fps = float(num) / float(den)
    else:
        fps = float(rate)
    cells = cell_series(path)
    n, ncells = cells.shape
    per_cell = [flash_times(cells[:, c]) for c in range(ncells)]
    win = int(round(fps))  # 1 second
    events = sorted((t, c) for c, ts in enumerate(per_cell) for t in ts)
    # coherent instants: moments where cells covering >= AREA of the
    # frame complete flashes within +-PHASE frames of each other.
    # Texture motion and pans complete at scattered times; a real
    # strobe (even phase-offset by a frame, the F-1 specimen) lands
    # together. Instants are deduped >=3 frames apart.
    instants = []
    for (t, _c) in events:
        area = len({c for (tt, c) in events
                    if t - PHASE <= tt <= t + PHASE}) / ncells
        if area >= AREA and (not instants or t - instants[-1] >= 3):
            instants.append(t)
    violations = []
    for t0 in instants:
        cnt = sum(1 for t in instants if t0 <= t < t0 + win)
        if cnt >= FLASHES:
            violations.append((t0 / fps, cnt))
    if violations:
        print(f"FAIL {path}: coherent flashing in {len(violations)} "
              f"window(s); first at t={violations[0][0]:.2f}s "
              f"({violations[0][1]} coherent flashes in 1s)")
        return 1
    print(f"PASS {path}: no >= {FLASHES} coherent flashes over "
          f">= {AREA:.0%} of frame in any 1s window "
          f"({n} frames, {ncells} cells, {len(instants)} coherent "
          f"instant(s) total)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
