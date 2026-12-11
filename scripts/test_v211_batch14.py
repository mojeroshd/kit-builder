#!/usr/bin/env python3
"""v2.11 Batch 14 — the red-team fix batch: flash regions,
roll-up integrity, spec/doc honesty, final_gates
hardenings, spec threading.

Fixtures drive the real tools end-to-end (the Batch 8
rule): flash_check (module seam + final_gates CLI),
run_rollup.py, final_gates.py, still_preflight.py
(py3.13 vehicle), small_speaker_check.py,
pixel_oracle.py. The flash constructions are the
red-team verifier's exact repro clips
(runtime/v211-redteam-verify/flash_gen.py); the
roll-up sets are the verifier's record sets.

Run: python3 scripts/test_v211_batch14.py
Exit 0 = all fixtures pass.
"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
SRC = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"
SPEC_PATH = SRC / "deliverable-spec.json"
FAILURES = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def run(args, **kw):
    return subprocess.run(args, capture_output=True, text=True,
                          **kw)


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


# ----------------------------------------------------------------
# A — flash constructions (the verifier's clips, 320x180,
# 30 fps, 3 s, crf-0; flash_check decodes at 160x90).
# ----------------------------------------------------------------
import numpy as np  # noqa: E402

FW, FH, FFPS, FN = 320, 180, 30, 90


def _solid(rgb):
    f = np.zeros((FH, FW, 3), np.uint8)
    f[:, :] = rgb
    return f


def _phase(i, period):
    return (i // period) % 2


def _encode_clip(dest, frames):
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}",
         "-r", str(FFPS), "-i", "-", "-c:v", "libx264",
         "-crf", "0", "-pix_fmt", "yuv420p", str(dest)],
        input=np.stack(frames).tobytes())
    assert p.returncode == 0, dest
    return dest


def flash_clips(td):
    clips = {}
    frames = []
    for i in range(FN):
        f = np.zeros((FH, FW, 3), np.uint8)
        if _phase(i, 2) == 0:
            f[:, :FW // 2] = 255
        else:
            f[:, FW // 2:] = 255
        frames.append(f)
    clips["counterphase"] = _encode_clip(
        Path(td) / "a_counterphase.mp4", frames)
    rw = int(FW * 0.6)
    x0 = (FW - rw) // 2
    frames = []
    for i in range(FN):
        f = _solid((76, 76, 76))
        if _phase(i, 2) == 0:
            f[:, x0:x0 + rw] = (255, 0, 0)
        frames.append(f)
    clips["red60"] = _encode_clip(Path(td) / "b_red60.mp4",
                                  frames)
    bw = int(FW * 0.30)
    frames = []
    for i in range(FN):
        f = _solid((128, 128, 128))
        f[:, :bw] = (40, 40, 40) if _phase(i, 2) == 0 \
            else (120, 120, 120)
        frames.append(f)
    clips["dilute30"] = _encode_clip(
        Path(td) / "c1_dilute30.mp4", frames)
    # the verifier's compensated masking construction
    # (c2b): white roundtrips to 253, so the dark value
    # is 70 and the inset 25.625% — decoded darker mean
    # lands above the 204 ceiling in the OLD form.
    iw = int(FW * 0.25625)
    frames = []
    for i in range(FN):
        f = _solid((255, 255, 255))
        f[:, :iw] = (70, 70, 70) if _phase(i, 2) == 0 \
            else (255, 255, 255)
        frames.append(f)
    clips["mask26"] = _encode_clip(Path(td) / "c2b_mask26.mp4",
                                   frames)
    clips["darkred"] = _encode_clip(
        Path(td) / "d1_darkred.mp4",
        [_solid((10, 1, 1)) if _phase(i, 3) == 0
         else _solid((10, 2, 2)) for i in range(FN)])
    clips["darkpulse"] = _encode_clip(
        Path(td) / "d2_darkpulse.mp4",
        [_solid((0, 0, 0)) if _phase(i, 3) == 0
         else _solid((30, 30, 30)) for i in range(FN)])
    clips["strobe"] = _encode_clip(
        Path(td) / "e1_strobe.mp4",
        [_solid((0, 0, 0)) if _phase(i, 2) == 0
         else _solid((255, 255, 255)) for i in range(FN)])
    clips["static"] = _encode_clip(
        Path(td) / "e2_static.mp4",
        [_solid((128, 128, 128))] * FN)
    clips["bright210"] = _encode_clip(
        Path(td) / "f_bright210.mp4",
        [_solid((210, 210, 210)) if _phase(i, 2) == 0
         else _solid((255, 255, 255)) for i in range(FN)])
    # grain: a fixed textured scene + small per-frame
    # noise (the batch-13 §3.3 grain shape, at clip
    # scale).
    # Segment C adjudication (B17-5 interaction): the
    # base is a SCENE-shaped texture (smooth gradient
    # field). The original per-pixel white-noise base
    # is, under the whole-frame checker, genuinely a
    # near-full-frame rapid change on ~98% of tiles —
    # the checker is right about it, and it is not
    # what "grain on a scene" means. Verified
    # standalone (runtime/b17c/a9-repro*.py): the
    # white-noise base FAILs with 31 flashes counted;
    # this scene base with the SAME sigma-6 grain
    # PASSes. The subject — grain must not false-fire
    # the flash gate — is unchanged.
    rng = np.random.default_rng(11)
    yy, xx = np.mgrid[0:FH, 0:FW]
    base1 = (90 + 60 * np.sin(xx / 300.0)
             + 40 * np.cos(yy / 200.0)
             + 30 * np.sin((xx + yy) / 90.0))
    base1 = np.clip(base1, 0, 255).astype(np.uint8)
    base = np.stack([base1, (base1 * 0.92).astype(np.uint8),
                     (base1 * 0.85).astype(np.uint8)],
                    axis=-1)
    frames = []
    for i in range(FN):
        nz = rng.normal(0, 6, (FH, FW, 3))
        frames.append(np.clip(base.astype(float) + nz, 0,
                              255).astype(np.uint8))
    clips["grain"] = _encode_clip(Path(td) / "g_grain.mp4",
                                  frames)
    # Hark H6: triplets of one-frame flashes every 17
    # frames = 6 flashes in 0.77 s. The Batch 13 run
    # form (a run of 4 with ALL gaps < 334 ms) passes
    # it — one gap inside the burst reaches the
    # separation and excuses the whole run.
    h6_frames = [
        _solid((255, 255, 255)) if i in (1, 4, 7, 18, 21, 24)
        else _solid((110, 110, 110)) for i in range(FN)]
    clips["h6_triplets"] = _encode_clip(
        Path(td) / "h6_triplets.mp4", h6_frames)
    return clips


def b14_a(td):
    fc = load_module("flash_check_b14", TOOLS / "flash_check.py")
    fspec = json.loads(SPEC_PATH.read_text())["flash"]
    clips = flash_clips(td)

    def ok(name):
        return fc.check_flash(str(clips[name]), fspec,
                              fps=30.0)[0]

    expect("B14-A1 counter-phase halves FAIL the flash "
           "check", not ok("counterphase"))
    expect("B14-A2 60%-area saturated red FAILs",
           not ok("red60"))
    expect("B14-A3 30%-area dilution FAILs",
           not ok("dilute30"))
    expect("B14-A4 bright-surround masking FAILs",
           not ok("mask26"))
    expect("B14-A5 dark-red 1-LSB flicker PASSes",
           ok("darkred"))
    expect("B14-A6 dark-grey pulse PASSes", ok("darkpulse"))
    expect("B14-A7 control: full-frame strobe FAILs",
           not ok("strobe"))
    expect("B14-A8 control: static grey PASSes",
           ok("static"))
    expect("B14-A9 grain PASSes", ok("grain"))
    expect("B14-A10 bright 210<->255 strobe FAILs "
           "(CE-B14-2, linear-space adjudication)",
           not ok("bright210"))
    expect("B14-A12 Hark H6: triplet bursts (6 flashes "
           "in 0.77 s) FAIL", not ok("h6_triplets"))
    return clips


# ----------------------------------------------------------------
# 1080p masters in the Batch 13 recipe (shared by A11/D).
# ----------------------------------------------------------------
def encode_master_1080(dest, kind, gain_db, interlaced=False):
    """The B13-2/B13-4 recipe: setparams colour trio,
    pink-noise audio generated short by the measured
    recipe constant (0.0213 s under the Batch 17
    FIX-20 two-pass shape — see
    test_v211_batch13.encode_master), alimiter 0.75,
    faststart, edit list suppressed."""
    rng = np.random.default_rng(7)
    frames = []
    for i in range(90):
        if kind == "counterphase":
            v_hi = 243 + int(rng.integers(-10, 11))
            v_lo = 8 + int(rng.integers(-8, 9))
            f = np.zeros((1080, 1920, 3), np.uint8)
            if (i // 2) % 2 == 0:
                f[:, :960] = v_hi
                f[:, 960:] = v_lo
            else:
                f[:, :960] = v_lo
                f[:, 960:] = v_hi
            nz = (rng.random((1080, 1920, 1)) * 24
                  ).astype(np.uint8)
            f = np.clip(f.astype(int) + nz - 12, 0,
                        255).astype(np.uint8)
        else:  # noise
            f = (rng.random((1080, 1920, 3)) * 255
                 ).astype(np.uint8)
        frames.append(f)
    vid = Path(str(dest) + ".vid.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1920x1080", "-r", "30", "-i", "-",
           "-vf", "setparams=color_primaries=bt709:"
                  "color_trc=bt709:colorspace=bt709",
           "-c:v", "libx264", "-profile:v", "high",
           "-level", "4.0", "-pix_fmt", "yuv420p",
           "-bf", "0",
           "-b:v", "8M", "-maxrate", "25M",
           "-bufsize", "25M", "-preset", "veryfast"]
    if interlaced:
        cmd += ["-flags", "+ilme+ildct",
                "-x264opts", "interlaced=1"]
    cmd += ["-video_track_timescale", "90000", str(vid)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode()
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"encode failed: {err[-400:]}")
    aud = Path(str(dest) + ".aud.m4a")
    r = run(["ffmpeg", "-v", "error", "-y",
             "-f", "lavfi", "-i",
             "anoisesrc=color=pink:sample_rate=48000:"
             "duration=2.9787",
             "-af", f"volume={gain_db}dB,"
                    "alimiter=limit=0.75:level=false",
             "-c:a", "aac", "-profile:a", "aac_low",
             "-b:a", "256k", "-ar", "48000", "-ac", "1",
             "-use_editlist", "0", str(aud)])
    if r.returncode != 0:
        raise RuntimeError(
            f"audio encode failed: {r.stderr[-400:]}")
    r = run(["ffmpeg", "-v", "error", "-y",
             "-i", str(vid), "-i", str(aud),
             "-map", "0:v", "-map", "1:a", "-c", "copy",
             "-movflags", "+faststart",
             "-use_editlist", "0", str(dest)])
    if r.returncode != 0:
        raise RuntimeError(
            f"remux failed: {r.stderr[-400:]}")
    vid.unlink(missing_ok=True)
    aud.unlink(missing_ok=True)
    return dest


def loudnorm_measure(path):
    r = run(["ffmpeg", "-v", "info", "-i", str(path), "-af",
             "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}",
                  r.stderr, re.S)
    j = json.loads(m.group(0))
    return float(j["input_i"]), float(j["input_tp"])


def final_gates(path, plan_frames, spec=None):
    cmd = [sys.executable, str(TOOLS / "final_gates.py"),
           str(path), "--plan-frames", str(plan_frames)]
    if spec is not None:
        cmd += ["--spec", str(spec)]
    return run(cmd)


def b14_a11_d(td):
    # calibrate once on a noise probe, as B13-2 does.
    probe = Path(td) / "probe1080.mp4"
    encode_master_1080(probe, "noise", -23.0)
    lufs, _tp = loudnorm_measure(probe)
    gain = -23.0 + (-15.0 - lufs)
    master = Path(td) / "conforming.mp4"
    encode_master_1080(master, "noise", gain)
    r = final_gates(master, 90)
    expect("B14-D0 conforming master PASSes final_gates",
           r.returncode == 0, r.stdout[-300:])
    # D2: the spec hash is printed, shipped + mutated.
    h = hashlib.sha256(SPEC_PATH.read_bytes()).hexdigest()
    expect("B14-D2 final_gates prints the shipped spec's "
           "sha256", f"spec_sha256={h}" in r.stdout,
           r.stdout[:300])
    # B17-4 migration: the override mutation moves a
    # surviving key (the loudness group left the spec;
    # the subject is the printed hash + the bind).
    # The bitrate floor cannot carry it any more: a
    # floor above the shipped ceiling refuses at
    # LOAD under the B17-4 cross-field rule (ceiling
    # must sit inside [floor, maxrate]), before any
    # hash prints. The dims key keeps the shape:
    # loadable, its own hash printed, the run FAILs.
    m = mutated_spec(td, **{"media.width": 160})
    mh = hashlib.sha256(m.read_bytes()).hexdigest()
    r2 = final_gates(master, 90, spec=m)
    expect("B14-D2 a --spec override is loud (its own "
           "hash printed)", f"spec_sha256={mh}" in r2.stdout
           and r2.returncode == 1, r2.stdout[:300])
    # D1: the interlaced variant is refused by media,
    # naming field_order.
    il = Path(td) / "interlaced.mp4"
    encode_master_1080(il, "noise", gain, interlaced=True)
    r = final_gates(il, 90)
    expect("B14-D1 interlaced master FAILs media naming "
           "field_order", r.returncode == 1
           and "media=FAIL" in r.stdout
           and "field_order" in r.stdout,
           r.stdout[-400:])
    # A11: a 1080p counter-phase master is flagged by
    # the flash check — and only by it. Flash is
    # ADVISORY/report-only (owner ruling 2026-11-30):
    # the verdict and detail print, the gate PASSes.
    cp = Path(td) / "counterphase1080.mp4"
    encode_master_1080(cp, "counterphase", gain)
    r = final_gates(cp, 90)
    checks_line = next((l for l in r.stdout.splitlines()
                        if l.startswith("checks:")), "")
    expect("B14-A11 final_gates reports the counter-phase "
           "master flash=ADVISORY-FAIL and does not block",
           r.returncode == 0
           and "flash=ADVISORY-FAIL" in checks_line
           and "media=PASS" in checks_line
           and "ADVISORY (owner ruling 2026-11-30"
           in r.stdout
           and "FINAL GATES PASS" in r.stdout,
           r.stdout[-400:])
    # D4 (Hark H8): a spec with media.faststart
    # DELETED must fail the load closed, naming the
    # key — never silently drop the faststart leg.
    doc = json.loads(SPEC_PATH.read_text())
    del doc["media"]["faststart"]
    nofs = Path(td) / "spec-no-faststart.json"
    nofs.write_text(json.dumps(doc))
    r = final_gates(master, 90, spec=nofs)
    expect("B14-D4 spec with media.faststart deleted "
           "FAILs final_gates closed, naming the key",
           r.returncode == 1 and "faststart" in r.stdout,
           r.stdout[-300:])
    # D3 (structural half): render_chunks extracts the
    # hash into the recorded gate entry.
    rc_src = (TOOLS / "render_chunks.py").read_text()
    expect("B14-D3 render_chunks records spec_sha256 from "
           "the final_gates run",
           "spec_sha256" in rc_src
           and "final_gates" in rc_src, "")


# ----------------------------------------------------------------
# B — roll-up record sets (the verifier's sets; the
# Batch 13 suite's record builder).
# ----------------------------------------------------------------
def _record(rc_mod, task_id, kind, attempt, outcome,
            cause=None, hour=None):
    started = f"2026-11-27T{hour or (13 + attempt):02d}:00:00Z"
    finished = f"2026-11-27T{hour or (13 + attempt):02d}:00:10Z"
    rec = {
        "schema": "tal-run-record", "schema_version": 1,
        "task_id": task_id, "kind": kind,
        "artifact_sha256": "a" * 64,
        "inputs_sha256": {},
        "attempt": attempt, "rerun_cause": cause,
        "ready_at": started, "started_at": started,
        "finished_at": finished, "wall_s": 10.0,
        "outcome": outcome, "phases": [],
        "host": {"route": "local", "box": None,
                 "workflow_run": None},
    }
    if kind == "join":
        rec["uninstrumented_s"] = 0.0
    canon = json.dumps(
        {"task_id": task_id, "artifact_sha256": "a" * 64,
         "started_at": started},
        sort_keys=True, separators=(",", ":")).encode()
    rec["run_id"] = hashlib.sha256(canon).hexdigest()
    rec["record_sha256"] = rc_mod.record_self_hash(rec)
    return rec


def _write_rec(td, name, rec):
    p = Path(td) / name
    p.write_text(json.dumps(rec, indent=1))
    return p


def rollup(*paths, out=None):
    cmd = [sys.executable, str(TOOLS / "run_rollup.py")]
    cmd += [str(p) for p in paths]
    if out is not None:
        cmd += ["--out", str(out)]
    return run(cmd)


def b14_b(td):
    rc_mod = load_module("render_chunks_b14",
                         TOOLS / "render_chunks.py")
    # B1: F-3.2's set — a task with no attempt-1 record.
    d = Path(td) / "b1"
    d.mkdir()
    _write_rec(d, "v1.json", _record(
        rc_mod, "e11/voice", "stage", 1, "PASS"))
    _write_rec(d, "r2.json", _record(
        rc_mod, "e11/render", "stage", 2, "FAIL",
        cause="defect"))
    _write_rec(d, "r3.json", _record(
        rc_mod, "e11/render", "stage", 3, "PASS",
        cause="defect"))
    r = rollup(d)
    expect("B14-B1 task without attempt-1 -> INCOMPLETE "
           "exit 3 naming the task", r.returncode == 3
           and "INCOMPLETE" in r.stdout
           and "e11/render" in r.stdout,
           f"rc={r.returncode} " + r.stdout[-300:])
    # B2: F-3.3's set — a PASS at attempt 2 indicted by
    # an attempt-3 defect rerun counts as escaped.
    d = Path(td) / "b2"
    d.mkdir()
    _write_rec(d, "f1.json", _record(
        rc_mod, "e11/full_render", "stage", 1, "INCOMPLETE"))
    _write_rec(d, "f2.json", _record(
        rc_mod, "e11/full_render", "stage", 2, "PASS",
        cause="defect"))
    _write_rec(d, "f3.json", _record(
        rc_mod, "e11/full_render", "stage", 3, "PASS",
        cause="defect"))
    out = Path(td) / "b2-report.json"
    r = rollup(d, out=out)
    rep = json.loads(out.read_text()) if out.exists() else {}
    ep = rep.get("episodes", {}).get("e11", {})
    expect("B14-B2 escape counts a PASS at any attempt "
           "(rate 1.000)", r.returncode == 0
           and ep.get("escaped_defects") == 1
           and abs(ep.get("escaped_defect_rate", -1)
                   - 1.0) < 1e-9,
           f"rc={r.returncode} " + json.dumps(ep)[:200])
    # B3: Xingchi's duplicate-attempt set.
    d = Path(td) / "b3"
    d.mkdir()
    a = _record(rc_mod, "e99/voice", "stage", 1, "PASS",
                hour=10)
    b = _record(rc_mod, "e99/voice", "stage", 1, "PASS",
                hour=11)
    _write_rec(d, "one.json", a)
    _write_rec(d, "two.json", b)
    r = rollup(d)
    expect("B14-B3 same (task, attempt) under distinct "
           "run_ids -> contradiction naming both",
           r.returncode == 1 and "one.json" in r.stdout
           and "two.json" in r.stdout,
           f"rc={r.returncode} " + r.stdout[-300:])
    # B4: control — fully identical duplicates validate.
    d = Path(td) / "b4"
    d.mkdir()
    _write_rec(d, "one.json", a)
    _write_rec(d, "two.json", a)
    r = rollup(d)
    expect("B14-B4 identical duplicates still validate "
           "(control)", r.returncode == 0,
           f"rc={r.returncode} " + r.stdout[-200:])


# ----------------------------------------------------------------
# C — spec/doc honesty.
# ----------------------------------------------------------------
def b14_c():
    spec = json.loads(SPEC_PATH.read_text())
    expect("B14-C1 the dead captions group has left the "
           "machine spec", "captions" not in spec)
    fg = load_module("final_gates_b14",
                     TOOLS / "final_gates.py")
    try:
        fg.load_spec(str(SPEC_PATH))
        loads = True
    except Exception:
        loads = False
    expect("B14-C1 final_gates load_spec still loads the "
           "shipped spec", loads)
    sheet = (ROOT / "docs" / "DELIVERABLE-SPEC.md"
             ).read_text()
    expect("B14-C2 the written flash row names "
           "dark_mean_max (204)", "dark_mean_max" in sheet
           and "204" in sheet)
    expect("B14-C2 the caption acceptance cell carries "
           "the verified facts", "78/87" in sheet
           and "re-measure inside the bound" not in sheet)
    expect("B14-C2 the intro claim is narrowed to the "
           "delivered file", "asserted against the "
           "DELIVERED file" in sheet)
    plan = (ROOT / "docs" / "CONTROL-PLAN.md").read_text()
    m = re.search(r"```json\s*\n(\{.*?\})\s*\n```",
                  plan, re.S)
    mapping = json.loads(m.group(1)) if m else {}
    ts = " ".join(mapping.get("tool:text_scan", []))
    expect("B14-C3 text_scan's disposition no longer "
           "names a spec section", "DELIVERABLE-SPEC"
           not in ts, ts)
    expect("B14-C3 text_scan maps to the plan's own "
           "triage row T1", mapping.get("tool:text_scan")
           == ["T1"], ts)
    t1 = re.search(r"^\|\s*T1\s*\|.*$", plan, re.M)
    expect("B14-C3 the plan carries a T1 row naming "
           "unexpected_text_scan", bool(t1)
           and "unexpected_text_scan" in t1.group(0),
           t1.group(0) if t1 else "no T1 row")
    cb = " ".join(mapping.get("check_render:B", []))
    expect("B14-C3 check_render:B names its spec group "
           "(render_checks)", "render_checks" in cb, cb)


# ----------------------------------------------------------------
# E — spec threading.
# ----------------------------------------------------------------
PY13 = (Path.home() / "workspace" / "studio-work"
        / "runtime" / "python313" / "bin" / "python3.13")
KITDEPS = (Path.home() / "workspace" / "studio-work"
           / "runtime" / "kitdeps313")


def _minimal_packet(td):
    """The preflight_negative_tests GOOD packet."""
    from PIL import Image
    assets = Path(td) / "assets"
    assets.mkdir()
    Image.new("RGB", (1600, 1000), (96, 84, 70)).save(
        assets / "a1.jpg")
    cues = {"spans": [
        {"id": "C1", "span_start": 0.0, "span_end": 6.0,
         "text": "the bankers met at noon"},
        {"id": "C2", "span_start": 6.0, "span_end": 12.0,
         "text": "the ledger closes the story"}]}
    (Path(td) / "cues.json").write_text(json.dumps(cues))
    (Path(td) / "narration.txt").write_text(
        "the bankers met at noon\n"
        "the ledger closes the story\n")
    pool = {"assets": {"A1": {
        "file": "a1.jpg", "verdict": "PASS",
        "license": "Public domain",
        "narration_line": "the bankers met at noon",
        "credit": "Public domain"}}}
    (Path(td) / "pool.json").write_text(json.dumps(pool))
    shotlist = {"shots": [
        {"shot_id": "T-PHOTO", "template": "PhotoFull",
         "start": 0.0, "end": 6.0, "duration_s": 6.0,
         "narration": {"cue_id": "C1"}, "asset_id": "A1",
         "asset": {"file": "a1.jpg"},
         "credit": "Public domain",
         "props": {"focal": {"x": 0.5, "y": 0.4},
                   "caption": {"text": "MARCH 1837",
                               "reveal": [1.2, 1.8],
                               "out": 5.8}}},
        {"shot_id": "T-END", "template": "EndCard",
         "start": 6.0, "end": 12.0, "duration_s": 6.0,
         "narration": {"cue_id": "C2"},
         "props": {"card": {"title": "THE LEDGER",
                            "subline": "Time And Ledger",
                            "reveal": [0.3, 0.9],
                            "out": 5.8}}}]}
    (Path(td) / "shotlist.json").write_text(
        json.dumps(shotlist))
    (Path(td) / "asr-words.json").write_text(
        json.dumps({"words": []}))
    # v2.12 item 9: the fixture's sealed alignment binds its
    # own ASR stream (master mode for the asr-binding layer).
    (Path(td) / "narration-alignment.json").write_text(json.dumps(
        {"schema": "narration-alignment.fixture",
         "asr_sha256": hashlib.sha256(
             (Path(td) / "asr-words.json").read_bytes()
         ).hexdigest()}))
    stills = Path(td) / "stills"
    stills.mkdir()
    Image.new("RGB", (640, 360), (200, 40, 40)).save(
        stills / "T-PHOTO-final.png")
    Image.new("RGB", (640, 360), (40, 40, 200)).save(
        stills / "T-END-final.png")
    return assets, stills


def b14_e1(td):
    if not PY13.exists():
        expect("B14-E1 py3.13 vehicle exists", False,
               str(PY13))
        return
    pkt = Path(td) / "packet"
    pkt.mkdir()
    assets, stills = _minimal_packet(pkt)
    env = dict(os.environ)
    env["PYTHONPATH"] = str(KITDEPS)

    def preflight(spec=None, tag=""):
        rec = Path(td) / f"record{tag}.json"
        cmd = [str(PY13), "-B",
               str(TOOLS / "still_preflight.py"),
               "--shotlist", str(pkt / "shotlist.json"),
               "--pool", str(pkt / "pool.json"),
               "--cues", str(pkt / "cues.json"),
               "--assets-dir", str(assets),
               "--stills-dir", str(stills),
               "--asr-words", str(pkt / "asr-words.json"),
               "--alignment", str(pkt / "narration-alignment.json"),
               "--narration", str(pkt / "narration.txt"),
               "--out", str(rec)]
        if spec is not None:
            cmd += ["--spec", str(spec)]
        r = run(cmd, env=env)
        return r, rec

    r, rec = preflight()
    limit = None
    if rec.exists():
        doc = json.loads(rec.read_text())
        limit = (doc.get("window_gates", {})
                 .get("first_reveal", {}).get("limit_s"))
    expect("B14-E1 shipped spec: preflight PASSes and the "
           "record binds first_reveal limit 0.5",
           r.returncode == 0 and limit == 0.5,
           f"rc={r.returncode} limit={limit} "
           + (r.stdout + r.stderr)[-300:])
    m = mutated_spec(td, **{"first_reveal.max_offset_s":
                             0.1})
    r, _rec = preflight(spec=m, tag="-mut")
    expect("B14-E1 mutated spec (first_reveal 0.1) FAILs "
           "the preflight at window-gates naming "
           "first_reveal", r.returncode == 1
           and "window-gates" in r.stdout
           and "first_reveal" in r.stdout,
           f"rc={r.returncode} " + (r.stdout + r.stderr)[-300:])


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


def b14_e2(td):
    sr = 48000
    rng = np.random.default_rng(3)
    n = 12 * sr
    narr = np.zeros(n)
    for a, b in ((0, 4 * sr), (6 * sr, 10 * sr)):
        narr[a:b] = _pink(b - a, rng) * 0.5
    bed = _pink(n, rng)
    act = narr != 0
    pa = float(np.mean(narr[act] ** 2))
    pb = float(np.mean(bed[~act] ** 2))
    gain = float(np.sqrt(pa / pb * 10 ** (-13.83 / 10)))
    bed = bed * gain
    np_ = Path(td) / "narr.wav"
    bp = Path(td) / "bed.wav"
    _write_wav(np_, narr)
    _write_wav(bp, bed)

    def check(spec=None):
        cmd = [sys.executable,
               str(TOOLS / "small_speaker_check.py"),
               "--narration", str(np_), "--bed", str(bp)]
        if spec is not None:
            cmd += ["--spec", str(spec)]
        return run(cmd)

    r = check()
    expect("B14-E2 matched stems PASS under the shipped "
           "spec", r.returncode == 0,
           r.stdout[-300:] + r.stderr[-200:])
    m = mutated_spec(td, **{"music.approved_gap_rel_db":
                             -8.83})
    r = check(spec=m)
    expect("B14-E2 mutated spec (approved -8.83) FAILs "
           "and names the mutated value",
           r.returncode == 1 and "-8.83" in r.stdout,
           f"rc={r.returncode} " + r.stdout[-300:])


def b14_e3(td):
    from PIL import Image
    page = np.zeros((200, 400, 3), np.uint8)
    page[:] = (230, 225, 220)
    withb = page.copy()
    withb[80:120, 100:300] = (235, 215, 195)
    wp = Path(td) / "with.png"
    np_p = Path(td) / "without.png"
    Image.fromarray(withb).save(wp)
    Image.fromarray(page).save(np_p)

    def oracle(spec=None):
        cmd = [sys.executable, str(TOOLS / "pixel_oracle.py"),
               "band", str(wp), str(np_p)]
        if spec is not None:
            cmd += ["--spec", str(spec)]
        return run(cmd)

    r = oracle()
    expect("B14-E3 band visible under the shipped spec "
           "(delta 30 >= 6.0)", r.returncode == 0
           and "visible=True" in r.stdout,
           f"rc={r.returncode} " + r.stdout[-200:])
    m = mutated_spec(td, **{
        "render_checks.highlight_min_warmth_delta": 90.0})
    r = oracle(spec=m)
    expect("B14-E3 mutated spec (warmth 90.0) FAILs the "
           "band verdict", r.returncode == 1
           and "visible=False" in r.stdout,
           f"rc={r.returncode} " + r.stdout[-200:])


def b14_e4(td):
    # The band_verdict refusal path (Hark addition):
    # a band that is NOT visible must produce a FAIL
    # verdict naming the gate value from the spec —
    # on the pre-batch tree this line raised NameError
    # (it referenced the deleted constant
    # HIGHLIGHT_MIN_WARMTH_DELTA).
    from PIL import Image
    po = load_module("pixel_oracle_b14",
                     TOOLS / "pixel_oracle.py")
    page = Image.new("RGB", (200, 120), (230, 225, 220))
    with_img = page.copy()
    px = with_img.load()
    for y in range(40, 70):
        for x in range(20, 180):
            # strong luma delta (the bounds find it),
            # same R-B as the page: warmth delta ~0.
            px[x, y] = (200, 195, 190)
    try:
        v = po.band_verdict(with_img, page)
        raised = ""
    except Exception as e:
        v, raised = None, f"{type(e).__name__}: {e}"
    expect("B14-E4 band_verdict refuses an invisible "
           "band with a verdict, not a NameError",
           v is not None and v["status"] == "FAIL"
           and any("below the 6.0 gate" in p
                   for p in v["problems"]),
           raised or str(v))


# ----------------------------------------------------------------
def main():
    with tempfile.TemporaryDirectory() as td:
        b14_a(td)
        b14_b(td)
        b14_c()
        b14_a11_d(td)
        b14_e1(td)
        b14_e2(td)
        b14_e3(td)
        b14_e4(td)
    print()
    if FAILURES:
        print(f"BATCH14 FIXTURES FAIL ({len(FAILURES)}):")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("BATCH14 FIXTURES PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
