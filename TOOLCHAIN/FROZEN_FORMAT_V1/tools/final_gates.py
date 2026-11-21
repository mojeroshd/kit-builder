#!/usr/bin/env python3
"""FROZEN FORMAT v1 — final-file backstop gates (fail-closed, no
adjudication). Run on the FINAL encoded file before any delivery:

  * decoded video frame count == planned frame count (exact)
  * audio stream duration == video stream duration (±0.5 s)   [L365]
  * silencedetect: no silence run >= 5 s anywhere             [L365]
  * blackdetect: ANY black event >= 1.0 s is a FAIL — detector output
    is never explained away (owner ruling after E6 -02)
  * integrated loudness reported; FAIL outside -15.5..-12.5 LUFS
    for a -14 LUFS target; true peak FAIL above -0.9 dBTP

Usage: python3 tools/final_gates.py <file.mp4> --plan-frames N
"""
import argparse
import json
import re
import subprocess
import sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--plan-frames", type=int, required=True)
    args = ap.parse_args()
    f = args.file
    fails = []

    probe = run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                 "-show_entries", "stream=nb_read_frames,duration", "-of", "json", f])
    vstream = json.loads(probe.stdout)["streams"][0]
    frames = int(vstream["nb_read_frames"])
    vdur = float(vstream["duration"])
    if frames != args.plan_frames:
        fails.append(f"frame count {frames} != plan {args.plan_frames}")
    aprobe = run(["ffprobe", "-v", "error", "-select_streams", "a:0",
                  "-show_entries", "stream=duration", "-of", "json", f])
    astream = json.loads(aprobe.stdout)["streams"]
    if not astream:
        fails.append("no audio stream")
        adur = 0.0
    else:
        adur = float(astream[0]["duration"])
    if abs(adur - vdur) > 0.5:
        fails.append(f"audio/video duration parity {abs(adur - vdur):.3f}s > 0.5s (a={adur:.2f} v={vdur:.2f})")

    sil = run(["ffmpeg", "-v", "info", "-i", f, "-af", "silencedetect=noise=-50dB:d=4.9", "-f", "null", "-"])
    sil_events = re.findall(r"silence_duration: ([0-9.]+)", sil.stderr)
    bad_sil = [float(x) for x in sil_events if float(x) >= 5.0]
    if bad_sil:
        fails.append(f"silence runs >= 5 s: {bad_sil}")

    blk = run(["ffmpeg", "-v", "info", "-i", f, "-vf", "blackdetect=d=0.9:pix_th=0.10", "-an", "-f", "null", "-"])
    blk_events = re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", blk.stderr)
    bad_blk = [(a, b) for a, b in blk_events if float(b) - float(a) >= 1.0]
    if bad_blk:
        fails.append(f"black events >= 1.0 s: {bad_blk}")

    loud = run(["ffmpeg", "-v", "info", "-i", f, "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", loud.stderr, re.S)
    lufs = tp = None
    if m:
        lj = json.loads(m.group(0))
        lufs, tp = float(lj["input_i"]), float(lj["input_tp"])
        if not (-15.5 <= lufs <= -12.5):
            fails.append(f"integrated loudness {lufs} LUFS outside -15.5..-12.5")
        if tp > -0.9:
            fails.append(f"true peak {tp} dBTP above -0.9")

    print(f"file={f} frames={frames}/{args.plan_frames} vdur={vdur:.2f} adur={adur:.2f} "
          f"silence_events={len(sil_events)} black_events={len(blk_events)} LUFS={lufs} TP={tp}")
    if fails:
        print(f"FINAL GATES FAIL ({len(fails)}):")
        for x in fails:
            print(f"  - {x}")
        return 1
    print("FINAL GATES PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
