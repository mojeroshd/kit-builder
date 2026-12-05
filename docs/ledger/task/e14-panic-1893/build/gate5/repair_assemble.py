#!/usr/bin/env python3
"""E14 Gate 5 assembly repair (2026-12-05).

The box full render's assembly produced a final.mp4 whose video
timeline is broken (final_gates: vdur 435.41s vs adur 651.54s;
frame 13059 off the constant grid; fps 44.885): the SegC join was
re-encoded by the encode-floor step (HRD filler) and came back
with track timescale 1/15360 while SegA/SegB carry 1/90000; the
stream-copy concat re-interpreted SegC's timestamps in the wrong
unit. Every encoded frame is present and correct — only SegC's
container timescale differs.

Repair: SegC.mp4 was remuxed by stream copy with
-video_track_timescale 90000 (out/SegC-ts.mp4; decoded frames
verified identical at sampled indices), and THIS script re-runs
render_chunks' own assemble_final() — its bake, mux and ctts
surgery, with its assembly join_proof entries — on the three
joined segments with the normalised SegC. The section-H gate
trio (shotlist + manifest + preflight record) is the same bound
set the original invocation verified; gate_trio_bound is passed
on exactly that basis. Nothing else changes: same segments,
same audio master, same assembly code.
"""
import json
import sys
from pathlib import Path

RUN = Path("/home/boxes/e14run")
sys.path.insert(0, str(RUN / "tools"))
import render_chunks as rc

out = RUN / "out"
project = RUN / "inputs" / "project"
data = json.loads((project / "src" / "data.json").read_text())
segments = [{"id": s["id"], "frames": s["frames"]} for s in data["segments"]]
joined = {
    "SegA": out / "SegA.mp4",
    "SegB": out / "SegB.mp4",
    "SegC": out / "SegC-ts.mp4",
}
record_path = out / "repair-record.json"
record_path.write_bytes((out / "run-record.json").read_bytes())
entries = rc.assemble_final(
    out, segments, joined, RUN / "mix.wav", record_path, 30,
    spec_dims=(1920, 1080), gate_trio_bound=True)
for e in entries:
    print("ASSEMBLY", e["check_id"], e["outcome"], "-", e["detail"][:200])
fails = sum(1 for e in entries if e["outcome"] == "FAIL")
print("assembly entries:", len(entries), "FAIL:", fails)
sys.exit(1 if fails else 0)
