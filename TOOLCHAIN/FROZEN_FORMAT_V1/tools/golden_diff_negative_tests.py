#!/usr/bin/env python3
"""Negative tests for tools/golden_diff.py (v2.6, red-team F3).

The whole-frame gate alone passed a golden with a 600x9
highlight bar removed (0.260% of the frame). The local gate —
largest connected component of changed pixels + its solidity —
must catch that shape while passing the shapes a designed
change produces: identical frames, a small global shift of
text-like marks (hollow edge components), and scattered
sub-threshold change.

Calibration record (build evidence, not re-run here): on the
real v2.4 -> v2.5 re-registration pairs the largest component
is <= 3,833 px at solidity <= 0.85; the bar fixture is
5,400 px at 1.00; the shipped defaults are 4,500 px / 0.90 and
trip on NONE of the 22 real pairs.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
TOOL = HERE / "golden_diff.py"
W, H = 1920, 1080


def base_frame():
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img[:, :] = (24, 24, 26)
    # text-like marks: small filled blocks in rows (glyphs)
    for row_y in (300, 700):
        x = 200
        while x < 1100:
            wdt = int(np.random.RandomState(x).randint(18, 42))
            img[row_y:row_y + 26, x:x + wdt] = (232, 213, 163)
            x += wdt + 14
    # a plate: large hollow rectangle outline
    img[800:1000, 300:1300] = (36, 36, 38)
    img[812:988, 312:1288] = (24, 24, 26)
    return img


def run(dir_a, dir_b):
    return subprocess.run(
        [sys.executable, str(TOOL), str(dir_a), str(dir_b)],
        capture_output=True, text=True)


def main() -> int:
    fails = 0

    def expect(name, cond, detail=""):
        nonlocal fails
        print(("PASS " if cond else "FAIL ") + name
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails += 1

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        da, db = td / "a", td / "b"
        da.mkdir(); db.mkdir()
        base = base_frame()
        Image.fromarray(base).save(da / "G-Test.png")

        # identical -> PASS
        Image.fromarray(base).save(db / "G-Test.png")
        r = run(da, db)
        expect("identical pair PASSes",
               r.returncode == 0 and "GOLDEN DIFF: PASS" in r.stdout,
               r.stdout[-200:])

        # bar removed: 600x9 solid block present in A, gone in B
        with_bar = base.copy()
        with_bar[500:509, 600:1200] = (212, 175, 55)
        Image.fromarray(with_bar).save(da / "G-Test.png")
        Image.fromarray(base).save(db / "G-Test.png")
        r = run(da, db)
        expect("F3: 600x9 bar removed (0.260% of frame) FAILS "
               "on the local gate",
               r.returncode == 1 and "LOCAL GATE" in r.stdout
               and "5400px" in r.stdout,
               r.stdout[-300:])

        # designed shift: every mark redrawn 2px right — changed
        # pixels are hollow edges, whole-frame share is small
        shifted = np.zeros_like(base)
        shifted[:, 2:] = base[:, :-2]
        shifted[:, :2] = (24, 24, 26)
        Image.fromarray(base).save(da / "G-Test.png")
        Image.fromarray(shifted).save(db / "G-Test.png")
        r = run(da, db)
        expect("designed 2px global shift PASSes (no local-gate "
               "trip)", r.returncode == 0
               and "LOCAL GATE" not in r.stdout,
               r.stdout[-300:])

        # small solid speck: 40x9 block removed — a real change
        # but under the component area bar; whole-frame gate
        # territory, reported, not a local-gate failure
        speck = base.copy()
        speck[500:509, 600:640] = (212, 175, 55)
        Image.fromarray(speck).save(da / "G-Test.png")
        Image.fromarray(base).save(db / "G-Test.png")
        r = run(da, db)
        expect("40x9 speck (360px solid) does not trip the "
               "local gate", "LOCAL GATE" not in r.stdout,
               r.stdout[-300:])

    print("GOLDEN DIFF TESTS: "
          + ("PASS" if fails == 0 else f"{fails} FAILURES"))
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
