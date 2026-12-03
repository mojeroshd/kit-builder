#!/usr/bin/env python3
"""v2.11 Batch 11 (W1 — join decomposition) fixtures.

Every fixture drives the real driver CLI end-to-end
(the Batch 8 acceptance rule) against the
fake-remotion harness pattern of
render_pipeline_negative_tests.py: a fake `remotion`
shell script copies small REAL libx264 encodes, so
chunk evidence is produced by the driver's own
--chunk mode, exactly as production chunk jobs
produce it.

  B11-1  decomposed join must-build (chunk jobs ->
         --join-only; join_proof PASS; independent
         decoded counts; full-mode run B11-1b)
  B11-2  seam/PTS glitch planted in a chunk's media
         (last packet duration doubled; evidence
         honestly re-issued) -> the join's seam
         proof FAILS, exit non-zero
  B11-3  silent audio re-encode planted in the
         assembly's mux command -> the master-
         identity proof FAILS; honest assembly
         (control + full-CLI) passes
  B11-4  dropped chunk evidence -> the join REFUSES;
         altered chunk bytes (sha256 mismatch) ->
         the join REFUSES
  B11-5  attribution bound: the run record's
         attribution block leaves <= 2% of wall
         unattributed; every phase is named
  B11-6  stream-copy contract: the joined segment's
         probe equals the chunk evidence's recorded
         values; the identity proof names its seam
         exceptions

Usage: python3 scripts/test_v211_batch11.py
Exit 0 when every expectation holds.
"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# v2.12 hardening fix 9: this suite drives the driver
# with a stub checker — the driver's test-stub env is
# the only route past the canonical-checker refusal,
# and stub-produced records still cannot seal.
os.environ["TAL_CHECK_RENDER_TEST_STUB"] = "1"

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
DRIVER = TOOLS / "render_chunks.py"

FAKE_REMOTION = """#!/bin/sh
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
  src=$(printf '%s/%s-%06d-%06d.mp4' "$TAL_RENDER_FAKE_CHUNKS_DIR" "$seg" "$start" "$end")
  cp "$src" "$dest"
  exit 0
fi
exit 0
"""

CHUNK_FRAMES = 45
SEGMENTS = ("SegA", "SegB")


def run(args, env=None):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True, env=env)


def ff(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *args],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg fixture failed: {args}: {r.stderr}")
    return r


def probe_json(path, entries):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", entries,
         "-of", "json", str(path)], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {path}: {r.stderr}")
    return json.loads(r.stdout)


def decoded_frames(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams",
         "v:0", "-show_entries", "stream=nb_read_frames", "-of",
         "csv=p=0", str(path)], capture_output=True, text=True)
    out = r.stdout.strip()
    return int(out) if out.isdigit() else None


def audio_streamhash(path):
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a",
         "-c", "copy", "-f", "streamhash", "-hash", "md5", "-"],
        capture_output=True, text=True)
    if r.returncode != 0 or "MD5=" not in r.stdout:
        raise RuntimeError(f"streamhash failed on {path}: {r.stderr}")
    return r.stdout.strip().split("MD5=")[-1]


def make_chunk_file(path, offset_s):
    # PM-B13-3: the colour trio is set with setparams —
    # from a lavfi input the -color_* output options
    # lose for primaries/transfer (they probe None),
    # and the chunk-evidence contract (CE-B13-2)
    # asserts the trio.
    ff(["-f", "lavfi", "-i", "testsrc=size=320x240:rate=30",
        "-ss", str(offset_s), "-frames:v", str(CHUNK_FRAMES),
        "-vf", "setparams=color_primaries=bt709:"
               "color_trc=bt709:colorspace=bt709",
        "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-video_track_timescale", "15360",
        str(path)])


def chunk_name(seg, start, end):
    return f"{seg}-{start:06d}-{end:06d}.mp4"


def make_project(td):
    project = td / "project"
    (project / "src").mkdir(parents=True)
    segs = []
    for seg in SEGMENTS:
        segs.append({"id": seg, "frames": CHUNK_FRAMES * 2,
                     "w": 320, "h": 240,
                     "shots": [{"from": 0,
                                "shot": {"shot_id": f"{seg}-S1"}}]})
    (project / "src" / "data.json").write_text(
        json.dumps({"fps": 30, "segments": segs}))
    (project / "src" / "index.tsx").write_text("export {};\n")
    bin_dir = project / "node_modules" / ".bin"
    bin_dir.mkdir(parents=True)
    stub = bin_dir / "remotion"
    stub.write_text(FAKE_REMOTION)
    stub.chmod(0o755)
    return project


def make_chunks_src(td):
    src = td / "chunks-src"
    src.mkdir(parents=True)
    off = 0
    for seg in SEGMENTS:
        for start in (0, CHUNK_FRAMES):
            dest = src / chunk_name(seg, start,
                                    start + CHUNK_FRAMES - 1)
            make_chunk_file(dest, off)
            if (seg, start) == ("SegB", CHUNK_FRAMES):
                # One chunk carries MULTIPLE keyframes (the
                # production shape: scene-cut keyframes inside
                # a chunk), so the identity proof's keyframe
                # exemption is exercised by the fixture, not
                # only by the E10 replay (PM-B11-1).
                multi = td / "multi-kf.mp4"
                ff(["-i", str(dest),
                    "-vf", "setparams=color_primaries=bt709:"
                           "color_trc=bt709:colorspace=bt709",
                    "-c:v", "libx264",
                    "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-g", "15",
                    "-video_track_timescale", "15360", str(multi)])
                multi.replace(dest)
            off += 10
    return src


def chunk_jobs(td, project, src, out):
    """Run the driver's --chunk mode for every chunk,
    as the workflow's chunk jobs do. Returns the list
    of chunk files produced."""
    import os
    env = dict(os.environ, TAL_RENDER_FAKE_CHUNKS_DIR=str(src))
    files = []
    (out / "chunks").mkdir(parents=True, exist_ok=True)
    for seg in SEGMENTS:
        for start in (0, CHUNK_FRAMES):
            end = start + CHUNK_FRAMES - 1
            dest = out / "chunks" / chunk_name(seg, start, end)
            r = run([str(DRIVER), "--project", str(project),
                     "--out", str(out), "--chunk", f"{seg}:{start}-{end}",
                     "--chunk-out", str(dest)], env=env)
            if r.returncode != 0:
                raise RuntimeError(
                    f"chunk job {seg}:{start}-{end} failed: "
                    f"{r.stdout} {r.stderr}")
            files.append(dest)
    return files


def join_run(project, out, *extra):
    return run([str(DRIVER), "--project", str(project), "--out", str(out),
                "--chunk-frames", str(CHUNK_FRAMES),
                "--record", str(out / "run-record.json"),
                *extra])


def gate_trio(project, td):
    """The §H gate trio for the assembly invocations
    (v2.11 Batch 17, B17-7 — the same construction
    the Batch 17 _c suite proves): shotlist +
    manifest + a preflight record binding them and
    data.json, sealed by the driver's own
    record_self_hash, plus a stub check_render that
    writes empty outcomes and prints the spec hash
    it was handed."""
    import hashlib
    shots = [{"shot_id": f"{s}-S1"} for s in SEGMENTS]
    shotlist = td / "trio-shotlist.json"
    shotlist.write_text(json.dumps({"shots": shots}))
    manifest = td / "trio-manifest.json"
    manifest.write_text(json.dumps({"shots": shots}))
    mod = load_driver_module()
    rec = {"shotlist_sha256": hashlib.sha256(
               shotlist.read_bytes()).hexdigest(),
           "manifest_sha256": hashlib.sha256(
               manifest.read_bytes()).hexdigest(),
           "data_sha256": hashlib.sha256(
               (project / "src" / "data.json")
               .read_bytes()).hexdigest()}
    rec["record_sha256"] = mod.record_self_hash(rec)
    rec_p = td / "trio-preflight-record.json"
    rec_p.write_text(json.dumps(rec))
    stub = td / "trio-stub-check-render.py"
    stub.write_text(
        "#!/usr/bin/env python3\n"
        "import hashlib, sys\n"
        "from pathlib import Path\n"
        "a = sys.argv[1:]\n"
        "if '--outcomes-out' in a:\n"
        "    Path(a[a.index('--outcomes-out') + 1])"
        ".write_text('[]')\n"
        "if '--spec' in a:\n"
        "    print('spec_sha256=' + hashlib.sha256(\n"
        "        Path(a[a.index('--spec') + 1])"
        ".read_bytes()).hexdigest())\n"
        "sys.exit(0)\n")
    return ["--shotlist", str(shotlist),
            "--manifest", str(manifest),
            "--preflight-record", str(rec_p),
            "--check-render", str(stub)]


def spec_320(td):
    """The canonical spec with the media dims of
    this suite's toy chunks (320x240): the B17-7
    spec-dims leg binds the assembly to the spec's
    dims, and this fixture's subject is the
    assembly mechanics at toy size, not the
    deliverable's 1080p shape."""
    src = (DRIVER.parents[1] / "src"
           / "deliverable-spec.json")
    spec = json.loads(src.read_text())
    spec["media"]["width"] = 320
    spec["media"]["height"] = 240
    out = td / "spec-320.json"
    out.write_text(json.dumps(spec))
    return out


def load_driver_module():
    spec = importlib.util.spec_from_file_location("render_chunks",
                                                  DRIVER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    fails = []

    def expect(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name}"
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails.append(f"{name}: {detail}")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        project = make_project(td)
        src = make_chunks_src(td)
        # v2.11 Batch 17 migration (B17-7, Q4): the
        # renderer env is an INPUT — the chunk jobs,
        # the joins and this process's own
        # enumerate_inputs must all see the SAME
        # environment, exactly as a production shell
        # carries it. Before this, the joins ran
        # without TAL_RENDER_FAKE_CHUNKS_DIR while
        # the chunk jobs ran with it, so no chunk
        # could ever carry and every join re-rendered
        # stale files and refused.
        import os
        os.environ["TAL_RENDER_FAKE_CHUNKS_DIR"] = str(src)
        trio = gate_trio(project, td)

        # ---------- B11-1: decomposed join must-build ----------
        out = td / "out1"
        try:
            files = chunk_jobs(td, project, src, out)
            chunk_err = ""
        except RuntimeError as exc:
            files, chunk_err = [], str(exc)
        expect("B11-1 chunk jobs produce chunk evidence",
               bool(files) and all(
                   Path(str(f) + ".evidence.json").exists()
                   and Path(str(f) + ".pkthashes").exists()
                   for f in files),
               chunk_err or "evidence files missing beside a chunk")
        r = join_run(project, out)
        rec = {}
        if (out / "run-record.json").exists():
            rec = json.loads((out / "run-record.json").read_text())
        outcomes = {(e.get("gate"), e.get("check_id")): e
                    for e in rec.get("gate_outcomes", [])}
        proof_ok = all(
            outcomes.get(("join_proof", f"{seg}:{cid}"), {})
            .get("outcome") == "PASS"
            for seg in SEGMENTS
            for cid in ("packet-identity", "seams", "container"))
        expect("B11-1 decomposed join passes with join_proof PASS",
               r.returncode == 0 and proof_ok,
               f"rc={r.returncode} outcomes={list(outcomes)} "
               f"{r.stdout[-400:]} {r.stderr[-400:]}")
        counts_ok = all(
            decoded_frames(out / f"{seg}.mp4") == CHUNK_FRAMES * 2
            for seg in SEGMENTS) if r.returncode == 0 else False
        expect("B11-1 joined segments carry the exact planned frames "
               "(verified independently)",
               counts_ok, "decoded counts differ from the plan")

        # B11-1b: full mode (bundle + chunks + join in one invocation)
        out_full = td / "out-full"
        import os
        env = dict(os.environ, TAL_RENDER_FAKE_CHUNKS_DIR=str(src))
        rf = run([str(DRIVER), "--project", str(project),
                  "--out", str(out_full),
                  "--chunk-frames", str(CHUNK_FRAMES),
                  "--record", str(out_full / "run-record.json")], env=env)
        expect("B11-1b full-mode run joins with evidence and proofs",
               rf.returncode == 0
               and (out_full / "SegA.mp4").exists()
               and (out_full / "chunks" /
                    (chunk_name("SegA", 0, CHUNK_FRAMES - 1)
                     + ".evidence.json")).exists(),
               f"rc={rf.returncode} {rf.stdout[-300:]} {rf.stderr[-300:]}")

        # ---------- B11-5: attribution bound ----------
        # The attribution runs on a join WITH assembly (the
        # --audio-master form), so every outer span of the
        # join path is exercised: join-span per segment, the
        # assembly span, and the closing wall span (PM-B11-4).
        out5 = td / "out5"
        master5 = td / "master5.m4a"
        ff(["-f", "lavfi", "-i",
            "sine=frequency=440:sample_rate=48000", "-t", "6",
            "-c:a", "aac", "-ac", "1", "-b:a", "192k", str(master5)])
        chunk_jobs(td, project, src, out5)
        r5 = join_run(project, out5, "--audio-master",
                      str(master5), "--spec",
                      str(spec_320(td)), *trio)
        rec5 = {}
        if (out5 / "run-record.json").exists():
            rec5 = json.loads((out5 / "run-record.json").read_text())
        attr = rec5.get("attribution") or {}
        phases_named = all(p.get("name") for p in rec5.get("phases", []))
        outer = {p["name"] for p in rec5.get("phases", [])
                 if p.get("outer")}
        # v2.11 Batch 15 migration (CE-B15-A1/A2): the
        # assembly's exit is now governed by the closing
        # final_gates:final gate, and this fixture's toy
        # sine master legitimately fails it (its bake is
        # under the audio bitrate floor) — the run's rc is
        # the gate's verdict, not the attribution's. The
        # attribution subject is unchanged, and the outer
        # spans now include the closing gate's own span.
        expect("B11-5 attribution: <=2% of wall unattributed, "
               "every phase named, outer spans marked",
               bool(attr)
               and attr.get("unattributed_fraction", 1) <= 0.02
               and phases_named and bool(rec5.get("phases"))
               and {"join-span:SegA", "join-span:SegB", "assembly",
                    "join-wall", "gates:final_gates"} <= outer,
               f"rc={r5.returncode} attribution={attr} "
               f"outer={sorted(outer)}")

        # ---------- B11-6: stream-copy contract ----------
        seg_probe = {}
        if (out / "SegA.mp4").exists():
            seg_probe = (probe_json(out / "SegA.mp4",
                                    "stream=codec_name,profile,pix_fmt,"
                                    "color_primaries,color_transfer,"
                                    "color_space,avg_frame_rate")
                         .get("streams") or [{}])[0]
        ev = {}
        ev_path = Path(str(out / "chunks" / chunk_name(
            "SegA", 0, CHUNK_FRAMES - 1)) + ".evidence.json")
        if ev_path.exists():
            ev = json.loads(ev_path.read_text()).get("probe", {})
        ident = outcomes.get(("join_proof", "SegA:packet-identity"), {})
        expect("B11-6 joined probe equals the chunk evidence values; "
               "identity proof names its seam exceptions",
               bool(seg_probe) and bool(ev)
               and seg_probe.get("codec_name") == "h264"
               and seg_probe.get("profile") == "High"
               and seg_probe.get("pix_fmt") == "yuv420p"
               and all(seg_probe.get(k) == ev.get(k) for k in
                       ("color_primaries", "color_transfer",
                        "color_space", "avg_frame_rate"))
               and ident.get("seam_exceptions") == 1,
               f"probe={seg_probe} evidence={ev} identity={ident}")

        # ---------- B11-2: seam/PTS glitch must-refuse ----------
        out2 = td / "out2"
        try:
            chunk_jobs(td, project, src, out2)
            victim = out2 / "chunks" / chunk_name("SegA", 0,
                                                  CHUNK_FRAMES - 1)
            glitched = td / "glitched.mp4"
            ff(["-i", str(victim), "-c", "copy", "-bsf:v",
                f"setts=duration='if(eq(N,{CHUNK_FRAMES - 1}),"
                "2*DURATION,DURATION)'", str(glitched)])
            glitched.replace(victim)
            mod = load_driver_module()
            # v2.11 Batch 15 migration (CE-B15-C1): the
            # re-issued record must bind the chunk's inputs
            # exactly as the chunk job's own write does —
            # an unbound re-issue is refused by the join
            # before the seam proof ever runs.
            data = json.loads(
                (project / "src" / "data.json").read_text())
            categories = mod.enumerate_inputs(project)
            inputs_sha256, input_hash = mod.chunk_inputs(
                categories, data, "SegA")
            mod.write_chunk_evidence(
                victim, {"segment": "SegA", "start": 0,
                         "end": CHUNK_FRAMES - 1,
                         "frames": CHUNK_FRAMES},
                (320, 240), 30, CHUNK_FRAMES,
                inputs_sha256=inputs_sha256,
                input_hash=input_hash)
            plant_err = ""
        except BaseException as exc:  # red tree: no evidence
            # writer; a contract refusal is also BaseException
            # (SystemExit) and must not kill the suite
            plant_err = f"{type(exc).__name__}: {exc}"
        if plant_err:
            expect("B11-2 seam glitch caught by the seam proof", False,
                   f"plant could not be built: {plant_err}")
        else:
            r2 = join_run(project, out2)
            rec2 = json.loads((out2 / "run-record.json").read_text()) \
                if (out2 / "run-record.json").exists() else {}
            oc2 = {(e.get("gate"), e.get("check_id")): e
                   for e in rec2.get("gate_outcomes", [])}
            seam = oc2.get(("join_proof", "SegA:seams"), {})
            expect("B11-2 seam glitch caught by the seam proof",
                   r2.returncode != 0
                   and seam.get("outcome") in ("FAIL", "BLOCKED"),
                   f"rc={r2.returncode} seam={seam} "
                   f"{r2.stdout[-300:]}")

        # ---------- B11-4: dropped / mismatched evidence ----------
        # v2.11 Batch 17 migration (B17-7, pre-declared
        # item (2)): stale or tampered evidence no
        # longer refuses the join — the chunk is
        # RE-RENDERED under the current inputs and the
        # tampered bytes never reach the output (the
        # carry check binds chunk bytes to the
        # evidence; a mismatch is a re-render, and the
        # re-render is the honest chunk). Refusal
        # survives only where the renderer cannot
        # produce a valid chunk. The property that
        # matters — unverified bytes never join —
        # is asserted directly: after the join, the
        # chunk on disk is the renderer's own product
        # (byte-equal to the pre-made source chunk),
        # not the tampered file.
        import hashlib as _hl
        out4 = td / "out4"
        chunk_jobs(td, project, src, out4)
        dropped = Path(str(out4 / "chunks" / chunk_name(
            "SegB", CHUNK_FRAMES, CHUNK_FRAMES * 2 - 1))
            + ".evidence.json")
        dropped.unlink(missing_ok=True)
        r4 = join_run(project, out4)
        expect("B11-4 dropped chunk evidence: the join "
               "re-renders the chunk and succeeds "
               "(evidence re-minted by the join)",
               r4.returncode == 0
               and (out4 / "SegB.mp4").exists()
               and dropped.exists(),
               f"rc={r4.returncode} {r4.stdout[-300:]} {r4.stderr[-300:]}")
        out4b = td / "out4b"
        chunk_jobs(td, project, src, out4b)
        victim = out4b / "chunks" / chunk_name("SegA", 0,
                                               CHUNK_FRAMES - 1)
        honest_sha = _hl.sha256(
            (src / victim.name).read_bytes()).hexdigest()
        with open(victim, "ab") as fh:
            fh.write(b"\x00")
        r4b = join_run(project, out4b)
        expect("B11-4 altered chunk bytes (sha256 "
               "mismatch): the tampered bytes never "
               "join — the chunk is re-rendered to the "
               "honest bytes and the join succeeds",
               r4b.returncode == 0
               and (out4b / "SegA.mp4").exists()
               and _hl.sha256(victim.read_bytes())
               .hexdigest() == honest_sha,
               f"rc={r4b.returncode} {r4b.stdout[-300:]} "
               f"{r4b.stderr[-300:]}")

        # ---------- B11-3: audio master identity ----------
        # v2.11 Batch 15 migration (CE-B15-A1): assembly no
        # longer stream-copies the master — the audio is
        # ONE AAC re-encode (the bake), so packet identity
        # with the master is retired as the proof. The
        # honest-assembly control now proves: the assembly
        # gates PASS (bake + container), the assembly's
        # placement leg of final_gates (sync_offset,
        # repeated independently here against the master)
        # PASSes, and the frame count is exact. The master
        # is pink noise, not a sine: a sine bakes under the
        # spec's 192 kbps audio floor and the control could
        # never pass the container gate it asserts.
        master = td / "master.m4a"
        ff(["-f", "lavfi", "-i",
            "anoisesrc=color=pink:r=48000:a=0.5", "-t", "6",
            "-ac", "2", "-c:a", "aac", "-b:a", "256k",
            str(master)])
        out3 = td / "out3"
        chunk_jobs(td, project, src, out3)
        r3 = join_run(project, out3, "--audio-master",
                      str(master), "--spec",
                      str(spec_320(td)), *trio)
        final = out3 / "final.mp4"
        rec3c = {}
        if (out3 / "run-record.json").exists():
            rec3c = json.loads(
                (out3 / "run-record.json").read_text())
        oc3c = {(e.get("gate"), e.get("check_id")): e
                for e in rec3c.get("gate_outcomes", [])}
        g3 = None
        if final.exists():
            g3 = run([str(TOOLS / "final_gates.py"), str(final),
                      "--plan-frames", str(CHUNK_FRAMES * 4),
                      "--audio-master", str(master)])
        checks3 = next((l for l in (g3.stdout.splitlines()
                                    if g3 else [])
                        if l.startswith("checks:")), "")
        # The closing final_gates:final verdict is NOT part
        # of this control: it also judges deliverable legs
        # this fixture's toy media cannot pass (testsrc
        # chunk video is ~60 kbps against the 8000 kbps
        # floor; the noise master is not loudness-calibrated
        # — measured, both FAIL). The assembly's own legs
        # are bake + container, and the assembly-relevant
        # final_gates leg is sync_offset, asserted on the
        # independent re-run.
        ctrl_ok = (final.exists()
                   and oc3c.get(("join_proof", "assembly:bake"),
                                {}).get("outcome") == "PASS"
                   and oc3c.get(("join_proof",
                                 "assembly:container"), {})
                   .get("outcome") == "PASS"
                   and g3 is not None
                   and "sync_offset=PASS" in checks3
                   and decoded_frames(final) == CHUNK_FRAMES * 4)
        expect("B11-3 honest assembly: bake + container PASS, "
               "sync_offset PASS on the independent run (control)",
               ctrl_ok,
               f"rc={r3.returncode} outcomes="
               f"{ {k: v.get('outcome') for k, v in oc3c.items()} } "
               f"checks={checks3} "
               f"{r3.stdout[-300:]} {r3.stderr[-300:]}")
        # Sabotage: the mux command re-encodes the audio.
        out3b = td / "out3b"
        chunk_jobs(td, project, src, out3b)
        mod = load_driver_module()
        orig_mux = getattr(mod, "mux_command", None)
        if orig_mux is None:
            expect("B11-3 silent audio re-encode detected", False,
                   "driver exposes no mux_command seam (red tree)")
        else:
            def bad_mux(video_in, audio_in, dest):
                return ["ffmpeg", "-y", "-v", "error", "-i", str(video_in),
                        "-i", str(audio_in), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "96k",
                        str(dest)]
            mod.mux_command = bad_mux
            argv = sys.argv
            # --chunk-frames must match the plan the chunk jobs
            # ran under (the driver's default is 900; this
            # fixture plans 45-frame chunks). Without it the
            # join plans 0-899 ranges and refuses on missing
            # chunk files before the assembly ever runs.
            sys.argv = ["render_chunks.py", "--project", str(project),
                        "--out", str(out3b),
                        "--chunk-frames", str(CHUNK_FRAMES),
                        "--record", str(out3b / "run-record.json"),
                        "--audio-master", str(master),
                        "--spec", str(spec_320(td)), *trio]
            try:
                rc3 = mod.main()
            except SystemExit as exc:
                rc3 = exc.code if isinstance(exc.code, int) else 1
            finally:
                sys.argv = argv
                mod.mux_command = orig_mux
            rec3 = json.loads((out3b / "run-record.json").read_text()) \
                if (out3b / "run-record.json").exists() else {}
            oc3 = {(e.get("gate"), e.get("check_id")): e
                   for e in rec3.get("gate_outcomes", [])}
            # v2.11 Batch 15 migration (CE-B15-A1): the
            # master-identity proof is retired with the
            # stream copy it policed. A sabotaged mux that
            # re-encodes at 96 kbps is now caught by the
            # assembly container gate — the spec's audio
            # bitrate floor is exactly the property the
            # sabotage violates.
            cont3 = oc3.get(("join_proof", "assembly:container"),
                            {})
            oc3s = {str(k): v.get("outcome")
                    for k, v in oc3.items()}
            expect("B11-3 silent audio re-encode detected",
                   rc3 != 0 and cont3.get("outcome") in ("FAIL",
                                                         "BLOCKED"),
                   f"rc={rc3} container={cont3} outcomes={oc3s}")

    print(f"\n{'ALL PASS' if not fails else 'FAILURES: ' + str(len(fails))}")
    for f in fails:
        print(f"  - {f}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
