#!/usr/bin/env python3
"""FROZEN FORMAT v1 — negative tests for the final-file gate tools.

Audit 2026-11-22, finding 9: a detector must never certify absence
without inspecting. final_gates.py used to PASS when a measurement
subprocess failed or its output was missing (LUFS/TP stayed None and
no failure was appended), and golden_diff.py used to PASS on two
empty directories. These tests pin the fail-closed behaviour:

  * final_gates on a missing file      -> exit 1, FINAL GATES FAIL
  * final_gates with a wrong plan      -> exit 1, FINAL GATES FAIL
  * golden_diff on two empty dirs      -> exit 1, GOLDEN DIFF: FAIL
  * golden_diff on a missing dir       -> exit 1, GOLDEN DIFF: FAIL
  * golden_diff on identical PNGs      -> exit 0, GOLDEN DIFF: PASS

Usage: python3 tools/gate_negative_tests.py   (exit 0 = all pass)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(args):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True)


def main() -> int:
    failures = []

    def expect(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            failures.append(name)

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # final_gates: missing input file must FAIL, never PASS or crash-pass.
        r = run([str(HERE / "final_gates.py"), str(td / "nope.mp4"),
                 "--plan-frames", "100"])
        expect("final_gates missing file fails closed",
               r.returncode == 1 and "FINAL GATES FAIL" in r.stdout,
               r.stdout[-200:] + r.stderr[-200:])

        # final_gates: a real file with a wrong frame plan must FAIL.
        tiny = td / "tiny.mp4"
        mk = subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
             "testsrc=duration=0.34:size=64x64:rate=30",
             "-f", "lavfi", "-i", "sine=frequency=440:duration=0.34",
             "-shortest", "-pix_fmt", "yuv420p", str(tiny)],
            capture_output=True, text=True)
        if mk.returncode != 0:
            expect("fixture encode", False, mk.stderr[-200:])
        else:
            r = run([str(HERE / "final_gates.py"), str(tiny),
                     "--plan-frames", "9999"])
            expect("final_gates wrong plan fails",
                   r.returncode == 1 and "FINAL GATES FAIL" in r.stdout,
                   r.stdout[-200:])

        # golden_diff: two empty dirs must FAIL (nothing was compared).
        (td / "a").mkdir(); (td / "b").mkdir()
        r = run([str(HERE / "golden_diff.py"), str(td / "a"), str(td / "b")])
        expect("golden_diff empty dirs fail closed",
               r.returncode == 1 and "GOLDEN DIFF: FAIL" in r.stdout,
               r.stdout[-200:])

        # golden_diff: a missing dir must FAIL.
        r = run([str(HERE / "golden_diff.py"), str(td / "a"),
                 str(td / "missing")])
        expect("golden_diff missing dir fails closed",
               r.returncode == 1 and "GOLDEN DIFF: FAIL" in r.stdout,
               r.stdout[-200:])

        # golden_diff: identical real PNGs still PASS (the gate did
        # not become a blanket failure).
        from PIL import Image
        img = Image.new("RGB", (8, 8), (10, 20, 30))
        img.save(td / "a" / "x.png"); img.save(td / "b" / "x.png")
        r = run([str(HERE / "golden_diff.py"), str(td / "a"), str(td / "b")])
        expect("golden_diff identical PNGs pass",
               r.returncode == 0 and "GOLDEN DIFF: PASS" in r.stdout,
               r.stdout[-200:])

    print("GATE NEGATIVE TESTS: " + ("FAIL" if failures else "PASS"))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
