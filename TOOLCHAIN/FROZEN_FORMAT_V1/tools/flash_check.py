#!/usr/bin/env python3
"""FROZEN FORMAT v1 — the photosensitive-flash check
(OQ11-RULING item 5; v2.11 Batch 13, W5).

BT.1702-3 Guideline 1, adopted BY REFERENCE in the
deliverable spec, operationalised as the ruling states:

  * a GENERAL FLASH transition: the area-mean luma
    (Y' — BT.601 coefficients on the decoded RGB, the
    ruling's recorded proxy for relative luminance)
    changes by >= the spec delta (10% of range)
    between consecutive frames, the darker frame's
    mean is below the spec ceiling (0.80 of range),
    and more than the spec area fraction (1/4) of
    pixels change in the same direction by >= the
    delta. (The area-mean form is what the OQ-11
    evidence instrument measured and what the
    guideline means by a change over an area;
    per-pixel sign counting would read ordinary
    high-frequency texture as a flash storm.)
  * a RED transition: the area-mean red ratio
    R/(R+G+B) crosses the spec line (0.8) between
    consecutive frames, with more than the area
    fraction of pixels crossing in the same
    direction (the chroma leg).
  * a FLASH is a pair of opposing transitions in
    one leg; flashes from both legs count together
    (edges within two frame periods merge — one
    excursion, one flash).
  * a VIOLATION is a run of more than the spec's
    max flashes (3) whose consecutive leading
    edges are closer than the spec separation
    (334 ms) spanning less than the spec window
    (1 s) — i.e. > 3 flashes in any 1 s, with the
    >= 334 ms separation exemption applied exactly
    as the ruling states it.

ONE decoded-frame pass at 160x90 RGB serves both
legs. Every value comes from the deliverable
spec's flash group — no literals here.

Usage: python3 tools/flash_check.py <file.mp4>
       [--spec deliverable-spec.json]
Exit 0 = no violation; 1 = violation or the file
could not be measured (fail closed).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

W, H = 160, 90
FRAME_BYTES = W * H * 3


def load_flash_spec(spec_path):
    doc = json.loads(Path(spec_path).read_text())
    if doc.get("schema") != "tal-deliverable-spec":
        raise ValueError("not a tal-deliverable-spec file")
    return doc["flash"]


def frame_stats(prev, cur):
    """(mean luma, mean red ratio, luma up/down area
    fractions at the delta, red-ratio crossing
    fractions) for the pair prev->cur."""
    pf = prev.reshape(-1, 3).astype(np.float64)
    cf = cur.reshape(-1, 3).astype(np.float64)
    py = pf @ np.array([0.299, 0.587, 0.114])
    cy = cf @ np.array([0.299, 0.587, 0.114])
    ps = pf.sum(axis=1)
    cs = cf.sum(axis=1)
    pr = np.where(ps > 0, pf[:, 0] / np.maximum(ps, 1e-9), 0.0)
    cr = np.where(cs > 0, cf[:, 0] / np.maximum(cs, 1e-9), 0.0)
    return py, cy, pr, cr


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
    prev_y = prev_r = None
    idx = -1
    try:
        while True:
            buf = proc.stdout.read(FRAME_BYTES)
            if len(buf) < FRAME_BYTES:
                break
            idx += 1
            cur = np.frombuffer(buf, dtype=np.uint8
                                ).reshape(H, W, 3)
            if prev is not None:
                py, cy, pr, cr = frame_stats(prev, cur)
                t = idx / fps
                dmean = float(cy.mean() - py.mean())
                if abs(dmean) >= delta and \
                        min(float(cy.mean()),
                            float(py.mean())) < dark_max:
                    direction = 1 if dmean > 0 else -1
                    d = cy - py
                    frac = float(((d * direction) >= delta
                                  ).mean())
                    if frac > area_frac:
                        transitions.append(
                            (t, "luma", direction))
                r_prev, r_cur = float(pr.mean()), \
                    float(cr.mean())
                cross = (r_prev < red_line <= r_cur) or \
                    (r_cur < red_line <= r_prev)
                if cross:
                    direction = 1 if r_cur > r_prev else -1
                    if direction == 1:
                        frac = float(((pr < red_line)
                                      & (cr >= red_line)
                                      ).mean())
                    else:
                        frac = float(((pr >= red_line)
                                      & (cr < red_line)
                                      ).mean())
                    if frac > area_frac:
                        transitions.append(
                            (t, "red", direction))
                prev_y, prev_r = cy, cr
            prev = cur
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
    # violation: a run of > max_in_window flashes,
    # consecutive gaps < sep_s, first->last < window_s
    violation = None
    need = max_in_window + 1
    for k in range(0, len(merged) - need + 1):
        run_edges = merged[k:k + need]
        if all(run_edges[i + 1] - run_edges[i] < sep_s
               for i in range(need - 1)) and \
                run_edges[-1] - run_edges[0] < window_s:
            violation = run_edges
            break
    stats = {"frames": idx + 1,
             "transitions": len(transitions),
             "flashes": len(merged),
             "flash_edges_s": [round(e, 3) for e in merged]}
    if violation is not None:
        return False, (
            f"flash: {need} flashes within "
            f"{violation[-1] - violation[0]:.3f}s "
            f"(edges {[round(e, 3) for e in violation]}; "
            f"> {max_in_window} in {window_s}s with "
            f"< {sep_s * 1000:.0f} ms separation)"), stats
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
