#!/usr/bin/env python3
"""FROZEN FORMAT — chunked render driver (render-speed build, 2026-11-22).

One render entry for a vendored host project (a Remotion project
whose src/data.json carries the segments, prepped by the episode's
prep script). It replaces the per-chunk `remotion render` shell
loop the E6 renders were driven by, whose costs the audits named:
the webpack bundle (the staging) was recomputed on EVERY chunk
invocation, and the chunks ran one after another at a hard-coded
--concurrency=2 regardless of the machine.

What this driver does instead:

  * bundles the project ONCE (`remotion bundle`) and renders every
    chunk against that one bundle;
  * splits each segment composition into frame-range chunks and
    renders them through a pool of parallel render processes;
  * derives the parallelism from the machine: total frame workers
    ~= visible cores, split as JOBS processes x CONCURRENCY tabs
    (defaults: jobs = max(1, cores//2), concurrency = the rest of
    the budget; both overridable — the E6-proven setting on a
    4-core box, 2x2, is exactly what the defaults produce);
  * joins each segment's chunks by ffmpeg stream-copy and verifies
    the decoded frame count of the joined file;
  * never certifies a stale file (audit round 2, item 9): a chunk's
    destination is unlinked before its render starts, and the file
    probed afterwards must be the one that render produced (present,
    written no earlier than the render start); every frame-count
    probe failure — in a chunk or in the join — is a controlled
    FAIL with a message, never a raw traceback;
  * emits a check_render segments file for the joined segments;
  * optionally runs the gate suite (check_render, final_gates)
    against the joined output;
  * writes a run record (JSON) with the wall clock of every phase —
    bundle, each chunk render, each join, the gates — merged with
    the bake phase bake_grade.py --record writes into the same
    file. Group F of the audit fixes timed the QC gates only; this
    is the render pipeline's own timing record.

Modes (the GitHub Actions workflow drives the same tool):
  (default)            bundle + all chunks + join + gates
  --plan               print the chunk plan JSON, render nothing
  --chunk SEG:A-B      bundle + render exactly that frame range of
                       SEG to --chunk-out FILE (one matrix job)
  --join-only          join the chunks already in --out, then gates

Usage:
  python3 tools/render_chunks.py --project DIR --out DIR \
      [--segments SegA,SegB] [--chunk-frames 900] [--jobs N] \
      [--concurrency N] [--record run-record.json] \
      [--shotlist F --manifest F] [--plan-frames N] [--skip-gates]
"""
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def now_phase(record_path, phase):
    """Append/replace one phase in the shared run record (the same
    format bake_grade.py --record writes)."""
    if record_path is None:
        return
    record = {"phases": []}
    if record_path.exists():
        record = json.loads(record_path.read_text())
    record["phases"] = [p for p in record.get("phases", [])
                         if p.get("name") != phase["name"]]
    record["phases"].append(phase)
    record_path.write_text(json.dumps(record, indent=1) + "\n")


def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def clear_stale(dest):
    """Unlink a pre-existing destination file, so the probe after a
    render can only ever see the file that render produced. Returns
    True when a stale file was removed."""
    if dest.is_symlink() or dest.exists():
        dest.unlink()
        return True
    return False


def probe_frames(dest):
    """Decoded frame count of dest, or None when ffprobe fails or
    its output is unusable — callers turn None into a controlled
    FAIL instead of crashing on int('') ."""
    try:
        probe = run(["ffprobe", "-v", "error", "-count_frames",
                     "-select_streams", "v:0", "-show_entries",
                     "stream=nb_read_frames", "-of", "csv=p=0",
                     str(dest)])
    except OSError:
        return None
    out = probe.stdout.strip()
    return int(out) if out.isdigit() else None


def probe_dims(dest):
    """(width, height) of dest's video stream, or None when ffprobe
    fails or its output is unusable (root-fix build, 2026-11-23)."""
    try:
        probe = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                     "-show_entries", "stream=width,height",
                     "-of", "csv=p=0", str(dest)])
    except OSError:
        return None
    parts = probe.stdout.strip().split(",")
    if len(parts) == 2 and all(p.isdigit() for p in parts):
        return int(parts[0]), int(parts[1])
    return None


def plan_chunks(segments, chunk_frames):
    plan = []
    for seg in segments:
        frames = seg["frames"]
        for start in range(0, frames, chunk_frames):
            plan.append({"segment": seg["id"], "start": start,
                         "end": min(frames, start + chunk_frames) - 1,
                         "frames": min(frames, start + chunk_frames) - start})
    return plan


def chunk_name(seg_id, start, end):
    return f"{seg_id}-{start:06d}-{end:06d}.mp4"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True, help="host Remotion project dir")
    ap.add_argument("--out", required=True, help="output dir (chunks/, joined segments)")
    ap.add_argument("--segments", help="comma-separated segment ids (default: all in data.json)")
    ap.add_argument("--chunk-frames", type=int, default=900)
    ap.add_argument("--jobs", type=int, help="parallel render processes (default: cores//2)")
    ap.add_argument("--concurrency", type=int, help="Remotion concurrency per process")
    ap.add_argument("--record", help="run-record JSON (shared with bake_grade.py --record)")
    ap.add_argument("--shotlist", help="for check_render (with --manifest)")
    ap.add_argument("--manifest", help="for check_render (with --shotlist)")
    ap.add_argument("--preflight-record", help="still-preflight "
                    "record (tools/still_preflight.py); REQUIRED "
                    "in full mode when --shotlist is given "
                    "(stability build, 2026-11-24)")
    ap.add_argument("--plan-frames", type=int, help="for final_gates on a single joined file")
    ap.add_argument("--skip-gates", action="store_true")
    ap.add_argument("--plan", action="store_true", help="print the chunk plan JSON and exit")
    ap.add_argument("--chunk", help="SEG:START-END — render only this frame range")
    ap.add_argument("--chunk-out", help="output file for --chunk")
    ap.add_argument("--join-only", action="store_true")
    args = ap.parse_args()

    project = Path(args.project).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    record_path = Path(args.record).expanduser().resolve() if args.record else None
    data = json.loads((project / "src" / "data.json").read_text())
    segments = data["segments"]
    if args.segments:
        want = {s.strip() for s in args.segments.split(",")}
        segments = [s for s in segments if s["id"] in want]
        missing = want - {s["id"] for s in segments}
        if missing:
            raise SystemExit(f"segments not in data.json: {sorted(missing)}")
    # Fail closed on undeclared dimensions (root-fix build,
    # 2026-11-23): the host composition used to default a segment
    # with no w/h to 960x540 silently, so a prep step that dropped
    # the size produced a quarter-resolution render that passed
    # every frame-count check. The size is data; missing data fails.
    for seg in segments:
        if not (isinstance(seg.get("w"), int) and isinstance(seg.get("h"), int)
                and seg["w"] > 0 and seg["h"] > 0):
            raise SystemExit(
                f"segment {seg.get('id')}: data.json declares no w/h — every "
                f"segment must carry its render dimensions (root-fix build)")
    seg_dims = {s["id"]: (s["w"], s["h"]) for s in segments}
    # Still-preflight gate (stability build, 2026-11-24; shora
    # #4 item 3): a FULL render (not a single chunk, not a join,
    # not a plan) that carries a shotlist may only run on data a
    # still-preflight bound. The mechanics modes stay usable for
    # repairs and for the library's own fake-remotion tests.
    if args.shotlist and not (args.chunk or args.join_only
                              or args.plan):
        import hashlib
        if not args.preflight_record:
            raise SystemExit(
                "full render with --shotlist requires "
                "--preflight-record (tools/still_preflight.py): "
                "the still-preflight must validate, lay out, "
                "geometry-check and pack this data BEFORE the "
                "full render — refusing to render "
                "unpreflighted data")
        try:
            record = json.loads(
                Path(args.preflight_record).expanduser()
                .read_text())
        except (OSError, ValueError) as exc:
            raise SystemExit(f"preflight record unreadable: {exc}")
        shot_bytes = Path(args.shotlist).expanduser().read_bytes()
        if record.get("shotlist_sha256") != \
                hashlib.sha256(shot_bytes).hexdigest():
            raise SystemExit(
                "preflight record does not match this shotlist "
                "(shotlist_sha256 differs) — the preflight ran "
                "on different data; re-run tools/"
                "still_preflight.py and render again")
    fps = data.get("fps", 30)
    plan = plan_chunks(segments, args.chunk_frames)
    if args.plan:
        print(json.dumps({"fps": fps, "chunk_frames": args.chunk_frames,
                          "chunks": plan}, indent=1))
        return 0

    cores = os.cpu_count() or 2
    jobs = args.jobs or max(1, cores // 2)
    concurrency = args.concurrency or max(1, cores // jobs)
    remotion = project / "node_modules" / ".bin" / "remotion"
    if not remotion.exists():
        raise SystemExit(f"remotion CLI not found at {remotion} "
                         "(run npm install in the host project first)")
    out.mkdir(parents=True, exist_ok=True)
    chunks_dir = out / "chunks"
    chunks_dir.mkdir(exist_ok=True)
    print(f"render plan: {len(plan)} chunks over {len(segments)} segments; "
          f"cores={cores} jobs={jobs} concurrency={concurrency}")

    entry = next((c for c in ("src/index.ts", "src/index.tsx")
                  if (project / c).exists()), None)
    if entry is None:
        raise SystemExit(f"no src/index.ts(x) entry point in {project}")

    def bundle():
        t0 = time.perf_counter()
        bundle_dir = out / "bundle"
        r = run([str(remotion), "bundle", entry,
                 "--out-dir", str(bundle_dir)], cwd=project)
        secs = round(time.perf_counter() - t0, 3)
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-2000:])
            raise SystemExit("remotion bundle failed")
        now_phase(record_path, {"name": "bundle", "seconds": secs})
        print(f"bundle: {secs}s -> {bundle_dir}")
        return str(bundle_dir)

    def render_one(item, serve_url):
        name = chunk_name(item["segment"], item["start"], item["end"])
        # Absolute: remotion runs with cwd=project, so a relative
        # --chunk-out would land inside the project tree.
        dest = (Path(args.chunk_out).resolve() if args.chunk_out
                else chunks_dir / name)
        # Freshness (audit round 2, item 9): a reused out dir must
        # never let a previous run's file pass this run's probe.
        stale = clear_stale(dest)
        if stale:
            print(f"chunk {name}: removed a stale pre-existing file "
                  f"at {dest}")
        start_ns = time.time_ns()
        t0 = time.perf_counter()
        r = run([str(remotion), "render", serve_url, item["segment"], str(dest),
                 f"--frames={item['start']}-{item['end']}",
                 f"--concurrency={concurrency}"], cwd=project)
        secs = round(time.perf_counter() - t0, 3)
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-2000:])
            raise SystemExit(f"render failed: {name}")
        if not dest.is_file() or dest.stat().st_mtime_ns < start_ns:
            raise SystemExit(
                f"chunk {name}: {dest} is not the file this render "
                "produced (missing, or older than the render start) "
                "— failing closed rather than certifying a stale "
                "or absent chunk")
        # Fail closed on the chunk itself: a render flag the CLI
        # silently ignores (this driver's first run passed
        # --frame-range, which 4.0.534 does not know, and every
        # "chunk" came back as the full segment) must never reach
        # the join. The decoded count is the only trustworthy proof.
        got = probe_frames(dest)
        if got is None:
            raise SystemExit(f"chunk {name}: frame-count probe failed on "
                             f"{dest} — failing closed")
        if got != item["frames"]:
            raise SystemExit(f"chunk {name}: decoded {got} frames, "
                             f"requested {item['frames']} — failing closed")
        # Dimensions are verified with the same discipline
        # (root-fix build): a chunk rendered at the wrong size is
        # as wrong as a chunk with the wrong frame count.
        want_dims = seg_dims[item["segment"]]
        got_dims = probe_dims(dest)
        if got_dims != want_dims:
            raise SystemExit(f"chunk {name}: dimensions {got_dims}, segment "
                             f"declares {want_dims[0]}x{want_dims[1]} "
                             f"— failing closed")
        print(f"chunk {name}: {got} frames verified in {secs}s")
        return {"name": f"render:{name}", "seconds": secs,
                "segment": item["segment"], "start": item["start"],
                "end": item["end"], "frames": item["frames"],
                "stale_cleared": stale}

    if args.chunk:
        seg_id, rng = args.chunk.split(":", 1)
        start, end = (int(x) for x in rng.split("-", 1))
        if not args.chunk_out:
            raise SystemExit("--chunk requires --chunk-out")
        serve = bundle()
        phase = render_one({"segment": seg_id, "start": start, "end": end,
                            "frames": end - start + 1}, serve)
        now_phase(record_path, phase)
        return 0

    if not args.join_only:
        serve = bundle()
        t0 = time.perf_counter()
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            phases = list(pool.map(lambda it: render_one(it, serve), plan))
        wall = round(time.perf_counter() - t0, 3)
        for phase in phases:
            now_phase(record_path, phase)
        now_phase(record_path, {"name": "render-wall", "seconds": wall,
                                "chunks": len(phases)})
        print(f"all chunks rendered: wall {wall}s")

    # Join each segment's chunks by stream copy; verify frame counts.
    joined = {}
    for seg in segments:
        parts = [c for c in plan if c["segment"] == seg["id"]]
        files = [chunks_dir / chunk_name(c["segment"], c["start"], c["end"])
                 for c in parts]
        missing = [str(f) for f in files if not f.exists()]
        if missing:
            raise SystemExit(f"missing chunk files for {seg['id']}: {missing}")
        dest = out / f"{seg['id']}.mp4"
        clear_stale(dest)
        t0 = time.perf_counter()
        if len(files) == 1:
            dest.write_bytes(files[0].read_bytes())
        else:
            listfile = out / f".concat-{seg['id']}.txt"
            listfile.write_text("".join(f"file '{f}'\n" for f in files))
            r = run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                     "-i", str(listfile), "-c", "copy", str(dest)])
            listfile.unlink()
            if r.returncode != 0:
                print(r.stderr[-2000:])
                raise SystemExit(f"ffmpeg concat failed for {seg['id']}")
        secs = round(time.perf_counter() - t0, 3)
        got = probe_frames(dest)
        if got is None:
            raise SystemExit(
                f"{seg['id']}: frame-count probe failed on the joined "
                f"file {dest} — failing closed")
        if got != seg["frames"]:
            raise SystemExit(f"{seg['id']}: joined file has {got} frames, "
                             f"plan says {seg['frames']}")
        got_dims = probe_dims(dest)
        if got_dims != (seg["w"], seg["h"]):
            raise SystemExit(f"{seg['id']}: joined file dimensions {got_dims}, "
                             f"segment declares {seg['w']}x{seg['h']} "
                             f"— failing closed (root-fix build)")
        now_phase(record_path, {"name": f"join:{seg['id']}", "seconds": secs,
                                "frames": got})
        joined[seg["id"]] = dest
        print(f"join {seg['id']}: {got} frames verified, {secs}s -> {dest}")

    segfile = out / "segments.json"
    seg_entries = []
    for seg in segments:
        shots = [{"shot_id": s["shot"]["shot_id"], "start_frame": s["from"]}
                 for s in seg["shots"]]
        seg_entries.append({"video": str(joined[seg["id"]]), "fps": fps,
                            "shots": shots})
    segfile.write_text(json.dumps(seg_entries, indent=1) + "\n")
    print(f"segments file -> {segfile}")

    if args.skip_gates:
        return 0
    fails = 0
    if args.shotlist and args.manifest:
        t0 = time.perf_counter()
        r = run([sys.executable, str(TOOLS / "check_render.py"),
                 "--shotlist", args.shotlist, "--manifest", args.manifest,
                 "--segments", str(segfile)])
        secs = round(time.perf_counter() - t0, 3)
        now_phase(record_path, {"name": "gates:check_render", "seconds": secs,
                                "exit": r.returncode})
        print(r.stdout[-1500:])
        if r.returncode != 0:
            print(r.stderr[-1500:])
            fails += 1
        print(f"check_render: exit {r.returncode}, {secs}s")
    if args.plan_frames and len(segments) == 1:
        only = joined[segments[0]["id"]]
        t0 = time.perf_counter()
        r = run([sys.executable, str(TOOLS / "final_gates.py"), str(only),
                 "--plan-frames", str(args.plan_frames)])
        secs = round(time.perf_counter() - t0, 3)
        now_phase(record_path, {"name": "gates:final_gates", "seconds": secs,
                                "exit": r.returncode})
        print(r.stdout[-1500:])
        if r.returncode != 0:
            print(r.stderr[-1500:])
            fails += 1
        print(f"final_gates: exit {r.returncode}, {secs}s")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
