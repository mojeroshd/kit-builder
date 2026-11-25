#!/usr/bin/env python3
"""FROZEN FORMAT v1 — golden-render pixel diff.

Compares two directories of golden PNGs (same filenames). Any template
change must regenerate the goldens and report this diff; a change that
moves pixels in templates it was not supposed to touch is a regression.

Usage: python3 tools/golden_diff.py <dir-a> <dir-b> [--fail-pct 0.5]
    [--fail-component-px 4500] [--fail-component-solidity 0.9]

Exit 1 when any image differs on more than --fail-pct of its pixels
(channel delta > 8), the file sets differ, or the LOCAL gate trips.

LOCAL GATE (v2.6, red-team F3): the whole-frame percentage is blind
to a small feature removed wholesale — a 600x9 highlight bar is
0.260% of a 1920x1080 frame and PASSED. The local signal is the
largest CONNECTED COMPONENT of changed pixels and its solidity
(component area / bounding-box area): a removed feature is one
solid block; a designed measurement shift re-renders text and
marks in place, so its changed pixels form hollow edge components
even where they concentrate. Calibration on the v2.5 golden
re-registration pairs (v2.4 registry vs v2.5 registry, all 22,
extracted from git history): largest component <= 3,833 px,
solidity <= 0.85. The red team's bar fixture: 5,400 px at
solidity 1.00. The defaults (4,500 px, 0.90) sit between the two
populations on both axes. A component must clear BOTH bars to
fail: a large hollow shift component and a small solid speck
both pass.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def largest_component(changed):
    """(area, solidity) of the largest 4-connected component of
    the boolean mask, via run-length union-find (no dependency
    beyond numpy). Solidity = area / bounding-box area."""
    parent = []

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    rows = []  # per row: list of (start, end_exclusive, run_id)
    for y in range(changed.shape[0]):
        xs = np.flatnonzero(changed[y])
        runs = []
        if len(xs):
            breaks = np.flatnonzero(np.diff(xs) > 1)
            starts = np.concatenate(([0], breaks + 1))
            ends = np.concatenate((breaks, [len(xs) - 1]))
            for s, e in zip(starts, ends):
                runs.append((int(xs[s]), int(xs[e]) + 1, len(parent)))
                parent.append(len(parent))
        rows.append(runs)
    for y in range(1, len(rows)):
        prev = rows[y - 1]
        pi = 0
        for (s, e, rid) in rows[y]:
            while pi < len(prev) and prev[pi][1] <= s:
                pi += 1
            pj = pi
            while pj < len(prev) and prev[pj][0] < e:
                if prev[pj][1] > s:  # overlap (4-connected via rows)
                    union(rid, prev[pj][2])
                pj += 1
    area = {}
    bbox = {}
    for y, runs in enumerate(rows):
        for (s, e, rid) in runs:
            r = find(rid)
            area[r] = area.get(r, 0) + (e - s)
            if r in bbox:
                b = bbox[r]
                b[0] = min(b[0], y); b[1] = max(b[1], y)
                b[2] = min(b[2], s); b[3] = max(b[3], e)
            else:
                bbox[r] = [y, y, s, e]
    best = (0, 0.0)
    for r, a in area.items():
        b = bbox[r]
        box = (b[1] - b[0] + 1) * (b[3] - b[2])
        sol = a / box if box else 0.0
        if a > best[0]:
            best = (a, sol)
    return best


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_a")
    ap.add_argument("dir_b")
    ap.add_argument("--fail-pct", type=float, default=0.5)
    ap.add_argument("--fail-component-px", type=int, default=4500)
    ap.add_argument("--fail-component-solidity", type=float,
                    default=0.9)
    args = ap.parse_args()
    a = {p.name: p for p in Path(args.dir_a).glob("*.png")}
    b = {p.name: p for p in Path(args.dir_b).glob("*.png")}
    fail = False
    if not a or not b:
        # An empty golden set proves nothing: two empty directories
        # used to PASS (audit 2026-11-22, finding 9). Fail closed.
        print(f"empty golden set: dir-a has {len(a)} PNGs, dir-b has {len(b)}; "
              "nothing was compared, failing closed")
        fail = True
    if set(a) != set(b):
        print(f"file sets differ: only-a={sorted(set(a) - set(b))} only-b={sorted(set(b) - set(a))}")
        fail = True
    for name in sorted(set(a) & set(b)):
        ia = np.asarray(Image.open(a[name]).convert("RGB"), dtype=np.int16)
        ib = np.asarray(Image.open(b[name]).convert("RGB"), dtype=np.int16)
        if ia.shape != ib.shape:
            print(f"{name}: SHAPE differs {ia.shape} vs {ib.shape}")
            fail = True
            continue
        delta = np.abs(ia - ib).max(axis=2)
        changed = delta > 8
        pct = float(changed.mean() * 100)
        area, solidity = largest_component(changed)
        print(f"{name}: {pct:.3f}% pixels changed, mean delta "
              f"{float(delta.mean()):.2f}, max {int(delta.max())}, "
              f"largest component {area}px (solidity {solidity:.2f})")
        if pct > args.fail_pct:
            fail = True
        if area >= args.fail_component_px \
                and solidity >= args.fail_component_solidity:
            print(f"{name}: LOCAL GATE — a solid component of "
                  f"{area}px (solidity {solidity:.2f}) changed: a "
                  f"whole feature appeared or vanished inside one "
                  f"region, however small its share of the frame")
            fail = True
    print("GOLDEN DIFF: " + ("FAIL" if fail else "PASS"))
    return 1 if fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
