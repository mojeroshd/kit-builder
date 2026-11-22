#!/usr/bin/env python3
"""FROZEN FORMAT v1 — golden-render pixel diff.

Compares two directories of golden PNGs (same filenames). Any template
change must regenerate the goldens and report this diff; a change that
moves pixels in templates it was not supposed to touch is a regression.

Usage: python3 tools/golden_diff.py <dir-a> <dir-b> [--fail-pct 0.5]
Exit 1 when any image differs on more than --fail-pct of its pixels
(channel delta > 8) or the file sets differ.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_a")
    ap.add_argument("dir_b")
    ap.add_argument("--fail-pct", type=float, default=0.5)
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
        pct = float((delta > 8).mean() * 100)
        print(f"{name}: {pct:.3f}% pixels changed, mean delta {float(delta.mean()):.2f}, max {int(delta.max())}")
        if pct > args.fail_pct:
            fail = True
    print("GOLDEN DIFF: " + ("FAIL" if fail else "PASS"))
    return 1 if fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
