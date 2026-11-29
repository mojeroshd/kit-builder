#!/usr/bin/env python3
"""v2.11 Batch 12 (W2 + W3-lite) fixtures.

W2 — dependency-aware invalidation on the full-render
path (render_chunks.py): a chunk whose inputs are
unchanged is not re-rendered; its Batch 11 evidence is
carried forward by input hash. Planted changes to a
template, a font file, the limits and a two-hop file
(chart.mjs, ERRATA-1 E-5) each fire invalidation; stale
evidence is caught. The clean-vs-incremental comparison
runs on its trimmed schedule and detects a planted
1-frame defect.

W3-lite — the synchronous dispatch runner
(dispatch_runner.py): registered steps run sequentially
against a hash-bound artifact; a superseded artifact
hash discards the run's results; a step overrunning its
timeout is killed (INCOMPLETE, no leaked child); steps
carrying a dispatch estimate consume Singleton 42's
quota guard (quota_guard.py) — boxes by default,
refusal when no pool fits, refusal when unguarded.

Every fixture drives the real CLIs end-to-end (the
Batch 8 acceptance rule) against the Batch 11
fake-remotion harness pattern, extended: the fake
project carries the full build graph (src/frozen,
fonts, limits, package files, public assets) and the
fake remotion APPENDS every invocation to a log, so
carry-forward is proven by the renderer's own
invocation log — the checker does not grade itself.

  B12-1  carry-forward must-build (+ first-run control)
  B12-2  template change fires invalidation
  B12-3  font-file change fires invalidation
  B12-4  limits change fires invalidation
  B12-5  E-5 transitive change (chart.mjs) fires
  B12-6  stale evidence caught (data change / dropped
         evidence / altered chunk bytes)
  B12-7  clean-vs-incremental comparison (due + honest;
         1-frame plant; not-due)
  B12-8  runner: sequential order, committed results,
         valid tal-run-record
  B12-9  runner: superseded artifact hash discards
  B12-10 runner: timeout kills the step's whole process
         group (INCOMPLETE, no leaked child)
  B12-11 runner: quota guard consumption (refusal,
         boxes default + settle, unguarded refusal)

Usage: python3 scripts/test_v211_batch12.py
Exit 0 when every expectation holds.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
DRIVER = TOOLS / "render_chunks.py"
RUNNER = TOOLS / "dispatch_runner.py"

FAKE_REMOTION = """#!/bin/sh
echo "$1" >> "$TAL_RENDER_FAKE_LOG"
if [ "$1" = "bundle" ]; then
  prev=""; out=""
  for a in "$@"; do [ "$prev" = "--out-dir" ] && out="$a"; prev="$a"; done
  mkdir -p "$out"
  exit 0
fi
if [ "$1" = "render" ]; then
  seg="$3"; dest="$4"; frames=""
  for a in "$@"; do case "$a" in --frames=*) frames="${a#--frames=}";; esac; done
  start="${frames%-*}"; end="${frames#*-}"
  echo "render $seg:$start-$end" >> "$TAL_RENDER_FAKE_LOG"
  src=$(printf '%s/%s-%06d-%06d.mp4' "$TAL_RENDER_FAKE_CHUNKS_DIR" "$seg" "$start" "$end")
  cp "$src" "$dest"
  exit 0
fi
exit 0
"""

CHUNK_FRAMES = 45
SEGMENTS = ("SegA", "SegB")
INPUT_KEYS = {"data", "templates", "fonts", "limits",
              "assets", "encoder"}


def run(args, env=None):
    return subprocess.run([sys.executable, *args],
                          capture_output=True, text=True, env=env)


def ff(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *args],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg fixture failed: {args}: {r.stderr}")
    return r


def decoded_frames(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames",
         "-select_streams", "v:0", "-show_entries",
         "stream=nb_read_frames", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True)
    out = r.stdout.strip()
    return int(out) if out.isdigit() else None


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def self_hash(record):
    body = {k: v for k, v in record.items()
            if k != "record_sha256"}
    enc = (json.dumps(body, sort_keys=True, ensure_ascii=False,
                      indent=2, allow_nan=False) + "\n").encode()
    return hashlib.sha256(enc).hexdigest()


def chunk_name(seg, start, end):
    return f"{seg}-{start:06d}-{end:06d}.mp4"


def make_chunk_file(path, offset_s):
    # PM-B13-3: setparams, not -color_* output options —
    # from a lavfi input the options lose for
    # primaries/transfer (they probe None), and the
    # chunk-evidence contract (CE-B13-2) asserts the
    # trio.
    ff(["-f", "lavfi", "-i", "testsrc=size=320x240:rate=30",
        "-ss", str(offset_s), "-frames:v", str(CHUNK_FRAMES),
        "-vf", "setparams=color_primaries=bt709:"
               "color_trc=bt709:colorspace=bt709",
        "-c:v", "libx264", "-profile:v", "high",
        "-pix_fmt", "yuv420p",
        "-video_track_timescale", "15360", str(path)])


def make_chunks_src(td):
    src = td / "chunks-src"
    src.mkdir(parents=True)
    off = 0
    for seg in SEGMENTS:
        for start in (0, CHUNK_FRAMES):
            make_chunk_file(
                src / chunk_name(seg, start,
                                 start + CHUNK_FRAMES - 1), off)
            off += 10
    return src


def make_project(td):
    """The fake host project, carrying the full build
    graph W2 enumerates: vendored library tree
    (templates.tsx importing chart.mjs — the two-hop
    file), limits, the fonts pin manifest, @fontsource
    font files, package files, public assets."""
    project = td / "project"
    (project / "src" / "frozen").mkdir(parents=True)
    segs = []
    for seg in SEGMENTS:
        segs.append({"id": seg, "frames": CHUNK_FRAMES * 2,
                     "w": 320, "h": 240,
                     "shots": [{"from": 0,
                                "shot": {"shot_id": f"{seg}-S1"}}]})
    (project / "src" / "data.json").write_text(
        json.dumps({"fps": 30, "segments": segs}))
    (project / "src" / "index.tsx").write_text(
        'import {T} from "./frozen/templates";\nexport {};\n')
    (project / "src" / "frozen" / "templates.tsx").write_text(
        'import "./chart.mjs";\nimport "./layout.mjs";\n'
        "export const T = 1;\n")
    (project / "src" / "frozen" / "chart.mjs").write_text(
        "export const CHART = 1;\n")
    (project / "src" / "frozen" / "layout.mjs").write_text(
        "export const LAYOUT = 1;\n")
    (project / "src" / "frozen" / "limits.json").write_text(
        json.dumps({"music_ratio_tolerance_db": 1.0}) + "\n")
    (project / "src" / "frozen" / "limits.mjs").write_text(
        "export const LIMITS = {};\n")
    (project / "src" / "frozen" / "fonts.json").write_text(
        json.dumps({"package_versions":
                    {"@fontsource/eb-garamond": "5.3.0"}}) + "\n")
    (project / "package.json").write_text(json.dumps(
        {"name": "fixture", "private": True,
         "dependencies": {"remotion": "4.0.546",
                          "@remotion/cli": "4.0.546"}}))
    (project / "package-lock.json").write_text(json.dumps(
        {"name": "fixture", "lockfileVersion": 3}))
    pub = project / "public" / "img"
    pub.mkdir(parents=True)
    (pub / "a1.jpg").write_bytes(b"\xff\xd8\xff\xd9")
    fonts = (project / "node_modules" / "@fontsource"
             / "eb-garamond" / "files")
    fonts.mkdir(parents=True)
    (fonts / "eb-garamond-latin-400-normal.woff2").write_bytes(
        b"FAKEFONT-garamond-400")
    bin_dir = project / "node_modules" / ".bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    stub = bin_dir / "remotion"
    stub.write_text(FAKE_REMOTION)
    stub.chmod(0o755)
    return project


class Harness:
    def __init__(self, td, name):
        self.dir = td / name
        self.dir.mkdir(parents=True)
        self.project = make_project(self.dir)
        self.src = make_chunks_src(self.dir)
        self.log = self.dir / "remotion.log"
        self.log.write_text("")
        self.env = dict(os.environ, TAL_RENDER_FAKE_CHUNKS_DIR=str(self.src),
                        TAL_RENDER_FAKE_LOG=str(self.log))
        self.out = self.dir / "out"

    def full_run(self, *extra):
        return run([str(DRIVER), "--project", str(self.project),
                    "--out", str(self.out),
                    "--chunk-frames", str(CHUNK_FRAMES),
                    "--record", str(self.out / "run-record.json"),
                    *extra], env=self.env)

    def log_lines(self):
        return [ln for ln in
                self.log.read_text().splitlines() if ln]

    def renders(self):
        return [ln for ln in self.log_lines()
                if ln.startswith("render ")]

    def bundles(self):
        return [ln for ln in self.log_lines() if ln == "bundle"]

    def evidence(self, seg, start):
        p = Path(str(self.out / "chunks" / chunk_name(
            seg, start, start + CHUNK_FRAMES - 1))
            + ".evidence.json")
        return json.loads(p.read_text()) if p.exists() else {}

    def record(self):
        p = self.out / "run-record.json"
        return json.loads(p.read_text()) if p.exists() else {}


def main() -> int:
    fails = []

    def expect(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name}"
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails.append(f"{name}: {detail}")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        # ---------- B12-1: carry-forward must-build ----------
        h = Harness(td, "b1")
        r1 = h.full_run()
        ev1 = h.evidence("SegA", 0)
        expect("B12-1 first full run builds and joins (control)",
               r1.returncode == 0 and len(h.renders()) == 4
               and (h.out / "SegA.mp4").exists()
               and decoded_frames(h.out / "SegA.mp4")
               == CHUNK_FRAMES * 2,
               f"rc={r1.returncode} renders={len(h.renders())} "
               f"{r1.stdout[-300:]} {r1.stderr[-300:]}")
        rp = run([str(DRIVER), "--project", str(h.project),
                  "--out", str(h.out), "--chunk-frames",
                  str(CHUNK_FRAMES), "--plan"], env=h.env)
        plan = {}
        try:
            plan = {c["segment"] + ":" + str(c["start"]): c
                    for c in json.loads(rp.stdout)["chunks"]}
        except (ValueError, KeyError):
            pass
        r2 = h.full_run()
        rec2 = h.record()
        render_phases = [p for p in rec2.get("phases", [])
                         if p.get("name", "").startswith("render:")]
        expect("B12-1 unchanged inputs: every chunk carried "
               "forward by input hash (no re-render, no "
               "re-bundle), evidence accepted by hash",
               r2.returncode == 0 and len(h.renders()) == 4
               and len(h.bundles()) == 1
               and bool(ev1.get("input_hash"))
               and set(ev1.get("inputs_sha256", {})) == INPUT_KEYS
               and plan.get("SegA:0", {}).get("input_hash")
               == ev1.get("input_hash")
               and len(render_phases) == 4
               and all(p.get("carried") for p in render_phases),
               f"rc={r2.returncode} renders={len(h.renders())} "
               f"bundles={len(h.bundles())} ev={ev1} "
               f"phases={render_phases} {r2.stdout[-300:]}")

        # ---------- B12-2..B12-5: planted input changes ----------
        h2 = Harness(td, "b2")
        h2.full_run()
        base = h2.evidence("SegA", 0)

        def plant(name, path, mutate, category):
            before = len(h2.renders())
            mutate(path)
            r = h2.full_run()
            ev = h2.evidence("SegA", 0)
            changed = (ev.get("inputs_sha256", {}).get(category)
                       != base.get("inputs_sha256", {}).get(category))
            others_same = all(
                ev.get("inputs_sha256", {}).get(k)
                == base.get("inputs_sha256", {}).get(k)
                for k in INPUT_KEYS - {category, "data"})
            ok = (r.returncode == 0
                  and len(h2.renders()) == before + 4
                  and ev.get("input_hash") != base.get("input_hash")
                  and changed and others_same)
            expect(name, ok,
                   f"rc={r.returncode} renders "
                   f"{before}->{len(h2.renders())} changed="
                   f"{changed} others_same={others_same}")
            return ev

        frozen = h2.project / "src" / "frozen"
        base = plant("B12-2 template change fires invalidation",
                     frozen / "templates.tsx",
                     lambda p: p.write_text(
                         p.read_text() + "// plant\n"),
                     "templates")
        fonts_file = (h2.project / "node_modules" / "@fontsource"
                      / "eb-garamond" / "files"
                      / "eb-garamond-latin-400-normal.woff2")
        base = plant("B12-3 font-file change fires invalidation",
                     fonts_file,
                     lambda p: p.write_bytes(p.read_bytes() + b"x"),
                     "fonts")
        base = plant("B12-4 limits change fires invalidation",
                     frozen / "limits.json",
                     lambda p: p.write_text(
                         json.dumps({"music_ratio_tolerance_db":
                                     2.0}) + "\n"),
                     "limits")
        base = plant("B12-5 E-5 transitive change (chart.mjs, "
                     "two hops) fires invalidation",
                     frozen / "chart.mjs",
                     lambda p: p.write_text(
                         "export const CHART = 2;\n"),
                     "templates")
        graph = h2.record().get("build_graph", {})
        graph_files = (graph.get("categories", {})
                       .get("templates", {}).get("files", {}))
        expect("B12-5 the build-graph enumeration names the "
               "two-hop file (chart.mjs under templates)",
               "src/frozen/chart.mjs" in graph_files,
               f"build_graph categories="
               f"{list(graph.get('categories', {}))} "
               f"template files={sorted(graph_files)}")

        # ---------- B12-6: stale evidence caught ----------
        h3 = Harness(td, "b6")
        h3.full_run()
        data_path = h3.project / "src" / "data.json"
        data = json.loads(data_path.read_text())
        for seg in data["segments"]:
            if seg["id"] == "SegB":
                seg["shots"][0]["shot"]["shot_id"] = "SegB-S1X"
        data_path.write_text(json.dumps(data))
        before = h3.renders()
        r = h3.full_run()
        delta = h3.renders()[len(before):]
        expect("B12-6 stale evidence (SegB data changed, hash "
               "not updated) is caught: SegB re-renders, SegA "
               "is carried",
               r.returncode == 0 and len(delta) == 2
               and all(ln.startswith("render SegB:")
                       for ln in delta),
               f"rc={r.returncode} delta={delta} "
               f"{r.stdout[-300:]}")

        h3b = Harness(td, "b6b")
        h3b.full_run()
        Path(str(h3b.out / "chunks"
                 / chunk_name("SegA", 0, CHUNK_FRAMES - 1))
             + ".evidence.json").unlink()
        before = len(h3b.renders())
        r = h3b.full_run()
        delta = h3b.renders()[before:]
        expect("B12-6 dropped chunk evidence: no carry, the "
               "chunk re-renders",
               r.returncode == 0 and delta
               == ["render SegA:0-44"],
               f"rc={r.returncode} delta={delta}")

        h3c = Harness(td, "b6c")
        h3c.full_run()
        victim = (h3c.out / "chunks"
                  / chunk_name("SegB", CHUNK_FRAMES,
                               CHUNK_FRAMES * 2 - 1))
        with open(victim, "ab") as fh:
            fh.write(b"\x00")
        before = len(h3c.renders())
        r = h3c.full_run()
        delta = h3c.renders()[before:]
        expect("B12-6 chunk bytes altered under intact "
               "evidence: the evidence binding refuses the "
               "carry, the chunk re-renders",
               r.returncode == 0 and delta
               == [f"render SegB:{CHUNK_FRAMES}-"
                   f"{CHUNK_FRAMES * 2 - 1}"],
               f"rc={r.returncode} delta={delta}")

        # ---------- B12-7: clean-vs-incremental comparison ----------
        h4 = Harness(td, "b7")
        h4.full_run()
        h4.full_run()  # the incremental build: fully carried
        state = td / "compare-state.json"
        cmp_args = ["--clean-compare", "--compare-state",
                    str(state)]
        r = h4.full_run(*cmp_args)
        st = json.loads(state.read_text()) if state.exists() else {}
        outcomes = {(e.get("gate"), e.get("check_id")): e
                    for e in h4.record().get("gate_outcomes", [])}
        expect("B12-7 due comparison: clean build matches the "
               "incremental build frame-for-frame; the "
               "comparison is recorded on the schedule",
               r.returncode == 0
               and st.get("comparisons_since_change") == 1
               and st.get("cache_code_sha256")
               == sha256_file(DRIVER)
               and outcomes.get(("clean_compare", "frames:SegA"),
                                {}).get("outcome") == "PASS"
               and outcomes.get(("clean_compare", "frames:SegB"),
                                {}).get("outcome") == "PASS"
               and not (h4.out / ".clean-build").exists(),
               f"rc={r.returncode} state={st} "
               f"outcomes={list(outcomes)} {r.stdout[-300:]} "
               f"{r.stderr[-300:]}")

        # 1-frame plant: frame 10 of the incremental SegA is
        # replaced by a red frame (lossless splice — every
        # other decoded frame stays bit-exact).
        seg_a = h4.out / "SegA.mp4"
        defective = td / "defective.mp4"
        fc = ("[0:v]split=3[a][b][c];"
              "[a]trim=end_frame=10,setpts=PTS-STARTPTS[v0];"
              "[b]trim=start_frame=10:end_frame=11,"
              "setpts=PTS-STARTPTS,"
              "drawbox=x=0:y=0:w=iw:h=ih:color=red:t=fill[v1];"
              "[c]trim=start_frame=11,setpts=PTS-STARTPTS[v2];"
              "[v0][v1][v2]concat=n=3:v=1:a=0[v]")
        ff(["-i", str(seg_a), "-filter_complex", fc, "-map",
            "[v]", "-c:v", "libx264", "-qp", "0",
            "-pix_fmt", "yuv420p", "-video_track_timescale",
            "15360", str(defective)])
        defective.replace(seg_a)
        state.unlink(missing_ok=True)
        r = h4.full_run(*cmp_args)
        st = json.loads(state.read_text()) if state.exists() else {}
        outcomes = {(e.get("gate"), e.get("check_id")): e
                    for e in h4.record().get("gate_outcomes", [])}
        seg_a_outcome = outcomes.get(
            ("clean_compare", "frames:SegA"), {})
        expect("B12-7 planted 1-frame defect in the "
               "incremental output is detected and blocks "
               "(recorded as a cache bug, scratch kept)",
               r.returncode != 0
               and seg_a_outcome.get("outcome") == "FAIL"
               and seg_a_outcome.get("first_diff_frame") == 10
               and outcomes.get(("clean_compare", "frames:SegB"),
                                {}).get("outcome") == "PASS"
               and "CACHE BUG" in json.dumps(st)
               and (h4.out / ".clean-build").exists(),
               f"rc={r.returncode} segA={seg_a_outcome} "
               f"state={st} {r.stdout[-300:]}")

        state3 = td / "compare-state-3.json"
        state3.write_text(json.dumps({
            "cache_code_sha256": sha256_file(DRIVER),
            "comparisons_since_change": 3, "history": []}))
        log_before = len(h4.log_lines())
        r = run([str(DRIVER), "--project", str(h4.project),
                 "--out", str(h4.out), "--chunk-frames",
                 str(CHUNK_FRAMES), "--record",
                 str(h4.out / "run-record.json"),
                 "--clean-compare", "--compare-state",
                 str(state3)], env=h4.env)
        outcomes = {(e.get("gate"), e.get("check_id")): e
                    for e in h4.record().get("gate_outcomes", [])}
        expect("B12-7 not due (3 comparisons, cache code "
               "unchanged): no build, NOT_APPLICABLE recorded",
               r.returncode == 0
               and outcomes.get(("clean_compare", "schedule"),
                                {}).get("outcome")
               == "NOT_APPLICABLE"
               and len(h4.log_lines()) == log_before,
               f"rc={r.returncode} schedule="
               f"{outcomes.get(('clean_compare', 'schedule'))} "
               f"log {log_before}->{len(h4.log_lines())}")

        # ---------- W3-lite: the dispatch runner ----------
        rdir = td / "runner"
        rdir.mkdir()

        def write_steps(name, steps):
            p = rdir / name
            p.write_text(json.dumps(steps))
            return p

        def appender(log, text):
            return [sys.executable, "-c",
                    "import sys; open(sys.argv[1], 'a')"
                    ".write(sys.argv[2] + '\\n')",
                    str(log), text]

        # B12-8: sequential order + committed results
        artifact = rdir / "artifact.bin"
        artifact.write_bytes(b"artifact-v1")
        order_log = rdir / "order.log"
        steps = write_steps("steps-order.json", [
            {"name": n, "command": appender(order_log, n),
             "timeout_s": 10}
            for n in ("step1", "step2", "step3")])
        rec_path = rdir / "record-order.json"
        r = run([str(RUNNER), "--artifact", str(artifact),
                 "--steps", str(steps), "--record",
                 str(rec_path)])
        rec = json.loads(rec_path.read_text()) \
            if rec_path.exists() else {}
        expect("B12-8 steps run sequentially in registered "
               "order; results committed in a valid "
               "tal-run-record bound to the artifact hash",
               r.returncode == 0
               and order_log.exists()
               and order_log.read_text().splitlines()
               == ["step1", "step2", "step3"]
               and rec.get("schema") == "tal-run-record"
               and rec.get("record_sha256") == self_hash(rec)
               and rec.get("artifact_sha256")
               == sha256_file(artifact)
               and rec.get("outcome") == "PASS"
               and [p.get("name") for p in rec.get("phases", [])]
               == ["step1", "step2", "step3"]
               and all(p.get("outcome") == "PASS"
                       and not p.get("discarded")
                       for p in rec.get("phases", [])),
               f"rc={r.returncode} rec={rec} "
               f"{r.stdout[-300:]} {r.stderr[-300:]}")

        # B12-9: superseded artifact hash discards
        artifact2 = rdir / "artifact2.bin"
        artifact2.write_bytes(b"artifact-v1")
        order2 = rdir / "order2.log"
        steps2 = write_steps("steps-supersede.json", [
            {"name": "mutate",
             "command": [sys.executable, "-c",
                         "import sys; open(sys.argv[1], 'w')"
                         ".write('v2')", str(artifact2)],
             "timeout_s": 10},
            {"name": "after", "command": appender(order2, "after"),
             "timeout_s": 10}])
        rec2_path = rdir / "record-supersede.json"
        r = run([str(RUNNER), "--artifact", str(artifact2),
                 "--steps", str(steps2), "--record",
                 str(rec2_path)])
        rec2 = json.loads(rec2_path.read_text()) \
            if rec2_path.exists() else {}
        phases2 = rec2.get("phases", [])
        expect("B12-9 artifact superseded mid-run: the step's "
               "result is DISCARDED, later steps do not run, "
               "the job records BLOCKED",
               r.returncode == 2
               and rec2.get("outcome") == "BLOCKED"
               and len(phases2) == 1
               and phases2[0].get("discarded") is True
               and not order2.exists(),
               f"rc={r.returncode} rec={rec2} "
               f"{r.stdout[-300:]} {r.stderr[-300:]}")

        # B12-10: timeout plant (no leaked child)
        hb = rdir / "heartbeat.txt"
        hb_code = ("import sys, time; p = sys.argv[1]; "
                   "t = time.time() + 30\n"
                   "while time.time() < t:\n"
                   "    open(p, 'a').write('x')\n"
                   "    time.sleep(0.2)\n")
        step_code = ("import subprocess, sys, time; "
                     "subprocess.Popen([sys.executable, '-c', "
                     "sys.argv[1], sys.argv[2]]); time.sleep(30)")
        steps3 = write_steps("steps-timeout.json", [
            {"name": "sleeper",
             "command": [sys.executable, "-c", step_code,
                         hb_code, str(hb)],
             "timeout_s": 1}])
        rec3_path = rdir / "record-timeout.json"
        t0 = time.monotonic()
        r = run([str(RUNNER), "--artifact", str(artifact),
                 "--steps", str(steps3), "--record",
                 str(rec3_path)])
        wall = time.monotonic() - t0
        rec3 = json.loads(rec3_path.read_text()) \
            if rec3_path.exists() else {}
        hb_mtime = hb.stat().st_mtime_ns if hb.exists() else None
        time.sleep(1.6)
        hb_mtime2 = hb.stat().st_mtime_ns if hb.exists() else None
        expect("B12-10 step overrunning its timeout is killed "
               "with its whole process group: INCOMPLETE, "
               "exit 3, no leaked child",
               r.returncode == 3 and wall < 10
               and rec3.get("outcome") == "INCOMPLETE"
               and rec3.get("phases", [{}])[0].get("outcome")
               == "INCOMPLETE"
               and hb_mtime is not None
               and hb_mtime == hb_mtime2,
               f"rc={r.returncode} wall={wall:.1f} rec={rec3} "
               f"hb {hb_mtime} -> {hb_mtime2}")

        # B12-11: quota guard consumption
        store = rdir / "quota.json"
        store.write_text(json.dumps({"pools": {
            "actions": {"capacity": 10, "used": 0, "reserved": 0},
            "boxes": {"capacity": 20, "used": 0, "reserved": 0}}}))
        side = rdir / "side-effect.log"
        steps4 = write_steps("steps-quota-big.json", [
            {"name": "big", "command": appender(side, "big"),
             "timeout_s": 10, "estimate_minutes": 999}])
        rec4_path = rdir / "record-quota-big.json"
        r = run([str(RUNNER), "--artifact", str(artifact),
                 "--steps", str(steps4), "--record",
                 str(rec4_path), "--quota-store", str(store)])
        rec4 = json.loads(rec4_path.read_text()) \
            if rec4_path.exists() else {}
        expect("B12-11 estimate exceeding every pool: the "
               "dispatch is refused (BLOCKED) and the step "
               "never runs",
               r.returncode == 2 and not side.exists()
               and rec4.get("outcome") == "BLOCKED",
               f"rc={r.returncode} rec={rec4} "
               f"{r.stdout[-300:]} {r.stderr[-300:]}")

        steps5 = write_steps("steps-quota-fit.json", [
            {"name": "fit", "command": appender(side, "fit"),
             "timeout_s": 10, "estimate_minutes": 5}])
        rec5_path = rdir / "record-quota-fit.json"
        r = run([str(RUNNER), "--artifact", str(artifact),
                 "--steps", str(steps5), "--record",
                 str(rec5_path), "--quota-store", str(store)])
        rec5 = json.loads(rec5_path.read_text()) \
            if rec5_path.exists() else {}
        store_after = json.loads(store.read_text())
        expect("B12-11 fitting dispatch runs on the default "
               "route (boxes) and the reservation settles "
               "into used minutes",
               r.returncode == 0 and side.exists()
               and rec5.get("phases", [{}])[0].get("pool")
               == "boxes"
               and store_after["pools"]["boxes"]["used"] == 1
               and store_after["pools"]["boxes"]["reserved"] == 0,
               f"rc={r.returncode} rec={rec5} "
               f"store={store_after} {r.stderr[-300:]}")

        rec6_path = rdir / "record-unguarded.json"
        r = run([str(RUNNER), "--artifact", str(artifact),
                 "--steps", str(steps5), "--record",
                 str(rec6_path)])
        expect("B12-11 a dispatch estimate without the quota "
               "store is refused at registration (dispatch "
               "without the guard re-opens 42)",
               r.returncode != 0 and not rec6_path.exists()
               and side.exists()
               and side.read_text().count("fit") == 1,
               f"rc={r.returncode} rec_exists="
               f"{rec6_path.exists()} {r.stderr[-300:]}")

    print(f"\n{'ALL PASS' if not fails else 'FAILURES: ' + str(len(fails))}")
    for f in fails:
        print(f"  - {f}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
