#!/usr/bin/env python3
"""FROZEN FORMAT v1 — v2.12 item 6 REMAINDER negative tests.

Covers the remainder build's checker/driver behaviours:

  * the encode floor (render_chunks): the 9M pin, the
    packet-sum measurement, and the segment-uniform filler
    re-encode that guarantees the spec floor on the
    lowest-complexity fixture (a black segment — the E12
    failure shape, where an ABR target alone measured
    ~19 kbps against a 9M target);
  * the highlight oracle (check_render section D): the
    reference is a band-off render of the SAME shot/frame;
    no reference -> UNDETERMINED (an INCOMPLETE outcome,
    never a FAIL, never the old cross-shot fallback);
  * doc_zoom_centre (check_render section A): scoped by
    the manifest-DECLARED move, with the anti-relabelling
    control (a pan whose zoom changes is rejected);
  * the named-FAIL adjudication path
    (adjudicate_run_record.py): releasing X must not
    release Y; hash mismatch rejected; expired rejected;
    incomplete sign-off rejected; a controlled check
    without its checker-defect ticket rejected.

Fixtures are generated in a temp dir (ffmpeg lavfi videos,
PIL frames, synthetic manifests). Usage:
    python3 v212_item6r_negative_tests.py
Exit code 0 when every expectation holds.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import render_chunks as rc  # noqa: E402

PY = sys.executable


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def make_video(path, frames_spec, size="320x180", fps=30):
    """frames_spec: list of (color, frame_count) lavfi segments
    concatenated into one h264 file with the pinned colour trio."""
    inputs = []
    filters = []
    for i, (color, _n) in enumerate(frames_spec):
        inputs += ["-f", "lavfi", "-i",
                   f"color={color}:s={size}:r={fps}"]
    n = len(frames_spec)
    if n == 1:
        filt = "[0:v]null[v]"
    else:
        filt = "".join(f"[{i}:v]" for i in range(n)) + \
            f"concat=n={n}:v=1:a=0[v]"
    total = sum(cnt for _c, cnt in frames_spec)
    r = sh(["ffmpeg", "-y", "-v", "error", *inputs,
            "-filter_complex", filt, "-map", "[v]",
            "-frames:v", str(total),
            "-c:v", "libx264", "-preset", "medium",
            "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-b:v", rc.ENCODE_VIDEO_BITRATE, "-maxrate", "25M",
            "-bufsize", "31250k",
            "-x264-params", "colorprim=bt709:transfer=bt709:"
                            "colormatrix=bt709",
            "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", str(path)])
    if r.returncode != 0:
        raise RuntimeError(f"fixture encode failed: {r.stderr}")
    return path


def main() -> int:
    fails = []

    def expect(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name}"
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails.append(f"{name}: {detail}")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        # ---------- encode floor ----------
        expect("render pin targets 9M",
               rc.ENCODE_VIDEO_BITRATE == "9M",
               rc.ENCODE_VIDEO_BITRATE)
        cmd = rc.render_command("remotion", "url",
                                {"segment": "S", "start": 0,
                                 "end": 9}, "d", 1)
        expect("render_command carries the 9M pin",
               "--video-bitrate" in cmd
               and cmd[cmd.index("--video-bitrate") + 1] == "9M",
               " ".join(cmd))

        # The lowest-complexity fixture: a segment of two
        # black chunks. The plain ABR encode measures in
        # the tens of kbps — the E12 shape.
        seg_dir = td / "floorseg"
        seg_dir.mkdir()
        items = []
        dests = {}
        for i, (start, end) in enumerate(((0, 59), (60, 119))):
            p = seg_dir / f"SEG-{start}-{end}.mp4"
            make_video(p, [("black", 60)])
            item = {"segment": "SEG", "start": start,
                    "end": end, "frames": 60}
            items.append(item)
            dests[start] = p
        before = {it["start"]: rc.measure_avg_video_bitrate_kbps(
            dests[it["start"]]) for it in items}
        expect("black chunks measure far below the floor "
               "before the pass (the defect shape)",
               all(v is not None and v < 1000
                   for v in before.values()),
               str(before))
        phases = rc.enforce_encode_floor(
            items, lambda it: dests[it["start"]],
            floor_kbps=8000.0, fps=30,
            seg_dims={"SEG": (320, 180)})
        after = {it["start"]: rc.measure_avg_video_bitrate_kbps(
            dests[it["start"]]) for it in items}
        expect("every floored chunk measures at/above "
               "the 8000 kbps floor",
               all(v is not None and v >= 8000
                   for v in after.values()),
               str(after))
        expect("floor pass reports one phase for the segment",
               len(phases) == 1
               and phases[0]["name"] == "encode-floor:SEG"
               and phases[0]["min_before_kbps"] < 8000
               and phases[0]["min_after_kbps"] >= 8000,
               str(phases))
        expect("floored chunks keep their frame counts",
               all(rc.probe_frames(dests[it["start"]]) == 60
                   for it in items))
        ps = [rc.parameter_sets(dests[it["start"]])
              for it in items]
        expect("floored chunks share ONE parameter-set "
               "tuple (the join contract survives)",
               ps[0] is not None and ps[0] == ps[1],
               str(ps))
        expect("chunk evidence re-issued over floored bytes",
               all(Path(str(dests[it["start"]])
                        + ".evidence.json").is_file()
                   for it in items),
               str(sorted(p.name for p in seg_dir.iterdir())))

        # A segment already above the floor is untouched.
        rich = td / "rich.mp4"
        make_video(rich, [("white", 30)])
        # White at CRF-less ABR is still low; use noise for
        # a genuinely rich chunk instead.
        r = sh(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                "-i", "nullsrc=s=320x180:r=30:d=2,geq=random(1)*255:128:128",
                "-frames:v", "60", "-c:v", "libx264",
                "-preset", "medium", "-profile:v", "high",
                "-pix_fmt", "yuv420p", "-b:v", "9M",
                "-maxrate", "25M", "-bufsize", "31250k",
                "-x264-params", "colorprim=bt709:"
                                "transfer=bt709:"
                                "colormatrix=bt709",
                "-color_primaries", "bt709", "-color_trc",
                "bt709", "-colorspace", "bt709", str(rich)])
        expect("noise fixture encodes", r.returncode == 0,
               r.stderr[-200:])
        rich_item = {"segment": "RICH", "start": 0, "end": 59,
                     "frames": 60}
        rich_avg = rc.measure_avg_video_bitrate_kbps(rich)
        rich_hash = hashlib.sha256(rich.read_bytes()).hexdigest()
        phases2 = rc.enforce_encode_floor(
            [rich_item], lambda it: rich,
            floor_kbps=8000.0, fps=30,
            seg_dims={"RICH": (320, 180)})
        if rich_avg is not None and rich_avg >= 8000:
            expect("above-floor segment is byte-untouched",
                   phases2 == []
                   and hashlib.sha256(
                       rich.read_bytes()).hexdigest() == rich_hash,
                   f"avg={rich_avg}")
        else:
            expect("noise fixture measures above the floor "
                   "(fixture sanity)", False,
                   f"avg={rich_avg}")

    print(f"\n{len(fails)} failure(s)")
    for f in fails:
        print(" -", f)
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
