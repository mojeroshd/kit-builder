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
  * runs the determinism spot-check (determinism_check.py) as
    part of the join whenever the preflight record and its
    stills are available to the join, recording its verdict in
    the run record (R4-C, post-E8 fix build);
  * runs the gate suite (check_render, final_gates) against the
    joined output, consuming check_render's machine-readable
    outcomes (--outcomes-out) when the checker writes them and
    its exit code as the fallback for older invocations. The
    join is DECOUPLED from any single gate line (shora
    synthesis decision 2): the joined segments and segments.json
    are written before the gates run, every non-PASS outcome is
    named in the run record's gate_outcomes (check id, section,
    outcome, in the six-state vocabulary PASS / FAIL /
    ADJUDICATED / NOT_APPLICABLE / BLOCKED / ERROR), and the
    driver's exit reflects only BLOCKED / ERROR or
    unadjudicated FAIL outcomes — one adjudicated line no
    longer withholds every segment (the E8 join failure mode);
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
      [--shotlist F --manifest F] [--plan-frames N]
      [--preflight-record F] [--stills-dir D] [--check-render F]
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
    # K2a (W-11): the run record is hash-bound downstream —
    # write its canonical bytes, never a text stream.
    record_path.write_bytes(
        (json.dumps(record, indent=1) + "\n").encode("utf-8"))


def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


# --- gate outcomes (post-E8 fix build; shora synthesis decision 2)
# The six-state outcome vocabulary. The join's exit reflects only
# BLOCKING outcomes; PASS / ADJUDICATED / NOT_APPLICABLE are
# recorded and printed, never hidden, but never block the segments.
OUTCOME_VOCABULARY = ("PASS", "FAIL", "ADJUDICATED",
                      "NOT_APPLICABLE", "BLOCKED", "ERROR",
                      "INCOMPLETE")
BLOCKING_OUTCOMES = {"FAIL", "BLOCKED", "ERROR", "INCOMPLETE"}
_OUTCOME_ALIASES = {"OK": "PASS", "PASSED": "PASS", "FAILED": "FAIL",
                    "NA": "NOT_APPLICABLE", "N/A": "NOT_APPLICABLE",
                    "NOT APPLICABLE": "NOT_APPLICABLE"}


def normalize_outcome(raw):
    """One outcome string -> the six-state vocabulary. An
    unrecognised or empty outcome is a checker-side reporting
    malfunction, so it normalizes to ERROR, never to a content
    FAIL and never to PASS."""
    o = str(raw or "").strip().upper()
    o = _OUTCOME_ALIASES.get(o, o)
    return o if o in OUTCOME_VOCABULARY else "ERROR"


def record_gate_outcomes(record_path, entries):
    """Merge gate outcome entries into the run record's top-level
    gate_outcomes list, keyed by (gate, check_id) so a re-run
    replaces its own lines instead of duplicating them. The
    phases list (bake_grade.py / now_phase) is left untouched."""
    if record_path is None or not entries:
        return
    record = {"phases": []}
    if record_path.exists():
        record = json.loads(record_path.read_text())
    keys = {(e.get("gate"), e.get("check_id")) for e in entries}
    kept = [e for e in record.get("gate_outcomes", [])
            if (e.get("gate"), e.get("check_id")) not in keys]
    record["gate_outcomes"] = kept + entries
    record_path.write_bytes(
        (json.dumps(record, indent=1) + "\n").encode("utf-8"))


def report_outcomes(entries):
    """Name every non-PASS outcome loudly, in plain sight."""
    for e in entries:
        if e["outcome"] != "PASS":
            print(f"GATE OUTCOME {e['gate']} "
                  f"[{e.get('section') or '-'}] {e['check_id']}: "
                  f"{e['outcome']}"
                  + (f" — {e['detail']}" if e.get("detail") else ""))


def parse_outcomes(data):
    """Tolerant reader for check_render's --outcomes-out JSON:
    a bare list of outcome objects, or an object carrying the
    list under outcomes / checks / lines / results. Each entry
    names its check (check_id / check / id), its section and its
    outcome (outcome / status / result).

    The producer's own shape (check_render post-E8 fix build) is
    a summary object: {overall, exit_code, sections{A..I:
    {outcome, fail, adjudicated}}, adjudicated[{check_id, line,
    register_id, reason}], failures[{check_id, line}], notes[]}.
    It expands to one entry per failure (FAIL) and per
    adjudicated line (ADJUDICATED), plus one entry per section
    whose outcome is BLOCKED or ERROR without a failure line
    (a missing segment video, a checker malfunction) so the
    join's blocking logic sees exactly what the checker
    decided — no more, no less."""
    if isinstance(data, dict) and isinstance(data.get("sections"), dict) \
            and (isinstance(data.get("failures"), list)
                 or isinstance(data.get("adjudicated"), list)):
        entries = []
        for item in data.get("failures") or []:
            if isinstance(item, dict):
                entries.append(_outcome_entry(item, "FAIL", len(entries)))
        for item in data.get("adjudicated") or []:
            if isinstance(item, dict):
                entries.append(_outcome_entry(
                    item, "ADJUDICATED", len(entries)))
        for section, sec in data["sections"].items():
            if not isinstance(sec, dict):
                continue
            outcome = normalize_outcome(sec.get("outcome"))
            if outcome in ("BLOCKED", "ERROR") and not any(
                    e["section"] == str(section)
                    and e["outcome"] == outcome for e in entries):
                entries.append({
                    "gate": "check_render",
                    "check_id": f"{section}:run",
                    "section": str(section), "outcome": outcome,
                    "detail": "section outcome reported by "
                              "check_render (see its output)"})
        if normalize_outcome(data.get("overall")) == "ERROR" \
                and not any(e["outcome"] == "ERROR" for e in entries):
            entries.append({
                "gate": "check_render", "check_id": "run",
                "section": "", "outcome": "ERROR",
                "detail": str(data.get("error")
                              or "check_render reported ERROR")})
        return entries
    if isinstance(data, dict):
        for key in ("outcomes", "checks", "lines", "results"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            data = [data] if data else []
    entries = []
    if not isinstance(data, list):
        return entries
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            continue
        entries.append(_outcome_entry(item, None, i))
    return entries


def _outcome_entry(item, default_outcome, i):
    check_id = str(item.get("check_id") or item.get("check")
                   or item.get("id") or f"line-{i + 1}")
    section = str(item.get("section") or "")
    if not section and ":" in check_id:
        # The producer's check_id is <section>:<shot>:<metric>.
        section = check_id.split(":", 1)[0]
    detail = str(item.get("detail") or item.get("message")
                 or item.get("line") or "")
    if item.get("register_id"):
        detail = (detail + f" (register: {item['register_id']})").strip()
    return {
        "gate": "check_render",
        "check_id": check_id,
        "section": section,
        "outcome": normalize_outcome(item.get("outcome")
                                     or item.get("status")
                                     or item.get("result")
                                     or default_outcome),
        "detail": detail,
    }


class OutcomesUnreadable(Exception):
    """The outcomes file EXISTS but cannot be read or parsed
    (v2.11, Class M1, F-46) — distinct from absent, which is
    the older-checker shape and keeps the exit-code fallback."""


def load_outcomes_file(path):
    """Parsed outcome entries from a checker's outcomes file,
    or None when the file is absent (the caller then falls
    back to the checker's exit code). A file that is present
    but unreadable raises OutcomesUnreadable: at v2.10 the
    two were conflated, so a corrupted outcomes file silently
    downgraded the gate's evidence to an exit code."""
    if not Path(path).exists():
        return None
    try:
        return parse_outcomes(json.loads(path.read_text()))
    except (OSError, ValueError) as exc:
        raise OutcomesUnreadable(
            f"{path}: {exc}") from exc


def record_self_hash(record):
    """SHA-256 of a preflight record minus its record_sha256
    field, in the codebase's _seal pattern (canonical encoding:
    JSON, sorted keys, indent 2, trailing newline) — the same
    computation package_render_inputs.py verifies with."""
    import hashlib
    body = {k: v for k, v in record.items() if k != "record_sha256"}
    enc = (json.dumps(body, sort_keys=True, ensure_ascii=False,
                      indent=2, allow_nan=False) + "\n").encode()
    return hashlib.sha256(enc).hexdigest()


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
    ap.add_argument("--samples-record", help="samples-package "
                    "record (package_render_inputs --samples); "
                    "when supplied without --preflight-record, "
                    "the join re-derives the samples kind from "
                    "the project + shotlist before recording "
                    "the determinism spot-check NOT_APPLICABLE "
                    "(v2.11, Class A1, item 12)")
    ap.add_argument("--preflight-record", help="still-preflight "
                    "record (tools/still_preflight.py); REQUIRED "
                    "in full mode when --shotlist is given "
                    "(stability build, 2026-11-24); at the join "
                    "it also feeds the determinism spot-check")
    ap.add_argument("--stills-dir", help="preflight stills dir for "
                    "the join's determinism spot-check (default: "
                    "the stills_dir named in the preflight record)")
    ap.add_argument("--check-render", help="check_render.py to "
                    "invoke at the gates (default: the vendored "
                    "one beside this tool)")
    ap.add_argument("--plan-frames", type=int, help="for final_gates on a single joined file")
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
        # Self-hash (R6-F12): verified when the record carries
        # one, tolerated when it does not (pre-build records).
        if "record_sha256" in record and \
                record["record_sha256"] != record_self_hash(record):
            raise SystemExit(
                "preflight record fails its own record_sha256 "
                "self-hash — the record was altered after the "
                "preflight wrote it; re-run tools/"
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
            # K2a (W-14): ffmpeg reads the list's bytes as-is;
            # write them exactly, on every OS.
            listfile.write_bytes(
                "".join(f"file '{f}'\n" for f in files).encode("utf-8"))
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
    # K2a (W-14): segments.json is consumed by hash-bound
    # gates downstream — canonical bytes only.
    segfile.write_bytes(
        (json.dumps(seg_entries, indent=1) + "\n").encode("utf-8"))
    print(f"segments file -> {segfile}")

    # The joined segments and segments.json are already written
    # at this point, on purpose: the gates below REPORT on them,
    # they do not gate their existence (join decoupling, shora
    # synthesis decision 2).
    fails = 0

    # --- determinism spot-check, as part of the join (R4-C) ----
    det_entries = []
    if args.preflight_record:
        rec_path = Path(args.preflight_record).expanduser()
        try:
            det_record = json.loads(rec_path.read_text())
            det_load_error = None
        except (OSError, ValueError) as exc:
            det_record, det_load_error = None, str(exc)
        if det_load_error is not None:
            det_entries.append({
                "gate": "determinism_check", "check_id": "record",
                "section": "", "outcome": "ERROR",
                "detail": f"preflight record unreadable: "
                          f"{det_load_error}"})
        elif "record_sha256" in det_record and \
                det_record["record_sha256"] != \
                record_self_hash(det_record):
            det_entries.append({
                "gate": "determinism_check", "check_id": "record",
                "section": "", "outcome": "BLOCKED",
                "detail": "preflight record fails its own "
                          "record_sha256 self-hash — refusing "
                          "to spot-check against an altered record"})
        else:
            stills_dir = None
            if args.stills_dir:
                stills_dir = Path(args.stills_dir).expanduser()
            elif det_record.get("stills_dir"):
                stills_dir = Path(det_record["stills_dir"])
            if stills_dir is None or not stills_dir.is_dir():
                det_entries.append({
                    "gate": "determinism_check",
                    "check_id": "spot-check", "section": "",
                    "outcome": "NOT_APPLICABLE",
                    "detail": "preflight stills are not available "
                              "to this join (pass --stills-dir); "
                              "the spot-check did not run"})
            else:
                t0 = time.perf_counter()
                try:
                    r = run([sys.executable,
                             str(TOOLS / "determinism_check.py"),
                             "--segments", str(segfile),
                             "--preflight-record", str(rec_path),
                             "--stills-dir", str(stills_dir)])
                    det_rc = r.returncode
                    print(r.stdout[-1500:])
                    if r.stderr:
                        print(r.stderr[-1500:])
                except OSError as exc:
                    det_rc, r = None, None
                    print(f"determinism_check could not run: {exc}")
                secs = round(time.perf_counter() - t0, 3)
                # The tool's own contract: exit 0 = every probe
                # matches, exit 1 = it ran and found drift (a
                # content FAIL). Anything else — a crash, a
                # traceback, an unusable invocation — is a tool
                # malfunction: ERROR, distinct from FAIL.
                if det_rc == 0:
                    det_outcome = "PASS"
                elif det_rc == 1:
                    det_outcome = "FAIL"
                else:
                    det_outcome = "ERROR"
                now_phase(record_path, {
                    "name": "gates:determinism_check",
                    "seconds": secs, "exit": det_rc,
                    "outcome": det_outcome})
                det_entries.append({
                    "gate": "determinism_check",
                    "check_id": "spot-check", "section": "",
                    "outcome": det_outcome,
                    "detail": "joined frames compared against the "
                              "preflight key stills"
                              if det_outcome == "PASS" else
                              "determinism_check exit "
                              f"{det_rc} (see output above)"})
                print(f"determinism_check: {det_outcome}, {secs}s")
    elif args.samples_record:
        # v2.11 (Class A1, item 12): a samples join records
        # the determinism spot-check NOT_APPLICABLE — but only
        # after the samples kind RE-DERIVES from the packaged
        # project against the bound shotlist. The record's
        # declared kind is not trusted: a full packet labelled
        # samples is an ERROR here, not an N/A.
        sr_detail, sr_outcome = None, "NOT_APPLICABLE"
        try:
            import hashlib
            sr = json.loads(Path(args.samples_record)
                            .expanduser().read_text())
            sl_bytes = Path(args.shotlist).expanduser() \
                .read_bytes() if args.shotlist else b""
            if not args.shotlist or sr.get("shotlist_sha256") \
                    != hashlib.sha256(sl_bytes).hexdigest():
                sr_outcome = "ERROR"
                sr_detail = ("the samples record does not "
                             "bind the join's shotlist by "
                             "hash — the samples derivation "
                             "cannot run")
            else:
                import importlib.util as _ilu
                _spec = _ilu.spec_from_file_location(
                    "package_render_inputs",
                    TOOLS / "package_render_inputs.py")
                _pri = _ilu.module_from_spec(_spec)
                _spec.loader.exec_module(_pri)
                _data = json.loads(
                    (Path(args.project) / "src" / "data.json")
                    .read_text())
                _pkg_ids, _pkg_res = _pri._data_envelope(_data)
                _plan_ids = [s["shot_id"] for s in
                             json.loads(sl_bytes)["shots"]]
                _kind = _pri.derive_package_kind(
                    _pkg_ids, _pkg_res, _plan_ids)
                if _kind != "SAMPLES":
                    sr_outcome = "ERROR"
                    sr_detail = ("the package claims samples "
                                 "but derives " + _kind
                                 + " against the plan envelope "
                                 "— refusing the NOT_APPLICABLE "
                                 "determinism record")
                else:
                    sr_detail = ("samples kind re-derived "
                                 "against the plan envelope "
                                 "(package_render_inputs "
                                 "derivation); no preflight "
                                 "record exists for a samples "
                                 "join, so the spot-check did "
                                 "not run")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            sr_outcome = "ERROR"
            sr_detail = ("the samples derivation could not "
                         "run: " + str(exc)[:160])
        det_entries.append({
            "gate": "determinism_check", "check_id": "spot-check",
            "section": "", "outcome": sr_outcome,
            "detail": sr_detail})
    elif args.shotlist:
        det_entries.append({
            "gate": "determinism_check", "check_id": "spot-check",
            "section": "", "outcome": "NOT_APPLICABLE",
            "detail": "no --preflight-record supplied to this "
                      "join; the spot-check did not run"})
    if det_entries:
        report_outcomes(det_entries)
        record_gate_outcomes(record_path, det_entries)
        # Determinism is a recorded SPOT-CHECK (R4-C's letter): a
        # FAIL means the sampled frames drifted past the threshold
        # — on E8 the frame-accurate checker still reports textured
        # shots above the uncalibrated 0.5% line (bake grain +
        # 1080->540 downscale), so a FAIL is printed loudly and
        # recorded in gate_outcomes for triage but does NOT fail
        # the join (post-E8 fix build, coordinator ruling at
        # integration; the threshold itself is unchanged). BLOCKED
        # (an altered preflight record) and ERROR (the checker
        # malfunctioned) still block: both mean the evidence itself
        # cannot be trusted.
        for e in det_entries:
            if e["outcome"] == "FAIL":
                print("determinism_check FAIL — recorded in "
                      "gate_outcomes for triage; the spot-check "
                      "does not block the join (R4-C)")
        fails += sum(1 for e in det_entries
                     if e["outcome"] in ("BLOCKED", "ERROR"))

    # --- check_render, decoupled (synthesis decision 2) --------
    if args.shotlist and args.manifest:
        checker = Path(args.check_render).expanduser() \
            if args.check_render else TOOLS / "check_render.py"
        outcomes_path = out / "check_render-outcomes.json"
        clear_stale(outcomes_path)
        t0 = time.perf_counter()
        r = run([sys.executable, str(checker),
                 "--shotlist", args.shotlist,
                 "--manifest", args.manifest,
                 "--segments", str(segfile),
                 "--outcomes-out", str(outcomes_path)])
        outcomes_unreadable = None
        try:
            entries = load_outcomes_file(outcomes_path)
        except OutcomesUnreadable as exc:
            entries = None
            outcomes_unreadable = str(exc)
        if entries is None and outcomes_unreadable is None \
                and r.returncode == 2:
            # An older checker rejects --outcomes-out outright
            # (argparse usage error): re-run without it and fall
            # back to its exit code, the pre-outcomes contract.
            r = run([sys.executable, str(checker),
                     "--shotlist", args.shotlist,
                     "--manifest", args.manifest,
                     "--segments", str(segfile)])
            try:
                entries = load_outcomes_file(outcomes_path)
            except OutcomesUnreadable as exc:
                entries = None
                outcomes_unreadable = str(exc)
        secs = round(time.perf_counter() - t0, 3)
        now_phase(record_path, {"name": "gates:check_render",
                                "seconds": secs,
                                "exit": r.returncode})
        print(r.stdout[-1500:])
        if r.returncode != 0:
            print(r.stderr[-1500:])
        if outcomes_unreadable is not None:
            # v2.11 (Class M1, F-46): the outcomes file exists
            # but could not be read — the gate's evidence is
            # downgraded, and the record says so as an
            # INCOMPLETE outcome instead of silently falling
            # back to the exit code.
            entries = [{"gate": "check_render",
                        "check_id": "check_render:overall",
                        "section": "", "outcome": "INCOMPLETE",
                        "detail": "checker outcomes file "
                                  "unreadable ("
                                  + outcomes_unreadable
                                  + ") — the outcomes evidence "
                                  "could not be read, so the "
                                  "gate did not complete "
                                  "(v2.11, Class M1, F-46)"}]
            fails += 1
        elif entries is None:
            # No outcomes file: the exit code is the whole
            # verdict (older invocations). A code outside 0/1 is
            # a checker malfunction — ERROR, not a content FAIL.
            outcome = {0: "PASS", 1: "FAIL"}.get(r.returncode,
                                                 "ERROR")
            entries = [{"gate": "check_render",
                        "check_id": "check_render:overall",
                        "section": "", "outcome": outcome,
                        "detail": f"no outcomes file; exit code "
                                  f"{r.returncode} is the verdict"}]
            if r.returncode != 0:
                fails += 1
        else:
            if not entries and r.returncode not in (0, 1):
                entries = [{"gate": "check_render",
                            "check_id": "check_render:overall",
                            "section": "", "outcome": "ERROR",
                            "detail": f"checker wrote no outcomes "
                                      f"and exited {r.returncode}"}]
            blocking = [e for e in entries
                        if e["outcome"] in BLOCKING_OUTCOMES]
            fails += len(blocking)
            print(f"check_render outcomes: "
                  f"{len(entries)} lines, "
                  f"{len(blocking)} blocking "
                  f"(exit {r.returncode} superseded by the "
                  f"outcomes file where they disagree)")
        report_outcomes(entries)
        record_gate_outcomes(record_path, entries)
        print(f"check_render: {secs}s, segments preserved at "
              f"{segfile} regardless of gate lines")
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
        fg_outcome = {0: "PASS", 1: "FAIL"}.get(r.returncode, "ERROR")
        fg_entries = [{"gate": "final_gates",
                       "check_id": "final_gates:overall",
                       "section": "", "outcome": fg_outcome,
                       "detail": f"exit code {r.returncode}"}]
        report_outcomes(fg_entries)
        record_gate_outcomes(record_path, fg_entries)
        print(f"final_gates: exit {r.returncode}, {secs}s")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
