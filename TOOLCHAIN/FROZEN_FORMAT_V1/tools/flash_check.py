#!/usr/bin/env python3
"""FROZEN FORMAT v1 — the photosensitive-flash check
(OQ11-RULING item 5; v2.11 Batch 13, W5; region form
v2.11 Batch 14, red-team fix A).

BT.1702-3 Guideline 1, adopted BY REFERENCE in the
deliverable spec, operationalised as the ruling
states — evaluated over REGIONS of the decoded
frame (a 16x9 grid of 10x10-pixel tiles at the
160x90 decode), never over the whole-frame mean:

  * a GENERAL FLASH transition: a tile's mean
    relative-luminance proxy changes by >= the
    spec delta (10% of range) between consecutive
    frames, with the tile's darker-state mean
    below the spec ceiling (0.80 of range). The
    proxy is the BT.601 luma Y' linearised,
    L = (Y'/255)^2.2 x 255 — the space the adopted
    guideline defines the flash in ("a change of
    >= 10% of maximum luminance", "the darker
    image below 0.80 relative luminance"); the
    spec sheet records that the luma proxy
    approximates relative luminance. A frame-level
    transition fires when the pixels swinging
    >= the delta in one direction inside the
    qualifying tiles cover at least the spec
    area fraction (1/4) of the frame — tiles
    carry the region TESTS (darker state, ratio),
    pixels carry the AREA, so the leg keeps its
    pixel semantics (whole-tile coverage failed
    a 20%-area strobe at 25% tile coverage,
    PM-B14-3).
  * a RED transition: a tile's red ratio
    R/(R+G+B) — computed from the tile's channel
    MEANS — crosses the spec line (0.8) between
    frames AND the tile's mean red channel swings
    by >= the delta in the crossing direction.
    The swing is the material-emission guard: a
    ratio can cross on a near-black denominator
    (e.g. (10,1,1) <-> (10,2,2)) with no red light
    emitted at all; such a flicker is not a
    saturated-red flash under the guideline.
    Frame-level coverage as the luma leg.
  * a FLASH is a pair of opposing transitions in
    one leg; flashes from both legs count together
    (edges within two frame periods merge — one
    excursion, one flash).
  * a VIOLATION is more than the spec's max
    flashes (3) within the spec window (1 s),
    counting only NON-EXEMPT flashes: a flash is
    exempt only when it stands >= the spec
    separation (334 ms) from BOTH its predecessor
    and its successor in the edge list (a missing
    neighbour counts as infinitely far). The
    Batch 13 run form — a run of max+1 flashes
    with ALL consecutive gaps < the separation —
    let dense bursts pass whenever a single gap
    inside the window reached the separation
    (triplets of one-frame flashes every 17
    frames: 6 flashes in 0.77 s, PASS — Hark H6,
    reproduced); the exemption belongs to a
    flash, not to a gap inside a burst.
  * Coverage compares >= the area fraction: the
    tile grid quantises area to 1/144 of the
    frame, so the ruling's "> 1/4" is honoured
    to within one tile quantum and the boundary
    itself fires — the conservative direction
    for a safety gate (a 26%-area strobing inset
    quantises to exactly 36/144 flashing tiles
    once its boundary tile is excluded by the
    darker-state test; a strict > missed it).

Why regions (Batch 14, executed red-team
evidence): the Batch 13 area-mean form required
the WHOLE-FRAME mean to move before any leg was
consulted, so counter-phase halves (each half
strobing at full contrast, means cancelling)
passed with zero transitions, a 60%-area
saturated-red strobe could not move the
frame-mean ratio to the 0.8 line, bright
surrounds diluted or masked real strobes, and
near-black flicker was inflated by the
gamma-space delta into false refusals. Tiles
answer the grain concern that motivated the
area-mean form (batch-13 §3.3) by aggregation at
two levels: the 1080p->160x90 downscale averages
~144 source pixels per decoded pixel, and each
tile mean aggregates 100 decoded pixels — random
grain moves a tile mean by a few units, never
the delta, and a frame-level event needs > 1/4
of the frame's tiles moving together.

ONE decoded-frame pass at 160x90 RGB serves both
legs. Every value comes from the deliverable
spec's flash group — no literals here (the tile
grid is this checker's sampling geometry, like
the 160x90 decode itself).

Usage: python3 tools/flash_check.py <file.mp4>
       [--spec deliverable-spec.json]
Exit 0 = no violation; 1 = violation or the file
could not be measured (fail closed).
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

W, H = 160, 90
FRAME_BYTES = W * H * 3
# the region grid: 16x9 tiles of 10x10 decoded
# pixels over the 160x90 decode.
GRID_C, GRID_R = 16, 9
TILE_W, TILE_H = W // GRID_C, H // GRID_R
LUMA_W = np.array([0.299, 0.587, 0.114])


def load_flash_spec(spec_path):
    doc = json.loads(Path(spec_path).read_text())
    if doc.get("schema") != "tal-deliverable-spec":
        raise ValueError("not a tal-deliverable-spec file")
    return doc["flash"]


def tile_stats(frame):
    """Per-tile aggregates + full-resolution fields
    for one decoded frame: (tile mean linearised
    luma in 0..255 space, tile mean red channel,
    tile red ratio from the tile's channel means —
    shapes (GRID_R, GRID_C) — and the full-frame
    linearised luma and red channel, (H, W))."""
    f = frame.astype(np.float64)
    y = f @ LUMA_W
    lin = (y / 255.0) ** 2.2 * 255.0
    lt = lin.reshape(GRID_R, TILE_H, GRID_C, TILE_W
                     ).mean(axis=(1, 3))
    rgbt = f.reshape(GRID_R, TILE_H, GRID_C, TILE_W, 3
                     ).mean(axis=(1, 3))
    r = rgbt[:, :, 0]
    s = rgbt.sum(axis=2)
    ratio = np.where(s > 0, r / np.maximum(s, 1e-9), 0.0)
    return lt, r, ratio, lin, f[:, :, 0]


def _tile_frac(pix_mask):
    """Per-tile fraction of True in a full-frame
    boolean mask. Shape (GRID_R, GRID_C)."""
    return pix_mask.reshape(GRID_R, TILE_H, GRID_C,
                            TILE_W).mean(axis=(1, 3))


def pair_transitions(prev, cur, delta, dark_max,
                     area_frac, red_line):
    """Frame-level transitions for one frame pair:
    a list of (leg, direction) whose coverage
    reaches the area fraction. A tile QUALIFIES
    for a leg+direction on its own aggregates
    (the region tests); the coverage is the
    fraction of the frame's PIXELS that swing
    >= the delta in that direction inside
    qualifying tiles — the ruling's area leg is
    a pixel fraction, and whole-tile coverage
    quantised it coarsely enough to fail a
    20%-area strobe whose boundary tiles tipped
    the tile count to 25% (PM-B14-3)."""
    pl, pr_chan, pr_ratio, pl_f, pr_f = prev
    cl, cr_chan, cr_ratio, cl_f, cr_f = cur
    out = []
    d = cl - pl
    darker = np.minimum(pl, cl)
    lum = (np.abs(d) >= delta) & (darker < dark_max)
    d_f = cl_f - pl_f
    for direction in (1, -1):
        qual = lum & (d * direction > 0)
        cov = float(np.where(
            qual, _tile_frac(d_f * direction >= delta),
            0.0).sum() / (GRID_R * GRID_C))
        if cov >= area_frac:
            out.append(("luma", direction))
    swing = cr_chan - pr_chan
    swing_f = cr_f - pr_f
    crosses = ((1, (pr_ratio < red_line)
                & (cr_ratio >= red_line)),
               (-1, (pr_ratio >= red_line)
                & (cr_ratio < red_line)))
    for direction, cross in crosses:
        qual = cross & (swing * direction >= delta)
        cov = float(np.where(
            qual,
            _tile_frac(swing_f * direction >= delta),
            0.0).sum() / (GRID_R * GRID_C))
        if cov >= area_frac:
            out.append(("red", direction))
    return out


def check_flash(path, fspec, fps=30.0):
    """Run the check. Returns (ok, detail, stats).
    ok=False with detail set when a violation is
    found OR the measurement failed (fail closed)."""
    delta = float(fspec["luma_delta"])
    dark_max = float(fspec["dark_mean_max"])
    area_frac = float(fspec["area_frac"])
    red_line = float(fspec["red_ratio"])
    max_in_window = int(fspec["max_flashes_in_window"])
    sep_s = float(fspec["min_separation_ms"]) / 1000.0
    window_s = float(fspec["window_s"])
    cmd = ["ffmpeg", "-v", "error", "-i", str(path),
           "-vf", f"scale={W}:{H}", "-pix_fmt", "rgb24",
           "-f", "rawvideo", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    transitions = []          # (time_s, leg, direction)
    prev = None
    idx = -1
    try:
        while True:
            buf = proc.stdout.read(FRAME_BYTES)
            if len(buf) < FRAME_BYTES:
                break
            idx += 1
            cur = np.frombuffer(buf, dtype=np.uint8
                                ).reshape(H, W, 3)
            cur_stats = tile_stats(cur)
            if prev is not None:
                t = idx / fps
                for leg, direction in pair_transitions(
                        prev, cur_stats, delta, dark_max,
                        area_frac, red_line):
                    transitions.append((t, leg, direction))
            prev = cur_stats
    finally:
        proc.stdout.close()
        proc.wait()
    if idx < 1:
        return False, ("flash: no frames decoded; "
                       "measurement unavailable, failing "
                       "closed"), {}
    if proc.returncode != 0:
        return False, ("flash: ffmpeg decode failed; "
                       "measurement unavailable, failing "
                       "closed"), {}
    # pair opposing transitions per leg into flashes
    edges = []
    pending = {}
    for t, leg, direction in transitions:
        p = pending.get(leg)
        if p is None:
            pending[leg] = (t, direction)
        elif direction != p[1]:
            edges.append(p[0])
            pending[leg] = None
        # same direction again: keep the earliest edge
    edges.sort()
    # merge edges closer than two frame periods (one
    # excursion seen by both legs counts once)
    merged = []
    for e in edges:
        if merged and e - merged[-1] < 2.0 / fps:
            continue
        merged.append(e)
    # violation (counting rule in the docstring):
    # a flash is exempt only when it stands
    # >= sep_s from BOTH neighbours; a violation
    # is any window holding > max_in_window
    # non-exempt flashes.
    n = len(merged)
    counted = []
    for i, e in enumerate(merged):
        prev_gap = e - merged[i - 1] if i > 0 \
            else float("inf")
        next_gap = merged[i + 1] - e if i + 1 < n \
            else float("inf")
        if not (prev_gap >= sep_s and next_gap >= sep_s):
            counted.append(e)
    violation = None
    need = max_in_window + 1
    for i, e in enumerate(counted):
        run_edges = [x for x in counted[i:]
                     if x - e < window_s]
        if len(run_edges) >= need:
            violation = run_edges[:need]
            break
    stats = {"frames": idx + 1,
             "transitions": len(transitions),
             "flashes": len(merged),
             "flash_edges_s": [round(e, 3) for e in merged]}
    if violation is not None:
        return False, (
            f"flash: {need} non-exempt flashes within "
            f"{violation[-1] - violation[0]:.3f}s "
            f"(edges {[round(e, 3) for e in violation]}; "
            f"> {max_in_window} in {window_s}s counting "
            f"only flashes < {sep_s * 1000:.0f} ms from "
            f"a neighbour)"), stats
    return True, "", stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--spec", default=str(
        Path(__file__).resolve().parent.parent / "src"
        / "deliverable-spec.json"))
    ap.add_argument("--fps", type=float, default=30.0)
    args = ap.parse_args()
    try:
        fspec = load_flash_spec(args.spec)
    except Exception as e:
        print(f"flash: spec load failed ({e}); failing "
              f"closed")
        return 1
    ok, detail, stats = check_flash(args.file, fspec,
                                    fps=args.fps)
    print(f"flash: frames={stats.get('frames')} "
          f"transitions={stats.get('transitions')} "
          f"flashes={stats.get('flashes')}")
    if ok:
        print("FLASH PASS")
        return 0
    print(f"FLASH FAIL: {detail}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
