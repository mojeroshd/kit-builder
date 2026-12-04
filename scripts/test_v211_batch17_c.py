#!/usr/bin/env python3
"""v2.11 Batch 17, Segment C — production paths:
assembly (B17-7), roll-up + runner (B17-8), publish
(B17-3), spec schema (B17-4). Fixtures are minted by
the real tools (INV-3): chunk evidence by the driver's
own writer, run records by the dispatch runner,
preflight records sealed by still_preflight's own
seal_record / render_chunks' record_self_hash, state
records through episode_state.record_stage. No
monkeypatching a gate under test.
"""
import hashlib
import importlib.util
import json
import os
import subprocess

# v2.12 hardening fix 9: stub-checker test route (see
# test_v211_batch11.py) — stub records cannot seal.
os.environ["TAL_CHECK_RENDER_TEST_STUB"] = "1"
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "TOOLCHAIN" / "SYSTEM"
                       / "scripts" / "python"))
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
SYSTEM_PY = (ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts"
             / "python")
DRIVER = TOOLS / "render_chunks.py"
SPEC_PATH = (ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1"
             / "src" / "deliverable-spec.json")

RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name
          + ((" — " + str(detail)[:240])
             if (detail and not cond) else ""))


def load_tool(name):
    p = TOOLS / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(args, env=None):
    return subprocess.run([sys.executable, *args],
                          capture_output=True, text=True,
                          env=env)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def ff(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error",
                        *args], capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg fixture failed: "
                           f"{args}: {r.stderr}")
    return r


rc = load_tool("render_chunks")
fg = load_tool("final_gates")
dspec = load_tool("deliverable_spec")

import test_v211_batch11 as t11  # noqa: E402
import test_v211_batch12 as t12  # noqa: E402
import test_v211_batch15 as t15  # noqa: E402


def gate_trio(project, td_, stub_checker=True):
    """The §H gate trio for a harness project:
    shotlist + manifest + a preflight record binding
    them and data.json, sealed by the real
    record_self_hash (as still_preflight's writer
    seals). Returns driver argv additions."""
    shots = [{"shot_id": f"{s}-S1"}
             for s in ("SegA", "SegB")]
    shotlist = td_ / "shotlist.json"
    shotlist.write_text(json.dumps({"shots": shots}))
    manifest = td_ / "manifest.json"
    manifest.write_text(json.dumps({"shots": shots}))
    rec = {"shotlist_sha256": sha(shotlist.read_bytes()),
           "manifest_sha256": sha(manifest.read_bytes()),
           "data_sha256": sha(
               (project / "src" / "data.json")
               .read_bytes())}
    rec["record_sha256"] = rc.record_self_hash(rec)
    rec_p = td_ / "preflight-record.json"
    rec_p.write_text(json.dumps(rec))
    args = ["--shotlist", str(shotlist),
            "--manifest", str(manifest),
            "--preflight-record", str(rec_p)]
    if stub_checker:
        stub = td_ / "stub_check_render.py"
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
        args += ["--check-render", str(stub)]
    return args


# ---------------------------------------------------------------
# B17-7 — assembly
# ---------------------------------------------------------------

def section_7(td):
    # ---- 7-1: --join-only is deleted.
    r = run([str(DRIVER), "--project", str(td),
             "--out", str(td / "o"), "--join-only"])
    check("B17C-7.1 --join-only is refused by the CLI "
          "(the mode is deleted)",
          r.returncode == 2
          and "unrecognized" in (r.stdout + r.stderr),
          (r.stdout + r.stderr)[-200:])

    # ---- 7-2: assembly without the gate trio refuses.
    h = t12.Harness(td, "a-notrio")
    master = td / "a-master.m4a"
    t15.make_master_m4a(master, timeline_s=6.0)
    r = h.full_run("--audio-master", str(master))
    check("B17C-7.2 an assembly invocation without "
          "the gate trio refuses, naming the missing "
          "flags", r.returncode != 0
          and "--shotlist" in (r.stdout + r.stderr)
          and "--preflight-record" in (
              r.stdout + r.stderr),
          (r.stdout + r.stderr)[-240:])

    # ---- 7-3: the choke point, called directly.
    out = td / "choke"
    out.mkdir()
    entries = rc.assemble_final(
        out, [], {}, master, None, 30,
        gate_trio_bound=False)
    check("B17C-7.3 assemble_final without the bound "
          "trio writes NO final and records a FAIL "
          "entry (the choke point)",
          any(e["check_id"] == "assembly:gate-trio"
              and e["outcome"] == "FAIL"
              for e in entries)
          and not (out / "final.mp4").exists(),
          str(entries))

    # a LOSSLESS master for the gated assembly: an
    # AAC master double-encodes into the final and
    # its noise decorrelates under the Segment B
    # sync shape measurement (the physics Segment
    # B's acceptance rebuilt the B16 controls for).
    _timeline = t15.make_master_m4a(td / "a-cal.m4a")
    _raw_wav = td / "a-master-raw.wav"
    t15._write_wav(_raw_wav, _timeline)
    master_wav = td / "a-master.wav"
    ff(["-i", str(_raw_wav), "-af",
        "alimiter=limit=0.75:level=false",
        str(master_wav)])
    # ---- 7-4: honest assembly through the one
    # guarded command seals a gated final (the
    # B15-A1 1080p shape, which passes the full
    # gate, now carrying the trio).
    base = td / "a-honest"
    base.mkdir()
    proj = t15._a_project(base)
    src = base / "chunks-src"
    src.mkdir()
    for i, seg in enumerate(t15.A_SEGMENTS):
        _chunk_file_c(
            src / f"{seg}-000000-"
                  f"{t15.A_CHUNK_FRAMES - 1:06d}.mp4",
            seed=21 + i)
    out = base / "out"
    (out / "chunks").mkdir(parents=True)
    env = dict(os.environ,
               TAL_RENDER_FAKE_CHUNKS_DIR=str(src))
    for seg in t15.A_SEGMENTS:
        dest = out / "chunks" / (
            f"{seg}-000000-"
            f"{t15.A_CHUNK_FRAMES - 1:06d}.mp4")
        r = run([str(DRIVER), "--project", str(proj),
                 "--out", str(out), "--chunk",
                 f"{seg}:0-{t15.A_CHUNK_FRAMES - 1}",
                 "--chunk-out", str(dest)], env=env)
        assert r.returncode == 0, (
            r.stdout + r.stderr)[-300:]
    r = run([str(DRIVER), "--project", str(proj),
             "--out", str(out),
             "--chunk-frames", str(t15.A_CHUNK_FRAMES),
             "--audio-master", str(master_wav),
             "--plan-frames", "90",
             *gate_trio(proj, base),
             "--record", str(out / "run-record.json")],
            env=env)
    rec = {}
    rp = out / "run-record.json"
    if rp.exists():
        rec = json.loads(rp.read_text())
    fg_ents = [g for g in rec.get("gate_outcomes", [])
               if g.get("check_id")
               == "final_gates:final"]
    check("B17C-7.4 the honest assembly produces "
          "final.mp4 and a final_gates PASS entry "
          "bound to its hash",
          r.returncode == 0
          and (out / "final.mp4").is_file()
          and len(fg_ents) == 1
          and fg_ents[0].get("outcome") == "PASS"
          and fg_ents[0].get("file_sha256") == sha(
              (out / "final.mp4").read_bytes()),
          f"rc={r.returncode} ents={fg_ents} "
          f"{(r.stdout + r.stderr)[-200:]}")

    # ---- 7-5: A-3 — governed records missing
    # binding fields refuse.
    for field, label in (
            ("data_sha256", "data_sha256"),
            ("record_sha256", "record_sha256")):
        h = t12.Harness(td, f"a-a3-{field}")
        trio = gate_trio(h.project, td)
        rec_p = Path(trio[trio.index(
            "--preflight-record") + 1])
        recd = json.loads(rec_p.read_text())
        del recd[field]
        if field != "record_sha256":
            recd["record_sha256"] = \
                rc.record_self_hash(recd)
        rec_p.write_text(json.dumps(recd))
        r = h.full_run("--audio-master", str(master),
                       *trio)
        check(f"B17C-7.5 a preflight record missing "
              f"{label} refuses the render (A-3, "
              f"INV-1)", r.returncode != 0
              and label in (r.stdout + r.stderr),
              (r.stdout + r.stderr)[-240:])

    # ---- 7-6: A-4 — hardlink twins both bound;
    # pruned symlink dirs recorded as link entries.
    proj = t12.make_project(td / "a-a4")
    real = proj / "src" / "pkg-real"
    real.mkdir()
    (real / "f.txt").write_text("one\n")
    twin_a = proj / "src" / "twin-a.txt"
    twin_a.write_text("twin\n")
    os.link(twin_a, proj / "src" / "twin-b.txt")
    (proj / "src" / "linkA").symlink_to(
        real, target_is_directory=True)
    (proj / "src" / "linkB").symlink_to(
        real, target_is_directory=True)
    cats = rc.enumerate_inputs(proj)
    tpl = cats["templates"]["files"]
    check("B17C-7.6 hardlink twins are BOTH bound "
          "by path (no inode dedup) and a pruned "
          "symlinked dir leaves a link entry",
          "src/twin-a.txt" in tpl
          and "src/twin-b.txt" in tpl
          and any(k.startswith("<link>:")
                  for k in tpl),
          str(sorted(tpl))[:240])
    other = td / "a-a4-other"
    other.mkdir()
    (other / "g.txt").write_text("two\n")
    (proj / "src" / "linkA").unlink()
    (proj / "src" / "linkA").symlink_to(
        other, target_is_directory=True)
    (proj / "src" / "linkB").unlink()
    (proj / "src" / "linkB").symlink_to(
        other, target_is_directory=True)
    cats2 = rc.enumerate_inputs(proj)
    check("B17C-7.6b repointing the package symlinks "
          "moves the templates hash (the pnpm "
          "repoint is visible)",
          cats2["templates"]["sha256"]
          != cats["templates"]["sha256"],
          f"{cats['templates']['sha256'][:12]} vs "
          f"{cats2['templates']['sha256'][:12]}")

    # ---- 7-7: Q4 — the constructed renderer env.
    env1 = rc.renderer_env(
        {"PATH": "/bin", "HOME": "/h",
         "NODE_OPTIONS": "--max-old-space-size=4096",
         "REMOTION_X": "1", "UNRELATED": "no"})
    env2 = rc.renderer_env(
        {"PATH": "/bin", "HOME": "/h",
         "REMOTION_X": "1", "UNRELATED": "no"})
    check("B17C-7.7 renderer_env constructs from "
          "the allowlist + REMOTION_*/TAL_RENDER_* "
          "families only, and NODE_OPTIONS (an "
          "ambient steering var) is INSIDE it",
          "NODE_OPTIONS" in env1
          and "UNRELATED" not in env1
          and env1 != env2,
          f"{sorted(env1)} vs {sorted(env2)}")
    proj = t12.make_project(td / "a-env")
    saved = dict(os.environ)
    try:
        os.environ["TAL_RENDER_PROBE"] = "one"
        c1 = rc.enumerate_inputs(proj)
        os.environ["TAL_RENDER_PROBE"] = "two"
        c2 = rc.enumerate_inputs(proj)
        os.environ.pop("TAL_RENDER_PROBE")
        os.environ["HOME"] = "/somewhere-else"
        c3 = rc.enumerate_inputs(proj)
    finally:
        os.environ.clear()
        os.environ.update(saved)
    enc = lambda c: c["encoder"]["files"].get(
        "<env:renderer>")
    check("B17C-7.7b the encoder category binds the "
          "CONSTRUCTED env fingerprint (TAL_RENDER_* "
          "and HOME move it)",
          enc(c1) and enc(c1) != enc(c2)
          and enc(c1) != enc(c3),
          f"{enc(c1)} {enc(c2)} {enc(c3)}")

    # ---- 7-8: DuckA-F10 — remotion.config.js is
    # enumerated.
    proj = t12.make_project(td / "a-cfg")
    (proj / "remotion.config.js").write_text(
        "export default {};\n")
    cats = rc.enumerate_inputs(proj)
    before = cats["encoder"]["sha256"]
    (proj / "remotion.config.js").write_text(
        "export default {x: 1};\n")
    cats = rc.enumerate_inputs(proj)
    check("B17C-7.8 a remotion.config.js (not .ts) "
          "is in the encoder category and its edit "
          "moves the hash",
          "remotion.config.js" in cats["encoder"]["files"]
          and cats["encoder"]["sha256"] != before,
          str([k for k in cats["encoder"]["files"]
               if "remotion" in k]))

    # ---- 7-9: chunk contract — a re-levelled chunk
    # breaks tuple equality at the join proof; a
    # stripped contract field refuses at load.
    base = td / "a-contract"
    base.mkdir()
    proj = t11.make_project(base)
    src = t11.make_chunks_src(base)
    out = base / "out"
    out.mkdir()
    files = t11.chunk_jobs(base, proj, src, out)
    data = json.loads((proj / "src" / "data.json")
                      .read_text())
    plan = rc.plan_chunks(data["segments"],
                          t11.CHUNK_FRAMES)
    # the chunk jobs ran with TAL_RENDER_FAKE_CHUNKS_DIR
    # in their (constructed) renderer env, so the
    # in-process enumeration must see the same env for
    # the input hashes to agree — by design (Q4).
    _saved = os.environ.get("TAL_RENDER_FAKE_CHUNKS_DIR")
    os.environ["TAL_RENDER_FAKE_CHUNKS_DIR"] = str(src)
    try:
        cats = rc.enumerate_inputs(proj)
    finally:
        if _saved is None:
            os.environ.pop("TAL_RENDER_FAKE_CHUNKS_DIR",
                           None)
        else:
            os.environ["TAL_RENDER_FAKE_CHUNKS_DIR"] = \
                _saved
    for seg in data["segments"]:
        s_in = rc.chunk_inputs(cats, data, seg["id"])
        for c in plan:
            if c["segment"] == seg["id"]:
                c["inputs_sha256"], c["input_hash"] = \
                    s_in
    seg = data["segments"][0]
    parts = [c for c in plan
             if c["segment"] == seg["id"]]
    cfiles = [out / "chunks" / rc.chunk_name(
        c["segment"], c["start"], c["end"])
        for c in parts]
    evidence = []
    for it, f in zip(parts, cfiles):
        loaded, refusal = rc.load_chunk_evidence(f, it)
        assert refusal is None, refusal
        evidence.append(loaded)
    dest = out / f"{seg['id']}.mp4"
    entries = rc.verify_joined_segment(
        seg, parts, cfiles, evidence, dest, 30)
    by = {e["check_id"].split(":", 1)[1]:
          e["outcome"] for e in entries}
    check("B17C-7.9 the honest join's chunk-contract "
          "leg PASSes", by.get("chunk-contract")
          == "PASS", str(by))
    # chunk 2 re-encoded at a different level; its
    # evidence re-minted by the real writer.
    alt = base / "alt-chunk.mp4"
    ff(["-i", str(cfiles[1]), "-c:v", "libx264",
        "-profile:v", "high", "-level", "3.0",
        "-pix_fmt", "yuv420p", "-an", str(alt)])
    item2 = dict(parts[1])
    rc.write_chunk_evidence(
        alt, item2, (320, 240), 30, item2["frames"],
        inputs_sha256=item2.get("inputs_sha256"),
        input_hash=item2.get("input_hash"))
    loaded2, refusal2 = rc.load_chunk_evidence(
        alt, item2)
    assert refusal2 is None, refusal2
    ev2 = [evidence[0], loaded2]
    files2 = [cfiles[0], alt]
    entries = rc.verify_joined_segment(
        seg, parts, files2, ev2, dest, 30)
    by = {e["check_id"].split(":", 1)[1]:
          e["outcome"] for e in entries}
    check("B17C-7.9b a chunk at a different x264 "
          "level FAILs the chunk-contract leg (the "
          "tuple is not identical)",
          by.get("chunk-contract") == "FAIL", str(by))
    # stripped contract field refuses at load.
    evp = Path(str(cfiles[0]) + ".evidence.json")
    recd = json.loads(evp.read_text())
    del recd["probe"]["level"]
    recd["record_sha256"] = rc.record_self_hash(recd)
    evp.write_text(json.dumps(recd))
    loaded3, refusal3 = rc.load_chunk_evidence(
        cfiles[0], parts[0])
    check("B17C-7.9c a /2 evidence record stripped "
          "of its level refuses at load (INV-1)",
          loaded3 is None and refusal3 is not None
          and "level" in refusal3,
          str(refusal3))

    # ---- 7-10: final_gates media legs — rotation
    # and the bitrate ceiling (module-level, on
    # purpose-built files).
    spec_doc, _raw, _sha = dspec.resolve_spec(
        SPEC_PATH)
    media = spec_doc["media"]
    good = td / "fg-good.mp4"
    t15.encode_noise_video(good, frames=90, seed=7,
                           audio_pcm=_noise_wav(td))
    fails, _m = fg.media_check(str(good), media, 0.05)
    check("B17C-7.10 a conforming encode passes the "
          "media leg's bitrate legs (floor + ceiling)",
          not any("bitrate" in f for f in fails),
          str(fails))
    loud = td / "fg-loud.mp4"
    _loud_video(loud, frames=90, seed=8,
                audio_pcm=_noise_wav(td))
    fails, _m = fg.media_check(str(loud), media, 0.05)
    check("B17C-7.10b a ~40 Mbps encode FAILs the "
          "measured-average ceiling (Hark's 46.8 "
          "Mbps shape, discharged without HRD)",
          any("ceiling" in f for f in fails),
          str(fails))
    rot = td / "fg-rot.mp4"
    _rotate_copy(good, rot)
    fails, _m = fg.media_check(str(rot), media, 0.05)
    check("B17C-7.10c a display-matrix rotation "
          "FAILs the media leg by name",
          any("rotation" in f for f in fails),
          str(fails))

    # ---- 7-11: A-F2 — the gate judges ONE
    # immutable snapshot (executed race).
    ok_race = _af2_race(td)
    check("B17C-7.11 under a mid-run file swap, the "
          "printed file hash and the verdict always "
          "describe the SAME bytes (A-F2)",
          ok_race, "race invariant violated")

    # ---- 7-12: INV-2 — final_gates reads the spec
    # ONCE (FIFO serves canonical, then lax).
    ok_fifo = _spec_fifo(td)
    check("B17C-7.12 final_gates resolves the spec "
          "in ONE read: a FIFO serving a lax spec "
          "second cannot move the printed hash or "
          "the verdict", ok_fifo, "fifo check failed")

    # ---- 7-13: clean_compare forwards the spec.
    h = t12.Harness(td, "a-cc")
    r = h.full_run()
    assert r.returncode == 0, (r.stdout + r.stderr)[-300:]
    custom = td / "custom-spec.json"
    doc = json.loads(SPEC_PATH.read_text())
    # a VALID spec whose dims disagree with the
    # harness's chunks: if the clean build receives
    # it, its join verification fails on dims; if
    # forwarding were broken (the default spec
    # silently used), the clean build would pass
    # and the compare would return 0.
    doc["media"]["width"] = 160
    doc["media"]["height"] = 120
    custom.write_text(json.dumps(doc))
    state_p = td / "cc-state.json"
    segs = json.loads((h.project / "src" / "data.json")
                      .read_text())["segments"]
    crc = rc.clean_compare(
        h.project, h.out, segs, 45, None,
        h.out / "run-record.json", state_p, True,
        spec=str(custom))
    rec = json.loads((h.out / "run-record.json")
                     .read_text())
    cc = [g for g in rec.get("gate_outcomes", [])
          if g.get("gate") == "clean_compare"]
    check("B17C-7.13 clean_compare forwards --spec "
          "to the clean build (a dims-disagreeing "
          "spec fails the clean build's join; the "
          "default spec would have passed it, "
          "A-5 limb 2)",
          crc == 1 and any(
              g.get("check_id") == "clean-build"
              and g.get("outcome") == "FAIL"
              for g in cc),
          f"crc={crc} entries={cc}")


def _chunk_file_c(path, seed):
    """A 1080p chunk in the pinned encode class
    whose content a gate can pass: amplitude-limited
    noise (per-frame luma swing far below the flash
    threshold, spatial detail saturating the ABR
    ladder), SAR signalled, level 4.0. (CRF pure
    noise measures ~213 Mbps and strobes — the
    gates are right to refuse it.)"""
    import numpy as np
    rng = np.random.default_rng(seed)
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1920x1080", "-r", "30", "-i", "-",
           "-vf", "setparams=color_primaries=bt709:"
                  "color_trc=bt709:colorspace=bt709"
                  ",setsar=1",
           "-c:v", "libx264", "-profile:v", "high",
           "-level", "4.0", "-pix_fmt", "yuv420p",
           "-b:v", "8M", "-maxrate", "25M",
           "-bufsize", "25M", "-preset", "veryfast",
           "-video_track_timescale", "90000",
           str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    for _ in range(t15.A_CHUNK_FRAMES):
        f = (128 + rng.integers(
            -12, 13, (1080, 1920, 3))).astype(np.uint8)
        p.stdin.write(f.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode()
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"chunk encode failed: "
                           f"{err[-300:]}")
    return path


def _noise_wav(td, seconds=3.0, seed=4):
    """A pink-noise WAV the AAC encoder actually
    spends bits on (a silent track measures ~1.5
    kbps and trips the audio floor for a fixture
    reason, not a gate reason)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    wav = td / f"noise-{seed}.wav"
    t15._write_wav(wav, t15._pink(
        int(seconds * 48000), rng) * 0.4)
    return wav


def _loud_video(dest, frames=90, seed=8,
                audio_pcm=None):
    """The conforming recipe at ~40 Mbps average —
    Hark's over-rate shape (a real encode, not a
    header plant)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1920x1080", "-r", "30", "-i", "-"]
    if audio_pcm is not None:
        cmd += ["-i", str(audio_pcm)]
    cmd += ["-vf", "setparams=color_primaries=bt709:"
                   "color_trc=bt709:colorspace=bt709",
            "-c:v", "libx264", "-profile:v", "high",
            "-pix_fmt", "yuv420p", "-b:v", "40M",
            "-maxrate", "60M", "-bufsize", "60M",
            "-preset", "veryfast",
            "-video_track_timescale", "90000"]
    if audio_pcm is not None:
        cmd += ["-c:a", "aac", "-profile:a", "aac_low",
                "-b:a", "256k", "-ar", "48000",
                "-ac", "1"]
    cmd += ["-movflags", "+faststart",
            "-use_editlist", "0", str(dest)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    for _ in range(frames):
        f = (rng.random((1080, 1920, 3)) * 255
             ).astype(np.uint8)
        p.stdin.write(f.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode()
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"loud encode failed: "
                           f"{err[-300:]}")
    return dest


def _rotate_copy(src, dest):
    """Copy with a 90-degree display matrix. The
    input-option route can succeed without writing
    any matrix (stream copy), so the product is
    probed and the metadata route used when no
    matrix landed — the fixture must carry the
    plant it names."""
    def _has_matrix(p):
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams",
             "v:0", "-show_entries",
             "stream_side_data=rotation", "-of", "json",
             str(p)], capture_output=True, text=True)
        return '"rotation"' in r.stdout

    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error",
         "-display_rotation:v", "90", "-i", str(src),
         "-c", "copy", "-movflags", "+faststart",
         "-use_editlist", "0", str(dest)],
        capture_output=True, text=True)
    if r.returncode != 0 or not _has_matrix(dest):
        ff(["-i", str(src), "-c", "copy",
            "-movflags", "+faststart",
            "-use_editlist", "0",
            "-metadata:s:v:0", "rotate=90", str(dest)])
    assert _has_matrix(dest), "rotation plant failed"


def _af2_race(td):
    """Swap the deliverable between two known files
    while final_gates runs; the printed hash and the
    verdict must agree about which file was judged.
    The invariant is SELF-consistency: each file's
    static verdict is measured first (no swapper),
    and the raced run must report exactly the
    verdict belonging to the hash it prints. (The
    fixture files' absolute verdicts are whatever
    the gates say — the AAC-priming start offset in
    this fixture family fails parity for both; what
    A-F2 forbids is a verdict bound to the OTHER
    file's bytes.)"""
    good = td / "race-good.mp4"
    t15.encode_noise_video(good, frames=90, seed=11,
                           audio_pcm=_noise_wav(td))
    bad = td / "race-bad.mp4"
    _loud_video(bad, frames=30, seed=12,
                audio_pcm=_noise_wav(td))

    def _parse(out):
        printed = None
        legs = {}
        for ln in out.splitlines():
            if ln.startswith("file_sha256="):
                printed = ln.split("=", 1)[1].strip()
            elif ln.startswith("checks:"):
                for tok in ln.split()[1:]:
                    if "=" in tok:
                        k, v = tok.split("=", 1)
                        legs[k] = v
        return printed, legs

    def verdict(p):
        r = run([str(TOOLS / "final_gates.py"),
                 str(p), "--plan-frames", "90",
                 "--spec", str(SPEC_PATH)])
        return _parse(r.stdout + r.stderr)

    g_sha, g_legs = verdict(good)
    b_sha, b_legs = verdict(bad)
    if g_sha != sha(good.read_bytes()) \
            or b_sha != sha(bad.read_bytes()) \
            or g_legs == b_legs:
        return False
    target = td / "race-target.mp4"
    target.write_bytes(good.read_bytes())
    stop = threading.Event()

    def swapper():
        flip = False
        while not stop.is_set():
            src = bad if flip else good
            tmp = td / "race-tmp.mp4"
            tmp.write_bytes(src.read_bytes())
            tmp.replace(target)
            flip = not flip
            time.sleep(0.05)

    th = threading.Thread(target=swapper, daemon=True)
    th.start()
    try:
        r = run([str(TOOLS / "final_gates.py"),
                 str(target), "--plan-frames", "90",
                 "--spec", str(SPEC_PATH)])
    finally:
        stop.set()
        th.join(timeout=5)
    printed, legs = _parse(r.stdout + r.stderr)
    if printed == g_sha:
        return legs == g_legs
    if printed == b_sha:
        return legs == b_legs
    # a torn read: the gate must fail closed overall
    return r.returncode != 0


def _spec_fifo(td):
    fifo = td / "spec.fifo"
    os.mkfifo(fifo)
    canonical = SPEC_PATH.read_bytes()
    lax_doc = json.loads(canonical)
    lax_doc["media"]["width"] = 160
    lax = json.dumps(lax_doc).encode()
    target = td / "fifo-target.mp4"
    t15.encode_noise_video(target, frames=90,
                           seed=13,
                           audio_pcm=_noise_wav(td))

    def writer():
        with open(fifo, "wb") as fh:
            fh.write(canonical)
        try:
            with open(fifo, "wb") as fh:
                fh.write(lax)
        except OSError:
            pass

    # control: the same file judged against the
    # canonical spec as a regular file.
    ctl = subprocess.run(
        [sys.executable, str(TOOLS / "final_gates.py"),
         str(target), "--plan-frames", "90",
         "--spec", str(SPEC_PATH)],
        capture_output=True, text=True, timeout=300)
    ctl_checks = [ln for ln in ctl.stdout.splitlines()
                  if ln.startswith("checks:")]
    th = threading.Thread(target=writer, daemon=True)
    th.start()
    try:
        r = subprocess.run(
            [sys.executable,
             str(TOOLS / "final_gates.py"),
             str(target), "--plan-frames", "90",
             "--spec", str(fifo)],
            capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return False
    th.join(timeout=5)
    out = r.stdout + r.stderr
    fifo_checks = [ln for ln in r.stdout.splitlines()
                   if ln.startswith("checks:")]
    # the printed hash is the canonical one AND the
    # whole verdict line equals the control's — a
    # lax second read (width 160) would flip the
    # media leg's dims verdict and the hash.
    return (f"spec_sha256={sha(canonical)}" in out
            and ctl_checks and fifo_checks
            and ctl_checks == fifo_checks)


RUNNER = TOOLS / "dispatch_runner.py"
ROLLUP = TOOLS / "run_rollup.py"


def drec(dirpath, name, task, attempt, outcome,
         cause=None, build=None, art="a" * 64,
         start="2026-11-28T10:00:00Z", wall=60.0,
         extra=None, kind="dispatch"):
    """A valid tal-run-record sealed by the real
    record_self_hash (the suites' standing fixture
    pattern) — for populations the runner cannot
    mint (cross-build, adjudicated predecessors)."""
    from datetime import datetime, timedelta
    st = datetime.fromisoformat(
        start.replace("Z", "+00:00"))
    fin = st + timedelta(seconds=wall)
    fmt = lambda d: d.isoformat(
        timespec="milliseconds").replace("+00:00", "Z")
    rec = {"schema": "tal-run-record",
           "schema_version": 1, "task_id": task,
           "kind": kind, "artifact_sha256": art,
           "attempt": attempt, "rerun_cause": cause,
           "ready_at": fmt(st), "started_at": fmt(st),
           "finished_at": fmt(fin), "wall_s": wall,
           "outcome": outcome,
           "host": {"route": "local", "box": None,
                    "workflow_run": None},
           "run_id": sha(f"{task}|{attempt}|{name}"
                         .encode())}
    if build is not None:
        rec["build_id"] = build
    if extra:
        rec.update(extra)
    rec["record_sha256"] = rc.record_self_hash(rec)
    p = Path(dirpath) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec))
    return p


def rollup_run(*paths, out=None):
    args = [str(ROLLUP), *[str(p) for p in paths]]
    if out is not None:
        args += ["--out", str(out)]
    r = run(args)
    rep = {}
    if out is not None and Path(out).exists():
        rep = json.loads(Path(out).read_text())
    return r, rep


def dispatch(rec_path, artifact, steps, *extra,
             env=None):
    return run([str(RUNNER), "--artifact",
                str(artifact), "--steps", str(steps),
                "--record", str(rec_path), *extra],
               env=env)


def ok_steps(td, name="steps-ok.json", est=None):
    step = {"name": "ok",
            "command": [sys.executable, "-c", "pass"],
            "timeout_s": 10}
    if est is not None:
        step["estimate_minutes"] = est
    p = td / name
    p.write_text(json.dumps([step]))
    return p


# ---------------------------------------------------------------
# B17-8 — roll-up + runner
# ---------------------------------------------------------------

def section_8(td):
    # ---- 8.1: R-5 — validate() type strictness.
    base = td / "r5"
    base.mkdir()
    poisons = [
        ("wall_s str", {"wall_s": "nan"}),
        ("wall_s bool", {"wall_s": True}),
        ("wall_s nan", {"wall_s": float("nan")}),
        ("wall_s negative", {"wall_s": -5.0}),
        ("schema_version bool", {"schema_version": True}),
        ("attempt bool", {"attempt": True}),
    ]
    for label, mut in poisons:
        d = base / label.replace(" ", "-")
        d.mkdir()
        p = drec(d, "r.json", "ep1/t", 1, "PASS")
        rec = json.loads(p.read_text())
        rec.update(mut)
        if "wall_s" in mut \
                and isinstance(mut["wall_s"], float) \
                and mut["wall_s"] == mut["wall_s"]:
            pass
        try:
            rec["record_sha256"] = \
                rc.record_self_hash(rec)
        except Exception:
            # a NaN leaf cannot even be self-hashed
            # by the real hasher — the record then
            # also fails the hash leg; either way it
            # must be REJECTED, never parsed as valid.
            rec["record_sha256"] = "0" * 64
        p.write_text(json.dumps(rec))
        r, _ = rollup_run(d)
        check(f"B17C-8.1 validate refuses {label} "
              f"(R-5: bools / non-numbers / non-finite "
              f"/ negative numerics never parse as "
              f"valid)", r.returncode == 1
              and "REJECTED" in r.stdout,
              (r.stdout + r.stderr)[-200:])
    d = base / "join-uninst"
    d.mkdir()
    p = drec(d, "r.json", "ep1/j", 1, "PASS",
             kind="join",
             extra={"uninstrumented_s": "soon"})
    r, _ = rollup_run(d)
    check("B17C-8.1b validate refuses a string "
          "uninstrumented_s on a join record",
          r.returncode == 1 and "REJECTED" in r.stdout,
          (r.stdout + r.stderr)[-200:])

    # ---- 8.2: canonicalisation convergence +
    # idempotence on the read path.
    d = td / "canon"
    d.mkdir()
    spellings = ["ep1/task", "ep1/t\u0430sk", "ep1\\task",
                 "ep1/ta\u3164sk", "ep1/task\u034f",
                 "EP1/TASK"]
    prev = None
    for i, sp in enumerate(spellings):
        cause = None if i == 0 else "operator"
        drec(d, f"r{i}.json", sp, i + 1, "PASS",
             cause=cause,
             start=f"2026-11-28T1{i}:00:00Z")
    r, rep = rollup_run(d, out=td / "canon-rep.json")
    tasks = sum(s["tasks"]
                for s in rep.get("stages", {}).values())
    attempts = sum(s["total_attempts"]
                   for s in rep.get("stages", {}).values())
    check("B17C-8.2 six spellings of one task "
          "(Cyrillic, backslash, U+3164, U+034F, "
          "case) are ONE population of six attempts "
          "at read time", r.returncode == 0
          and tasks == 1 and attempts == 6,
          f"rc={r.returncode} tasks={tasks} "
          f"attempts={attempts} {r.stdout[-160:]}")

    # ---- 8.3: R-1(A/B) — populations keyed by
    # (task, build).
    d = td / "r1ab"
    d.mkdir()
    drec(d, "a.json", "ep1/t", 1, "PASS", build="b1")
    drec(d, "b.json", "ep1/t", 1, "PASS", build="b2")
    r, rep = rollup_run(d, out=td / "r1-rep.json")
    tasks = sum(s["tasks"]
                for s in rep.get("stages", {}).values())
    check("B17C-8.3 the same task at attempt 1 "
          "under two builds is two populations — "
          "no merge, no contradiction (R-1)",
          r.returncode == 0 and tasks == 2
          and "2 population(s)" in r.stdout,
          f"rc={r.returncode} tasks={tasks} "
          f"{r.stdout[-160:]}")

    # ---- 8.4: R-1(C) — a build-less bridge cannot
    # merge two builds transitively.
    d = td / "r1c"
    d.mkdir()
    drec(d, "x.json", "ep1/x", 1, "PASS", build="b1")
    drec(d, "y.json", "ep1/y", 1, "PASS", build="b2")
    # the bridge carries the lineage numbering (its
    # first record continues ep1/x at attempt 2);
    # its second link, to ep1/y, would pull build
    # b2 into a component already carrying b1.
    drec(d, "z1.json", "ep1/z", 2, "PASS",
         cause="operator",
         extra={"lineage": {
             "supersedes_task_id": "ep1/x",
             "supersedes_run_id": "q"}})
    drec(d, "z2.json", "ep1/z", 3, "PASS",
         cause="operator",
         extra={"lineage": {
             "supersedes_task_id": "ep1/y",
             "supersedes_run_id": "q"}})
    r, rep = rollup_run(d, out=td / "r1c-rep.json")
    tasks = sum(s["tasks"]
                for s in rep.get("stages", {}).values())
    check("B17C-8.4 a build-less bridge task links "
          "two builds: the accumulated build sets "
          "refuse the second union (mismatch "
          "reported, ep1/y stays its own population)",
          r.returncode == 0 and tasks == 2
          and len(rep.get(
              "lineage_build_mismatches", [])) >= 1,
          f"rc={r.returncode} tasks={tasks} "
          f"mm={rep.get('lineage_build_mismatches')}")

    # ---- 8.5: Sol-5 — Q3 runs over the lineage.
    d = td / "sol5"
    d.mkdir()
    drec(d, "a.json", "ep1/old", 1, "FAIL")
    drec(d, "b.json", "ep1/new", 2, "PASS",
         cause="superseded",
         extra={"lineage": {
             "supersedes_task_id": "ep1/old",
             "supersedes_run_id": "q"}})
    r, _ = rollup_run(d)
    check("B17C-8.5 a FAIL followed across a rename "
          "by a 'superseded' cause CONTRADICTS (Q3 "
          "sees the unioned lineage, Sol-5)",
          r.returncode == 1
          and "CONTRADICTION" in r.stdout,
          (r.stdout + r.stderr)[-200:])
    d2 = td / "sol5-ok"
    d2.mkdir()
    drec(d2, "a.json", "ep1/old", 1, "FAIL")
    drec(d2, "b.json", "ep1/new", 2, "PASS",
         cause="defect",
         extra={"lineage": {
             "supersedes_task_id": "ep1/old",
             "supersedes_run_id": "q"}})
    r, _ = rollup_run(d2)
    check("B17C-8.5b the same rename with the "
          "derived 'defect' cause is consistent",
          r.returncode == 0, (r.stdout + r.stderr)[-200:])

    # ---- 8.6: R-2(A) — the escape walk clears the
    # chargeable pass on FAIL.
    d = td / "r2a"
    d.mkdir()
    drec(d, "a1.json", "ep1/t", 1, "PASS")
    drec(d, "a2.json", "ep1/t", 2, "FAIL",
         cause="operator", start="2026-11-28T11:00:00Z")
    drec(d, "a3.json", "ep1/t", 3, "PASS",
         cause="defect", start="2026-11-28T12:00:00Z")
    drec(d, "b1.json", "ep1/u", 1, "PASS")
    drec(d, "b2.json", "ep1/u", 2, "PASS",
         cause="defect", start="2026-11-28T11:00:00Z")
    r, rep = rollup_run(d, out=td / "r2a-rep.json")
    esc = sum(e["escaped_defects"]
              for e in rep.get("episodes", {}).values())
    check("B17C-8.6 PASS→FAIL→defect-PASS charges "
          "NO escape (the defect cause derives from "
          "the FAIL); PASS→defect-PASS charges one "
          "(R-2(A))", r.returncode == 0 and esc == 1,
          f"rc={r.returncode} esc={esc} {rep}")

    # ---- 8.7: R-2(B) — the artifact-hash backstop
    # no longer charges across tasks.
    d = td / "r2b"
    d.mkdir()
    drec(d, "p.json", "ep1/p", 1, "PASS", art="f" * 64)
    drec(d, "q1.json", "ep1/q", 1, "PASS", art="f" * 64)
    drec(d, "q2.json", "ep1/q", 2, "PASS",
         cause="defect", art="f" * 64,
         start="2026-11-28T11:00:00Z")
    r, rep = rollup_run(d, out=td / "r2b-rep.json")
    esc = sum(e["escaped_defects"]
              for e in rep.get("episodes", {}).values())
    check("B17C-8.7 two tasks sharing an attempt-1 "
          "artifact: the defect record charges its "
          "OWN task's pass only once, and the pair "
          "is reported as lineage suspects — no "
          "cross-task charging (R-2(B))",
          r.returncode == 0 and esc == 1
          and len(rep.get("lineage_suspects", [])) == 1,
          f"rc={r.returncode} esc={esc} "
          f"sus={rep.get('lineage_suspects')}")

    # ---- 8.8: R-3 — a defect record after an
    # ADJUDICATED attempt is an unattributed escape
    # NAMING the predecessor.
    d = td / "r3"
    d.mkdir()
    drec(d, "a.json", "ep1/t", 1, "ADJUDICATED")
    drec(d, "b.json", "ep1/t", 2, "PASS",
         cause="defect", start="2026-11-28T11:00:00Z")
    r, rep = rollup_run(d, out=td / "r3-rep.json")
    un = rep.get("unattributed_escapes", [])
    check("B17C-8.8 a defect record following an "
          "ADJUDICATED attempt counts as an "
          "unattributed escape naming the "
          "predecessor (R-3's dead metric, made "
          "reachable)", r.returncode == 0
          and len(un) == 1
          and un[0].get("predecessor_outcome")
          == "ADJUDICATED",
          f"rc={r.returncode} un={un}")

    # ---- 8.9: escape order follows attempts, not
    # timestamps.
    d = td / "order"
    d.mkdir()
    drec(d, "a.json", "ep1/t", 1, "PASS",
         start="2026-11-28T12:00:00Z")
    drec(d, "b.json", "ep1/t", 2, "PASS",
         cause="defect", start="2026-11-28T10:00:00Z")
    r, rep = rollup_run(d, out=td / "ord-rep.json")
    esc = sum(e["escaped_defects"]
              for e in rep.get("episodes", {}).values())
    check("B17C-8.9 with inverted timestamps the "
          "defect record still charges the attempt-1 "
          "PASS (order is by attempt, Hark R)",
          r.returncode == 0 and esc == 1,
          f"rc={r.returncode} esc={esc}")

    # ---- 8.10: Hark Q3 scope — BLOCKED / INCOMPLETE
    # predecessors leave the cause declarable.
    d = td / "q3scope"
    d.mkdir()
    drec(d, "a.json", "ep1/t", 1, "PASS")
    drec(d, "b.json", "ep1/t", 2, "BLOCKED",
         cause="superseded",
         start="2026-11-28T11:00:00Z")
    drec(d, "c.json", "ep1/t", 3, "PASS",
         cause="environment",
         start="2026-11-28T12:00:00Z")
    r, _ = rollup_run(d)
    check("B17C-8.10 a rerun after a quota BLOCKED "
          "declares its cause — no derived 'defect', "
          "no contradiction, no false escape (Hark R)",
          r.returncode == 0, (r.stdout + r.stderr)[-200:])

    # ---- 8.11: a finished INCOMPLETE (record_
    # complete) is terminal; an unfinished one is
    # not.
    d = td / "timeout"
    d.mkdir()
    drec(d, "a.json", "ep1/t", 1, "INCOMPLETE",
         extra={"record_complete": True})
    drec(d, "b.json", "ep1/t", 2, "PASS",
         cause="timeout", start="2026-11-28T11:00:00Z")
    r, _ = rollup_run(d)
    check("B17C-8.11 a timeout's finished INCOMPLETE "
          "record does not poison the roll-up after "
          "a successful rerun (Hark R)",
          r.returncode == 0, (r.stdout + r.stderr)[-200:])
    d2 = td / "timeout-open"
    d2.mkdir()
    drec(d2, "a.json", "ep1/t", 1, "INCOMPLETE")
    r, _ = rollup_run(d2)
    check("B17C-8.11b an UNFINISHED INCOMPLETE "
          "record still makes the population "
          "INCOMPLETE (rc 3)", r.returncode == 3,
          f"rc={r.returncode}")

    # ---- 8.12: the runner — charset, deleted
    # --attempt, derivation.
    d = td / "runner"
    d.mkdir()
    art = d / "art.bin"
    art.write_bytes(b"v1")
    steps = ok_steps(d)
    r = dispatch(d / "x.json", art, steps,
                 "--task-id", "a/b")
    check("B17C-8.12 the runner refuses a task id "
          "outside the creation charset (a/b)",
          r.returncode != 0
          and not (d / "x.json").exists(),
          (r.stdout + r.stderr)[-200:])
    r = dispatch(d / "x.json", art, steps)
    recd = json.loads((d / "x.json").read_text()) \
        if (d / "x.json").exists() else {}
    check("B17C-8.12b the runner's DEFAULT task id "
          "is constructed IN the charset "
          "('<steps stem>-<artifact name>', "
          "sanitised) and the dispatch runs — an "
          "explicit out-of-charset id refuses "
          "(8.12), a tool-made default must satisfy "
          "the charset, not die on it (Segment C "
          "regression fix; the Batch 12 dispatch "
          "pattern)",
          r.returncode == 0
          and recd.get("task_id") == "steps-ok-art.bin",
          f"rc={r.returncode} rec={recd} "
          f"{(r.stdout + r.stderr)[-160:]}")
    r = dispatch(d / "x.json", art, steps,
                 "--task-id", "ep1-task",
                 "--attempt", "2")
    check("B17C-8.12c --attempt is deleted from "
          "the runner CLI (argparse refuses it)",
          r.returncode == 2, f"rc={r.returncode}")
    r = dispatch(d / "one.json", art, steps,
                 "--task-id", "ep1-task")
    rec1 = json.loads((d / "one.json").read_text()) \
        if (d / "one.json").exists() else {}
    r2 = dispatch(d / "two.json", art, steps,
                  "--task-id", "ep1-task",
                  "--rerun-cause", "operator")
    rec2 = json.loads((d / "two.json").read_text()) \
        if (d / "two.json").exists() else {}
    check("B17C-8.12d attempts are derived (1 then "
          "2) and the final record is complete",
          r.returncode == 0 and r2.returncode == 0
          and rec1.get("attempt") == 1
          and rec2.get("attempt") == 2
          and rec2.get("record_complete") is True,
          f"{rec1.get('attempt')} {rec2.get('attempt')}")

    # ---- 8.13: the runner's sibling scan is
    # recursive (R-4(A)).
    d = td / "nested"
    (d / "deep").mkdir(parents=True)
    art = d / "art.bin"
    art.write_bytes(b"v1")
    steps = ok_steps(d)
    drec(d / "deep", "a.json", "ep1-task", 1, "PASS")
    r = dispatch(d / "two.json", art, steps,
                 "--task-id", "ep1-task",
                 "--rerun-cause", "operator")
    rec = json.loads((d / "two.json").read_text()) \
        if (d / "two.json").exists() else {}
    check("B17C-8.13 a prior record one directory "
          "down is seen by the runner's derivation "
          "(attempt 2, not a second attempt 1)",
          r.returncode == 0
          and rec.get("attempt") == 2,
          f"rc={r.returncode} rec={rec.get('attempt')} "
          f"{(r.stdout + r.stderr)[-160:]}")

    # ---- 8.14: the closed manifest. (Records live
    # in their own directory: the roll-up treats
    # every *.json in the record tree as a record
    # candidate, so steps/artifact files stay out.)
    d = td / "manifest"
    d.mkdir()
    recs = d / "recs"
    recs.mkdir()
    art = d / "art.bin"
    art.write_bytes(b"v1")
    steps = ok_steps(d)
    r = dispatch(recs / "one.json", art, steps,
                 "--task-id", "ep1-task")
    r0, _ = rollup_run(recs)
    drec(recs, "rogue.json", "ep1-rogue", 1, "PASS")
    r1, _ = rollup_run(recs)
    check("B17C-8.14 the runner's manifest closes "
          "the population: an undeclared task id "
          "filed into the directory is REFUSED by "
          "the roll-up", r.returncode == 0
          and r0.returncode == 0
          and r1.returncode == 1
          and "not declared" in r1.stdout,
          f"disp={r.returncode} before={r0.returncode} "
          f"after={r1.returncode} {r1.stdout[-160:]}")

    # ---- 8.15: the attempt claim.
    d = td / "claim"
    d.mkdir()
    art = d / "art.bin"
    art.write_bytes(b"v1")
    steps = ok_steps(d)
    claim = d / ".claim-ep1-task-1.claim"
    claim.write_text(json.dumps(
        {"run_id": "x",
         "reap_after": "2999-01-01T00:00:00Z"}))
    r = dispatch(d / "two.json", art, steps,
                 "--task-id", "ep1-task",
                 "--rerun-cause", "operator")
    rec = json.loads((d / "two.json").read_text()) \
        if (d / "two.json").exists() else {}
    check("B17C-8.15 a live claim on attempt 1 "
          "moves a fresh dispatch to attempt 2 "
          "(atomic claim, B17-8)",
          r.returncode == 0
          and rec.get("attempt") == 2,
          f"rc={r.returncode} rec={rec.get('attempt')}")
    stale_claim = d / ".claim-ep1-fresh-1.claim"
    stale_claim.write_text(json.dumps(
        {"run_id": "x",
         "reap_after": "2000-01-01T00:00:00Z"}))
    r = dispatch(d / "one.json", art, steps,
                 "--task-id", "ep1-fresh")
    rec = json.loads((d / "one.json").read_text()) \
        if (d / "one.json").exists() else {}
    check("B17C-8.15b a stale claim (reap_after "
          "passed) is taken over",
          r.returncode == 0
          and rec.get("attempt") == 1,
          f"rc={r.returncode} rec={rec.get('attempt')}")

    # ---- 8.16: artifact deletion (R-4(C)).
    d = td / "delete"
    d.mkdir()
    art = d / "art.bin"
    art.write_bytes(b"v1")
    steps_p = d / "steps.json"
    steps_p.write_text(json.dumps([{
        "name": "del",
        "command": [sys.executable, "-c",
                    "import os, sys; "
                    "os.unlink(sys.argv[1])",
                    str(art)],
        "timeout_s": 10, "estimate_minutes": 10}]))
    store_p = d / "quota.json"
    r = dispatch(d / "rec.json", art, steps_p,
                 "--task-id", "ep1-task",
                 "--quota-store", str(store_p))
    rec = json.loads((d / "rec.json").read_text()) \
        if (d / "rec.json").exists() else {}
    store = json.loads(store_p.read_text()) \
        if store_p.exists() else {}
    reserved = store.get("pools", {}).get(
        "boxes", {}).get("reserved")
    check("B17C-8.16 a step that DELETES its "
          "artifact: the run records BLOCKED "
          "(superseded), no crash, and the quota "
          "reservation is released (R-4(C))",
          r.returncode == 2
          and rec.get("outcome") == "BLOCKED"
          and reserved == 0,
          f"rc={r.returncode} out={rec.get('outcome')} "
          f"reserved={reserved} "
          f"{(r.stdout + r.stderr)[-160:]}")

    # ---- 8.17: the reaper.
    d = td / "reap"
    d.mkdir()
    art = d / "art.bin"
    art.write_bytes(b"v1")
    steps = ok_steps(d)
    store_p = d / "quota.json"
    import importlib.util as iu
    qspec = iu.spec_from_file_location(
        "quota_guard_c8", TOOLS / "quota_guard.py")
    qg = iu.module_from_spec(qspec)
    qspec.loader.exec_module(qg)
    store = qg.QuotaStore(str(store_p))
    assert store.reserve("boxes", 10)
    stale = drec(d, "stale.json", "ep1-stale", 1,
                 "INCOMPLETE",
                 extra={"reap_after":
                        "2000-01-01T00:00:00Z",
                        "pending_reservation": {
                            "pool": "boxes",
                            "estimate_minutes": 10}})
    r = dispatch(d / "new.json", art, steps,
                 "--task-id", "ep1-task",
                 "--quota-store", str(store_p))
    after = json.loads(stale.read_text())
    store2 = json.loads(store_p.read_text())
    check("B17C-8.17 at the next start a stale "
          "started record is reaped: closed as "
          "ERROR + record_complete, and its pending "
          "reservation is released",
          r.returncode == 0
          and after.get("outcome") == "ERROR"
          and after.get("record_complete") is True
          and store2["pools"]["boxes"]["reserved"]
          == 0,
          f"rc={r.returncode} after={after.get('outcome')} "
          f"res={store2['pools']['boxes']['reserved']}")

    # ---- 8.18: a BLOCKED predecessor at the
    # runner (Hark R, runner side).
    d = td / "blocked"
    d.mkdir()
    art = d / "art.bin"
    art.write_bytes(b"v1")
    steps = ok_steps(d)
    dispatch(d / "one.json", art, steps,
             "--task-id", "ep1-task")
    big = ok_steps(d, "steps-big.json", est=100000)
    store_p = d / "quota.json"
    r = dispatch(d / "two.json", art, big,
                 "--task-id", "ep1-task",
                 "--rerun-cause", "superseded",
                 "--quota-store", str(store_p))
    rec2 = json.loads((d / "two.json").read_text()) \
        if (d / "two.json").exists() else {}
    r = dispatch(d / "three.json", art, steps,
                 "--task-id", "ep1-task",
                 "--rerun-cause", "environment")
    rec3 = json.loads((d / "three.json").read_text()) \
        if (d / "three.json").exists() else {}
    check("B17C-8.18 after a quota BLOCKED the "
          "runner accepts a declared cause (no "
          "derived 'defect' is forced)",
          rec2.get("outcome") == "BLOCKED"
          and r.returncode == 0
          and rec3.get("rerun_cause") == "environment"
          and rec3.get("attempt") == 3,
          f"rec2={rec2.get('outcome')} rc={r.returncode} "
          f"rec3={rec3.get('rerun_cause')}")


# ---------------------------------------------------------------
# B17-3 — publish path (youtube_upload)
# ---------------------------------------------------------------

def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def section_3(td):
    import types as _types
    up = _load("youtube_upload_c3",
               SYSTEM_PY / "youtube_upload.py")
    # The SAME module object youtube_upload imports
    # (its verify_stage is seamed below — the seal
    # layer is episode_state's own tested surface).
    sys.path.insert(0, str(SYSTEM_PY))
    import episode_state as E
    na = _load("narration_alignment_c3",
               TOOLS / "narration_alignment.py")
    ps = _load("publication_step_c3",
               ROOT / "scripts" / "publication_step.py")
    eb = _load("episode_build_c3",
               SYSTEM_PY / "episode_build.py")

    # ---- 3.1/3.2: U-1 against E10's REAL sealed
    # record (read-only): the full_render entry binds
    # the render-record DOCUMENT; the deliverable hash
    # lives inside it. The pre-fix compare hashed the
    # MP4 against the entry and refused every honestly
    # sealed episode of that generation.
    e10_dir = (Path.home() / "workspace" / "studio-work"
               / "kit-wt-e10topic" / "docs" / "ledger"
               / "task" / "e10-silver-thursday")
    e10_state = e10_dir / "episode-state.json"
    if e10_state.is_file():
        rec = E.load(e10_state)
        doc = json.loads(
            (e10_dir / "full-render-record.json")
            .read_text())
        want = doc["deliverable"]["sha256"]
        got = up.sealed_deliverable_sha256(e10_state, rec)
        check("B17C-3.1 the deliverable resolver reads "
              "E10's real sealed record: the entry binds "
              "the render-record document and the "
              "deliverable hash inside it is the "
              "published file's (U-1)",
              got == want, f"got={got} want={want}")
        # tamper: the render record's bytes change
        # without the sealed entry following — the
        # resolver's own chain refuses.
        d = td / "e10copy"
        d.mkdir()
        doc2 = dict(doc)
        doc2["deliverable"] = {"sha256": "0" * 64}
        (d / "full-render-record.json").write_text(
            json.dumps(doc2))
        st = json.loads(e10_state.read_text())
        (d / "episode-state.json").write_text(
            json.dumps(st))
        rec2 = E.load(d / "episode-state.json")
        try:
            up.sealed_deliverable_sha256(
                d / "episode-state.json", rec2)
            refused = ""
        except up.UploadError as exc:
            refused = str(exc)
        check("B17C-3.2 a render record whose bytes no "
              "longer hash to the sealed entry is "
              "refused by the resolver chain",
              "do not hash to the sealed" in refused,
              refused)
        # conflicting spellings inside the document
        # (entry re-pointed at the tampered document,
        # as a hand-edited packet would): refuse.
        doc3 = dict(doc)
        doc3["uploaded_artifact"] = {"sha256": "1" * 64}
        raw3 = json.dumps(doc3)
        (d / "full-render-record.json").write_text(raw3)
        st["stages"]["full_render"]["sha256"] = \
            sha(raw3.encode())
        st["state_sha256"] = E._seal(st)
        (d / "episode-state.json").write_text(
            json.dumps(st))
        rec3 = E.load(d / "episode-state.json")
        try:
            up.sealed_deliverable_sha256(
                d / "episode-state.json", rec3)
            refused = ""
        except up.UploadError as exc:
            refused = str(exc)
        check("B17C-3.2b conflicting deliverable "
              "spellings in the render record refuse "
              "(never resolve to the first)",
              "conflicting deliverable" in refused,
              refused)
    else:
        check("B17C-3.1 E10 sealed record present for "
              "the U-1 fixture", False,
              f"missing: {e10_state}")

    # ---- synthetic sealed packet (the seal layer —
    # episode_state.verify_stage — is seamed: it is
    # episode_state's own tested surface, the B16-U
    # precedent; every binding leg under test runs
    # for real).
    d = td / "u"
    d.mkdir()
    video = d / "video.mp4"
    ff(["-f", "lavfi", "-i",
        "testsrc=duration=3:size=320x240:rate=30",
        "-f", "lavfi", "-i",
        "sine=frequency=440:duration=3",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest", str(video)])
    video_sha = sha(video.read_bytes())
    narration = ("Alpha bravo charlie. "
                 "Delta echo foxtrot.")
    (d / "narration.txt").write_text(narration)
    atoms = [{"word": w, "start": i * 0.5,
              "end": i * 0.5 + 0.5}
             for i, w in enumerate(narration.split())]
    asr_path = d / "asr.json"
    asr_path.write_text(json.dumps({"words": atoms}))
    artifact = na.seal(na.build_alignment(
        narration.encode(), asr_path.read_bytes()))
    align_path = d / "alignment.json"
    align_path.write_text(json.dumps(artifact))
    align_sha = sha(align_path.read_bytes())
    srt = ("1\n00:00:00,000 --> 00:00:01,500\n"
           "Alpha bravo charlie.\n\n"
           "2\n00:00:01,500 --> 00:00:03,000\n"
           "Delta echo foxtrot.\n")
    srt_path = d / "captions.srt"
    srt_path.write_text(srt)
    srt_sha = sha(srt.encode())
    render_doc = {"deliverable": {"sha256": video_sha}}
    (d / "full-render-record.json").write_text(
        json.dumps(render_doc))
    package = {"qc_status": "QC complete",
               "gemini_qc_video_pass": {
                   "attempts": ["fixture pass"],
                   "budget_accounting": "fixture"},
               "deliverable": {"sha256": video_sha},
               "captions": {"file_sha256": srt_sha}}
    (d / "final-package-record.json").write_text(
        json.dumps(package))
    state = {"schema": E.SCHEMA, "episode": "c3-fixture",
             "stages": {
                 "text_lock": {
                     "artifact": "narration.txt",
                     "sha256": sha(narration.encode())},
                 "voice": {"checks": {
                     "narration_alignment": {
                         "sha256": align_sha}}},
                 "full_render": {
                     "artifact": "full-render-record.json",
                     "sha256": sha(json.dumps(render_doc)
                                   .encode())},
                 "final_package": {
                     "artifact":
                         "final-package-record.json",
                     "sha256": sha(json.dumps(package)
                                   .encode())}}}
    state["state_sha256"] = E._seal(state)
    state_path = d / "episode-state.json"
    state_path.write_text(json.dumps(state))

    orig_verify = E.verify_stage
    E.verify_stage = lambda *a, **k: None
    try:
        # ---- 3.3: honest verify_state_record PASSes
        # through the resolver (U-1's synthetic form).
        rep = up.verify_state_record(state_path, video)
        check("B17C-3.3 verify_state_record PASSes an "
              "honest packet whose full_render entry "
              "binds a render-record document (U-1)",
              rep["video_sha256"] == video_sha,
              str(rep))
        # ---- 3.4: conflicting package spellings.
        pkg2 = dict(package)
        pkg2["video"] = {"file_sha256": "2" * 64}
        (d / "final-package-record.json").write_text(
            json.dumps(pkg2))
        st2 = json.loads(state_path.read_text())
        st2["stages"]["final_package"]["sha256"] = \
            sha(json.dumps(pkg2).encode())
        st2["state_sha256"] = E._seal(st2)
        state_path.write_text(json.dumps(st2))
        try:
            up.verify_state_record(state_path, video)
            refused = ""
        except up.UploadError as exc:
            refused = str(exc)
        check("B17C-3.4 conflicting deliverable "
              "spellings in the final-package record "
              "refuse (never the first)",
              "conflicting deliverable" in refused,
              refused)
        (d / "final-package-record.json").write_text(
            json.dumps(package))
        state_path.write_text(json.dumps(state))

        # ---- 3.5: honest caption binding with the
        # REAL sealed alignment artifact.
        binding = up.verify_caption_binding(
            state_path, video, srt_path, align_path)
        check("B17C-3.5 captions verify against the "
              "sealed narration alignment (real "
              "narration-alignment/1 artifact, chained "
              "to text_lock) with the duration bound "
              "applied",
              binding["captions_sha256"] == srt_sha
              and binding["alignment_sha256"] == align_sha
              and binding["srt_bytes"] == srt.encode(),
              str({k: v for k, v in binding.items()
                   if k != "srt_bytes"}))
        # ---- 3.6: the forged self-consistent
        # alignment of the U-2 attack refuses.
        forged = d / "forged-alignment.json"
        forged.write_text(json.dumps(
            {"narration": narration,
             "word_times": [[0, 500], [500, 1000],
                            [1000, 1500], [1500, 2000],
                            [2000, 2500], [2500, 3000]]}))
        try:
            up.verify_caption_binding(
                state_path, video, srt_path, forged)
            refused = ""
        except up.UploadError as exc:
            refused = str(exc)
        check("B17C-3.6 a forged self-consistent "
              "alignment (the U-2 shape) is refused — "
              "the file is not the sealed artifact",
              "not the sealed one" in refused
              or "does not equal the hash" in refused,
              refused)
        # ---- 3.6b: a real artifact minted over a
        # DIFFERENT narration, bound in place of the
        # honest one, refuses at the chain.
        other = "Completely different words here now."
        art2 = na.seal(na.build_alignment(
            other.encode(),
            json.dumps({"words": [
                {"word": w, "start": i * 0.5,
                 "end": i * 0.5 + 0.5}
                for i, w in enumerate(other.split())]})
            .encode()))
        align2 = d / "alignment2.json"
        align2.write_text(json.dumps(art2))
        st3 = json.loads(state_path.read_text())
        st3["stages"]["voice"]["checks"][
            "narration_alignment"]["sha256"] = \
            sha(align2.read_bytes())
        st3["state_sha256"] = E._seal(st3)
        state_path.write_text(json.dumps(st3))
        try:
            up.verify_caption_binding(
                state_path, video, srt_path, align2)
            refused = ""
        except up.UploadError as exc:
            refused = str(exc)
        check("B17C-3.6b an alignment whose narration "
              "does not chain to the sealed text_lock "
              "narration refuses",
              "does not chain" in refused, refused)
        state_path.write_text(json.dumps(state))

        # ---- 3.7: caption TOCTOU — the upload
        # inserts and read-back-verifies the CHECKED
        # bytes, not the (now swapped) file.
        srt_path.write_text(
            "1\n00:00:00,000 --> 00:00:01,500\n"
            "Swapped evil captions.\n")
        sent = {}

        def fake_http(method, url, headers, body=None):
            sent["body"] = body
            return 200, {}, b"{}"

        up.insert_captions("tok", "VID1",
                           binding["srt_bytes"],
                           http=fake_http)
        check("B17C-3.7 insert_captions sends the "
              "bytes verify_caption_binding checked, "
              "not the file swapped after the check "
              "(caption TOCTOU)",
              srt.encode() in (sent.get("body") or b"")
              and b"Swapped evil" not in
              (sent.get("body") or b""),
              str(sent.get("body"))[:160])

        def fake_readback(method, url, headers,
                          body=None):
            if "tfmt=srt" in url:
                return 200, {}, srt.encode()
            return 200, {}, json.dumps({"items": [
                {"id": "T1", "snippet": {
                    "language": "en",
                    "trackKind": "standard"}}]}).encode()

        cues = up.verify_captions(
            "tok", "VID1", binding["srt_bytes"],
            http=fake_readback)
        check("B17C-3.7b verify_captions compares "
              "the serving track against the CHECKED "
              "bytes", cues == 2, f"cues={cues}")
        srt_path.write_text(srt)

        # ---- 3.9: set-visibility ordering — seal
        # and identity checks complete BEFORE any
        # client/token call.
        calls = []
        orig_client = up.load_client
        up.load_client = lambda c: calls.append(c) or {}
        try:
            # (a) broken seal-side: package doc gone.
            (d / "final-package-record.json").rename(
                d / "pkg-gone.json")
            va = _types.SimpleNamespace(
                state=str(state_path), video=str(video),
                video_id="VID1", captions=None,
                alignment=None,
                upload_record=str(d / "up.json"),
                client="c", token="t", publish_at=None,
                publish=True)
            (d / "up.json").write_text(json.dumps(
                {"video_id": "VID1",
                 "video_sha256": video_sha}))
            try:
                up.cmd_set_visibility(va)
                refused = ""
            except up.UploadError as exc:
                refused = str(exc)
            check("B17C-3.9a set-visibility verifies "
                  "the seal BEFORE any client/token "
                  "call", refused != "" and calls == [],
                  f"{refused} calls={calls}")
            (d / "pkg-gone.json").rename(
                d / "final-package-record.json")
            # (b) the upload record names another
            # video: refused before any client call.
            (d / "up.json").write_text(json.dumps(
                {"video_id": "OTHER",
                 "video_sha256": video_sha}))
            try:
                up.cmd_set_visibility(va)
                refused = ""
            except up.UploadError as exc:
                refused = str(exc)
            check("B17C-3.9b an upload record for a "
                  "different video_id refuses before "
                  "any client/token call",
                  "video_id" in refused and calls == [],
                  f"{refused} calls={calls}")
            # (c) captions are bound but --captions
            # omitted: refused before any client call
            # (the pre-fix skip).
            (d / "up.json").write_text(json.dumps(
                {"video_id": "VID1",
                 "video_sha256": video_sha,
                 "checked_sha256": video_sha,
                 "captions_sha256": srt_sha}))
            try:
                up.cmd_set_visibility(va)
                refused = ""
            except up.UploadError as exc:
                refused = str(exc)
            check("B17C-3.9c bound captions omitted "
                  "at set-visibility refuse (no "
                  "silent skip) before any client "
                  "call",
                  "requires --captions" in refused
                  and calls == [], f"{refused} "
                  f"calls={calls}")
        finally:
            up.load_client = orig_client
    finally:
        E.verify_stage = orig_verify

    # ---- 3.8: U-4 — the short-span cue is
    # satisfiable now, on both sides of the contract.
    notes = []
    try:
        ps.validate_srt(
            b"1\n00:00:01,000 --> 00:00:02,200\n"
            b"It failed.\n",
            "It failed.", notes,
            word_times=[(1000, 1200), (1200, 1500)])
        ok34 = True
    except ValueError:
        ok34 = False
    check("B17C-3.8 a 500 ms spoken span admits a "
          "valid cue (end extended toward the "
          "reading floor) — the U-4 unsatisfiable "
          "pair of bounds is gone", ok34, "")
    try:
        ps.validate_srt(
            b"1\n00:00:00,500 --> 00:00:02,200\n"
            b"It failed.\n",
            "It failed.", [],
            word_times=[(1000, 1200), (1200, 1500)])
        start_refused = False
    except ValueError:
        start_refused = True
    check("B17C-3.8b the START construction bound "
          "stays ±100 ms (only the end relaxes)",
          start_refused, "")
    # builder side: back-to-back short sentences
    # tiling the timeline merge into cues that pass
    # the same validator end to end.
    sentences = [{"id": "S1", "text": "It failed."},
                 {"id": "S2", "text": "All gone."},
                 {"id": "S3",
                  "text": "Nobody paid attention."}]
    bwords = [{"word": "It", "start": 1.0, "end": 1.2},
              {"word": "failed.", "start": 1.2,
               "end": 1.5},
              {"word": "All", "start": 1.5, "end": 1.7},
              {"word": "gone.", "start": 1.7,
               "end": 2.0},
              {"word": "Nobody", "start": 2.0,
               "end": 2.6},
              {"word": "paid", "start": 2.6, "end": 3.2},
              {"word": "attention.", "start": 3.2,
               "end": 4.0}]
    res = eb.build_cue_spans(sentences, bwords, 4.0)

    def _ts(s):
        ms = int(round(s * 1000))
        return (f"{ms // 3600000:02d}:"
                f"{(ms // 60000) % 60:02d}:"
                f"{(ms // 1000) % 60:02d},{ms % 1000:03d}")

    srt_out = "\n".join(
        f"{i}\n{_ts(sp['cue_start'])} --> "
        f"{_ts(sp['cue_end'])}\n{sp['text']}\n"
        for i, sp in enumerate(res["spans"], 1))
    narration_b = " ".join(s["text"] for s in sentences)
    wt_b = [(int(w["start"] * 1000),
             int(w["end"] * 1000)) for w in bwords]
    try:
        ps.validate_srt(srt_out.encode(), narration_b,
                        [], duration_ms=4000,
                        word_times=wt_b)
        builder_ok = True
    except ValueError as exc:
        builder_ok = str(exc)
    check("B17C-3.8c the builder merges/extends "
          "back-to-back short cues so its own SRT "
          "passes validate_srt (one contract, both "
          "sides)", builder_ok is True,
          f"{builder_ok} srt={srt_out!r} "
          f"spans={res['spans']}")


# ---------------------------------------------------------------
# B17-4 — spec schema
# ---------------------------------------------------------------

def section_4(td):
    ds = _load("deliverable_spec_c4",
               TOOLS / "deliverable_spec.py")
    fc = _load("flash_check_c4", TOOLS / "flash_check.py")
    fg = _load("final_gates_c4", TOOLS / "final_gates.py")
    shipped = json.loads(SPEC_PATH.read_text())

    # ---- 4.1: the meta-test — every numeric key in
    # the schema carries a FINITE range (or the key
    # is not numeric). A key without one is a load
    # error by construction from now on.
    bad = []
    for g in ds._GROUPS:
        for key, (kind, lo, hi) in g.keys.items():
            if kind in ("num", "int") \
                    and (lo is None or hi is None):
                bad.append(f"{g.name}.{key}")
    check("B17C-4.1 schema meta-test: every numeric "
          "spec key carries a finite range",
          bad == []
          and all(k in ds._RENDER_CHECK_RANGES
                  for k in ds.RENDER_CHECK_KEYS)
          and all(v[0] is not None and v[1] is not None
                  for v in
                  ds._RENDER_CHECK_RANGES.values())
          and ds.PROBE_STD_RANGE[1] is not None
          and ds.PROBE_MEAN_RANGE[1] is not None,
          str(bad))
    doc, _raw, _sha = ds.resolve_spec()
    check("B17C-4.1b the shipped spec loads; the "
          "loudness/av_parity groups are gone and "
          "flash carries only its decode",
          "loudness" not in doc
          and "av_parity" not in doc
          and doc["flash"] == {
              "decode": "bt1886_limited"},
          str(doc.get("flash")))

    # ---- 4.2: the constants carry the shipped
    # values at their new addresses.
    check("B17C-4.2 the verdict constants sit in "
          "code at the shipped values",
          fc.LUMA_DELTA == 25.5
          and fc.DARK_MEAN_MAX == 204
          and fc.AREA_FRAC == 0.25
          and fc.RED_RATIO == 0.8
          and fc.MAX_FLASHES_IN_WINDOW == 3
          and fc.WINDOW_S == 1.0
          and fc.SEPARATION_GUIDELINE_US == 334_000
          and fg.AV_PARITY_MAX_ABS_S == 0.05
          and fg.LOUDNESS_MIN_LUFS == -15.5
          and fg.LOUDNESS_MAX_LUFS == -14.5
          and fg.TRUE_PEAK_MAX_DBTP == -1.0, "")

    # ---- 4.3: poison specs refuse at load (one
    # fixture per executed exploit).
    def poison(label, mutate):
        doc2 = json.loads(SPEC_PATH.read_text())
        mutate(doc2)
        try:
            ds.load_spec_bytes(json.dumps(doc2).encode())
            err = ""
        except ValueError as exc:
            err = str(exc)
        check(f"B17C-4.3 poison refused: {label}",
              err != "", "loaded")

    poison("P-1 flash.min_separation_ms=0.0004 "
           "(the separation that exempted every "
           "flash)",
           lambda d: d["flash"].update(
               {"min_separation_ms": 0.0004}))
    poison("P-1b a flash verdict key rides the "
           "spec (luma_delta)",
           lambda d: d["flash"].update(
               {"luma_delta": 0.5}))
    poison("Opus-7 probe_rules [1e-9, null] (a "
           "probe that accepts everything)",
           lambda d: d["probe_rules"].update(
               {"photo": [1e-9, None]}))
    poison("Opus-7b probe_rules [8.0, -1e9] (a "
           "probe that can never pass)",
           lambda d: d["probe_rules"].update(
               {"photo": [8.0, -1e9]}))
    poison("Sol-7 blackscreen_mean_max=0.0 "
           "(in-range leg disarm)",
           lambda d: d["render_checks"].update(
               {"blackscreen_mean_max": 0.0}))
    poison("Sol-7b credit_endstate_min_std=0.0",
           lambda d: d["render_checks"].update(
               {"credit_endstate_min_std": 0.0}))
    poison("DuckB loudness group present (band "
           "retune)",
           lambda d: d.update({"loudness": {
               "integrated_min_lufs": -70.0,
               "integrated_max_lufs": 0.0,
               "true_peak_max_dbtp": 0.0}}))
    poison("DuckB av_parity.max_abs_s=10.0",
           lambda d: d.update(
               {"av_parity": {"max_abs_s": 10.0}}))
    poison("DuckB flash.max_flashes_in_window=100",
           lambda d: d["flash"].update(
               {"max_flashes_in_window": 100}))
    poison("media.level=63 (outside the H.264 "
           "domain)",
           lambda d: d["media"].update({"level": 63}))
    poison("media.width=8 (below the frame domain)",
           lambda d: d["media"].update({"width": 8}))
    poison("media.fps=240",
           lambda d: d["media"].update({"fps": 240}))
    poison("media.audio_sample_rate=4000",
           lambda d: d["media"].update(
               {"audio_sample_rate": 4000}))
    poison("bitrate ceiling below the floor "
           "(cross-field)",
           lambda d: d["media"].update(
               {"video_bitrate_ceiling_kbps": 100}))
    poison("bufsize below maxrate (cross-field)",
           lambda d: d["media"].update(
               {"video_bufsize_max_kbit": 100}))

    # ---- 4.4: the separation derivation, against
    # real files. Pulses 9 frames apart at 30 fps
    # (300 ms < the 334 ms guideline) are counted
    # and burst-fail, and the violation names the
    # DERIVED separation for the file's own period;
    # pulses 11 frames apart stand at the derived
    # separation and are exempt.
    import numpy as np

    def encode_pulses(dest, pulse_frames, n=40):
        cmd = ["ffmpeg", "-y", "-v", "error", "-f",
               "rawvideo", "-pix_fmt", "rgb24", "-s",
               "640x360", "-r", "30", "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "6", "-pix_fmt", "yuv420p",
               str(dest)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                             stderr=subprocess.PIPE)
        for i in range(n):
            v = 255 if i in pulse_frames else 0
            p.stdin.write(np.full((360, 640, 3), v,
                                  dtype=np.uint8)
                          .tobytes())
        p.stdin.close()
        assert p.wait() == 0
        return dest

    fspec = doc["flash"]
    # (Five pulses: a flash closes only when an
    # opposing transition follows it, so the fifth
    # pulse's rise closes the fourth's flash; the
    # counted edges land 9 frames apart.)
    burst = encode_pulses(td / "sep-burst.mp4",
                          {0, 9, 18, 27, 36})
    ok_b, detail_b, st_b = fc.check_flash(
        str(burst), fspec, fps=30.0)
    period = st_b.get("period_us") or 0
    sep_frames = -(-334_000 // period) if period else 0
    derived_ms = f"{sep_frames * period / 1000:g}" \
        if period else "?"
    check("B17C-4.4 flashes 9 frames apart at "
          "30 fps burst-fail, and the violation "
          "names the separation DERIVED from the "
          "measured period (334 ms guideline in "
          "whole frames)",
          not ok_b and period > 0
          and derived_ms in detail_b,
          f"ok={ok_b} period={period} "
          f"derived={derived_ms} detail={detail_b}")
    train = encode_pulses(td / "sep-train.mp4",
                          {0, 11, 22, 33})
    ok_t, detail_t, st_t = fc.check_flash(
        str(train), fspec, fps=30.0)
    check("B17C-4.4b flashes standing at the "
          "derived separation (11 frames at 30 fps) "
          "are exempt — the file PASSes",
          ok_t, f"{detail_t} {st_t}")


def main():
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        for sec in (section_7, section_8, section_3,
                    section_4):
            try:
                sec(td)
            except Exception as exc:  # noqa: BLE001
                import traceback
                traceback.print_exc()
                check(f"{sec.__name__} completed "
                      f"without harness error", False,
                      repr(exc))
    fails = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} "
          f"checks passed")
    if fails:
        print("FAILURES:")
        for n in fails:
            print(f"  - {n}")
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
