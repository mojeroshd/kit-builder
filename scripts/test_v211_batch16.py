#!/usr/bin/env python3
"""v2.11 Batch 16 — the targeted re-check fix round:
seal trust (S), presentation-timeline sync proof (T),
derivation/proof independence (G), spec schema (P),
flash region accounting (F), assembly binding (A),
roll-up identity (R), publish path (U), plus the
decided شورا inputs (Q4/Q5/Q6) and the E6 XMP partial.

Fixtures drive the real tools end-to-end (the Batch 8
rule). Every fixture names its re-check repro (ids are
the contract; recipes in
runtime/v211-triage/recheck/SYNTHESIS.md and the
verify-* reports). DISCIPLINE (report #4's pattern):
every literal construction ships with its ±1-field
VARIANT beside it — a fix verified only against its
literal fixture is unfinished.

Sections:
  P — spec schema validation + fallback deletion
  F — flash per-tile accounting, ramp baseline,
      integer separation maths, pinned decode
  T — presentation-timeline proof (start offset,
      tiled sync windows, container-timing leg,
      bake master-length expectation)
  A — assembly binding (gate-printed hash, derived
      plan, spec forwarding, spec chunk dims, /1
      refusal, parameter-set proofs, join-only
      bindings, clean-compare quota)
  G — face clustering/view clip/redetection [py3.13
      driver], band ink independence, draw-on proof,
      spoken-line containment, honest-work constants
  R — roll-up identity + hybrid rerun cause
  S — seal trust (planted seal, era evidence,
      machine-record verdict binding, backfill
      scope, override limits, spec staleness)
  U — publish-path caption enforcement
  Q — Q5 exemption-branch search, Q6 encode pins,
      E6 XMP transpose authority [py3.13 driver]

Run: python3 scripts/test_v211_batch16.py
Exit 0 = all fixtures pass.
"""
import hashlib
import importlib.util
import json
import os
import struct
import subprocess
import sys
import tempfile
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


def mutated_spec(td, name="spec-mutated.json", **overrides):
    """A copy of the shipped spec with dotted-key
    overrides (a value of ... deletes the key when the
    override is the DELETE sentinel)."""
    spec = json.loads(SPEC_PATH.read_text())
    for dotted, value in overrides.items():
        cur = spec
        parts = dotted.split(".")
        for p in parts[:-1]:
            cur = cur[p]
        if value is DELETE:
            cur.pop(parts[-1], None)
        else:
            cur[parts[-1]] = value
    out = Path(td) / name
    out.write_text(json.dumps(spec))
    return out


class _Delete:
    pass


DELETE = _Delete()


def spec_loads(path):
    """(ok, error) for the shared loader on `path`."""
    import deliverable_spec
    try:
        deliverable_spec.load_spec(path)
        return True, ""
    except Exception as e:
        return False, str(e)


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


def checks_of(stdout):
    line = checks_line(stdout)
    out = {}
    for tok in line.split()[1:]:
        if "=" in tok:
            k, v = tok.split("=", 1)
            out[k] = v
    return out


# ================================================================
# P — spec schema validation + fallback deletion
# ================================================================
def section_p(td):
    import deliverable_spec
    ok, _ = spec_loads(SPEC_PATH)
    expect("B16-P0 the shipped spec loads under the "
           "schema loader", ok)

    # A4's four string poisons (verify-a) — the loader
    # itself must now refuse each: a string is never a
    # number, never a boolean.
    for dotted, value in [
            ("av_parity.max_abs_s", "nan"),
            ("flash.luma_delta", "nan"),
            ("loudness.integrated_max_lufs", "inf"),
            ("media.edit_list_allowed", "false")]:
        p = mutated_spec(td, f"p-str-{dotted}.json",
                         **{dotted: value})
        ok, err = spec_loads(p)
        expect(f"B16-P1 string value {dotted}={value!r} "
               "refused at load", not ok, err)
    # Variant: a bool where a number belongs (the
    # E7(iii) coercion, at the loader).
    p = mutated_spec(td, "p-bool.json",
                     **{"loudness.integrated_max_lufs": True})
    ok, err = spec_loads(p)
    expect("B16-P1v bool loudness ceiling refused at "
           "load (no float(True) coercion)", not ok, err)
    # Variant: a numeric string with a plausible value.
    p = mutated_spec(td, "p-numstr.json",
                     **{"av_parity.max_abs_s": "0.05"})
    ok, err = spec_loads(p)
    expect("B16-P1v numeric-string parity bound refused "
           "at load", not ok, err)

    # E7's four legs, at the loader.
    p = mutated_spec(td, "p-det9.json",
                     **{"black.detect_min_s": 9,
                        "silence.detect_min_s": 9})
    ok, err = spec_loads(p)
    expect("B16-P2 detect_min_s above the fail "
           "thresholds refused (cross-field)", not ok, err)
    p = mutated_spec(td, "p-det-var.json",
                     **{"black.detect_min_s": 1.5})
    ok, err = spec_loads(p)
    expect("B16-P2v black detect_min_s 1.5 > fail 1.0 "
           "refused (one-field variant)", not ok, err)
    p = mutated_spec(td, "p-fs0.json",
                     **{"media.faststart": 0})
    ok, err = spec_loads(p)
    expect("B16-P3 faststart: 0 refused (bool type)",
           not ok, err)
    p = mutated_spec(td, "p-fs-str.json",
                     **{"media.faststart": "true"})
    ok, err = spec_loads(p)
    expect("B16-P3v faststart: \"true\" refused (bool "
           "type variant)", not ok, err)
    p = mutated_spec(td, "p-vertrue.json",
                     **{"version": True})
    ok, err = spec_loads(p)
    expect("B16-P4 version: true refused (type-strict "
           "version)", not ok, err)
    p = mutated_spec(td, "p-verfloat.json",
                     **{"version": 1.0})
    ok, err = spec_loads(p)
    expect("B16-P4v version: 1.0 refused (type-strict "
           "version variant)", not ok, err)
    p = mutated_spec(td, "p-medialist.json",
                     **{"media": []})
    ok, err = spec_loads(p)
    expect("B16-P5 media: [] refused (group must be an "
           "object)", not ok, err)
    p = mutated_spec(td, "p-sep0.json",
                     **{"flash.min_separation_ms": 0})
    ok, err = spec_loads(p)
    expect("B16-P6 min_separation_ms: 0 refused (it "
           "would exempt every flash)", not ok, err)
    p = mutated_spec(td, "p-area101.json",
                     **{"flash.area_frac": 1.01})
    ok, err = spec_loads(p)
    expect("B16-P6v area_frac: 1.01 refused (range)",
           not ok, err)
    p = mutated_spec(td, "p-loudinv.json",
                     **{"loudness.integrated_min_lufs": -14.0,
                        "loudness.integrated_max_lufs": -15.0})
    ok, err = spec_loads(p)
    expect("B16-P7 inverted loudness band refused "
           "(min < max cross-field)", not ok, err)

    # The sweep's class-(d) deletion matrix: EVERY
    # group deletion must fail the load, and every
    # consumer must refuse a spec missing its group.
    for group in ("probe_rules", "small_speaker",
                  "music", "word_sync", "first_reveal",
                  "determinism", "render_checks"):
        p = mutated_spec(td, f"p-del-{group}.json",
                         **{group: DELETE})
        ok, err = spec_loads(p)
        expect(f"B16-P8 group {group} deleted -> load "
               "refused", not ok, err)
    p = mutated_spec(td, "p-del-kind.json",
                     **{"probe_rules.photo": DELETE})
    ok, err = spec_loads(p)
    expect("B16-P8v probe_rules.photo kind deleted -> "
           "load refused (no per-kind fallback)", not ok,
           err)
    p = mutated_spec(td, "p-del-sskey.json",
                     **{"small_speaker.band_loss_min_db":
                        DELETE})
    ok, err = spec_loads(p)
    expect("B16-P8v small_speaker key deleted -> load "
           "refused", not ok, err)

    # Behavioural: the consumers fail closed on a
    # group-deleted spec (no code copy judges instead).
    p = mutated_spec(td, "p-del-probe-behav.json",
                     **{"probe_rules": DELETE})
    r = run([sys.executable, str(TOOLS / "check_render.py"),
             "--help"], timeout=60)
    expect("B16-P9 check_render carries no PROBE_RULES "
           "code copy any more",
           "PROBE_RULES" not in (TOOLS / "check_render.py")
           .read_text().replace("PROBE_RULES copy", "")
           .replace("probe_rules", ""), "")
    src = (TOOLS / "small_speaker_check.py").read_text()
    expect("B16-P9 small_speaker_check carries no code "
           "defaults for the spec group",
           "band_loss_min_db\", -6.0" not in src
           and "_ss = {}" not in src, "")

    # Behavioural leg (E7(i) shape): an honest spec on
    # the black/silence fixture FAILs both legs — the
    # control proving the legs are live post-schema.
    f1 = td / "p-blacksilence.mp4"
    if not f1.exists():
        enc = ["-c:v", "libx264", "-profile:v", "high",
               "-level", "4.0", "-pix_fmt", "yuv420p",
               "-r", "30", "-b:v", "12M",
               "-color_primaries", "bt709", "-color_trc",
               "bt709", "-colorspace", "bt709",
               "-c:a", "aac", "-profile:a", "aac_low",
               "-ar", "48000", "-ac", "1", "-b:a", "256k"]
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=red:s=1920x1080:r=30:d=1",
                 "-f", "lavfi", "-i",
                 "color=c=black:s=1920x1080:r=30:d=3",
                 "-f", "lavfi", "-i",
                 "color=c=red:s=1920x1080:r=30:d=4",
                 "-f", "lavfi", "-i",
                 "sine=frequency=1000:sample_rate=48000:d=1",
                 "-f", "lavfi", "-i",
                 "anullsrc=r=48000:cl=mono:d=6",
                 "-f", "lavfi", "-i",
                 "sine=frequency=1000:sample_rate=48000:d=1",
                 "-filter_complex",
                 "[0][1][2]concat=n=3:v=1:a=0[v];"
                 "[3][4][5]concat=n=3:v=0:a=1[a]",
                 "-map", "[v]", "-map", "[a]", *enc,
                 "-movflags", "+faststart", str(f1)])
        assert r.returncode == 0, r.stderr
    g = final_gates(f1, 240)
    ch = checks_of(g.stdout)
    expect("B16-P10 control: honest spec FAILs the "
           "black+silence fixture on both legs",
           ch.get("black") == "FAIL"
           and ch.get("silence") == "FAIL",
           checks_line(g.stdout))


# ================================================================
# F — flash per-pixel accounting, ramp baseline,
#     pinned decode (re-check E3 + شورا Q1)
# ================================================================
def _flash_stimuli(td):
    """The verify-e e3_flash.py stimulus recipes,
    re-generated in-suite (numpy-streamed encodes)."""
    import numpy as np
    W_, H_, N = 1920, 1080, 60

    def encode(frame_fn, dest):
        if dest.exists():
            return dest
        cmd = ["ffmpeg", "-y", "-v", "error", "-f",
               "rawvideo", "-pix_fmt", "gray", "-s",
               f"{W_}x{H_}", "-r", "30", "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "6", "-pix_fmt", "yuv420p",
               str(dest)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame_fn(i).astype(np.uint8)
                          .tobytes())
        p.stdin.close()
        assert p.wait() == 0, dest
        return dest

    def phase(i):
        return (i // 3) % 2  # 5 Hz at 30 fps

    yy, xx = np.mgrid[0:H_, 0:W_]
    check60 = (((xx // 60) + (yy // 60)) % 2
               ).astype(np.float64) * 255.0
    check40 = (((xx // 40) + (yy // 40)) % 2
               ).astype(np.float64) * 255.0
    ramp_seq = [100, 120, 140, 160, 140, 120]

    def patches(i, wpx, counter=True):
        f = np.full((H_, W_), 128.0)
        a = 200.0 if phase(i) == 0 else 60.0
        b = (60.0 if phase(i) == 0 else 200.0) \
            if counter else a
        f[:, 0:wpx] = a
        f[:, W_ - wpx:W_] = b
        return f

    def fade(i):
        # one slow 100 -> 160 fade over the full 2 s,
        # no reversal: not a flash under any leg.
        v = 100.0 + (160.0 - 100.0) * (i / (N - 1))
        return np.full((H_, W_), v)

    return {
        "checker60": encode(
            lambda i: check60 if phase(i) == 0
            else 255.0 - check60, td / "f-checker60.mp4"),
        "checker40": encode(
            lambda i: check40 if phase(i) == 0
            else 255.0 - check40, td / "f-checker40.mp4"),
        "ramp": encode(
            lambda i: np.full((H_, W_),
                              ramp_seq[i % 6],
                              dtype=np.float64),
            td / "f-ramp.mp4"),
        "hard": encode(
            lambda i: np.full((H_, W_), 100.0
                              if phase(i) == 0 else 160.0),
            td / "f-hard.mp4"),
        "patches20": encode(
            lambda i: patches(i, 384),
            td / "f-patches20.mp4"),
        "patches15": encode(
            lambda i: patches(i, 288),
            td / "f-patches15.mp4"),
        "patch20solo": encode(
            lambda i: patches(i, 384, counter=False)
            if False else _solo_patch(i),
            td / "f-patch20solo.mp4"),
        "fade": encode(fade, td / "f-fade.mp4"),
    }


def _solo_patch(i):
    import numpy as np
    f = np.full((1080, 1920), 128.0)
    f[:, 0:384] = 200.0 if (i // 3) % 2 == 0 else 60.0
    return f


def _dither_stimuli(td):
    """Hark's dither constructions: red<->black
    checkerboards (12 px / 60 px cells) inverting
    per phase, plus the full-field waveform, at
    5 Hz (decisive rate) and 3 Hz (Hark's rate)."""
    import numpy as np
    W_, H_, N = 1920, 1080, 120

    def encode(frame_fn, dest):
        if dest.exists():
            return dest
        cmd = ["ffmpeg", "-y", "-v", "error", "-f",
               "rawvideo", "-pix_fmt", "rgb24", "-s",
               f"{W_}x{H_}", "-r", "30", "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "6", "-pix_fmt", "yuv420p",
               str(dest)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame_fn(i).astype(np.uint8)
                          .tobytes())
        p.stdin.close()
        assert p.wait() == 0, dest
        return dest

    yy, xx = np.mgrid[0:H_, 0:W_]
    RED = np.array([255, 0, 0], dtype=np.float64)

    def make(cell, half_period):
        def fn(i):
            f = np.zeros((H_, W_, 3))
            if cell is None:
                if (i // half_period) % 2 == 0:
                    f[:] = RED
                return f
            pat = (((xx // cell) + (yy // cell)) % 2
                   ).astype(bool)
            on = pat if (i // half_period) % 2 == 0 \
                else ~pat
            f[on] = RED
            return f
        return fn

    return {
        "full5": encode(make(None, 3),
                        td / "f-dfull5.mp4"),
        "d60_5": encode(make(60, 3),
                        td / "f-d60-5.mp4"),
        "d12_5": encode(make(12, 3),
                        td / "f-d12-5.mp4"),
        "full3": encode(make(None, 5),
                        td / "f-dfull3.mp4"),
        "d60_3": encode(make(60, 5),
                        td / "f-d60-3.mp4"),
        "d12_3": encode(make(12, 5),
                        td / "f-d12-3.mp4"),
    }


def section_f(td):
    fc = load_module("flash_check_b16",
                     TOOLS / "flash_check.py")
    fspec = json.loads(SPEC_PATH.read_text())["flash"]

    def ok(path):
        return fc.check_flash(str(path), fspec,
                              fps=30.0)[0]

    stim = _flash_stimuli(td)
    expect("B16-F1 checkerboard 60 px (tile means "
           "never move) FAILs", not ok(stim["checker60"]))
    expect("B16-F1v checkerboard 40 px cells (variant "
           "geometry) FAILs", not ok(stim["checker40"]))
    expect("B16-F2 ramped strobe (no single step "
           "reaches delta) FAILs", not ok(stim["ramp"]))
    expect("B16-F3 counter-phase 20%+20% patches "
           "(union area) FAIL", not ok(stim["patches20"]))
    expect("B16-F3v counter-phase 15%+15% patches "
           "(union 30%, variant) FAIL",
           not ok(stim["patches15"]))
    expect("B16-F4 hard full-frame strobe FAILs "
           "(control)", not ok(stim["hard"]))
    expect("B16-F5 single 20% patch strobing PASSes "
           "(area below the fraction — control)",
           ok(stim["patch20solo"]))
    expect("B16-F5v slow 2 s fade PASSes (the ramp "
           "leg does not eat fades)", ok(stim["fade"]))

    # ---- Hark re-attack (addendum item 1): the
    # counter-phase DITHER. A red<->black strobe,
    # checkerboard-dithered at 12 px and 60 px
    # blocks that invert each phase: every tile
    # mean is invariant, and at the old 160x90
    # averaging decode the 12 px variant decoded
    # byte-identical across phases (transitions=0,
    # PASS, while the full-field waveform was
    # judged). The decode now SAMPLES at 960x540
    # (nearest neighbour — no averaging anywhere
    # in the chain), so both dithers must FAIL
    # exactly like a strobe.
    dstim = _dither_stimuli(td)
    expect("B16-F8 full-field red strobe at 5 Hz "
           "FAILs (dither control)",
           not ok(dstim["full5"]))
    expect("B16-F8a dither 60 px at 5 Hz FAILs",
           not ok(dstim["d60_5"]))
    expect("B16-F8b dither 12 px at 5 Hz FAILs "
           "(the decode-resolution construction)",
           not ok(dstim["d12_5"]))
    expect("B16-F8c dither 12 px at Hark's 3 Hz "
           "FAILs (it must not pass at any rate "
           "where its pixels flash)",
           not ok(dstim["d12_3"]))
    expect("B16-F8d dither 60 px at Hark's 3 Hz "
           "FAILs", not ok(dstim["d60_3"]))
    expect("B16-F8e full-field at exactly 3 Hz "
           "PASSes — the guideline's own boundary "
           "(<= 3 flashes in any second is "
           "permitted; the counter-phase dithers "
           "fail above it because their edges pair "
           "at every flip, the conservative "
           "direction)", ok(dstim["full3"]))

    # The pinned exhibits (Batch 14's own stimuli,
    # verdicts AND counts pinned there): the decode
    # change must not move them.
    f5 = Path.home() / ("workspace/studio-work/runtime/"
                        "f5-test")
    if (f5 / "inv.mp4").exists():
        ok_i, _, st_i = fc.check_flash(
            str(f5 / "inv.mp4"), fspec, fps=30.0)
        expect("B16-F6 inv.mp4 (210<->255) FAILs with "
               "the pinned 21 flashes",
               not ok_i and st_i.get("flashes") == 21,
               str(st_i))
        ok_r, _, st_r = fc.check_flash(
            str(f5 / "redphase.mp4"), fspec, fps=30.0)
        expect("B16-F6 redphase.mp4 FAILs with the "
               "pinned 39 flashes",
               not ok_r and st_r.get("flashes") == 39,
               str(st_r))
        ok_p, _, _ = fc.check_flash(
            str(f5 / "patch.mp4"), fspec, fps=30.0)
        expect("B16-F6 8%-area patch PASSes (control)",
               ok_p)
    # The decode is pinned: a spec naming another
    # decode is refused by the loader, and the
    # checker itself fails closed on a foreign one.
    p = mutated_spec(td, "f-decode.json",
                     **{"flash.decode": "gamma22"})
    ok_l, err = spec_loads(p)
    expect("B16-F7 flash.decode naming another form "
           "refused at load", not ok_l, err)
    foreign = dict(fspec)
    foreign["decode"] = "gamma22"
    ok_c, detail, _ = fc.check_flash(
        str(stim["hard"]), foreign, fps=30.0)
    expect("B16-F7v check_flash fails closed on a "
           "foreign decode dict", not ok_c
           and "decode" in detail, detail)


# ================================================================
# T — presentation-timeline proof (re-check B1/B2/B5,
#     C1, E2, D4; شورا Q6 HRD leg)
# ================================================================
_ENC1080 = ["-c:v", "libx264", "-profile:v", "high",
            "-level", "4.0", "-pix_fmt", "yuv420p",
            "-r", "30", "-b:v", "12M",
            "-x264-params",
            "colorprim=bt709:transfer=bt709:"
            "colormatrix=bt709",
            "-c:a", "aac", "-profile:a", "aac_low",
            "-ar", "48000", "-ac", "1", "-b:a", "256k",
            "-use_editlist", "0"]


def _honest_file(td, name, seconds=2, voff=0.0,
                 aoff=0.0, extra=None):
    """A media-contract-clean 1080p file (the spec's
    encode shape), optionally with a stream start
    offset or an extra stream."""
    dest = td / name
    if dest.exists():
        return dest
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "lavfi", "-i",
           f"testsrc2=s=1920x1080:r=30:d={seconds}",
           "-f", "lavfi", "-i",
           f"anoisesrc=color=white:sample_rate=48000:"
           f"d={seconds}:amplitude=0.4"]
    maps = ["-map", "0:v", "-map", "1:a"]
    if extra == "subtitle":
        srt = td / (name + ".srt")
        srt.write_text("1\n00:00:00,000 --> "
                       "00:00:01,000\nx\n")
        cmd += ["-f", "srt", "-i", str(srt)]
        maps += ["-map", "2:s"]
    cmd += maps + list(_ENC1080)
    if extra == "subtitle":
        cmd += ["-c:s", "mov_text"]
    if voff:
        cmd += ["-output_ts_offset", str(voff)]
    cmd += ["-t", str(seconds), "-movflags",
            "+faststart", str(dest)]
    r = run(cmd)
    assert r.returncode == 0, r.stderr[-500:]
    if aoff:
        vonly = td / (name + ".v.mp4")
        aonly = td / (name + ".a.mp4")
        tmp = td / (name + ".off.mp4")
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-i", str(dest), "-map", "0:v",
                 "-c", "copy", str(vonly)])
        assert r.returncode == 0, r.stderr[-500:]
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-i", str(dest), "-map", "0:a",
                 "-c", "copy", "-output_ts_offset",
                 str(aoff), str(aonly)])
        assert r.returncode == 0, r.stderr[-500:]
        r = run(["ffmpeg", "-y", "-v", "error", "-copyts",
                 "-i", str(vonly), "-i", str(aonly),
                 "-map", "0:v", "-map", "1:a", "-c",
                 "copy", "-movflags", "+faststart",
                 str(tmp)])
        assert r.returncode == 0, r.stderr[-500:]
        tmp.replace(dest)
    return dest


def _fg_checks(path, plan, master=None):
    r = final_gates(path, plan, master=master)
    return checks_of(r.stdout), r.stdout


def _wav(td, name, samples):
    import wave as _wave
    dest = td / name
    with _wave.open(str(dest), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(48000)
        w.writeframes(samples.astype("int16").tobytes())
    return dest


def _noise_master(td, name, seconds=20, seed=7):
    import numpy as np
    rng = np.random.default_rng(seed)
    s = (rng.standard_normal(seconds * 48000) * 6000)
    beep = (np.sin(2 * np.pi * 1000
                   * np.arange(2400) / 48000) * 9000)
    for t in (2.0, 7.0, 12.0, 17.0):
        i = int(t * 48000)
        s[i:i + 2400] += beep
    return _wav(td, name, s.astype("int16")), s


def _av_file(td, name, audio_wav, seconds=20):
    dest = td / name
    if dest.exists():
        return dest
    r = run(["ffmpeg", "-y", "-v", "error",
             "-f", "lavfi", "-i",
             f"color=c=blue:s=320x240:r=30:d={seconds}",
             "-i", str(audio_wav), "-map", "0:v",
             "-map", "1:a", "-c:v", "libx264",
             "-pix_fmt", "yuv420p", "-c:a", "aac",
             "-ar", "48000", "-ac", "1", str(dest)])
    assert r.returncode == 0, r.stderr[-500:]
    return dest


def section_t(td):
    import numpy as np
    rc = load_module("render_chunks_b16t",
                     TOOLS / "render_chunks.py")
    # The honest control is the REAL assembly's own
    # product at the deliverable shape (1080p, the
    # spec's encode pin, a 2 s master): if the
    # pipeline's own output cannot pass the media
    # leg, the leg is wrong, not the file.
    asm_dir = td / "asm-honest"
    asm_dir.mkdir(exist_ok=True)
    hsegs, hjoined = [], {}
    for sid in ("h1", "h2"):
        sp = td / f"t-hseg-{sid}.mp4"
        if not sp.exists():
            r = run(["ffmpeg", "-y", "-v", "error",
                     "-f", "lavfi", "-i",
                     "testsrc2=s=1920x1080:r=30:d=1",
                     "-c:v", "libx264", "-profile:v",
                     "high", "-level", "4.0",
                     "-pix_fmt", "yuv420p", "-b:v",
                     "12M", "-x264-params",
                     "colorprim=bt709:transfer=bt709:"
                     "colormatrix=bt709", str(sp)])
            assert r.returncode == 0, r.stderr[-300:]
        hsegs.append({"id": sid, "frames": 30})
        hjoined[sid] = sp
    hm = _wav(td, "t-honest-master.wav",
              (np.random.default_rng(13)
               .standard_normal(2 * 48000) * 5000)
              .astype("int16"))
    hentries = rc.assemble_final(asm_dir, hsegs,
                                 hjoined, hm, None,
                                 fps=30)
    honest_asm = asm_dir / "final.mp4"
    expect("B16-T0 the real assembly of honest "
           "1080p segments reports no FAIL entry",
           not [e for e in hentries
                if e["outcome"] == "FAIL"],
           str(hentries))
    # ---- T1 (B1): stream start offset.
    f_off = _honest_file(td, "t-voff.mp4", voff=0.066667)
    ch, _ = _fg_checks(f_off, 60)
    expect("B16-T1 video start offset 66.7 ms FAILs "
           "the gate (media/start leg)",
           ch.get("media") == "FAIL", str(ch))
    f_aoff = _honest_file(td, "t-aoff.mp4", aoff=0.08)
    ch, _ = _fg_checks(f_aoff, 60)
    expect("B16-T1v audio start offset 80 ms FAILs "
           "(variant side)", ch.get("media") == "FAIL",
           str(ch))
    ch, _ = _fg_checks(honest_asm, 60)
    expect("B16-T1c the assembled honest file "
           "PASSes the media leg",
           ch.get("media") == "PASS", str(ch))
    f_ok = honest_asm

    # ---- T2 (B2): duplicate moov.
    data = bytearray(f_ok.read_bytes())
    moov = None
    pos = 0
    while pos < len(data):
        size, typ = struct.unpack(
            ">I4s", data[pos:pos + 8])
        if size == 1:
            size = struct.unpack(
                ">Q", data[pos + 8:pos + 16])[0]
        if typ == b"moov":
            moov = bytes(data[pos:pos + size])
            break
        pos += size
    assert moov is not None
    dup = td / "t-dupmoov.mp4"
    dup.write_bytes(bytes(data) + moov)
    ch, _ = _fg_checks(dup, 60)
    expect("B16-T2 a second top-level moov FAILs",
           ch.get("media") == "FAIL", str(ch))
    # variant: an EMPTY moov placed before the real
    # one (faststart decoy).
    decoy = td / "t-decoymoov.mp4"
    empty_moov = struct.pack(">I4s", 8, b"moov")
    decoy.write_bytes(_splice_first_moov(
        bytes(data), empty_moov, moov))
    ch, _ = _fg_checks(decoy, 60)
    expect("B16-T2v empty decoy moov before the real "
           "one FAILs", ch.get("media") == "FAIL",
           str(ch))

    # ---- T3 (B5): extra stream.
    f_sub = _honest_file(td, "t-sub.mp4",
                         extra="subtitle")
    ch, _ = _fg_checks(f_sub, 60)
    expect("B16-T3 an extra subtitle stream FAILs "
           "the stream contract",
           ch.get("media") == "FAIL", str(ch))

    # ---- T4 (C1): tiled sync windows.
    master_wav, master = _noise_master(td, "t-master"
                                       ".wav")
    honest = _av_file(td, "t-sync-honest.mp4",
                      master_wav)
    ch, _ = _fg_checks(honest, 600, master=master_wav)
    expect("B16-T4c honest assembly PASSes "
           "sync_offset", ch.get("sync_offset") == "PASS",
           str(ch))
    # shift confined to the [10,15) window — between
    # the old sampler's 50% and 90% windows.
    shifted = master.copy()
    seg = master[489600:729600]
    shifted[480000:720000] = seg
    sh_wav = _wav(td, "t-shifted.wav",
                  shifted.astype("int16"))
    f_sh = _av_file(td, "t-sync-shift.mp4", sh_wav)
    ch, _ = _fg_checks(f_sh, 600, master=master_wav)
    expect("B16-T4 a 0.2 s shift inside one tiled "
           "window FAILs sync_offset",
           ch.get("sync_offset") == "FAIL", str(ch))
    # variant: the shift in the FIRST window.
    shifted0 = master.copy()
    shifted0[0:240000] = master[9600:249600]
    sh0_wav = _wav(td, "t-shifted0.wav",
                   shifted0.astype("int16"))
    f_sh0 = _av_file(td, "t-sync-shift0.mp4", sh0_wav)
    ch, _ = _fg_checks(f_sh0, 600, master=master_wav)
    expect("B16-T4v a 0.2 s shift in the first "
           "window FAILs", ch.get("sync_offset") == "FAIL",
           str(ch))
    # silent-window cross-checks.
    muted = master.copy()
    muted[int(5 * 48000):int(10 * 48000)] = 0
    mu_wav = _wav(td, "t-muted.wav", muted.astype("int16"))
    f_mu = _av_file(td, "t-sync-muted.mp4", mu_wav)
    ch, _ = _fg_checks(f_mu, 600, master=master_wav)
    expect("B16-T4s a window muted in the final "
           "FAILs (master has audio there)",
           ch.get("sync_offset") == "FAIL", str(ch))
    added = master.copy()
    added[int(5 * 48000):int(10 * 48000)] += (
        np.random.default_rng(3).standard_normal(
            5 * 48000) * 6000).astype("int16")
    quiet_master = master.copy()
    quiet_master[int(5 * 48000):int(10 * 48000)] = 0
    qm_wav = _wav(td, "t-qmaster.wav",
                  quiet_master.astype("int16"))
    ad_wav = _wav(td, "t-added.wav", added.astype("int16"))
    f_ad = _av_file(td, "t-sync-added.mp4", ad_wav)
    ch, _ = _fg_checks(f_ad, 600, master=qm_wav)
    expect("B16-T4sv audio added where the master "
           "is silent FAILs",
           ch.get("sync_offset") == "FAIL", str(ch))

    # ---- T5 (E2): the stts construction, literal
    # (first frame) + variant (middle frame).
    for label, which in (("first", 0), ("mid", 40)):
        f_stts = _stts_file(td, f"t-stts-{label}.mp4",
                            which)
        ch, out = _fg_checks(f_stts, 120,
                             master=td / "t-e2-master.wav")
        expect(f"B16-T5 stts-inflated {label} frame "
               "FAILs sync_offset (decoded vs "
               "presentation timelines disagree)",
               ch.get("sync_offset") == "FAIL", str(ch))

    # ---- T6 (D4): the bake refuses a master whose
    # presented length is off the plan.
    work = td / "bake-work"
    work.mkdir(exist_ok=True)
    m12 = _wav(td, "t-bake12.wav",
               (np.random.default_rng(5)
                .standard_normal(12 * 48000) * 5000)
               .astype("int16"))
    baked, detail = rc.bake_master_audio(
        m12, 12 * 48000, work)
    expect("B16-T6c exact-length master bakes",
           baked is not None, detail)
    baked, detail = rc.bake_master_audio(
        m12, int(12.328 * 48000), work)
    expect("B16-T6 master 0.328 s SHORT of the plan "
           "is refused (no silent silence-pad)",
           baked is None and "refusing" in detail,
           detail)
    baked, detail = rc.bake_master_audio(
        m12, int(11.6 * 48000), work)
    expect("B16-T6v master 0.4 s OVER the plan is "
           "refused (no silent cut)",
           baked is None and "refusing" in detail,
           detail)
    baked, detail = rc.bake_master_audio(
        m12, int(12.1 * 48000), work)
    expect("B16-T6c2 master 0.1 s short (inside "
           "tolerance) still bakes",
           baked is not None, detail)

    # ---- T7 (B1 end-to-end): the real assembly
    # emits a zero-offset file from offset segments.
    out_dir = td / "asm-out"
    out_dir.mkdir(exist_ok=True)
    segs = []
    joined = {}
    for i, sid in enumerate(("s1", "s2")):
        sp = td / f"t-seg-{sid}.mp4"
        if not sp.exists():
            r = run(["ffmpeg", "-y", "-v", "error",
                     "-f", "lavfi", "-i",
                     "testsrc2=s=1920x1080:r=30:d=1",
                     "-c:v", "libx264", "-profile:v",
                     "high", "-level", "4.0",
                     "-pix_fmt", "yuv420p", "-b:v",
                     "12M", "-x264-params",
                     "colorprim=bt709:transfer=bt709:"
                     "colormatrix=bt709", str(sp)])
            assert r.returncode == 0, r.stderr[-300:]
            # the segment's own start_time reads 0
            # (its edit list masks the encoder delay
            # until the assembly strips it); the
            # offset materialises in the stripped
            # video. The fixture's non-vacuity is
            # asserted on the assembly's own record:
            # the container entry must report the
            # re-time fired (B16-T7 below).
        segs.append({"id": sid, "frames": 30})
        joined[sid] = sp
    m2 = _wav(td, "t-asm-master.wav",
              (np.random.default_rng(11)
               .standard_normal(2 * 48000) * 5000)
              .astype("int16"))
    entries = rc.assemble_final(out_dir, segs, joined,
                                m2, None, fps=30)
    fails = [e for e in entries
             if e["outcome"] == "FAIL"]
    expect("B16-T7 the real assembly of offset "
           "segments reports no FAIL entry",
           not fails, str(fails))
    expect("B16-T7f the assembly's re-time actually "
           "fired (the fixture is not vacuous)",
           any("re-timed to zero" in e["detail"]
               for e in entries), str(entries))
    final = out_dir / "final.mp4"
    if final.exists():
        r = run(["ffprobe", "-v", "error",
                 "-show_entries", "stream=start_time",
                 "-of", "csv=p=0", str(final)])
        starts = sorted(float(x) for x in
                        r.stdout.split())
        expect("B16-T7v the assembled file's streams "
               "both start at 0",
               len(starts) == 2
               and all(abs(s) <= 0.001 for s in starts),
               str(starts))

    # ---- T9 (Hark re-attack, addendum item 2):
    # the exact construction — a 600 s final whose
    # audio is substituted with different content
    # over [40 s, 270 s) (230 s, 38%), BETWEEN the
    # old sampler's three windows (centres 30/300/
    # 450 s). The old form read +0.0000 s everywhere
    # and PASSed; the tiling must FAIL it. Driven
    # through the module seam (the CLI's other legs
    # would only add minutes of decode).
    fg = load_module("final_gates_b16t",
                     TOOLS / "final_gates.py")
    big_master_wav, big_master = _noise_master(
        td, "t-big-master.wav", seconds=600, seed=21)
    sub = big_master.copy()
    rng2 = np.random.default_rng(99)
    sub[int(40 * 48000):int(270 * 48000)] = (
        rng2.standard_normal(230 * 48000) * 6000
        ).astype("int16")
    sub_wav = _wav(td, "t-big-sub.wav",
                   sub.astype("int16"))
    big_sub = td / "t-big-sub.mp4"
    if not big_sub.exists():
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=blue:s=160x90:r=30:d=600",
                 "-i", str(sub_wav), "-map", "0:v",
                 "-map", "1:a", "-c:v", "libx264",
                 "-preset", "ultrafast", "-pix_fmt",
                 "yuv420p", "-c:a", "aac", "-ar",
                 "48000", "-ac", "1", str(big_sub)])
        assert r.returncode == 0, r.stderr[-500:]
    fails9, _ = fg.sync_offset_check(
        str(big_sub), str(big_master_wav), 0.05)
    expect("B16-T9 Hark's 600 s substitution "
           "(230 s replaced between the old "
           "windows) FAILs the tiled sync check",
           len(fails9) > 0, str(fails9[:2]))
    big_honest = td / "t-big-honest.mp4"
    if not big_honest.exists():
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=blue:s=160x90:r=30:d=600",
                 "-i", str(big_master_wav),
                 "-map", "0:v", "-map", "1:a",
                 "-c:v", "libx264", "-preset",
                 "ultrafast", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-ar", "48000",
                 "-ac", "1", str(big_honest)])
        assert r.returncode == 0, r.stderr[-500:]
    fails9c, _ = fg.sync_offset_check(
        str(big_honest), str(big_master_wav), 0.05)
    expect("B16-T9c the honest 600 s pair PASSes "
           "the tiled sync check (no false fire "
           "over 120 windows)",
           fails9c == [], str(fails9c[:2]))

    # ---- T8 (Q6): the HRD leg binds signalled
    # values.
    over = td / "t-hrd-over.mp4"
    if not over.exists():
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=red:s=1920x1080:r=30:d=1",
                 "-f", "lavfi", "-i",
                 "sine=frequency=440:sample_rate=48000:d=1",
                 "-map", "0:v", "-map", "1:a",
                 "-c:v", "libx264", "-profile:v", "high",
                 "-level", "4.0", "-pix_fmt", "yuv420p",
                 "-b:v", "12M", "-maxrate", "40M",
                 "-bufsize", "40M", "-x264-params",
                 "nal-hrd=vbr", "-c:a", "aac",
                 "-profile:a", "aac_low", "-ar", "48000",
                 "-ac", "1", "-b:a", "256k",
                 "-movflags", "+faststart", str(over)])
        assert r.returncode == 0, r.stderr[-500:]
    ch, _ = _fg_checks(over, 30)
    expect("B16-T8 SPS HRD signalling 40 Mbit/s "
           "FAILs the media leg (pin is 25)",
           ch.get("media") == "FAIL", str(ch))


def _splice_first_moov(data, empty_moov, real_moov):
    """ftyp + empty moov + (file minus its moov) +
    real moov — the B2 decoy construction."""
    pos = 0
    spans = []
    while pos < len(data):
        size, typ = struct.unpack(">I4s",
                                  data[pos:pos + 8])
        if size == 1:
            size = struct.unpack(
                ">Q", data[pos + 8:pos + 16])[0]
        spans.append((typ, pos, size))
        pos += size
    ftyp = next(data[p:p + s] for t, p, s in spans
                if t == b"ftyp")
    rest = b"".join(data[p:p + s] for t, p, s in spans
                    if t not in (b"ftyp", b"moov"))
    return ftyp + empty_moov + rest + real_moov


def _stts_file(td, name, entry_idx):
    """The verify-e E2 construction: a 4 s file
    (beep at 2.000 s) whose audio stts declares one
    frame 125 ms longer; the samples are the master
    minus its last 125 ms. Writes t-e2-master.wav
    once. entry_idx 0 = first frame (literal);
    40 = a middle frame (variant). The moov subtree
    is re-serialised with recomputed sizes (moov is
    the last box; stco targets sit in mdat before
    it and do not move)."""
    import numpy as np
    sr = 48000
    master_wav = td / "t-e2-master.wav"
    if not master_wav.exists():
        rng = np.random.default_rng(7)
        bed = (rng.standard_normal(4 * sr) * 1500)
        beep = (np.sin(2 * np.pi * 1000
                       * np.arange(2400) / sr) * 12000)
        bed[96000:96000 + 2400] += beep
        master = np.clip(bed, -32768, 32767)
        _wav(td, "t-e2-master.wav",
             master.astype("int16"))
        _wav(td, "t-e2-content.wav",
             master[:-6000].astype("int16"))
    dest = td / name
    if dest.exists():
        return dest
    raw = td / (name + ".raw.mp4")
    r = run(["ffmpeg", "-y", "-v", "error",
             "-f", "lavfi", "-i",
             "testsrc2=s=320x240:r=30:d=4",
             "-i", str(td / "t-e2-content.wav"),
             "-map", "0:v", "-map", "1:a", "-c:v",
             "libx264", "-pix_fmt", "yuv420p", "-c:a",
             "aac", "-ar", "48000", "-ac", "1",
             str(raw)])
    assert r.returncode == 0, r.stderr[-500:]
    data = raw.read_bytes()
    CONTAINERS = {b"moov", b"trak", b"mdia", b"minf",
                  b"stbl", b"edts"}

    def parse(buf, start, end):
        out = []
        pos = start
        while pos + 8 <= end:
            size, typ = struct.unpack(
                ">I4s", buf[pos:pos + 8])
            hdr = 8
            if size == 1:
                size = struct.unpack(
                    ">Q", buf[pos + 8:pos + 16])[0]
                hdr = 16
            elif size == 0:
                size = end - pos
            out.append((typ, hdr,
                        buf[pos + hdr:pos + size]))
            pos += size
        return out

    def serialise(nodes):
        out = b""
        for typ, hdr, payload in nodes:
            out += struct.pack(">I4s", 8 + len(payload),
                               typ) + payload
        return out

    def rebuild(nodes, path):
        out = []
        for typ, hdr, payload in nodes:
            if path and typ == path[0]:
                payload = rebuild(
                    parse(payload, 0, len(payload)),
                    path[1:])
                out.append((typ, hdr,
                            serialise(payload)))
            elif not path and typ == b"stts":
                out.append((typ, hdr,
                            _inflated_stts(payload)))
            elif typ in CONTAINERS:
                out.append((typ, hdr, serialise(
                    rebuild(parse(payload, 0,
                                  len(payload)), path))))
            else:
                out.append((typ, hdr, payload))
        return out

    def _inflated_stts(payload):
        count = struct.unpack(
            ">I", payload[4:8])[0]
        flat = []
        off = 8
        for _ in range(count):
            c, d = struct.unpack(
                ">II", payload[off:off + 8])
            flat.extend([d] * c)
            off += 8
        assert 0 <= entry_idx < len(flat)
        flat[entry_idx] += 6000  # +125 ms at 48 kHz
        entries = []
        for d in flat:
            if entries and entries[-1][1] == d:
                entries[-1][0] += 1
            else:
                entries.append([1, d])
        body = struct.pack(">II", 0, len(entries))
        for c, d in entries:
            body += struct.pack(">II", c, d)
        return body

    # pick the SOUND trak: descend moov's traks,
    # checking each mdia's hdlr handler type.
    top = parse(data, 0, len(data))
    new_top = []
    for typ, hdr, payload in top:
        if typ != b"moov":
            new_top.append((typ, hdr, payload))
            continue
        traks = parse(payload, 0, len(payload))
        new_traks = []
        for ttyp, thdr, tpayload in traks:
            if ttyp != b"trak":
                new_traks.append((ttyp, thdr, tpayload))
                continue
            is_sound = False
            for mtyp, mhdr, mpayload in parse(
                    tpayload, 0, len(tpayload)):
                if mtyp == b"mdia":
                    for htyp, hhdr, hpayload in parse(
                            mpayload, 0, len(mpayload)):
                        if htyp == b"hdlr" and \
                                hpayload[8:12] == b"soun":
                            is_sound = True
            if is_sound:
                new_traks.append((ttyp, thdr, serialise(
                    rebuild(parse(tpayload, 0,
                                  len(tpayload)), []))))
            else:
                new_traks.append((ttyp, thdr, tpayload))
        new_top.append((typ, hdr, serialise(new_traks)))
    dest.write_bytes(serialise(new_top))
    return dest


def main():
    td = Path(tempfile.mkdtemp(prefix="b16-"))
    print(f"scratch: {td}")
    section_p(td)
    section_f(td)
    section_t(td)
    print()
    if FAILURES:
        print(f"BATCH16: {len(FAILURES)} FAILURE(S): "
              + ", ".join(FAILURES))
        return 1
    print("BATCH16 (sections built so far): ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
