#!/usr/bin/env python3
"""FROZEN FORMAT — negative tests for the determinism
spot-check's frame extraction and probe frame (post-E8 fix
build, 2026-11-24; shora synthesis item 6 / Duck's regression
requirement).

The shipped checker false-failed E8's full render 66/66 for
two measured reasons (E8 full-render record, determinism
block): (1) it extracted probe frames with `ffmpeg -ss <t>`,
which lands on wrong frames for edit-list-carrying MP4s
under ffmpeg 8.1.2; (2) it probed each shot's LAST frame,
while the key still shows the frame 0.4 s before the shot
end (dur - 13 at 30 fps) and the last frame sits inside the
boundary crossfade.

This fixture reproduces BOTH conditions synthetically:
  * an MP4 that carries an edit list (libx264 B-frames make
    the muxer write an elst; asserted from the file bytes);
  * two shots whose last 12 frames crossfade toward the next
    shot's colour, so the last frame provably differs from
    the key still while the key frame matches it exactly;
  * every frame a distinct solid colour computed from its
    index (R = 37g mod 256, G = 91g mod 256), so an extracted
    frame's identity is provable from its pixels.

  LEGACY (the shipped method, replicated inline: -ss at the
       bound last frame) -> FAILs both shots on identical
       content (the E8 false FAIL)
  GOOD new tool on the same fixture -> PASS
  GOOD new tool, probe bound mid-shot -> PASS at the bound
       frame (non-last bindings are kept)
  BAD  new tool, one still tampered -> FAIL (a genuine
       difference is still caught)

Usage: python3 tools/determinism_negative_tests.py
Exit 0 when every expectation holds.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
DETERMINISM = HERE / "determinism_check.py"

FPS = 30
DUR = 60            # frames per shot
XFADE = 12          # boundary crossfade length, frames
W, H = 320, 180


def frame_color(g: int):
    return ((37 * g) % 256, (91 * g) % 256, 128)


def shot_frame(shot: int, local: int) -> Image.Image:
    """Shot `shot`, frame `local`: the shot's own colour for
    its global index, crossfading over the last XFADE frames
    toward the NEXT shot's opening colour."""
    g = shot * DUR + local
    own = np.array(frame_color(g), dtype=np.float64)
    if local >= DUR - XFADE:
        nxt = np.array(frame_color((shot + 1) * DUR),
                       dtype=np.float64)
        alpha = (local - (DUR - XFADE) + 1) / (XFADE + 1)
        own = own * (1 - alpha) + nxt * alpha
    return Image.new("RGB", (W, H), tuple(own.astype(int)))


def run(cmd):
    return subprocess.run([str(c) for c in cmd],
                          capture_output=True, text=True)


def legacy_verdict(video: Path, start: int, bound: int,
                   still: Path) -> float:
    """The shipped checker's method, verbatim in miniature:
    ffmpeg -ss at (start + bound) / fps, golden metric,
    0.5% threshold. Returns the changed-pixel percentage."""
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "f.png"
        r = run(["ffmpeg", "-loglevel", "error", "-ss",
                 f"{(start + bound) / FPS:.3f}", "-i",
                 str(video), "-frames:v", "1", "-y", str(out)])
        if r.returncode != 0 or not out.exists():
            return 100.0
        a = np.asarray(Image.open(still).convert("RGB")
                       ).astype(np.int16)
        b = np.asarray(Image.open(out).convert("RGB")
                       ).astype(np.int16)
        delta = np.abs(a - b).max(axis=2)
        return float((delta > 8).mean() * 100)


def main() -> int:
    fails = []

    def expect(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name}"
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails.append(f"{name}: {detail}")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        frames_dir = td / "frames"
        frames_dir.mkdir()
        for shot in range(2):
            for local in range(DUR):
                shot_frame(shot, local).save(
                    frames_dir / f"f{shot * DUR + local:04d}.png")
        video = td / "seg.mp4"
        r = run(["ffmpeg", "-loglevel", "error", "-y",
                 "-framerate", str(FPS), "-i",
                 str(frames_dir / "f%04d.png"),
                 "-c:v", "libx264", "-crf", "10",
                 "-pix_fmt", "yuv420p", str(video)])
        expect("fixture video builds", r.returncode == 0,
               r.stderr[-300:])
        if r.returncode != 0:
            return 1
        expect("fixture MP4 carries an edit list (elst)",
               b"elst" in video.read_bytes())

        stills = td / "stills"
        stills.mkdir()
        # Key stills show the key frame: dur - 13, the still
        # extraction's 0.4 s holdback frame.
        for shot, sid in enumerate(["T-A", "T-B"]):
            shot_frame(shot, DUR - 13).save(
                stills / f"{sid}__final.png")
        segments = td / "segments.json"
        segments.write_text(json.dumps([{
            "video": str(video), "fps": FPS,
            "shots": [{"shot_id": "T-A", "start_frame": 0},
                      {"shot_id": "T-B", "start_frame": DUR}]}]))
        record = td / "record.json"
        record.write_text(json.dumps({"probes": [
            {"shot_id": sid, "key_still": f"{sid}__final.png",
             "frame_in_shot": DUR - 1, "fps": FPS}
            for sid in ["T-A", "T-B"]]}))

        # Frame identity is provable from pixels: the frame
        # the new extraction must land on (T-A key frame,
        # global 47) has exactly its computed colour, and the
        # crossfading last frame (59) does not.
        out = td / "probe47.png"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(video),
             "-vf", "select='eq(n\\,47)'", "-vsync", "0",
             str(out)])
        px = Image.open(out).convert("RGB").getpixel((4, 4))
        want = frame_color(47)
        expect("frame-number extraction lands on frame 47 "
               "(pixel identity)",
               all(abs(px[i] - want[i]) <= 8 for i in range(3)),
               f"pixel {px} vs computed {want}")

        # LEGACY: the shipped method false-fails this
        # identical content (the E8 defect, reproduced).
        for shot, sid in enumerate(["T-A", "T-B"]):
            pct = legacy_verdict(video, shot * DUR, DUR - 1,
                                 stills / f"{sid}__final.png")
            expect(f"LEGACY -ss at the last frame FAILs {sid} "
                   f"on identical content (old verdict)",
                   pct > 0.5, f"legacy diff {pct:.3f}%")

        # GOOD: the repaired tool passes the same fixture.
        r = run([sys.executable, DETERMINISM,
                 "--segments", segments,
                 "--preflight-record", record,
                 "--stills-dir", stills])
        expect("GOOD determinism: edit-list MP4 + crossfade, "
               "key-frame probes match (new verdict)",
               r.returncode == 0,
               r.stdout[-500:] + r.stderr[-300:])

        # GOOD: a probe bound mid-shot keeps its bound frame.
        shot_frame(0, 20).save(stills / "T-A__mid.png")
        mid_record = td / "record-mid.json"
        mid_record.write_text(json.dumps({"probes": [
            {"shot_id": "T-A", "key_still": "T-A__mid.png",
             "frame_in_shot": 20, "fps": FPS}]}))
        r = run([sys.executable, DETERMINISM,
                 "--segments", segments,
                 "--preflight-record", mid_record,
                 "--stills-dir", stills])
        expect("GOOD determinism: mid-shot bound frame is "
               "probed as bound",
               r.returncode == 0,
               r.stdout[-500:] + r.stderr[-300:])

        # BAD: a genuinely different still is still caught.
        Image.new("RGB", (W, H), (250, 250, 250)).save(
            stills / "T-B__final.png")
        r = run([sys.executable, DETERMINISM,
                 "--segments", segments,
                 "--preflight-record", record,
                 "--stills-dir", stills])
        expect("BAD determinism: a tampered still is caught",
               r.returncode != 0 and "infrastructure" in r.stdout,
               r.stdout[-500:] + r.stderr[-300:])

    print()
    if fails:
        print(f"DETERMINISM NEGATIVE TESTS: FAIL ({len(fails)})")
        for f in fails:
            print(" -", f)
        return 1
    print("DETERMINISM NEGATIVE TESTS: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
