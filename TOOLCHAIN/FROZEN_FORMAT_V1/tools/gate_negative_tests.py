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

Root-fix build (2026-11-23) — check_render's new gates:
  * plate-lead: a manifest whose statement plate starts at frame
    0 while its words land at 3.0 s -> exit 1, plate-lead named;
    the corrected manifest (plate at the onset) -> exit 0
  * black-screen recalibration: a dark QuoteCard frame whose
    elements all pass their section B probes -> exit 0 (designed
    frame); the same shot rendered pure black -> exit 1,
    black-screen gate named
  * centre-content chart recalibration: a LineChart whose plate
    carries content at the chart's complete state -> exit 0; the
    same shot rendered pure black -> exit 1, chart plate named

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

        # ---- check_render root-fix gates ------------------------------
        import json
        import random

        def run_check(shotlist, manifest, segments=None):
            ps, pm = td / "cr-shotlist.json", td / "cr-manifest.json"
            ps.write_text(json.dumps(shotlist))
            pm.write_text(json.dumps(manifest))
            args = [str(HERE / "check_render.py"), "--shotlist", str(ps),
                    "--manifest", str(pm)]
            if segments is not None:
                pg = td / "cr-segments.json"
                pg.write_text(json.dumps(segments))
                args += ["--segments", str(pg)]
            return run(args)

        env320 = {"width": 320, "height": 180, "fps": 30}

        # plate-lead: statement words land at 3.0 s (frame 90).
        ks_sl = {"shots": [{"shot_id": "G1", "template": "KineticStatement",
                            "duration_s": 6.0,
                            "props": {"statement": {
                                "text": "A LEGEND NEEDS A DATE",
                                "groups": [{"text": "A LEGEND", "at": 3.0},
                                           {"text": "NEEDS A DATE", "at": 4.0}],
                                "out": 5.8}}}]}

        def ks_manifest(plate_from):
            return {"env": env320, "shots": [{"shot_id": "G1", "elements": [
                {"id": "G1:statement-plate", "kind": "plate", "plate": True,
                 "bbox": {"x": 96, "y": 66, "w": 128, "h": 38},
                 "frames": {"from": plate_from, "to": 174}},
                {"id": "G1:statement", "kind": "text", "role": "statement",
                 "plate": True, "text": "A LEGEND NEEDS A DATE", "fontSize": 20,
                 "bbox": {"x": 100, "y": 70, "w": 120, "h": 30},
                 "frames": {"from": 90, "to": 174}}]}]}

        r = run_check(ks_sl, ks_manifest(0))
        expect("check_render plate-lead fires on an empty-plate manifest",
               r.returncode == 1 and "plate-lead" in r.stdout,
               r.stdout[-300:] + r.stderr[-200:])
        r = run_check(ks_sl, ks_manifest(86))
        expect("check_render plate-lead passes the onset-derived manifest",
               r.returncode == 0, r.stdout[-300:] + r.stderr[-200:])

        # Synthetic videos: 90 frames at 320x180. A sparse bright
        # pattern (text-like strokes) inside a bbox from a given
        # frame on; or pure black.
        def make_video(name, pattern):
            fdir = td / name
            fdir.mkdir()
            rng = random.Random(7)
            for f in range(90):
                im = Image.new("L", (320, 180), 0)
                if pattern and f >= pattern["from"]:
                    px = im.load()
                    bx, by, bw, bh = pattern["bbox"]
                    n = int(bw * bh * pattern["density"])
                    for _ in range(n):
                        px[bx + rng.randrange(bw), by + rng.randrange(bh)] = pattern["value"]
                im.save(fdir / f"f{f:03d}.png")
            out = td / f"{name}.mp4"
            enc = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-framerate", "30",
                 "-i", str(fdir / "f%03d.png"), "-c:v", "libx264",
                 "-pix_fmt", "yuv420p", str(out)],
                capture_output=True, text=True)
            if enc.returncode != 0:
                raise RuntimeError("fixture encode failed: " + enc.stderr)
            return str(out)

        # QuoteCard: quote lands at frame 6 (0.2 s) inside the
        # centre box; the full frame stays dark (a designed quiet
        # frame, the E1 bare-QuoteCard calibration shape).
        quote_sl = {"shots": [{"shot_id": "G2", "template": "QuoteCard",
                               "duration_s": 3.0, "props": {}}]}
        quote_man = {"env": env320, "shots": [{"shot_id": "G2", "elements": [
            {"id": "G2:quote-plate", "kind": "plate", "plate": True,
             "bbox": {"x": 96, "y": 66, "w": 128, "h": 38},
             "frames": {"from": 6, "to": 89}},
            {"id": "G2:quote", "kind": "text", "role": "quote", "plate": True,
             "text": "A QUOTED LINE", "fontSize": 20,
             "bbox": {"x": 100, "y": 70, "w": 120, "h": 30},
             "frames": {"from": 6, "to": 89}}]}]}
        good_v = make_video("qgood", {"from": 6, "bbox": (100, 70, 120, 30),
                                      "density": 0.16, "value": 110})
        seg = [{"video": good_v, "fps": 30,
                "shots": [{"shot_id": "G2", "start_frame": 0}]}]
        r = run_check(quote_sl, quote_man, seg)
        expect("check_render accepts a dark designed QuoteCard frame "
               "(elements probed present)",
               r.returncode == 0, r.stdout[-400:] + r.stderr[-200:])
        bad_v = make_video("qbad", None)
        seg = [{"video": bad_v, "fps": 30,
                "shots": [{"shot_id": "G2", "start_frame": 0}]}]
        r = run_check(quote_sl, quote_man, seg)
        expect("check_render black-screen gate fires on a pure-black QuoteCard",
               r.returncode == 1 and "black-screen gate" in r.stdout,
               r.stdout[-300:] + r.stderr[-200:])

        # LineChart: content inside the chart plate by the chart's
        # complete state (chart frames 12..80; probe at 69).
        chart_sl = {"shots": [{"shot_id": "G3", "template": "LineChart",
                               "duration_s": 3.0, "props": {}}]}
        chart_man = {"env": env320, "shots": [{"shot_id": "G3", "elements": [
            {"id": "G3:chart-plate", "kind": "plate", "plate": True,
             "bbox": {"x": 40, "y": 30, "w": 240, "h": 120},
             "frames": {"from": 12, "to": 89}},
            {"id": "G3:chart", "kind": "chart", "plate": False,
             "bbox": {"x": 60, "y": 50, "w": 200, "h": 80},
             "frames": {"from": 12, "to": 80}},
            {"id": "G3:title", "kind": "text", "role": "title", "plate": False,
             "text": "A CHART TITLE", "fontSize": 20,
             "bbox": {"x": 60, "y": 34, "w": 160, "h": 14},
             "frames": {"from": 12, "to": 89}}]}]}
        good_v = make_video("cgood", {"from": 12, "bbox": (44, 34, 232, 112),
                                      "density": 0.08, "value": 140})
        seg = [{"video": good_v, "fps": 30,
                "shots": [{"shot_id": "G3", "start_frame": 0}]}]
        r = run_check(chart_sl, chart_man, seg)
        expect("check_render accepts a chart plate with content at completion",
               r.returncode == 0, r.stdout[-400:] + r.stderr[-200:])
        seg = [{"video": bad_v, "fps": 30,
                "shots": [{"shot_id": "G3", "start_frame": 0}]}]
        r = run_check(chart_sl, chart_man, seg)
        expect("check_render centre-content fires on an empty chart plate",
               r.returncode == 1 and "chart plate is near-black" in r.stdout,
               r.stdout[-300:] + r.stderr[-200:])

    print("GATE NEGATIVE TESTS: " + ("FAIL" if failures else "PASS"))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
