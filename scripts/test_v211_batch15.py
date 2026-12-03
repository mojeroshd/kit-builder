#!/usr/bin/env python3
"""v2.11 Batch 15 — the Hark fix batch: deliverable gate,
seal era + receipt integrity, join/input-hash completeness,
roll-up population honesty, face gate, check_render trust,
spec + misc mediums.

Fixtures drive the real tools end-to-end (the Batch 8
rule). Every fixture names its Hark repro (ids are the
contract; recipes in runtime/v211-triage/
redteam-hark-report.md). Sections:

  A — the deliverable gate + R-B13-1 (C1, H7)
  B — seal era + receipt integrity (C2, C3, H10–H14)
  C — join + input-hash completeness (H1, H2, H3)
  D — roll-up population honesty (H20, H21, H22)
  E — face gate (H15, H16, resolution_limited) [py3.13]
  F — check_render record trust (H17, H18)
  G — spec + misc mediums

Run: python3 scripts/test_v211_batch15.py
Exit 0 = all fixtures pass.
"""
import hashlib
import importlib.util
import json
import os
import re

# v2.12 hardening fix 9: stub-checker test route (see
# test_v211_batch11.py) — stub records cannot seal.
os.environ["TAL_CHECK_RENDER_TEST_STUB"] = "1"
import struct
import subprocess
import sys
import tempfile
import time
import wave
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
SRC = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"
SYSTEM_PY = ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"
SPEC_PATH = SRC / "deliverable-spec.json"
PY13 = Path.home() / ("workspace/studio-work/runtime/"
                      "python313/bin/python3.13")
KITDEPS = Path.home() / ("workspace/studio-work/runtime/"
                         "kitdeps313")
FAILURES = []

sys.path.insert(0, str(SYSTEM_PY))
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT / "scripts"))


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def run(args, **kw):
    return subprocess.run(args, capture_output=True, text=True,
                          **kw)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def mutated_spec(td, **overrides):
    spec = json.loads(SPEC_PATH.read_text())
    for dotted, value in overrides.items():
        cur = spec
        parts = dotted.split(".")
        for p in parts[:-1]:
            cur = cur[p]
        cur[parts[-1]] = value
    out = Path(td) / "spec-mutated.json"
    out.write_text(json.dumps(spec))
    return out


def final_gates(path, plan_frames, spec=None, master=None,
                timeout=600):
    cmd = [sys.executable, str(TOOLS / "final_gates.py"),
           str(path), "--plan-frames", str(plan_frames)]
    if spec is not None:
        cmd += ["--spec", str(spec)]
    if master is not None:
        cmd += ["--audio-master", str(master)]
    return run(cmd, timeout=timeout)


def checks_line(stdout):
    return next((l for l in stdout.splitlines()
                 if l.startswith("checks:")), "")


# ----------------------------------------------------------------
# MP4 box helpers (the fixture's OWN parser — independent of
# the tools under test, so a shared bug cannot confirm itself).
# ----------------------------------------------------------------
def _boxes(data, start, end):
    pos = start
    while pos < end:
        if pos + 8 > end:
            break
        size, typ = struct.unpack(">I4s", data[pos:pos + 8])
        hdr = 8
        if size == 1:
            size = struct.unpack(">Q", data[pos + 8:pos + 16])[0]
            hdr = 16
        elif size == 0:
            size = end - pos
        yield typ.decode("latin1"), pos, size, hdr
        if size <= 0:
            break
        pos += size


def box_types_deep(path):
    """Every box type in the file, descending into the
    container boxes — used to prove NO elst exists."""
    data = Path(path).read_bytes()
    found = []

    def walk(start, end, depth):
        for typ, pos, size, hdr in _boxes(data, start, end):
            found.append(typ)
            if typ in ("moov", "trak", "edts", "mdia", "minf",
                       "stbl", "udta", "dinf") and depth < 8:
                walk(pos + hdr, pos + size, depth + 1)
            elif typ == "meta" and depth < 8:
                walk(pos + hdr + 4, pos + size, depth + 1)
    walk(0, len(data), 0)
    return found


def top_box_order(path):
    data = Path(path).read_bytes()
    return [t for t, _, _, _ in _boxes(data, 0, len(data))]


def patch_elst_media_time(path, new_media_time):
    """Rewrite the (single) elst entry's media_time in
    place — manufactures the shipped-master shape (an
    audio head trim carried by an edit list) from a plain
    encode. Box sizes do not change."""
    data = bytearray(Path(path).read_bytes())
    # locate the elst payload by a bounded box walk
    stack = [(0, len(data))]
    target = None
    while stack:
        start, end = stack.pop()
        for typ, pos, size, hdr in _boxes(bytes(data), start,
                                          end):
            if typ == "elst":
                target = pos + hdr
                break
            if typ in ("moov", "trak", "edts"):
                stack.append((pos + hdr, pos + size))
        if target is not None:
            break
    assert target is not None, "no elst box to patch"
    version = data[target]
    count = struct.unpack(">I", data[target + 4:
                                       target + 8])[0]
    assert count == 1 and version == 0
    ep = target + 8
    dur, _mt = struct.unpack(">Ii", data[ep:ep + 8])
    struct.pack_into(">Ii", data, ep, dur, new_media_time)
    Path(path).write_bytes(bytes(data))
    return dur


# ----------------------------------------------------------------
# Media builders (Batch 13/14 recipes).
# ----------------------------------------------------------------
import numpy as np  # noqa: E402


def _pink(n, rng):
    w = rng.standard_normal(n)
    b = np.empty(n)
    acc = 0.0
    for i, x in enumerate(w):
        acc = 0.98 * acc + x
        b[i] = acc
    return b / np.max(np.abs(b))


def _write_wav(path, x, sr=48000):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767
                       ).astype(np.int16).tobytes())


def loudnorm_measure(path):
    r = run(["ffmpeg", "-v", "info", "-i", str(path), "-af",
             "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}",
                  r.stderr, re.S)
    j = json.loads(m.group(0))
    return float(j["input_i"]), float(j["input_tp"])


def make_master_m4a(dest, timeline_s=3.0, trim_samples=6000,
                    target_lufs=-15.0, seed=7):
    """An audio master in the SHIPPED shape: AAC-LC 48k
    mono whose head trim lives in an edit list
    (media_time=trim_samples), pink-noise programme
    calibrated to target_lufs, true peak held by an
    alimiter at 0.75 (PM-B13-3). Returns the timeline PCM
    (float array) so fixtures can build shifted variants.
    """
    sr = 48000
    rng = np.random.default_rng(seed)
    n = int(timeline_s * sr)
    pink = _pink(n + trim_samples, rng)
    # calibrate on a probe encode of the timeline part
    probe_wav = Path(dest).with_suffix(".probe.wav")
    _write_wav(probe_wav, pink[trim_samples:] * 0.5)
    probe = Path(dest).with_suffix(".probe.m4a")
    r = run(["ffmpeg", "-v", "error", "-y", "-i",
             str(probe_wav), "-c:a", "aac", "-profile:a",
             "aac_low", "-b:a", "256k", "-ar", "48000",
             "-ac", "1", str(probe)])
    assert r.returncode == 0, r.stderr[-300:]
    lufs, _ = loudnorm_measure(probe)
    gain_db = target_lufs - lufs
    full = pink * 0.5 * (10 ** (gain_db / 20.0))
    wav = Path(dest).with_suffix(".wav")
    _write_wav(wav, full)
    r = run(["ffmpeg", "-v", "error", "-y", "-i", str(wav),
             "-af", "alimiter=limit=0.75:level=false",
             "-c:a", "aac", "-profile:a", "aac_low",
             "-b:a", "256k", "-ar", "48000", "-ac", "1",
             str(dest)])
    assert r.returncode == 0, r.stderr[-300:]
    if trim_samples != 1024:
        patch_elst_media_time(dest, trim_samples)
    for p in (probe_wav, probe, wav):
        p.unlink(missing_ok=True)
    return full[trim_samples:]


def encode_noise_video(dest, frames=90, w=1920, h=1080,
                       seed=11, audio_pcm=None, gain_af=None):
    """The Batch 14 conforming-video recipe (noise frames,
    setparams colour trio, faststart, edit list
    suppressed), optionally with an audio track encoded
    from a PCM WAV path. Batch 17 (FIX-20): with audio
    the recipe is TWO-PASS (video-only encode at -bf 0,
    audio-only encode, -c copy remux) — no single-pass
    shape satisfies the start-offset, T-2 grid, parity
    and flash frame-binding legs at once; see
    test_v211_batch13.encode_master. The audio pass
    measures the WAV + 0.0213 s (AAC priming in the
    track duration), so callers plant WAVs short by
    that constant where durations must agree."""
    rng = np.random.default_rng(seed)
    vid = dest if audio_pcm is None else Path(
        str(dest) + ".vid.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{w}x{h}", "-r", "30", "-i", "-"]
    cmd += ["-vf", "setparams=color_primaries=bt709:"
                   "color_trc=bt709:colorspace=bt709",
            "-c:v", "libx264", "-profile:v", "high",
            "-level", "4.0", "-pix_fmt", "yuv420p",
            "-bf", "0",
            "-b:v", "8M", "-maxrate", "25M",
            "-bufsize", "25M", "-preset", "veryfast",
            "-video_track_timescale", "90000"]
    if audio_pcm is None:
        cmd += ["-movflags", "+faststart",
                "-use_editlist", "0"]
    cmd += [str(vid)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    # Segment C migration (same adjudication as
    # _a_chunk_file): the carrier noise is
    # amplitude-limited (128 +/- 12) — full-range
    # noise overspends the B17-7 bitrate ceiling and
    # strobes under the whole-frame flash check, so
    # no consumer of this carrier could ever present
    # a conforming file. Every consumer's subject is
    # an audio/other leg; the carrier now conforms.
    for _ in range(frames):
        f = rng.integers(116, 141,
                         (h, w, 3)).astype(np.uint8)
        p.stdin.write(f.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode()
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"encode failed: {err[-400:]}")
    if audio_pcm is None:
        return dest
    aud = Path(str(dest) + ".aud.m4a")
    acmd = ["ffmpeg", "-v", "error", "-y",
            "-i", str(audio_pcm),
            "-c:a", "aac", "-profile:a", "aac_low",
            "-b:a", "256k", "-ar", "48000", "-ac", "1"]
    if gain_af:
        acmd += ["-af", gain_af]
    acmd += ["-use_editlist", "0", str(aud)]
    r = subprocess.run(acmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(
            f"audio encode failed: {r.stderr[-400:]}")
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-y",
         "-i", str(vid), "-i", str(aud),
         "-map", "0:v", "-map", "1:a", "-c", "copy",
         "-movflags", "+faststart", "-use_editlist", "0",
         str(dest)], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"remux failed: {r.stderr[-400:]}")
    vid.unlink(missing_ok=True)
    aud.unlink(missing_ok=True)
    return dest


def ff(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *args],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg fixture failed: {args}: "
                           f"{r.stderr}")
    return r


# ----------------------------------------------------------------
# A — the deliverable gate + R-B13-1 (Hark C1 + H7;
# ML.ai Persian-report findings 1–2).
# ----------------------------------------------------------------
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

A_CHUNK_FRAMES = 45
A_SEGMENTS = ("SegA", "SegB")


def _a_chunk_file(path, seed):
    rng = np.random.default_rng(seed)
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1920x1080", "-r", "30", "-i", "-",
           "-vf", "setparams=color_primaries=bt709:"
                  "color_trc=bt709:colorspace=bt709"
                  ",setsar=1",
           "-c:v", "libx264", "-profile:v", "high",
           "-level", "4.0", "-pix_fmt", "yuv420p",
           "-preset", "veryfast",
           "-b:v", "8M", "-maxrate", "25M",
           "-bufsize", "31250k",
           "-video_track_timescale", "90000", str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    # B17-7/B17-9 migration (Segment C adjudication
    # of the pre-declared item (9) family): the chunk
    # content is amplitude-limited noise (128 +/- 12)
    # at the pinned encode — the old full-range
    # noise measures ~200 Mbps (over the B17-7
    # measured-average ceiling) and strobes under
    # the whole-frame flash check; the limited form
    # measures ~8.7 Mbps and passes both, as the
    # Batch 17 _c suite's gated-assembly fixture
    # proved. The subject (assembly + gates) is
    # unchanged; the carrier now conforms.
    for _ in range(A_CHUNK_FRAMES):
        f = rng.integers(116, 141,
                         (1080, 1920, 3)).astype(np.uint8)
        p.stdin.write(f.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode()
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"chunk encode failed: {err[-300:]}")
    return path


def _a_project(td):
    project = td / "project"
    (project / "src").mkdir(parents=True)
    segs = []
    for seg in A_SEGMENTS:
        segs.append({"id": seg, "frames": A_CHUNK_FRAMES,
                     "w": 1920, "h": 1080,
                     "shots": [{"from": 0,
                                "shot": {"shot_id":
                                         f"{seg}-S1"}}]})
    (project / "src" / "data.json").write_text(
        json.dumps({"fps": 30, "segments": segs}))
    (project / "src" / "index.tsx").write_text("export {};\n")
    bin_dir = project / "node_modules" / ".bin"
    bin_dir.mkdir(parents=True)
    stub = bin_dir / "remotion"
    stub.write_text(FAKE_REMOTION)
    stub.chmod(0o755)
    return project


def b15_a(td):
    # ---- A1 (C1 inverted): conforming chunks + a shipped-
    # shape master in -> a conforming, GATED final.mp4 out.
    proj = _a_project(td)
    src = td / "chunks-src"
    src.mkdir()
    for i, seg in enumerate(A_SEGMENTS):
        _a_chunk_file(src / f"{seg}-000000-"
                            f"{A_CHUNK_FRAMES - 1:06d}.mp4",
                      seed=21 + i)
    # B17-9 migration (pre-declared item (9),
    # adjudicated Segment C): the assembly's master
    # is the LOSSLESS timeline (the production
    # shape) — an AAC master double-encodes through
    # the bake and decorrelates under the sync
    # check's floors (the same codec physics the
    # coordinator accepted for B16-T4c/T9c at
    # Segment B). make_master_m4a calibrates the
    # timeline; the WAV carries its presented PCM.
    _pcm = make_master_m4a(td / "master.m4a",
                           timeline_s=3.0,
                           trim_samples=6000)
    _raw_wav = td / "master-raw.wav"
    _write_wav(_raw_wav, _pcm)
    master = td / "master.wav"
    # The m4a path applied the 0.75 limiter at encode
    # time; the WAV must carry the same limiting or
    # the bake's true peak overshoots the -1.0
    # ceiling (measured -0.65 dBTP unlimited).
    ff(["-i", str(_raw_wav), "-af",
        "alimiter=limit=0.75:level=false",
        str(master)])
    out = td / "out"
    (out / "chunks").mkdir(parents=True)
    env = dict(os.environ, TAL_RENDER_FAKE_CHUNKS_DIR=str(src))
    driver = TOOLS / "render_chunks.py"
    for seg in A_SEGMENTS:
        dest = out / "chunks" / (f"{seg}-000000-"
                                 f"{A_CHUNK_FRAMES - 1:06d}.mp4")
        r = run([sys.executable, str(driver), "--project",
                 str(proj), "--out", str(out), "--chunk",
                 f"{seg}:0-{A_CHUNK_FRAMES - 1}",
                 "--chunk-out", str(dest)], env=env)
        assert r.returncode == 0, (r.stdout + r.stderr)[-400:]
    # v2.11 Batch 17 (B17-7, pre-declared migration 1):
    # the §H gate trio is REQUIRED for assembly now —
    # the join-only exemption this fixture used is the
    # deleted one. The trio is minted for the fixture
    # project; the checker is a stub honouring the
    # current interface (outcomes file + printed spec
    # hash) because check_render is not this fixture's
    # subject — assembly + final_gates are.
    shotlist = td / "shotlist.json"
    shotlist.write_text(json.dumps({"shots": [
        {"shot_id": f"{s}-S1"} for s in A_SEGMENTS]}))
    manifest = td / "manifest.json"
    manifest.write_text(json.dumps({"shots": [
        {"shot_id": f"{s}-S1"} for s in A_SEGMENTS]}))
    rc_mod = load_module("render_chunks_b15a",
                         TOOLS / "render_chunks.py")
    pf_rec = {"shotlist_sha256": sha(shotlist.read_bytes()),
              "manifest_sha256": sha(manifest.read_bytes()),
              "data_sha256": sha(
                  (proj / "src" / "data.json").read_bytes())}
    pf_rec["record_sha256"] = rc_mod.record_self_hash(pf_rec)
    pf_path = td / "preflight-record.json"
    pf_path.write_text(json.dumps(pf_rec))
    stub = td / "stub_check_render.py"
    stub.write_text(
        "#!/usr/bin/env python3\n"
        "import hashlib, json, sys\n"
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
    r = run([sys.executable, str(driver), "--project",
             str(proj), "--out", str(out),
             "--chunk-frames", str(A_CHUNK_FRAMES),
             "--audio-master", str(master),
             "--plan-frames", "90",
             "--shotlist", str(shotlist),
             "--manifest", str(manifest),
             "--preflight-record", str(pf_path),
             "--check-render", str(stub),
             "--record", str(out / "run-record.json")],
            env=env)
    final = out / "final.mp4"
    expect("B15-A1 assembly exits 0 and produces "
           "out/final.mp4", r.returncode == 0
           and final.is_file(),
           (r.stdout + r.stderr)[-400:])
    if final.is_file():
        order = top_box_order(final)
        expect("B15-A1 final.mp4 is faststart (moov "
               "before mdat, ftyp first)",
               order[0] == "ftyp"
               and order.index("moov") < order.index("mdat"),
               str(order[:6]))
        types = box_types_deep(final)
        expect("B15-A1 final.mp4 carries NO elst box on "
               "any track (the trim is baked into the "
               "samples)", "elst" not in types,
               str([t for t in types if t == "elst"]))
        rec = json.loads((out / "run-record.json")
                         .read_text())
        fh = sha(final.read_bytes())
        entries = [g for g in rec.get("gate_outcomes", [])
                   if g.get("gate") == "final_gates"
                   and fh in (g.get("detail") or "")]
        expect("B15-A1 the run record binds a final_gates "
               "PASS verdict to final.mp4's own sha256",
               len(entries) == 1
               and entries[0].get("outcome") == "PASS",
               json.dumps(rec.get("gate_outcomes"))[-400:])
        # the gate itself, re-run on the product, agrees —
        # and its sync_offset leg measures ~0.
        g = final_gates(final, 90, master=master)
        expect("B15-A1 final_gates on the assembled file "
               "PASSes incl. sync_offset",
               g.returncode == 0
               and "sync_offset=PASS" in checks_line(
                   g.stdout),
               (g.stdout + g.stderr)[-400:])

    # ---- A2 (H7): the offset plant. av_parity compares
    # durations only, so a 125 ms placement error sails
    # through it; the offset proof must catch it. (The
    # WAV is 2.9787 s for a 3.0 s film: PM-B13-3's
    # measured recipe constant for the elst-suppressed
    # AAC encode — +0.0213 s under the Batch 17 FIX-20
    # two-pass encode_noise_video — so durations agree
    # and parity is not the discriminator.)
    sr = 48000
    rng = np.random.default_rng(5)
    n2 = int(2.9787 * sr)
    # PM-B15-7: the timeline is calibrated to the spec's
    # loudness band (probe-encode method, as
    # make_master_m4a) — uncalibrated pink x0.4 measures
    # -21.77 LUFS and the control below could never pass
    # the full gate it asserts.
    _base = _pink(n2, rng) * 0.4
    _probe_wav = td / "a2-probe.wav"
    _write_wav(_probe_wav, _base)
    _probe_m4a = td / "a2-probe.m4a"
    ff(["-i", str(_probe_wav), "-c:a", "aac",
        "-profile:a", "aac_low", "-b:a", "256k", "-ar",
        "48000", "-ac", "1", str(_probe_m4a)])
    _lufs, _ = loudnorm_measure(_probe_m4a)
    timeline = _base * (10 ** ((-15.0 - _lufs) / 20.0))
    _probe_wav.unlink(missing_ok=True)
    _probe_m4a.unlink(missing_ok=True)
    good_wav = td / "a2-good.wav"
    _write_wav(good_wav, timeline)
    good_master = td / "a2-master.m4a"
    ff(["-i", str(good_wav), "-af",
        "alimiter=limit=0.75:level=false", "-c:a", "aac",
        "-profile:a", "aac_low", "-b:a", "256k", "-ar",
        "48000", "-ac", "1", str(good_master)])
    shifted = np.concatenate(
        [np.zeros(6000), timeline])[:n2]
    shifted_wav = td / "a2-shifted.wav"
    _write_wav(shifted_wav, shifted)
    plant = td / "a2-plant.mp4"
    encode_noise_video(plant, frames=90,
                       audio_pcm=shifted_wav)
    # B17-9 migration (item (9) family): the sync
    # check judges PRESENTED timelines — the AAC
    # master's presented timeline disagrees with the
    # video's by its priming shape, so the fixture
    # judges against the lossless timeline source
    # (the production master shape). The plant's
    # discriminator is unchanged.
    g = final_gates(plant, 90, master=good_wav)
    cl = checks_line(g.stdout)
    expect("B15-A2 offset plant (audio +125 ms): "
           "av_parity PASSes but sync_offset FAILs and "
           "the gate refuses", g.returncode == 1
           and "av_parity=PASS" in cl
           and "sync_offset=FAIL" in cl,
           (g.stdout + g.stderr)[-400:])
    control = td / "a2-control.mp4"
    encode_noise_video(control, frames=90,
                       audio_pcm=good_wav)
    g = final_gates(control, 90, master=good_wav)
    expect("B15-A2 unshifted control PASSes sync_offset",
           g.returncode == 0
           and "sync_offset=PASS" in checks_line(g.stdout),
           (g.stdout + g.stderr)[-400:])

    # ---- A4 (render.yml): the publish path consumes the
    # verdict; the dead FINAL_SEG read is gone.
    wf_a = (ROOT / ".github" / "workflows"
            / "render.yml").read_text()
    wf_b = (ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1"
            / "workflows" / "render.yml").read_text()
    expect("B15-A4 the two render.yml copies stay "
           "byte-identical", wf_a == wf_b, "")
    expect("B15-A4 render.yml no longer reads the dead "
           "FINAL_SEG", "FINAL_SEG" not in wf_a, "")
    film_steps = re.findall(
        r"final\.mp4[\s\S]{0,200}?if:\s*always\(\)", wf_a)
    expect("B15-A4 no `if: always()` upload covers "
           "final.mp4", not film_steps, str(film_steps)[:200])
    expect("B15-A4 render.yml consumes the final_gates "
           "verdict before the film upload",
           "final_gates" in wf_a, "")


# ----------------------------------------------------------------
# G — spec + misc mediums.
# ----------------------------------------------------------------
def b15_g(td):
    # ---- G1: the shared loader validates VALUES.
    try:
        ds = load_module("deliverable_spec",
                         TOOLS / "deliverable_spec.py")
        loader_err = ""
    except Exception as e:  # noqa: BLE001
        ds, loader_err = None, str(e)
    expect("B15-G1 a shared spec loader exists "
           "(tools/deliverable_spec.py)", ds is not None,
           loader_err)
    raw = SPEC_PATH.read_text()
    nan_spec = Path(td) / "spec-nan.json"
    doc = json.loads(raw)
    # B17-4 migration: the NaN rides a surviving
    # numeric key (the loudness group left the spec).
    doc["media"]["fps"] = float("nan")
    nan_spec.write_text(json.dumps(doc))
    inf_spec = Path(td) / "spec-inf.json"
    doc = json.loads(raw)
    doc["media"]["video_bitrate_floor_kbps"] = float("inf")
    inf_spec.write_text(json.dumps(doc))
    dup_spec = Path(td) / "spec-dup.json"
    dup_spec.write_text(raw.replace(
        '"fps": 30', '"fps": 30, "fps": 25', 1))
    probe_master = Path(td) / "g1-probe.mp4"
    encode_noise_video(probe_master, frames=30)
    for label, bad in (("NaN", nan_spec), ("Infinity",
                       inf_spec), ("duplicate key", dup_spec)):
        ok = False
        if ds is not None:
            try:
                ds.load_spec(bad)
            except Exception:  # noqa: BLE001
                ok = True
        g = final_gates(probe_master, 30, spec=bad)
        expect(f"B15-G1 spec carrying a {label} leaf/key "
               "fails the shared load AND final_gates "
               "closed", ok and g.returncode == 1,
               (g.stdout + g.stderr)[-200:])

    # ---- G2: planted defects for the spec keys no suite
    # mutated before (black, silence, audio bitrate
    # floor, loudness band, true-peak ceiling). Each
    # defective master FAILs its leg under the shipped
    # spec and PASSes that leg with only that key
    # loosened — the key is wired, in both directions.
    sr = 48000
    rng = np.random.default_rng(9)
    pink3 = _pink(3 * sr, rng) * 0.4
    wav3 = td / "g2.wav"
    _write_wav(wav3, pink3)

    def plant_verdicts(master_path, frames, loosened):
        g1 = final_gates(master_path, frames)
        m = mutated_spec(td, **loosened)
        g2 = final_gates(master_path, frames, spec=m)
        return g1, g2

    def legacy_spec(name, group, values):
        # B17-4: a spec carrying a group that LEFT
        # the spec (loudness / av_parity — their
        # values are code constants now) refuses at
        # load; the plant's loosened run is that
        # refusal, never a loosened verdict.
        doc = json.loads(SPEC_PATH.read_text())
        doc[group] = values
        out = Path(td) / name
        out.write_text(json.dumps(doc))
        return out

    # black: 2 s of black in a 3 s master.
    black = td / "g2-black.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
           "1920x1080", "-r", "30", "-i", "-", "-i",
           str(wav3),
           "-vf", "setparams=color_primaries=bt709:"
                  "color_trc=bt709:colorspace=bt709",
           "-c:v", "libx264", "-profile:v", "high",
           "-level", "4.0", "-pix_fmt", "yuv420p",
           "-b:v", "8M", "-maxrate", "25M", "-bufsize",
           "25M", "-preset", "veryfast",
           "-video_track_timescale", "90000",
           "-c:a", "aac", "-profile:a", "aac_low",
           "-b:a", "256k", "-ar", "48000", "-ac", "1",
           "-movflags", "+faststart", "-use_editlist", "0",
           str(black)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    rngb = np.random.default_rng(13)
    for i in range(90):
        if 30 <= i < 90:
            f = np.zeros((1080, 1920, 3), np.uint8)
        else:
            f = (rngb.random((1080, 1920, 3)) * 255
                 ).astype(np.uint8)
        p.stdin.write(f.tobytes())
    p.stdin.close()
    p.wait()
    assert p.returncode == 0
    g1, g2 = plant_verdicts(black, 90,
                            {"black.fail_event_s": 3.0})
    expect("B15-G2 black plant: black leg FAILs under "
           "the shipped spec, PASSes with "
           "black.fail_event_s loosened",
           "black=FAIL" in checks_line(g1.stdout)
           and "black=PASS" in checks_line(g2.stdout),
           checks_line(g1.stdout) + " || "
           + checks_line(g2.stdout))

    # silence: a 7.5 s master whose last 5.5 s are
    # silent (spec: detect >= 4.9 s, fail run >= 5.0 s).
    sil_wav = td / "g2-sil.wav"
    _write_wav(sil_wav, np.concatenate(
        [_pink(2 * sr, rng) * 0.4,
         np.zeros(int(5.5 * sr))]))
    sil = td / "g2-silence.mp4"
    encode_noise_video(sil, frames=225, audio_pcm=sil_wav)
    g1, g2 = plant_verdicts(sil, 225,
                            {"silence.fail_run_s": 9.0})
    expect("B15-G2 silence plant: silence leg FAILs "
           "under the shipped spec, PASSes with "
           "silence.fail_run_s loosened",
           "silence=FAIL" in checks_line(g1.stdout)
           and "silence=PASS" in checks_line(g2.stdout),
           checks_line(g1.stdout) + " || "
           + checks_line(g2.stdout))

    # audio bitrate floor: conforming video, 64k audio
    # (programme-like pink: near-silent material would
    # under-spend far below the 64k setting and defeat
    # the loosened-floor control).
    lowbr = td / "g2-lowbr.mp4"
    # Batch 17 (FIX-20 family): the m4a encode carries
    # -use_editlist 0 so its first packet sits at 0 —
    # without it the packet starts at -0.0213 (AAC
    # priming behind an edit list) and the remux below
    # stretches the second video packet by that amount
    # to compensate, tripping the frame-grid leg
    # instead of this plant's own audio-bitrate leg.
    ff(["-i", str(wav3), "-vn", "-c:a", "aac",
        "-profile:a", "aac_low", "-b:a", "64k", "-ar",
        "48000", "-ac", "1", "-use_editlist", "0",
        str(td / "g2-lowbr.m4a")])
    vid_only = td / "g2-vid.mp4"
    encode_noise_video(vid_only, frames=90)
    ff(["-i", str(vid_only), "-i",
        str(td / "g2-lowbr.m4a"), "-map", "0:v", "-map",
        "1:a", "-c", "copy", "-movflags", "+faststart",
        "-use_editlist", "0", str(lowbr)])
    g1, g2 = plant_verdicts(
        lowbr, 90, {"media.audio_bitrate_floor_kbps": 32})
    expect("B15-G2 audio-bitrate plant: media leg FAILs "
           "on the audio bitrate floor under the shipped "
           "spec, PASSes with the floor loosened",
           "media=FAIL" in checks_line(g1.stdout)
           and "audio bitrate" in g1.stdout
           and "media=PASS" in checks_line(g2.stdout),
           (g1.stdout)[-300:] + " || "
           + checks_line(g2.stdout))

    # loudness band: a master calibrated to -22 LUFS —
    # under the shipped band (-15.5), inside a band
    # whose floor is loosened to -30.
    probe_q = td / "g2-quiet-probe.mp4"
    encode_noise_video(probe_q, frames=90, audio_pcm=wav3)
    l0, _tp0 = loudnorm_measure(probe_q)
    quiet_wav = td / "g2-quiet.wav"
    _write_wav(quiet_wav,
               pink3 * (10 ** ((-22.0 - l0) / 20.0)))
    quiet = td / "g2-quiet.mp4"
    encode_noise_video(quiet, frames=90,
                       audio_pcm=quiet_wav)
    g1 = final_gates(quiet, 90)
    g2 = final_gates(quiet, 90, spec=legacy_spec(
        "spec-legacy-loud.json", "loudness",
        {"integrated_min_lufs": -30.0,
         "integrated_max_lufs": -14.5,
         "true_peak_max_dbtp": -1.0}))
    expect("B15-G2 loudness plant: loudness leg FAILs "
           "under the shipped band (a code constant "
           "since B17-4); a spec carrying the loosened "
           "band is REFUSED at load — the plant cannot "
           "loosen the gate any more",
           "loudness=FAIL" in checks_line(g1.stdout)
           and g2.returncode == 1
           and "cannot load deliverable spec"
           in g2.stdout
           and "loudness=PASS" not in g2.stdout,
           checks_line(g1.stdout) + " || "
           + (g2.stdout)[-200:])

    # true-peak ceiling: a 12 kHz wave phased so its
    # SAMPLES sit at +/-0.99 while its continuous peak
    # is 1.4 — intersample overshoot the AAC preserves
    # (measured +3.16 dBTP through the gate's own
    # loudnorm; a clipped waveform only reached -1.1).
    hot_wav = td / "g2-hot.wav"
    _k = np.arange(len(pink3))
    _write_wav(hot_wav,
               np.sin(np.pi / 4 + _k * np.pi / 2) * 1.4)
    hot = td / "g2-hot.mp4"
    encode_noise_video(hot, frames=90, audio_pcm=hot_wav)
    g1 = final_gates(hot, 90)
    g2 = final_gates(hot, 90, spec=legacy_spec(
        "spec-legacy-tp.json", "loudness",
        {"integrated_min_lufs": -15.5,
         "integrated_max_lufs": -14.5,
         "true_peak_max_dbtp": 6.0}))
    expect("B15-G2 true-peak plant: a 'true peak' "
           "failure appears under the shipped ceiling "
           "(a code constant since B17-4); a spec "
           "carrying the loosened ceiling is REFUSED "
           "at load — the failure cannot be spec'd "
           "away",
           "true peak" in g1.stdout
           and g2.returncode == 1
           and "cannot load deliverable spec"
           in g2.stdout
           and "true peak" not in g2.stdout,
           (g1.stdout)[-300:] + " || " + (g2.stdout)[-300:])

    # ---- G3: the limits ratchet's dead copy is gone;
    # the spec is the music value's one home.
    limits = json.loads((SRC / "limits.json").read_text())
    ratchets = limits.get("ratchets") or {}
    spec = json.loads(SPEC_PATH.read_text())
    expect("B15-G3 limits.json ratchets no longer carry "
           "music_rel_db (the spec's music pair is the "
           "one home)", "music_rel_db" not in ratchets
           and "music" in spec, json.dumps(ratchets)[:200])

    # ---- G4: cues — spans tile (Batch 9 contract), cues
    # speak (this batch's reconciliation).
    eb = load_module("episode_build", SYSTEM_PY
                     / "episode_build.py")
    sentences = [
        {"id": "S1", "text": "alpha bravo"},
        {"id": "S2", "text": "charlie delta"},
        {"id": "S3", "text": "echo foxtrot"},
        {"id": "S4", "text": "golf hotel"}]
    words = [
        {"word": "alpha", "start": 1.0, "end": 1.75},
        {"word": "bravo", "start": 1.75, "end": 2.5},
        {"word": "charlie", "start": 14.0, "end": 14.75},
        {"word": "delta", "start": 14.75, "end": 15.5},
        {"word": "echo", "start": 20.0, "end": 19.5},
        {"word": "foxtrot", "start": 19.5, "end": 19.0},
        {"word": "golf", "start": 25.0, "end": 25.75},
        {"word": "hotel", "start": 25.75, "end": 26.5}]
    res = eb.build_cue_spans(sentences, words, 30.0)
    spans = {s["id"]: s for s in res["spans"]}
    expect("B15-G4 spans keep the Batch-9 tiling "
           "contract (S1 0.0->14.0, S2 14.0->25.0 — the "
           "flush jumps the unemitted S3)",
           spans["S1"]["span_start"] == 0.0
           and spans["S1"]["span_end"] == 14.0
           and spans["S2"]["span_start"] == 14.0
           and spans["S2"]["span_end"] == 25.0,
           json.dumps(res["spans"])[:300])
    cue = {s["id"]: s for s in res["spans"]}
    expect("B15-G4 cue bounds are the SPOKEN bounds "
           "(S1 1.0->2.5 across the 12 s silence; cue 1 "
           "not forced to 0.0)",
           cue["S1"].get("cue_start") == 1.0
           and cue["S1"].get("cue_end") == 2.5
           and cue["S2"].get("cue_start") == 14.0
           and cue["S2"].get("cue_end") == 15.5,
           json.dumps(res["spans"])[:300])
    expect("B15-G4 degenerate spoken bounds (S3: end "
           "before start) are INCOMPLETE, never a "
           "zero/negative cue",
           any(i["id"] == "S3" for i in res["incomplete"])
           and "S3" not in spans, json.dumps(res)[:300])
    # end to end through the CLI: the SRT carries cue
    # times, and publication_step's validator accepts
    # them against the same atoms (one contract).
    pkt = td / "cuepkt"
    pkt.mkdir()
    (pkt / "map.csv").write_text(
        "sentence_id,sentence,paragraph_id,beat_id\n"
        "S1,alpha bravo,P1,B1\n"
        "S2,charlie delta,P1,B1\n"
        "S4,golf hotel,P1,B1\n")
    (pkt / "narration.txt").write_text(
        "alpha bravo\ncharlie delta\ngolf hotel\n")
    good_words = [w for w in words
                  if w["word"] not in ("echo", "foxtrot")]
    (pkt / "asr.json").write_text(json.dumps(good_words))
    out_dir = td / "cueout"
    r = run([sys.executable, str(ROOT / "scripts"
             / "make_cues.py"), "--map",
             str(pkt / "map.csv"), "--narration",
             str(pkt / "narration.txt"), "--asr-words",
             str(pkt / "asr.json"), "--total-end", "30.0",
             "--out-dir", str(out_dir)])
    srt = (out_dir / "captions.srt").read_text() \
        if (out_dir / "captions.srt").exists() else ""
    expect("B15-G4 make_cues writes cue 1 at its first "
           "atom (00:00:01,000), not 00:00:00,000, and "
           "cue 1 ends at its last atom (00:00:02,500), "
           "not at the next cue's start",
           r.returncode == 0
           and "00:00:01,000 --> 00:00:02,500" in srt
           and "00:00:14,000 --> 00:00:15,500" in srt,
           f"rc={r.returncode} srt={srt[:200]}")
    ps = load_module("publication_step",
                     ROOT / "scripts" / "publication_step.py")
    wt = [(int(w["start"] * 1000), int(w["end"] * 1000))
          for w in good_words]
    try:
        ps.validate_srt(srt.encode(),
                        "alpha bravo charlie delta golf "
                        "hotel", word_times=wt)
        vs_ok = True
    except ValueError:
        vs_ok = False
    expect("B15-G4 validate_srt accepts the produced "
           "SRT against the same atoms (one contract, "
           "end to end)", vs_ok, "")

    # ---- G5: edit-list detection parses boxes.
    kelston = td / "g5-kelston.mp4"
    encode_noise_video(kelston, frames=90,
                       audio_pcm=wav3)
    ff(["-i", str(kelston), "-map", "0", "-c", "copy",
        "-metadata", "title=Kelston Road",
        "-movflags", "+faststart", "-use_editlist", "0",
        str(td / "g5-kelston2.mp4")])
    (td / "g5-kelston2.mp4").replace(kelston)
    g = final_gates(kelston, 90)
    expect("B15-G5 a title containing 'elst' "
           "('Kelston Road') does NOT trip the edit-list "
           "leg", "edit list" not in g.stdout,
           (g.stdout)[-300:])
    # a real elst beyond 64 MiB of moov: pad the moov
    # with a giant free box ahead of the trak.
    bigmoov = _make_big_moov_elst(td)
    g = final_gates(bigmoov, 30, timeout=300)
    expect("B15-G5 a real elst box beyond 64 MiB into "
           "the moov is still caught (no scan-cap blind "
           "spot)", g.returncode == 1
           and "edit list" in g.stdout,
           (g.stdout)[-300:])
    # a crafted box size in 1..7 must fail the walk
    # closed BY RULE. The craft: after ftyp, a tiled
    # 5-byte pattern makes every misaligned re-read see
    # size=5 again — today's walk chews the whole tail
    # (millions of phantom boxes, measured 3.35M boxes /
    # 16 MiB) and fails only incidentally on the missing
    # moov; the size-sanity rule must refuse the size
    # itself ("box walk failed" in the media line).
    crafted = td / "g5-crafted.mp4"
    good = encode_noise_video(td / "g5-good.mp4",
                              frames=90, audio_pcm=wav3)
    data = bytearray()
    data += struct.pack(">I4s", 24, b"ftyp") + b"isom" \
        + struct.pack(">I", 0) + b"isomiso2"
    data += bytes([0, 0, 0, 5, 0x78]) * (32 * 1024
                                         * 1024 // 5)
    crafted.write_bytes(bytes(data))
    try:
        g = run([sys.executable,
                 str(TOOLS / "final_gates.py"),
                 str(crafted), "--plan-frames", "90"],
                timeout=60)
        hang = False
        rc = g.returncode
        out = g.stdout + g.stderr
    except subprocess.TimeoutExpired:
        hang, rc, out = True, None, ""
    expect("B15-G5 a crafted box size in 1..7 fails "
           "closed by rule (the walk refuses the size; "
           "no garbage walk)", not hang and rc == 1
           and "box walk" in out,
           f"hang={hang} rc={rc} out={out[-200:]}")

    # ---- G6: media_check refuses extra streams.
    extra = td / "g6-extra.mp4"
    ff(["-i", str(good), "-i", str(good), "-map", "0:v",
        "-map", "0:a", "-map", "1:a", "-c", "copy",
        "-movflags", "+faststart", "-use_editlist", "0",
        str(extra)])
    g = final_gates(extra, 90)
    expect("B15-G6 a file with a second audio stream "
           "FAILs media, naming the extra stream",
           g.returncode == 1 and "media=FAIL"
           in checks_line(g.stdout)
           and "stream" in g.stdout,
           (g.stdout)[-300:])


def _make_big_moov_elst(td):
    """A small conforming file whose moov carries a
    real elst (from a plain encode) pushed beyond
    64 MiB by a giant free box inserted into the moov;
    stco entries are shifted so the file stays valid.
    """
    src = Path(td) / "g5-big-src.mp4"
    rng = np.random.default_rng(17)
    wav = Path(td) / "g5-big.wav"
    # 0.9333 s of programme for a 1.0 s film (PM-B13-3's
    # recipe constant), so av_parity is not the mover.
    _write_wav(wav, _pink(44800, rng) * 0.4)
    vid = encode_noise_video(Path(td) / "g5-big-vid.mp4",
                             frames=30)
    aud = Path(td) / "g5-big.m4a"
    ff(["-i", str(wav), "-c:a", "aac", "-profile:a",
        "aac_low", "-b:a", "256k", "-ar", "48000", "-ac",
        "1", str(aud)])
    ff(["-i", str(vid), "-i", str(aud), "-map", "0:v",
        "-map", "1:a", "-c", "copy", "-movflags",
        "+faststart", str(src)])
    data = Path(src).read_bytes()
    assert "elst" in [t for t in box_types_deep(src)]
    # parse top level
    top = list(_boxes(data, 0, len(data)))
    moov = next(b for b in top if b[0] == "moov")
    _, mpos, msize, mhdr = moov
    pad = 65 * 1024 * 1024
    free_box = struct.pack(">I4s", pad + 8, b"free") \
        + b"\x00" * pad
    new = data[:mpos + mhdr] + free_box \
        + data[mpos + mhdr:]
    # moov size grows
    new = bytearray(new)
    struct.pack_into(">I", new, mpos, msize + pad + 8)
    # shift every stco entry by pad+8 (mdat moved)
    text = bytes(new)
    stack = [(mpos + mhdr, mpos + msize + pad + 8)]
    while stack:
        s0, e0 = stack.pop()
        for typ, pos, size, hdr in _boxes(text, s0, e0):
            if typ in ("moov", "trak", "mdia", "minf",
                       "stbl"):
                stack.append((pos + hdr, pos + size))
            elif typ == "stco":
                cnt = struct.unpack(
                    ">I", text[pos + hdr + 4:
                               pos + hdr + 8])[0]
                for i in range(cnt):
                    off = pos + hdr + 8 + 4 * i
                    val = struct.unpack(
                        ">I", text[off:off + 4])[0]
                    struct.pack_into(">I", new, off,
                                     val + pad + 8)
            elif typ == "co64":
                cnt = struct.unpack(
                    ">I", text[pos + hdr + 4:
                               pos + hdr + 8])[0]
                for i in range(cnt):
                    off = pos + hdr + 8 + 8 * i
                    val = struct.unpack(
                        ">Q", text[off:off + 8])[0]
                    struct.pack_into(">Q", new, off,
                                     val + pad + 8)
    out = Path(td) / "g5-bigmoov.mp4"
    out.write_bytes(bytes(new))
    return out


# ----------------------------------------------------------------
# B — seal era + receipt integrity (Hark C2, C3, H10–H14)
# + A3, the full_render final_gates binding.
# ----------------------------------------------------------------
import test_trust_model as tm  # noqa: E402

# The real seal tool, loaded by path: ROOT/scripts holds a
# same-named wrapper that shadows it on sys.path.
E = load_module("episode_state_b15",
                SYSTEM_PY / "episode_state.py")


def _b_packet(td):
    """The Batch-2 Fixture packet shape."""
    td.mkdir(parents=True, exist_ok=True)
    for name in ("plan.md", "comparison.md", "lock.json",
                 "voice.mp3", "sample.mp4", "full.mp4",
                 "package.zip"):
        (td / name).write_bytes((name + "-bytes").encode())
    (td / "narration.md").write_text(
        "The bank received the gold. The window stayed "
        "shut.\n", encoding="utf-8")
    (td / "claim-ledger.csv").write_text(
        "claim,source\nThe bank received the gold,ledger\n",
        encoding="utf-8")
    (td / "review.md").write_text(
        "Independent review: PASS on all claims.\n",
        encoding="utf-8")
    return td


def _tampered_record(td):
    """A current record whose STORED window gates PASS
    but whose bound manifest derives a text_hold
    violation (the test_trust_model case-4 tamper)."""
    import copy
    rec = tm.build_current_record(td)
    mf_path = td / "manifest.json"
    manifest = json.loads(mf_path.read_text())
    manifest["shots"][0]["elements"][0]["holdTo"] = 60
    manifest["shots"][0]["elements"][0]["frames"]["to"] = 60
    mf_raw = (json.dumps(manifest, indent=1) + "\n").encode()
    mf_path.write_bytes(mf_raw)
    rec2 = copy.deepcopy(rec)
    rec2["manifest_sha256"] = sha(mf_raw)
    tm.seal(rec2)
    return rec2


def b15_b(td):
    os.environ[E.TEST_SENTINEL_ENV] = "1"

    # ---- B1 (C2): the seal date is the clock's, not the
    # caller's. A record_stage with --date <yesterday>
    # must NOT mint a <yesterday> first seal.
    from datetime import date as _date, timedelta
    yesterday = (_date.today()
                 - timedelta(days=1)).isoformat()
    today = _date.today().isoformat()
    pkt = _b_packet(td / "b1")
    state = pkt / "episode-state.json"
    ev = {"claim_ledger": "claim-ledger.csv",
          "independent_review": "review.md",
          "reviewer": "test"}

    def attest(stage):
        return [{"rule": r, "status": "done"}
                for r in E.ATTESTATION_RULES[stage]]

    E.record_stage(state, "topic", "plan.md", "test",
                   on=yesterday, attestations=attest("topic"))
    rec = json.loads(state.read_text())
    sealed = rec["stages"]["topic"]["sealed_on"]
    expect("B15-B1 record_stage --date <yesterday> keeps "
           "--date as the declared date but the first "
           "seal is the real clock, never the claimed "
           "midday of the declared date",
           rec["stages"]["topic"]["date"] == yesterday
           and sealed.startswith(today),
           f"sealed_on={sealed} today={today}")
    # Hark's repro, verbatim dates: a proof-dirty lock
    # (British spelling — the A4 proof binds from
    # 2026-11-25) that seals at --date 2026-11-24 today
    # must be refused: the claimed date cannot buy the
    # pre-proof era. (At the fixed code ANY of the
    # three records may be the one that raises — a
    # 2026-11-24 declared date against a real seal is
    # itself a refused backfill; refusal is the point.)
    pkt2 = _b_packet(td / "b1b")
    (pkt2 / "narration.md").write_text(
        "The bank organised the gold. The window stayed "
        "shut.\n", encoding="utf-8")
    state2 = pkt2 / "episode-state.json"
    refused = False
    try:
        E.record_stage(state2, "topic", "plan.md", "test",
                       on="2026-11-24",
                       attestations=attest("topic"))
        E.record_stage(state2, "comparison",
                       "comparison.md", "test",
                       on="2026-11-24",
                       attestations=attest("comparison"))
        E.record_stage(state2, "text_lock", "lock.json",
                       "test", on="2026-11-24",
                       attestations=attest("text_lock"),
                       evidence=ev)
    except ValueError:
        refused = True
    expect("B15-B1 a proof-dirty text_lock is refused "
           "even at --date 2026-11-24 (no legacy era for "
           "sale)", refused, "")

    # ---- B2 (C3 shape 1): receipt + layers + every era
    # signal stripped from a record whose inputs derive
    # a FAIL, bound to a GOVERNED entry: today the seal
    # derives pre-receipt and the false PASS sails; the
    # era floor must FAIL it. On an UNGOVERNED entry the
    # same stripped record keeps Batch-02 §3.1's
    # recorded behaviour (control).
    pkt = td / "b2"
    pkt.mkdir()
    rec = _tampered_record(pkt)
    for key in ("receipt", "layers", "version"):
        rec.pop(key, None)
    rec.pop("narration_sha256", None)
    tm.seal(rec)
    entry = tm.write_packet(pkt, rec)
    errs = E._d6_machine_errors(entry, pkt)
    expect("B15-B2 governed entry + fully stripped "
           "record: an era-evidence FAIL, not a silent "
           "binding-level pass",
           len(errs) > 0
           and any("era" in e.lower() for e in errs),
           str(errs)[:240])
    # Batch 17 (B17-11b; S-6): the genuinely
    # pre-governance seal form is DATE-ONLY — every
    # shipped pre-cutoff seal (E1–E8) is date-only,
    # and a full-timestamp seal predating the
    # governance cutoff is the S-6 clock-minted shape
    # itself, which _is_governed now governs. The
    # control's entry takes the era's true form; the
    # assertion is unchanged.
    legacy_entry = {"date": "2026-11-22",
                    "sealed_on": "2026-11-22",
                    "preflight": entry["preflight"]}
    errs = E._d6_machine_errors(legacy_entry, pkt)
    expect("B15-B2 control: the same stripped record "
           "on a genuinely pre-governance entry keeps "
           "the binding-level pass (Batch-02 §3.1)",
           errs == [], str(errs)[:240])

    # ---- B3 (C3 shape 2): receipt only stripped + a
    # loud override excusing receipt_stripped. The
    # re-derived FAIL must stand — an override can
    # never erase it (the :2221 hard limit).
    pkt = td / "b3"
    pkt.mkdir()
    rec = _tampered_record(pkt)
    rec.pop("receipt", None)
    tm.seal(rec)
    entry = tm.write_packet(pkt, rec)
    (pkt / "overrides.json").write_text(json.dumps(
        {"overrides": [{
            "gate": "D6",
            "preflight_sha256": entry["preflight"]["sha256"],
            "excuses": ["receipt_stripped"],
            "reason": "receipt lost; inputs re-verified",
            "by": "test", "date": "2026-11-25"}]}))
    errs = E._d6_machine_errors(entry, pkt)
    expect("B15-B3 receipt stripped + override: the "
           "re-derived FAIL stands (no override erases "
           "a FAIL)",
           len(errs) > 0
           and any("re-derivation" in e for e in errs),
           str(errs)[:240])
    # control: same shape, honest inputs — the excusal
    # still works for the genuine BLOCKED.
    pkt = td / "b3c"
    pkt.mkdir()
    rec = tm.build_current_record(pkt)
    rec.pop("receipt", None)
    tm.seal(rec)
    entry = tm.write_packet(pkt, rec)
    (pkt / "overrides.json").write_text(json.dumps(
        {"overrides": [{
            "gate": "D6",
            "preflight_sha256": entry["preflight"]["sha256"],
            "excuses": ["receipt_stripped"],
            "reason": "receipt lost; inputs re-verified",
            "by": "test", "date": "2026-11-25"}]}))
    errs = E._d6_machine_errors(entry, pkt)
    expect("B15-B3 control: honest record, receipt "
           "stripped + override -> the BLOCKED is "
           "excused as before (H6 intact)",
           errs == [], str(errs)[:240])

    # ---- B4 (H10): a markerless record created under
    # the current library is judged by current rules.
    pkt = td / "b4"
    pkt.mkdir()
    rec = tm.build_current_record(pkt)
    raw = (json.dumps(rec, indent=1) + "\n").encode()
    (pkt / "preflight-record.json").write_bytes(raw)
    triage = "# triage\n- FULL route — ACCEPTED.\n"
    (pkt / "triage.md").write_text(triage, encoding="utf-8")

    def fr_entry(day, seal, artifact_bytes):
        (pkt / "full-render-record.json").write_bytes(
            artifact_bytes)
        h = sha(artifact_bytes)
        return {"artifact": "full-render-record.json",
                "sha256": h, "date": day,
                "recorded_by": "test", "sealed_on": seal,
                "attestations": [
                    {"rule": r, "status": "done"}
                    for r in E.ATTESTATION_RULES[
                        "full_render"]],
                "cold_review": {
                    "file_sha256": h, "routes": ["gemini-web"],
                    "triage_ref": "triage.md",
                    "triage_sha256": sha(triage.encode())}}

    unbound = json.dumps({"inputs": {}}).encode()
    record = {"schema": E.SCHEMA, "episode": "fixture",
              "stages": {}}
    errs = E.stage_rule_errors(
        record, "full_render",
        fr_entry("2026-11-26", "2026-11-26T12:00:00+00:00",
                 unbound), base=pkt)
    expect("B15-B4 markerless record dated 2026-11-26 "
           "is judged by current rules (the unbound "
           "full_render errors)",
           any("preflight" in e for e in errs),
           str(errs)[:240])
    errs = E.stage_rule_errors(
        record, "full_render",
        fr_entry("2026-11-19", "2026-11-19T12:00:00+00:00",
                 unbound), base=pkt)
    expect("B15-B4 control: a genuinely pre-cutoff "
           "markerless record keeps the exemption",
           not any("preflight" in e for e in errs),
           str(errs)[:240])

    # ---- B5 (H11): kind is derived from verified
    # content; the packet self-hash is recomputed.
    pri_rec = {"kind": "samples-package",
               "tool": "package_render_inputs.py",
               "derived_kind": "SAMPLES",
               "shotlist_sha256": "a" * 64,
               "pool_sha256": "b" * 64,
               "cues_sha256": "c" * 64,
               "manifest_sha256": "d" * 64,
               "pack_sha256": "e" * 64,
               "preflight_record": True}
    no_kind = {k: v for k, v in pri_rec.items()
               if k != "kind"}
    expect("B15-B5 a samples record with kind deleted "
           "still derives 'samples' from its envelope",
           E._preflight_kind(no_kind) == "samples",
           str(E._preflight_kind(no_kind)))
    full_rec = tm.build_current_record(td / "b5f"
                                       if (td / "b5f").mkdir(
                                           exist_ok=True)
                                       is None else td)
    no_kind_full = {k: v for k, v in full_rec.items()
                    if k != "kind"}
    expect("B15-B5 control: a full preflight record "
           "derives 'full' from its structure",
           E._preflight_kind(no_kind_full) == "full",
           str(E._preflight_kind(no_kind_full)))
    pkt = td / "b5"
    pkt.mkdir(exist_ok=True)
    honest = tm.build_current_record(pkt)
    honest_raw = (json.dumps(honest, indent=1)
                  + "\n").encode()
    (pkt / "honest.json").write_bytes(honest_raw)
    want = honest["record_sha256"]
    got = E._packet_file_by_self_hash(pkt, want)
    expect("B15-B5 control: the honest packet record "
           "is found by its self-hash",
           got is not None
           and got.get("record_sha256") == want,
           str(type(got)))
    forged = json.loads(honest_raw)
    forged["window_gates"]["text_hold"]["status"] = \
        "FORGED"
    forged_raw = (json.dumps(forged, indent=1)
                  + "\n").encode()
    (pkt / "forged.json").write_bytes(forged_raw)
    (pkt / "honest.json").unlink()
    got = E._packet_file_by_self_hash(pkt, want)
    expect("B15-B5 a packet file whose declared "
           "record_sha256 does not recompute is NOT a "
           "self-hash match", got is None, str(got))

    # ---- B7 (H13): face fields deleted + self-hash
    # resealed must not turn a face FAIL into silence.
    pkt = td / "b7"
    pkt.mkdir()
    rec = tm.build_current_record(pkt)
    rec["version"] = "2.10"
    rec["layers"]["face_overlap"] = "PASS"
    rec["face_check"] = {
        "tool": "face_overlap/2.10",
        "violations": [{"shot_id": "T_01",
                        "coverage": 0.5,
                        "face": {"x": 100, "y": 100,
                                 "w": 50, "h": 50}}],
        "adjudicated": []}
    rec["manifest_540p_sha256"] = "ab" * 32
    rec["receipt"]["tools"]["face_overlap.py"] = sha(
        (TOOLS / "face_overlap.py").read_bytes())
    rec["face_adjudications_sha256"] = None
    tm.seal(rec)
    entry = tm.write_packet(pkt, rec)
    errs = E._d6_machine_errors(entry, pkt)
    expect("B15-B7 control: the face violation errors "
           "on the intact record",
           any("face" in e.lower() for e in errs),
           str(errs)[:240])
    for key in ("face_check", "manifest_540p_sha256",
                "face_adjudications_sha256"):
        rec.pop(key, None)
    rec["layers"].pop("face_overlap", None)
    rec["receipt"]["tools"].pop("face_overlap.py", None)
    tm.seal(rec)
    entry = tm.write_packet(pkt, rec)
    errs = E._d6_machine_errors(entry, pkt)
    expect("B15-B7 face fields stripped + resealed on "
           "a governed entry: a face-era FAIL, not "
           "errors=[]",
           any("face" in e.lower() for e in errs),
           str(errs)[:240])
    # the current writer's shape: no version stamp at
    # all (still_preflight stopped stamping in v2.11)
    # — a receipt-era record with no version and no
    # face content is bound by the same floor.
    rec.pop("version", None)
    tm.seal(rec)
    entry = tm.write_packet(pkt, rec)
    errs = E._d6_machine_errors(entry, pkt)
    expect("B15-B7 the versionless (current-writer) "
           "shape stripped of face content also FAILs "
           "the face floor",
           any("face" in e.lower() for e in errs),
           str(errs)[:240])

    # ---- A3 (item A seal binding): a full_render
    # entry first-sealed under the v2.11 library binds
    # the final_gates verdict for the exact deliverable
    # hash it names.
    pkt = td / "a3"
    pkt.mkdir()
    rec = tm.build_current_record(pkt)
    raw = (json.dumps(rec, indent=1) + "\n").encode()
    (pkt / "preflight-record.json").write_bytes(raw)
    triage = "# triage\n- FULL route — ACCEPTED.\n"
    (pkt / "triage.md").write_text(triage, encoding="utf-8")
    film_hash = sha(b"the-final-film")

    def a3_entry(record_doc, seal="2026-12-01T12:00:00"
                                   "+00:00"):
        body = (json.dumps(record_doc, indent=1)
                + "\n").encode()
        (pkt / "full-render-record.json").write_bytes(body)
        h = sha(body)
        return {"artifact": "full-render-record.json",
                "sha256": h, "date": "2026-12-01",
                "recorded_by": "test", "sealed_on": seal,
                "attestations": [
                    {"rule": r, "status": "done"}
                    for r in E.ATTESTATION_RULES[
                        "full_render"]],
                "preflight": {
                    "artifact": "preflight-record.json",
                    "sha256": sha(raw)},
                "cold_review": {
                    "file_sha256": h,
                    "routes": ["gemini-web"],
                    "triage_ref": "triage.md",
                    "triage_sha256": sha(triage.encode())}}

    record = {"schema": E.SCHEMA, "episode": "fixture",
              "stage_rules": E.RULES_MARKER, "stages": {}}
    base_doc = {"inputs": {},
                "deliverable": {"file": "final.mp4",
                                "sha256": film_hash}}
    errs = E.stage_rule_errors(record, "full_render",
                               a3_entry(base_doc), base=pkt)
    expect("B15-A3 a v2.11-era full_render record with "
           "NO final_gates verdict refuses to seal",
           any("final_gates" in e for e in errs),
           str(errs)[:240])
    fail_doc = dict(base_doc, final_gates={
        "verdict": "FAIL", "file_sha256": film_hash,
        "spec_sha256": "x" * 64})
    errs = E.stage_rule_errors(record, "full_render",
                               a3_entry(fail_doc), base=pkt)
    expect("B15-A3 a FAIL verdict refuses to seal",
           any("final_gates" in e for e in errs),
           str(errs)[:240])
    wrong_doc = dict(base_doc, final_gates={
        "verdict": "PASS", "file_sha256": sha(b"other"),
        "spec_sha256": "x" * 64})
    errs = E.stage_rule_errors(record, "full_render",
                               a3_entry(wrong_doc), base=pkt)
    expect("B15-A3 a PASS verdict bound to a DIFFERENT "
           "hash refuses to seal",
           any("final_gates" in e for e in errs),
           str(errs)[:240])
    good_doc = dict(base_doc, final_gates={
        "verdict": "PASS", "file_sha256": film_hash,
        "spec_sha256": "x" * 64})
    errs = E.stage_rule_errors(record, "full_render",
                               a3_entry(good_doc), base=pkt)
    expect("B15-A3 control: a PASS verdict bound to "
           "the deliverable's own hash seals (no "
           "final_gates error)",
           not any("final_gates" in e for e in errs),
           str(errs)[:240])
    errs = E.stage_rule_errors(
        record, "full_render",
        a3_entry(base_doc, seal="2026-11-26T12:00:00"
                                "+00:00"), base=pkt)
    expect("B15-A3 control: a pre-v2.11 seal (E10's "
           "era) carries no verdict and is untouched",
           not any("final_gates" in e for e in errs),
           str(errs)[:240])


PRI = TOOLS / "package_render_inputs.py"


def _b6_project(base, ids, w=960, h=540):
    """The Batch-2 packager project shape, verbatim
    (test_v211_batch2.A1SamplesKind._project)."""
    proj = base / "project"
    (proj / "src").mkdir(parents=True)
    (proj / "public" / "img").mkdir(parents=True)
    shots = []
    for i, sid in enumerate(ids):
        fname = sid.lower() + ".jpg"
        (proj / "public" / "img" / fname).write_bytes(
            b"\xff\xd8\xff\xd9")
        shots.append({"from": i * 30, "shot": {
            "shot_id": sid, "asset": {"file": fname}}})
    seg = {"id": "SegA", "frames": 360, "w": w, "h": h,
           "shots": shots}
    (proj / "src" / "data.json").write_text(json.dumps(
        {"fps": 30, "segments": [seg]}))
    (proj / "src" / "index.tsx").write_text(
        "export {};\n", encoding="utf-8")
    (proj / "public" / "img" / "grain.png").write_bytes(
        b"\x89PNG")
    deps = {"@remotion/cli": "4.0.546",
            "remotion": "4.0.546"}
    deps.update({f"dep{i}": "1.0.0" for i in range(5)})
    (proj / "package.json").write_text(json.dumps(
        {"name": "fixture", "private": True,
         "dependencies": deps}))
    packages = {"": {"name": "fixture", "version": "1.0.0",
                     "dependencies": deps},
                "node_modules/@remotion/cli": {
                    "version": "4.0.546",
                    "bin": {"remotion": "remotion-cli.js"}},
                "node_modules/remotion": {
                    "version": "4.0.546"}}
    for i in range(5):
        packages[f"node_modules/dep{i}"] = {"version": "1.0.0"}
    (proj / "package-lock.json").write_text(json.dumps(
        {"name": "fixture", "version": "1.0.0",
         "lockfileVersion": 3, "packages": packages}))
    return proj


def _b6_shotlist(base, name, ids):
    p = base / name
    p.write_text(json.dumps({"shots": [
        {"shot_id": s} for s in ids]}), encoding="utf-8")
    return p


def _b6_manifest(base, ids):
    p = base / "manifest.json"
    p.write_text(json.dumps({"shots": [
        {"shot_id": s, "template": "DocPage",
         "frames": {"from": i * 90, "to": i * 90 + 90},
         "elements": []} for i, s in enumerate(ids)]}),
        encoding="utf-8")
    return p


def _b6_package(base, proj, shotlist, manifest, samples):
    out = base / "inputs.zip"
    argv = [sys.executable, str(PRI), "--project", str(proj),
            "--out", str(out), "--shotlist", str(shotlist),
            "--manifest", str(manifest)]
    if samples:
        argv.append("--samples")
    r = run(argv, timeout=300)
    return r, out


def _b6_verify(zip_path, base):
    """Extract the package and run --verify-inputs."""
    ext = base / "extracted"
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(ext)
    return run([sys.executable, str(PRI),
                "--verify-inputs", str(ext)])


def b15_b6(td):
    plan = ["S1", "S2", "S3", "S4"]
    # honest samples: pkg = 2 of plan 4 at proxy res.
    base = td / "honest"
    base.mkdir()
    proj = _b6_project(base, ["S1", "S2"])
    sl = _b6_shotlist(base, "shotlist.json", plan)
    mf = _b6_manifest(base, plan)
    r, out = _b6_package(base, proj, sl, mf, samples=True)
    v = _b6_verify(out, base) if r.returncode == 0 else r
    expect("B15-B6 control: an honest samples package "
           "(2 of 4, proxy) verifies",
           r.returncode == 0 and v.returncode == 0,
           (r.stdout + r.stderr + v.stdout + v.stderr)
           [-300:])
    # padded: pkg = ALL FOUR at proxy res (a full-count
    # proxy render) + the plan padded with a fifth,
    # non-existent shot so 4 reads as a subset.
    base = td / "padded"
    base.mkdir()
    proj = _b6_project(base, plan)
    sl = _b6_shotlist(base, "shotlist.json",
                      plan + ["SX"])
    mf = _b6_manifest(base, plan)
    r, out = _b6_package(base, proj, sl, mf, samples=True)
    refused = r.returncode != 0
    detail = (r.stdout + r.stderr)[-300:]
    if not refused:
        v = _b6_verify(out, base)
        refused = v.returncode != 0
        detail = (v.stdout + v.stderr)[-300:]
        if not refused:
            # the record itself must not claim SAMPLES
            ext = base / "extracted"
            rec_p = ext / "gates" / "samples-record.json"
            if rec_p.is_file():
                rec = json.loads(rec_p.read_text())
                refused = rec.get("derived_kind") != \
                    "SAMPLES"
                detail = "derived_kind=" + str(
                    rec.get("derived_kind"))
    expect("B15-B6 a full-count proxy package with a "
           "PADDED plan shotlist must not pass as "
           "SAMPLES (packaging or verification refuses)",
           refused, detail)
    # the samples record names its plan + pkg ids.
    base = td / "honest"
    ext = base / "extracted"
    rec_p = ext / "gates" / "samples-record.json"
    rec = json.loads(rec_p.read_text()) \
        if rec_p.is_file() else {}
    expect("B15-B6 the samples record binds "
           "plan_shot_ids (the rendered plan) and "
           "pkg_shot_ids",
           rec.get("plan_shot_ids") == plan
           and rec.get("pkg_shot_ids") == ["S1", "S2"],
           str({k: rec.get(k) for k in
                ("plan_shot_ids", "pkg_shot_ids")}))


def b15_b8(td):
    """H14: X5's corpus excludes the episode's own
    claim ledger."""
    os.environ[E.TEST_SENTINEL_ENV] = "1"
    real = "The window closed at noon on Friday"
    fab = "Silver poured through the golden window"

    def packet(name, fab_home):
        pkt = td / name
        (pkt / "sources").mkdir(parents=True)
        (pkt / "sources" / "doc.txt").write_text(
            "Archive note. " + real + ", the clerk "
            "wrote.\n", encoding="utf-8")
        ledger = "claim,source\nThe window claim,doc\n"
        if fab_home == "ledger":
            ledger += fab + ",forged\n"
        (pkt / "claim-ledger.csv").write_text(
            ledger, encoding="utf-8")
        if fab_home == "sources":
            (pkt / "sources" / "doc.txt").write_text(
                "Archive note. " + real + ". " + fab
                + ".\n", encoding="utf-8")
        plan = [{"text": real, "source": "doc.txt"},
                {"text": fab, "source": "doc.txt"}]
        raw = (json.dumps(plan, indent=1) + "\n").encode()
        (pkt / "quotes-plan.json").write_bytes(raw)
        entry = {
            "artifact": "lock.json",
            "sha256": sha(b"lock"), "date": "2026-11-26",
            "sealed_on": "2026-11-26T12:00:00+00:00",
            "attestations": [
                {"rule": r, "status": "done"}
                for r in E.ATTESTATION_RULES["text_lock"]],
            "evidence": {"files": {"quotes_plan": {
                "artifact": "quotes-plan.json",
                "sha256": sha(raw)}}}}
        record = {"schema": E.SCHEMA, "episode": "fixture",
                  "stage_rules": E.RULES_MARKER,
                  "stages": {}}
        return E.stage_rule_errors(record, "text_lock",
                                   entry, base=pkt)

    errs = packet("ledger", "ledger")
    expect("B15-B8 a quote attested ONLY by the "
           "episode's own claim ledger fails X5",
           any("verbatim" in e for e in errs),
           str(errs)[:300])
    errs = packet("sources", "sources")
    expect("B15-B8 control: the same quote present in "
           "sources/ passes X5 (no verbatim error)",
           not any("verbatim" in e for e in errs),
           str(errs)[:300])


# ----------------------------------------------------------------
# C — join + input-hash completeness (Hark H1, H2, H3)
# ----------------------------------------------------------------
import test_v211_batch11 as t11  # noqa: E402
import test_v211_batch12 as t12  # noqa: E402

DRIVER = TOOLS / "render_chunks.py"
RUNNER = TOOLS / "dispatch_runner.py"
ROLLUP = TOOLS / "run_rollup.py"


def b15_c(td):
    # ---- C1 (H1): the join compares input hashes.
    # v2.11 Batch 17 (B17-7, pre-declared migration 2):
    # --join-only is deleted; the invocation is the one
    # guarded command. A chunk whose recomputed input
    # hash differs from its evidence is NOT silently
    # joined — it is re-rendered under the current
    # inputs and the NEW evidence binds the new hash
    # (B12-6 semantics). The property C1 exists for —
    # a drifted input never joins on stale evidence —
    # is asserted on the evidence itself.
    base = td / "c1"
    base.mkdir()
    project = t11.make_project(base)
    (project / "src" / "chart.mjs").write_text(
        "export const chart = 1;\n", encoding="utf-8")
    src = t11.make_chunks_src(base)
    out = base / "out"
    out.mkdir()
    t11.chunk_jobs(base, project, src, out)
    # B17-7 migration (Q4): the FIRST join must run
    # under the same renderer env as the chunk jobs
    # (the fixture already did this for the second
    # join below) — the env is an input, and a join
    # under a different env cannot carry any chunk.
    os.environ["TAL_RENDER_FAKE_CHUNKS_DIR"] = str(src)
    r = t11.join_run(project, out)
    expect("B15-C1 control: the join succeeds on "
           "untouched inputs", r.returncode == 0,
           (r.stdout + r.stderr)[-300:])
    ev_before = json.loads(
        Path(str(out / "chunks" / "SegA-000000-000044.mp4")
             + ".evidence.json").read_text())
    (project / "src" / "chart.mjs").write_text(
        "export const chart = 2; // Hark's edit\n",
        encoding="utf-8")
    _old_env = os.environ.get(
        "TAL_RENDER_FAKE_CHUNKS_DIR")
    os.environ["TAL_RENDER_FAKE_CHUNKS_DIR"] = str(src)
    try:
        r = t11.join_run(project, out)
    finally:
        if _old_env is None:
            os.environ.pop(
                "TAL_RENDER_FAKE_CHUNKS_DIR", None)
        else:
            os.environ["TAL_RENDER_FAKE_CHUNKS_DIR"] = \
                _old_env
    ev_after = json.loads(
        Path(str(out / "chunks" / "SegA-000000-000044.mp4")
             + ".evidence.json").read_text())
    expect("B15-C1 a chunk whose recomputed input hash "
           "differs from its evidence is re-rendered, "
           "never silently joined: the run succeeds and "
           "the evidence now binds the EDITED inputs "
           "(templates hash moved)",
           r.returncode == 0
           and ev_after.get("input_hash")
           != ev_before.get("input_hash")
           and ev_after.get("inputs_sha256", {}).get(
               "templates")
           != ev_before.get("inputs_sha256", {}).get(
               "templates"),
           f"rc={r.returncode} "
           f"{(r.stdout + r.stderr)[-300:]}")

    # ---- C2 (H2 + gaps): enumeration completeness,
    # via the Batch-12 harness's evidence deltas.
    # (a) a symlinked package dir INSIDE the walked
    # @fontsource tree (the pnpm/@fontsource layout:
    # node_modules/@fontsource/<pkg> is itself a link).
    h = t12.Harness(td, "c2a")
    fs_real = td / "fontsource-real"
    fs_in = h.project / "node_modules" / "@fontsource" \
        / "eb-garamond"
    import shutil
    shutil.copytree(fs_in, fs_real)
    shutil.rmtree(fs_in)
    fs_in.symlink_to(fs_real, target_is_directory=True)
    r = h.full_run()
    ev0 = h.evidence("SegA", 0)
    woff = fs_real / "files" / \
        "eb-garamond-latin-400-normal.woff2"
    woff.write_bytes(woff.read_bytes() + b"plant")
    before = len(h.renders())
    r = h.full_run()
    ev1 = h.evidence("SegA", 0)
    expect("B15-C2 a change inside a SYMLINKED font "
           "dir changes the fonts hash and re-renders",
           r.returncode == 0
           and ev1.get("inputs_sha256", {}).get("fonts")
           != ev0.get("inputs_sha256", {}).get("fonts")
           and len(h.renders()) > before,
           f"rc={r.returncode} fonts "
           f"{ev0.get('inputs_sha256', {}).get('fonts')} -> "
           f"{ev1.get('inputs_sha256', {}).get('fonts')} "
           f"renders {before}->{len(h.renders())}")
    # (b) a top-level (episode-level) data.json key.
    h = t12.Harness(td, "c2b")
    h.full_run()
    ev0 = h.evidence("SegA", 0)
    data_p = h.project / "src" / "data.json"
    data = json.loads(data_p.read_text())
    data["episode_title"] = "A Different Title"
    data_p.write_text(json.dumps(data))
    before = len(h.renders())
    r = h.full_run()
    ev1 = h.evidence("SegA", 0)
    expect("B15-C2 an episode-level (top-level) "
           "data.json key change moves the data hash "
           "and re-renders",
           r.returncode == 0
           and ev1.get("inputs_sha256", {}).get("data")
           != ev0.get("inputs_sha256", {}).get("data")
           and len(h.renders()) > before,
           f"rc={r.returncode} renders "
           f"{before}->{len(h.renders())}")
    # (c) encoder/config files: remotion.config.ts,
    # tsconfig.json, pnpm-lock.yaml.
    h = t12.Harness(td, "c2c")
    for name, body in (
            ("remotion.config.ts", "export {};\n"),
            ("tsconfig.json", '{"compilerOptions": {}}\n'),
            ("pnpm-lock.yaml", "lockfileVersion: 9\n")):
        (h.project / name).write_text(body,
                                      encoding="utf-8")
    h.full_run()
    ev0 = h.evidence("SegA", 0)
    (h.project / "remotion.config.ts").write_text(
        "export {}; // plant\n", encoding="utf-8")
    before = len(h.renders())
    r = h.full_run()
    ev1 = h.evidence("SegA", 0)
    changed = {k for k in t12.INPUT_KEYS
               if ev1.get("inputs_sha256", {}).get(k)
               != ev0.get("inputs_sha256", {}).get(k)}
    expect("B15-C2 editing remotion.config.ts moves "
           "an input category and re-renders (the "
           "encoder/config category is not package.json "
           "alone)",
           r.returncode == 0 and changed
           and len(h.renders()) > before,
           f"rc={r.returncode} changed={changed} renders "
           f"{before}->{len(h.renders())}")

    # ---- C3 (H3): the clean comparison re-arms on
    # ANY input-category change, not only driver bytes.
    h = t12.Harness(td, "c3")
    h.full_run()
    h.full_run()
    state = td / "c3-state.json"
    cmp_args = ["--clean-compare", "--compare-state",
                str(state)]

    def schedule_outcome():
        outcomes = {(e.get("gate"), e.get("check_id")): e
                    for e in h.record().get(
                        "gate_outcomes", [])}
        return outcomes.get(("clean_compare", "schedule"),
                            {}).get("outcome"), outcomes

    for i in (1, 2, 3):
        r = h.full_run(*cmp_args)
        st = json.loads(state.read_text()) \
            if state.exists() else {}
        expect(f"B15-C3 comparison {i} is due and runs",
               r.returncode == 0
               and st.get("comparisons_since_change") == i,
               f"rc={r.returncode} state={st}")
    r = h.full_run(*cmp_args)
    sched, _ = schedule_outcome()
    expect("B15-C3 control: a 4th run with nothing "
           "changed is NOT_APPLICABLE (not due)",
           r.returncode == 0
           and sched == "NOT_APPLICABLE",
           f"rc={r.returncode} schedule={sched}")
    frozen = h.project / "src" / "frozen"
    (frozen / "templates.tsx").write_text(
        (frozen / "templates.tsx").read_text()
        + "// re-arm plant\n", encoding="utf-8")
    r = h.full_run(*cmp_args)
    sched, outcomes = schedule_outcome()
    st = json.loads(state.read_text()) \
        if state.exists() else {}
    expect("B15-C3 a templates-category change (driver "
           "bytes untouched) RE-ARMS the comparison: "
           "it runs and the count restarts",
           r.returncode == 0
           and outcomes.get(("clean_compare",
                             "frames:SegA"), {}).get(
                                 "outcome") == "PASS"
           and st.get("comparisons_since_change") == 1,
           f"rc={r.returncode} schedule={sched} "
           f"state={st} {(r.stdout + r.stderr)[-200:]}")


# ----------------------------------------------------------------
# D — roll-up population honesty (Hark H20–H22 + task id)
# ----------------------------------------------------------------
def _d_record(rc_mod, task_id, attempt, outcome,
              cause=None, hour=13, artifact="a" * 64):
    started = f"2026-11-27T{hour:02d}:00:00Z"
    finished = f"2026-11-27T{hour:02d}:00:10Z"
    rec = {
        "schema": "tal-run-record", "schema_version": 1,
        "task_id": task_id, "kind": "stage",
        "artifact_sha256": artifact,
        "inputs_sha256": {},
        "attempt": attempt, "rerun_cause": cause,
        "ready_at": started, "started_at": started,
        "finished_at": finished, "wall_s": 10.0,
        "outcome": outcome, "phases": [],
        "host": {"route": "local", "box": None,
                 "workflow_run": None}}
    canon = json.dumps(
        {"task_id": task_id, "artifact_sha256": artifact,
         "started_at": started},
        sort_keys=True, separators=(",", ":")).encode()
    rec["run_id"] = hashlib.sha256(canon).hexdigest()
    rec["record_sha256"] = rc_mod.record_self_hash(rec)
    return rec


def _rollup_report(*paths):
    out = Path(paths[0]) / "rollup-report.json"
    cmd = [sys.executable, str(ROLLUP)]
    cmd += [str(p) for p in paths]
    cmd += ["--out", str(out)]
    r = run(cmd)
    rep = {}
    if out.exists():
        try:
            rep = json.loads(out.read_text())
        except ValueError:
            rep = {}
    return r, rep


def _find_key(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            got = _find_key(v, key)
            if got is not None:
                return got
    return None


def b15_d(td):
    rc_mod = load_module("render_chunks_b15d", DRIVER)

    # ---- D1 (H20): a runner killed mid-step still
    # leaves a record the roll-up counts.
    d = td / "d1"
    d.mkdir()
    artifact = d / "artifact.bin"
    artifact.write_bytes(b"artifact-v1")
    steps = d / "steps.json"
    steps.write_text(json.dumps([{
        "name": "slow",
        "command": [sys.executable, "-c",
                    "import time; time.sleep(30)"],
        "timeout_s": 60}]))
    rec_dir = d / "records"
    rec_dir.mkdir()
    rec_path = rec_dir / "record-killed.json"
    proc = subprocess.Popen(
        [sys.executable, str(RUNNER), "--artifact",
         str(artifact), "--steps", str(steps),
         "--record", str(rec_path), "--task-id",
         "e15-killed"], stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True)
    import time as _time
    _time.sleep(3)
    proc.kill()
    proc.wait(timeout=30)
    rec = {}
    if rec_path.exists():
        try:
            rec = json.loads(rec_path.read_text())
        except ValueError:
            rec = {}
    expect("B15-D1 a runner KILLED mid-step leaves a "
           "record (started-record updated at outcome; "
           "a kill leaves the INCOMPLETE started "
           "record)",
           rec.get("task_id") == "e15-killed"
           and rec.get("outcome") == "INCOMPLETE",
           f"rec={ {k: rec.get(k) for k in ('task_id', 'outcome', 'attempt')} }")
    r, rep = _rollup_report(rec_dir)
    tasks = _find_key(rep, "tasks")
    expect("B15-D1 the roll-up counts the killed task "
           "in the population",
           tasks == 1
           or (rep == {} and "e15-killed" in r.stdout),
           f"rc={r.returncode} tasks={tasks} "
           f"{r.stdout[-200:]}")

    # ---- D2 (H21): a rerun that omits the cause
    # derives it or refuses — never a silent second
    # attempt-1.
    d = td / "d2"
    d.mkdir()
    artifact = d / "artifact.bin"
    artifact.write_bytes(b"artifact-v1")
    steps = d / "steps.json"
    steps.write_text(json.dumps([{
        "name": "ok",
        "command": [sys.executable, "-c", "pass"],
        "timeout_s": 10}]))
    rec1 = d / "rec-a.json"
    r = run([sys.executable, str(RUNNER), "--artifact",
             str(artifact), "--steps", str(steps),
             "--record", str(rec1), "--task-id",
             "e15-rerun"])
    expect("B15-D2 control: the first run records "
           "attempt 1", r.returncode == 0
           and rec1.exists(), (r.stdout + r.stderr)[-200:])
    rec2 = d / "rec-b.json"
    r = run([sys.executable, str(RUNNER), "--artifact",
             str(artifact), "--steps", str(steps),
             "--record", str(rec2), "--task-id",
             "e15-rerun"])
    expect("B15-D2 a rerun omitting attempt + cause "
           "with the artifact UNCHANGED is refused "
           "(no record minted)",
           r.returncode != 0 and not rec2.exists(),
           f"rc={r.returncode} exists={rec2.exists()} "
           f"{(r.stdout + r.stderr)[-200:]}")
    artifact.write_bytes(b"artifact-v2")
    # B17-8 migration (ledger pre-declaration 6): the
    # Batch 15 auto-derived 'superseded' expectation
    # is stale under the Batch 16 Q3 hybrid — after a
    # PASS the cause is DECLARED, never inferred from
    # artifact bytes.
    r = run([sys.executable, str(RUNNER), "--artifact",
             str(artifact), "--steps", str(steps),
             "--record", str(rec2), "--task-id",
             "e15-rerun", "--rerun-cause", "superseded"])
    rec2d = json.loads(rec2.read_text()) \
        if rec2.exists() else {}
    expect("B15-D2 a rerun with the artifact CHANGED "
           "and the cause declared runs attempt "
           "2 with cause 'superseded'",
           r.returncode == 0
           and rec2d.get("attempt") == 2
           and rec2d.get("rerun_cause") == "superseded",
           f"rc={r.returncode} rec={ {k: rec2d.get(k) for k in ('attempt', 'rerun_cause')} }")

    # ---- D3 (H22): recursive discovery + corrupt
    # files named.
    d = td / "d3"
    (d / "nested" / "deeper").mkdir(parents=True)
    (d / "a.json").write_text(json.dumps(_d_record(
        rc_mod, "e15/render", 1, "PASS", hour=10)))
    (d / "nested" / "deeper" / "b.json").write_text(
        json.dumps(_d_record(rc_mod, "e16/render", 1,
                             "FAIL", hour=11)))
    r, rep = _rollup_report(d)
    fpy = _find_key(rep, "first_pass_yield")
    tasks = _find_key(rep, "tasks")
    expect("B15-D3 records are discovered RECURSIVELY "
           "(the nested FAIL counts: FPY 0.500)",
           r.returncode == 0 and tasks == 2
           and fpy is not None and abs(fpy - 0.5) < 1e-9,
           f"rc={r.returncode} tasks={tasks} fpy={fpy} "
           f"{r.stdout[-200:]}")
    d = td / "d3c"
    (d / "sub").mkdir(parents=True)
    (d / "ok.json").write_text(json.dumps(_d_record(
        rc_mod, "e15/alpha", 1, "PASS", hour=10)))
    (d / "sub" / "broken.json").write_text("{not json")
    r = run([sys.executable, str(ROLLUP), str(d)])
    expect("B15-D3 an unparseable record file is "
           "NAMED in the output (never silently "
           "skipped), wherever it nests",
           r.returncode != 0
           and "broken.json" in (r.stdout + r.stderr),
           f"rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")

    # ---- D4: task identity normalises.
    d = td / "d4"
    d.mkdir()
    (d / "one.json").write_text(json.dumps(_d_record(
        rc_mod, "E15/Voice", 1, "PASS", hour=10)))
    (d / "two.json").write_text(json.dumps(_d_record(
        rc_mod, "e15/voice ", 1, "PASS", hour=11)))
    r = run([sys.executable, str(ROLLUP), str(d)])
    expect("B15-D4 case/whitespace task_id variants "
           "are ONE task: two attempt-1 records under "
           "distinct run_ids are the contradiction "
           "(rc 1, both files named)",
           r.returncode == 1 and "one.json" in r.stdout
           and "two.json" in r.stdout,
           f"rc={r.returncode} {r.stdout[-240:]}")
    d = td / "d4b"
    d.mkdir()
    artifact = d / "artifact.bin"
    artifact.write_bytes(b"x")
    steps = d / "steps.json"
    steps.write_text(json.dumps([{
        "name": "ok",
        "command": [sys.executable, "-c", "pass"],
        "timeout_s": 10}]))
    rec_path = d / "rec.json"
    r = run([sys.executable, str(RUNNER), "--artifact",
             str(artifact), "--steps", str(steps),
             "--record", str(rec_path), "--task-id",
             "   "])
    expect("B15-D4 the runner refuses a whitespace-"
           "only task_id (no record minted)",
           r.returncode != 0 and not rec_path.exists(),
           f"rc={r.returncode} exists={rec_path.exists()}")


# ----------------------------------------------------------------
# E — face gate (Hark H15, H16 + resolution_limited).
# Driven under py3.13 (cv2/YuNet live there) via a driver
# script that reuses the Batch-6 harness.
# ----------------------------------------------------------------
E_DRIVER = r'''
import json
import sys
from pathlib import Path

sys.path.append("SCRIPTS_DIR_PLACEHOLDER")
import test_v211_batch6 as b6
from PIL import Image

POOL = b6.POOL
out = {}


def verdict(fc):
    reasons = {r.get("reason") for r in
               fc.get("incomplete_reasons", [])}
    for sh in fc.get("shots", []):
        reasons |= {r.get("reason") for r in
                    sh.get("incomplete_reasons", [])}
    return {
        "status": fc.get("status"),
        "violations": sorted({v.get("rule") for v in
                              fc.get("violations", [])}),
        "incomplete": sorted(reasons)}


def canvas_with_face(w, h, face_w, at):
    crop, cbox = b6.face_crop(POOL / "nixon-address-close.jpg")
    s = face_w / cbox[2]
    big = crop.resize((max(1, int(crop.width * s)),
                       max(1, int(crop.height * s))))
    img = Image.new("RGB", (w, h), (18, 16, 13))
    img.paste(big, (int(at[0] - cbox[0] * s),
                    int(at[1] - cbox[1] * s)))
    face = (at[0], at[1], cbox[2] * s, cbox[3] * s)
    return img, face


def main():
    import tempfile
    td = Path(tempfile.mkdtemp(prefix="b15e-"))
    assets = td / "assets"
    assets.mkdir()
    if not b6.POOL_OK:
        print(json.dumps({"pool": False}))
        return
    out["pool"] = True
    cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
           "txFrom": 0.0, "txTo": 0.0}
    focal = {"x": 0.5, "y": 0.5}

    # ---- E1 (H15): EXIF orientation. The same displayed
    # image, stored upright vs stored rotated with
    # Orientation=6; a plate over the face's lower 30%.
    img, face = canvas_with_face(1920, 1080, 300, (700, 300))
    up = assets / "upright.jpg"
    img.save(up, quality=92)
    stored = img.transpose(
        Image.Transpose.ROTATE_90)
    exif = Image.Exif()
    exif[274] = 6
    rot = assets / "rotated.jpg"
    stored.save(rot, quality=92, exif=exif)
    fx, fy, fw, fh = face
    occ = b6.plate("T_01", {"x": fx, "y": fy + fh * 0.7,
                            "w": fw, "h": fh * 0.3},
                   {"from": 0, "to": 119})
    for name, fname in (("e1_upright", "upright.jpg"),
                        ("e1_rotated", "rotated.jpg")):
        man = b6.photo_manifest("T_01", 120, cam, focal,
                                [occ])
        fc = b6.run_layer(b6.shotlist("T_01", fname, 4.0),
                          man, assets)
        out[name] = verdict(fc)

    # ---- E2 (H16): the DocPage visible view clips the
    # coverage denominator. Page 1600x2000; the view
    # (560,90,800,900) shows page x 400..1200, y
    # 200..1100; the face's derived frame box is
    # (700,890,200,200) — its lower half is BELOW the
    # view (view bottom = 990) and never visible.
    page = Image.new("RGB", (1600, 2000), (232, 228, 218))
    crop, cbox = b6.face_crop(POOL / "nixon-address-close.jpg")
    s = 200.0 / cbox[2]
    big = crop.resize((max(1, int(crop.width * s)),
                       max(1, int(crop.height * s))))
    page.paste(big, (int(540 - cbox[0] * s),
                     int(1000 - cbox[1] * s)))
    scan = assets / "scan.jpg"
    page.save(scan, quality=92)
    doc_el = {"id": "T_07:doc", "shot_id": "T_07",
              "kind": "doc", "plate": False,
              "bbox": {"x": 560, "y": 90, "w": 800,
                       "h": 900},
              "frames": {"from": 0, "to": 149},
              "crop": {"x0": 0.25, "y0": 0.1,
                       "x1": 0.75, "y1": 0.55},
              "cam": {"move": "static",
                      "from": {"z": 1.0, "cx": 960,
                               "cy": 540},
                      "to": {"z": 1.0, "cx": 960,
                             "cy": 540},
                      "land_s": 2.5}}
    sl = {"shots": [{"shot_id": "T_07", "duration_s": 5.0,
                     "template": "DocPage",
                     "asset": {"file": "scan.jpg"}}]}
    # dir1: a band over the visible part's lower 25.9 px
    # = 25.9% of the VISIBLE face, 12.95% of the full
    # derived box.
    band = {"id": "T_07:band", "shot_id": "T_07",
            "kind": "band", "plate": False,
            "bbox": {"x": 700, "y": 964.1, "w": 200,
                     "h": 25.9},
            "frames": {"from": 0, "to": 149}}
    man = {"env": dict(b6.ENV), "shots": [
        {"shot_id": "T_07", "elements": [doc_el, band]}]}
    out["e2_dir1"] = verdict(b6.run_layer(sl, man, assets))
    # dir2: a plate over the OFF-VIEW part of the
    # derived box only (y 1040..1120; the view ends at
    # 990) — it hides nothing visible. (Geometry from
    # the MEASURED detection, PM-B15-3: the real face
    # box is 204x293 with eyes at screen y ~985 — a
    # plate at y 1000 clipped the eye disk itself and
    # was a true violation, not an H16 case.)
    plate_el = {"id": "T_07:plate", "shot_id": "T_07",
                "kind": "plate", "plate": True,
                "bbox": {"x": 700, "y": 1040, "w": 200,
                         "h": 80},
                "frames": {"from": 0, "to": 149}}
    man = {"env": dict(b6.ENV), "shots": [
        {"shot_id": "T_07", "elements": [doc_el, plate_el]}]}
    out["e2_dir2"] = verdict(b6.run_layer(sl, man, assets))

    # ---- E3 (resolution_limited per-face): a small
    # backing upscaled to the frame (floor_native
    # ~8 px < 11) whose face IS found, plus an
    # occluder elsewhere on the carrier.
    small, sface = canvas_with_face(400, 300, 140, (130, 80))
    sm = assets / "small.jpg"
    small.save(sm, quality=92)
    occ = b6.plate("T_03", {"x": 1700, "y": 900, "w": 200,
                            "h": 150},
                   {"from": 0, "to": 119})
    man = b6.photo_manifest("T_03", 120, cam, focal, [occ])
    out["e3_occ"] = verdict(b6.run_layer(
        b6.shotlist("T_03", "small.jpg", 4.0), man, assets))
    man = b6.photo_manifest("T_03", 120, cam, focal, [])
    out["e3_free"] = verdict(b6.run_layer(
        b6.shotlist("T_03", "small.jpg", 4.0), man, assets))
    print(json.dumps(out))


main()
'''


def b15_e(td):
    # ---- E1 (bake_grade half): the bake follows the
    # DISPLAYED orientation.
    from PIL import Image
    bg = load_module("bake_grade_b15",
                     TOOLS / "bake_grade.py")
    src = td / "bake-src"
    src.mkdir()
    img = Image.new("RGB", (1920, 1080), (200, 180, 160))
    img.save(src / "upright.jpg", quality=95)
    stored = img.transpose(
        Image.Transpose.ROTATE_90)
    exif = Image.Exif()
    exif[274] = 6
    stored.save(src / "rotated.jpg", quality=95, exif=exif)
    recipe = {"seed": 7,
              "endpoints": {"black": [0, 0, 0],
                            "white": [255, 255, 255]},
              "classes": {"photo": {"retain": 1.0,
                                    "grain_sigma": 0}}}
    outs = {}
    for name in ("upright.jpg", "rotated.jpg"):
        dst = td / ("bake-" + name)
        bg.bake(src / name, dst, "photo", recipe)
        with Image.open(dst) as im:
            outs[name] = (im.size, im.convert("RGB")
                          .tobytes()[:64])
    expect("B15-E1 bake_grade bakes the DISPLAYED "
           "orientation (a rotated-stored file bakes to "
           "the upright geometry)",
           outs["upright.jpg"][0] == outs["rotated.jpg"][0]
           == (1920, 1080),
           str({k: v[0] for k, v in outs.items()}))

    # ---- the py3.13 face driver.
    drv = td / "e_driver.py"
    drv.write_text(E_DRIVER.replace(
        "SCRIPTS_DIR_PLACEHOLDER", str(ROOT / "scripts")),
        encoding="utf-8")
    env = dict(os.environ,
               PYTHONPATH=str(KITDEPS),
               TAL_CORPUS_ROOT=str(
                   Path.home() / "workspace" / "studio-work"))
    r = subprocess.run([str(PY13), str(drv)],
                       capture_output=True, text=True,
                       env=env, timeout=1200,
                       cwd=str(drv.parent))
    res = {}
    try:
        res = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        pass
    expect("B15-E driver ran (pool present, YuNet up)",
           res.get("pool") is True,
           (r.stdout + r.stderr)[-300:])
    if res.get("pool") is not True:
        return
    up, rot = res["e1_upright"], res["e1_rotated"]
    expect("B15-E1 control: the upright face photo "
           "with a plate over its lower 30% violates",
           "area" in up["violations"]
           or "eye" in up["violations"],
           str(up))
    expect("B15-E1 the EXIF-rotated copy of the same "
           "photo yields the SAME verdict as upright",
           rot == up, f"upright={up} rotated={rot}")
    d1 = res["e2_dir1"]
    expect("B15-E2 coverage is measured on the "
           "VISIBLE part of a DocPage face: 25.9% of "
           "the visible face covered refuses (it reads "
           "12.95% of the full derived box)",
           "area" in d1["violations"], str(d1))
    d2 = res["e2_dir2"]
    expect("B15-E2 an occluder over only the OFF-VIEW "
           "part of the derived box hides nothing: no "
           "violation",
           d2["violations"] == [], str(d2))
    e3 = res["e3_occ"]
    expect("B15-E3 a sub-resolution carrier (floor "
           "~8 px) with a found face AND an occluder "
           "is INCOMPLETE (resolution_limited): a "
           "floor-sized face could hide under the "
           "occluder undetected",
           "resolution_limited" in e3["incomplete"]
           and e3["status"] == "INCOMPLETE", str(e3))
    e3f = res["e3_free"]
    expect("B15-E3 control: the same carrier with NO "
           "occluder is not resolution-limited (the "
           "found face certifies the carrier)",
           "resolution_limited" not in e3f["incomplete"],
           str(e3f))


# ----------------------------------------------------------------
# F — check_render record trust (Hark H17, H18)
# ----------------------------------------------------------------
CHECK_RENDER = TOOLS / "check_render.py"
LIMITS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src" \
    / "limits.json"


def _f_run(td, name, manifest, shotlist, segments=None,
           extra_argv=()):
    man_p = td / f"{name}-manifest.json"
    man_p.write_text(json.dumps(manifest))
    sl_p = td / f"{name}-shotlist.json"
    sl_p.write_text(json.dumps({"shots": shotlist}))
    out_p = td / f"{name}-outcomes.json"
    argv = [sys.executable, str(CHECK_RENDER),
            "--manifest", str(man_p), "--shotlist",
            str(sl_p), "--limits", str(LIMITS),
            "--outcomes-out", str(out_p)]
    if segments is not None:
        seg_p = td / f"{name}-segments.json"
        seg_p.write_text(json.dumps(segments))
        argv += ["--segments", str(seg_p)]
    argv += list(extra_argv)
    r = run(argv, timeout=600)
    outcomes = {}
    if out_p.exists():
        outcomes = json.loads(out_p.read_text())
    return r, outcomes


def _section(outcomes, letter):
    return outcomes.get("sections", {}).get(letter, {})


def b15_f(td):
    from PIL import Image
    doc_bbox = {"x": 150, "y": 60, "w": 1620, "h": 960}
    # ---- F1 (H17): zoom says the page lands on-frame;
    # cam (what the renderer follows) ends with the
    # page fully off-frame, land_s = duration.
    manifest = {
        "env": {"width": 1920, "height": 1080, "fps": 30},
        "title": {"text": "T", "width": 10},
        "shots": [{"shot_id": "F1", "template": "DocPage",
                   "elements": [
                       {"id": "F1:doc", "kind": "doc",
                        "bbox": doc_bbox,
                        "frames": {"from": 0, "to": 209},
                        "zoom": {"z": 1.91, "cx": 960,
                                 "cy": 540, "land_s": 2.5},
                        "cam": {
                            "from": {"z": 1.91, "cx": 960,
                                     "cy": 540},
                            "to": {"z": 1, "cx": -1500,
                                   "cy": 540},
                            "land_s": 7.0}}]}]}
    shotlist = [{"shot_id": "F1", "template": "DocPage",
                 "duration_s": 7.0, "asset_id": "A1",
                 "asset": {"file": "page.jpg"},
                 "narration": {"cue_id": "C1"}, "props": {}}]
    r, outcomes = _f_run(td, "f1", manifest, shotlist)
    sec_a = _section(outcomes, "A")
    expect("B15-F1 section A asserts against doc.cam "
           "(the value the renderer follows): a page "
           "ending fully off-frame via cam.to FAILS "
           "even though doc.zoom lands it on-frame",
           sec_a.get("outcome") == "FAIL",
           f"A={sec_a} {(r.stdout + r.stderr)[-240:]}")
    # control: cam agrees with zoom (on-frame end
    # state, same landing) -> A does not fail.
    manifest["shots"][0]["elements"][0]["cam"]["to"] = \
        {"z": 1.91, "cx": 960, "cy": 540}
    manifest["shots"][0]["elements"][0]["cam"]["land_s"] = 2.5
    r, outcomes = _f_run(td, "f1c", manifest, shotlist)
    sec_a = _section(outcomes, "A")
    expect("B15-F1 control: cam.to on-frame (agreeing "
           "with zoom) -> section A does not FAIL",
           sec_a.get("outcome") != "FAIL",
           f"A={sec_a} {(r.stdout + r.stderr)[-240:]}")

    # ---- F2 (H18): a BLANK cream page centred on the
    # matte; the landed rect (full frame at z=1) reads
    # the matte as ink today (0.528-style) and passes
    # the content floor.
    frames_dir = td / "f2-frames"
    frames_dir.mkdir()
    img = Image.new("RGB", (1920, 1080), (14, 13, 11))
    page = Image.new("RGB", (1317, 780), (232, 228, 218))
    img.paste(page, (301, 150))
    frame_png = frames_dir / "f.png"
    img.save(frame_png)
    video = td / "f2.mp4"
    ff(["-loop", "1", "-i", str(frame_png), "-t", "3",
        "-r", "30", "-vf",
        "setparams=color_primaries=bt709:color_trc=bt709"
        ":colorspace=bt709", "-c:v", "libx264",
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-video_track_timescale", "15360", str(video)])
    manifest = {
        "env": {"width": 1920, "height": 1080, "fps": 30},
        "title": {"text": "T", "width": 10},
        "shots": [{"shot_id": "F2", "template": "DocPage",
                   "elements": [
                       {"id": "F2:doc", "kind": "doc",
                        "bbox": {"x": 0, "y": 0, "w": 1920,
                                 "h": 1080},
                        "frames": {"from": 0, "to": 89},
                        "zoom": {"z": 1.0, "cx": 960,
                                 "cy": 540,
                                 "land_s": 1.0}}]}]}
    shotlist = [{"shot_id": "F2", "template": "DocPage",
                 "duration_s": 3.0, "asset_id": "A1",
                 "asset": {"file": "page.jpg"},
                 "narration": {"cue_id": "C1"}, "props": {}}]
    segments = [{"video": str(video), "fps": 30,
                 "shots": [{"shot_id": "F2",
                            "start_frame": 0}]}]
    r, outcomes = _f_run(td, "f2", manifest, shotlist,
                         segments)
    sec_g = _section(outcomes, "G")
    expect("B15-F2 section G's ink floor excludes the "
           "matte colour: a blank page on the matte "
           "REFUSES (the matte is not ink)",
           sec_g.get("outcome") == "FAIL",
           f"G={sec_g} {(r.stdout + r.stderr)[-300:]}")


# ----------------------------------------------------------------
def main():
    sections = [("A", b15_a), ("B", b15_b), ("B6", b15_b6),
                ("B8", b15_b8), ("C", b15_c), ("D", b15_d),
                ("E", b15_e), ("F", b15_f), ("G", b15_g)]
    only = os.environ.get("B15_ONLY")
    if only:
        want = set(only.split(","))
        sections = [s for s in sections if s[0] in want]
    for name, fn in sections:
        with tempfile.TemporaryDirectory(
                prefix=f"b15-{name}-") as td:
            try:
                fn(Path(td))
            except Exception as exc:  # noqa: BLE001
                import traceback
                expect(f"B15-{name} section completed "
                       f"without harness error", False,
                       f"{exc!r} "
                       + traceback.format_exc()[-400:])
    print(f"\n{'ALL PASS' if not FAILURES else 'FAILURES: ' + str(len(FAILURES))}")
    for f in FAILURES:
        print(f"  - {f}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
