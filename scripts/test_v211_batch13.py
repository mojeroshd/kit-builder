#!/usr/bin/env python3
"""v2.11 Batch 13 — W4 roll-up + W5 (one deliverable spec) +
W6 (control plan), ERRATA E-6, PM-B9-3 decoupling, encode
pinning, OQ-11 flash/caption legs.

Fixtures drive the real CLIs end-to-end (the Batch 8 rule):
final_gates.py, check_render.py, run_rollup.py,
render_chunks (module seam), the five PM-B9-3 suites'
path rule, and the control plan's gate<->row mapping.

Run: python3 scripts/test_v211_batch13.py
Exit 0 = all fixtures pass.
"""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
SRC = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"
SPEC_PATH = SRC / "deliverable-spec.json"
LIMITS_PATH = SRC / "limits.json"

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


# ----------------------------------------------------------------
# media synthesis: numpy frames -> ffmpeg with the pinned encode
# shape; one calibrated tone recipe shared by every master.
# ----------------------------------------------------------------
import numpy as np  # noqa: E402

FPS = 30


def synth_frames(kind, seconds=3.0, w=1920, h=1080, seed=7):
    """Yield (seconds*FPS) RGB frames as uint8 arrays."""
    rng = np.random.default_rng(seed)
    n = int(seconds * FPS)
    noise = (rng.random((h, w)) * 255).astype(np.uint8)
    base = None  # scene-texture base (slowflash/areastrobe)
    for i in range(n):
        t = i / FPS
        if kind == "noise":            # high-entropy picture
            f = (rng.random((h, w, 3)) * 255).astype(np.uint8)
        elif kind == "flat":           # near-zero entropy
            f = np.full((h, w, 3), 96, np.uint8)
        elif kind == "strobe":         # 6 Hz full-frame B<->W
            v = 245 if (i % 5) < 2 else 8
            base = np.full((h, w, 3), v, np.uint8)
            nz = (rng.random((h, w, 1)) * 24).astype(np.uint8)
            f = np.clip(base.astype(int) + nz - 12, 0,
                        255).astype(np.uint8)
        elif kind == "twoflash":       # noisy base + 2 pulses
            f = (rng.random((h, w, 3)) * 255).astype(np.uint8)
            if i in (30, 45):          # 1-frame white pulses
                f[:] = 245
        elif kind == "redstrobe":      # red <-> equal-luma grey
            if (i % 5) < 2:
                f = np.zeros((h, w, 3), np.uint8)
                f[:, :, 0] = 255       # pure red: ratio 1.0,
                # ~0.89 after lossy decode — safely > 0.8
            else:
                g = 76 + (rng.random((h, w)) * 20 - 10
                          ).astype(np.int16)
                f = np.repeat(
                    np.clip(g, 0, 255).astype(np.uint8)[:, :, None],
                    3, axis=2)
        elif kind in ("slowflash", "areastrobe"):
            # Batch 17 (FIX-20 follow-on): the base is
            # the SCENE-shaped texture + sigma-6 grain
            # construction batch14's section 3.3
            # settled on (Segment C adjudication,
            # B17-5 interaction): under the whole-frame
            # changing-area checker a per-frame
            # white-noise base is genuinely a
            # near-full-frame rapid change — the
            # checker is right about it, and it masked
            # both plants' subjects (the pulses'
            # separation; the strip's 20% area). The
            # pre-FIX-20 files never reached content
            # judgement at all: the flash leg refused
            # them on frame binding (92 decoded vs 90
            # packets). Subjects unchanged: slowflash
            # pulses every 400 ms; areastrobe a 6 Hz
            # strobe over the left 20%.
            if base is None:
                yy, xx = np.mgrid[0:h, 0:w]
                b1 = (90 + 60 * np.sin(xx / 300.0)
                      + 40 * np.cos(yy / 200.0)
                      + 30 * np.sin((xx + yy) / 90.0))
                b1 = np.clip(b1, 0, 255).astype(np.uint8)
                base = np.stack(
                    [b1, (b1 * 0.92).astype(np.uint8),
                     (b1 * 0.85).astype(np.uint8)], axis=-1)
            nz = np.random.default_rng(11 + i).normal(
                0, 6, (h, w, 3))
            f = np.clip(base.astype(float) + nz, 0,
                        255).astype(np.uint8)
            if kind == "slowflash":
                if i % 12 == 0 and i > 0:
                    f[:] = 245
            else:
                v = 245 if (i % 5) < 2 else 8
                f[:, : w // 5] = v
        else:
            raise ValueError(kind)
        yield f


def encode_master(dest, kind, seconds=3.0, gain_db=-23.0,
                  audio_s=3.0, stereo=False, faststart=True,
                  trc="bt709", bitrate="8M", maxrate="25M",
                  editlist=False):
    """Encode a synthetic master with the pinned shape.
    gain_db: noise level (calibrated by the caller).
    PM-B13-1: the colour trio is set with setparams —
    the -color_* output options lose to the raw
    frames' unknown metadata for primaries/transfer;
    the audio is pink noise because a pure sine is
    too compressible for AAC to spend 192 kbps; the
    muxer's AAC-priming edit list is suppressed
    unless editlist=True (the B13-4 plant).
    PM-B13-3: three measured recipe constants —
    (1) the audio pass's track duration measures
    exactly +0.0213 s over the generated length
    (the native AAC encoder's priming lands in
    the track duration with the elst suppressed),
    so the noise is generated short by that
    constant and the MEASURED duration is the
    planted audio_s. Batch 17 (FIX-20): the
    recipe is TWO-PASS (video-only encode, audio-
    only encode, -c copy remux) because no
    single-pass shape satisfies every leg: the
    original one-pass shape (default B-frames,
    elst suppressed) started the video 0.0667 s
    after the audio (media start-offset leg);
    -bf 0 in one pass lets the muxer stretch the
    first video packet by the priming amount
    (T-2 grid leg) and inflates the video
    duration; -bf 1 starts the video 0.0333 s in
    and the flash leg's frame binding counts a
    duplicated first frame (91 decoded vs 90
    packets). Two-pass at -bf 0 measures clean on
    all of them: starts 0/0, durations exact,
    grid deviation ~0, 90 packets = 90 frames
    (runtime/b17d/scratch/fix20-*.py);
    (2) pink noise under a 192k setting spends
    only ~189 kbps, so the setting is 256k
    (measured spend ~215 kbps) — the gate
    measures the spend, the setting is a knob;
    (3) an alimiter at 0.75 caps the random
    pink-noise peak (crest 12.9-14.0 dB varies
    per encode; one run-2 encode landed
    -0.96 dBTP, over the -1.0 ceiling)."""
    frames = synth_frames(kind, seconds)
    vid = Path(str(dest) + ".vid.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1920x1080", "-r", str(FPS), "-i", "-",
           "-vf", f"setparams=color_primaries=bt709:"
                  f"color_trc={trc}:colorspace=bt709",
           "-c:v", "libx264", "-profile:v", "high",
           "-level", "4.0", "-pix_fmt", "yuv420p",
           "-bf", "0",
           "-b:v", bitrate, "-maxrate", maxrate,
           "-bufsize", "25M", "-preset", "veryfast",
           "-video_track_timescale", "90000",
           str(vid)]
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
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "lavfi", "-i",
           f"anoisesrc=color=pink:sample_rate=48000:"
           f"duration={audio_s - 0.0213}",
           "-af", f"volume={gain_db}dB,"
                  f"alimiter=limit=0.75:level=false",
           "-c:a", "aac", "-profile:a", "aac_low",
           "-b:a", "256k", "-ar", "48000",
           "-ac", "2" if stereo else "1"]
    if not editlist:
        cmd += ["-use_editlist", "0"]
    cmd += [str(aud)]
    r = run(cmd)
    if r.returncode != 0:
        raise RuntimeError(
            f"audio encode failed: {r.stderr[-400:]}")
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-i", str(vid), "-i", str(aud),
           "-map", "0:v", "-map", "1:a", "-c", "copy"]
    if faststart:
        cmd += ["-movflags", "+faststart"]
    if not editlist:
        cmd += ["-use_editlist", "0"]
    cmd += [str(dest)]
    r = run(cmd)
    if r.returncode != 0:
        raise RuntimeError(
            f"remux failed: {r.stderr[-400:]}")
    vid.unlink(missing_ok=True)
    aud.unlink(missing_ok=True)
    return dest


def loudnorm_measure(path):
    r = run(["ffmpeg", "-v", "info", "-i", str(path), "-af",
             "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    j = json.loads(m.group(0))
    return float(j["input_i"]), float(j["input_tp"])


def final_gates(path, plan_frames, spec=None):
    cmd = [sys.executable, str(TOOLS / "final_gates.py"),
           str(path), "--plan-frames", str(plan_frames)]
    if spec is not None:
        cmd += ["--spec", str(spec)]
    return run(cmd)


def mutated_spec(td, **overrides):
    """Copy the shipped spec, apply dotted-key overrides."""
    if not SPEC_PATH.exists():
        out = Path(td) / "spec-mutated.json"
        out.write_text("{}")
        return out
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
def b13_1():
    fg = (TOOLS / "final_gates.py").read_text()
    cr = (TOOLS / "check_render.py").read_text()
    po = (TOOLS / "pixel_oracle.py").read_text()
    expect("B13-1 final_gates loads the spec by default",
           "deliverable-spec.json" in fg and "--spec" in fg)
    expect("B13-1 check_render loads the spec by default",
           "deliverable-spec.json" in cr and "--spec" in cr)
    for lit in ('"noise=-50dB:d=4.9"', "d=0.9:pix_th=0.10",
                "-15.5 <= lufs <= -12.5", "tp > -0.9",
                "> 0.5s (a="):
        expect(f"B13-1 final_gates literal gone: {lit}",
               lit not in fg)
    migrated = ["blackscreen_mean_max", "blackscreen_std_max",
                "highlight_min_warmth_delta",
                "photo_min_camera_path", "photo_min_scale_travel",
                "credit_endstate_max_mean_luma",
                "credit_endstate_min_std", "docpage_min_ink_frac",
                "text_completeness_min_span_frac",
                "plate_pad_min_px_at_1080",
                "plate_pad_max_px_at_1080",
                "centre_content_mean_max",
                "map_line_min_warmth_delta"]
    bad = [k for k in migrated
           if re.search(rf"\.get\(\s*\"{k}\"", cr)]
    expect("B13-1 check_render migrated .get defaults deleted",
           not bad, f"still present: {bad}")
    expect("B13-1 pixel_oracle warmth constant deleted",
           "HIGHLIGHT_MIN_WARMTH_DELTA = 6.0" not in po
           and "HIGHLIGHT_MIN_WARMTH_DELTA =" not in po)
    limits = json.loads(LIMITS_PATH.read_text())
    gates = limits.get("gates", {})
    global_ = limits.get("global", {})
    left = [k for k in migrated + [
        "music_approved_gap_rel_db", "music_ratio_tolerance_db",
        "word_sync_early_tolerance_s",
        "word_sync_late_tolerance_s",
        "first_reveal_max_offset_s", "centre_content_std_max",
        "centre_content_chart_mean_max",
        "centre_content_chart_std_max",
        "map_registration_max_drift_px_at_1080",
        "map_line_min_on_line_frac", "plate_max_lead_s"]
        if k in gates]
    left += []
    expect("B13-1 migrated keys have left limits.json",
           not left, f"still in limits: {left}")
    expect("B13-1 check_render safe-margin stale defaults "
           "deleted (values stay in limits global)",
           '.get("safe_margin_x_frac", 0.05)' not in cr
           and '.get("safe_margin_top_frac", 0.055)' not in cr)
    if not SPEC_PATH.exists():
        expect("B13-1 spec file exists", False,
               str(SPEC_PATH))
        return
    spec = json.loads(SPEC_PATH.read_text())
    # B17-4 migration: the loudness band and the
    # parity bound are code constants in final_gates
    # now (they left the spec); the ratified VALUES
    # are asserted at their new address.
    fg13 = load_module("final_gates_b13_1",
                       TOOLS / "final_gates.py")
    expect("B13-1 spec carries the ratified values",
           fg13.LOUDNESS_MIN_LUFS == -15.5
           and fg13.LOUDNESS_MAX_LUFS == -14.5
           and fg13.TRUE_PEAK_MAX_DBTP == -1.0
           and fg13.AV_PARITY_MAX_ABS_S == 0.05
           and "loudness" not in spec
           and "av_parity" not in spec
           and spec["music"]["ratio_tolerance_db"] == 1.0
           and spec["media"]["video_bitrate_floor_kbps"] == 8000)


def b13_2(td):
    # calibrate the tone gain once: encode a probe, measure,
    # correct (LUFS tracks gain 1:1), re-encode as the master.
    probe = Path(td) / "probe.mp4"
    encode_master(probe, "noise", seconds=3.0, gain_db=-23.0)
    lufs, tp = loudnorm_measure(probe)
    gain = -23.0 + (-15.0 - lufs)
    master = Path(td) / "master.mp4"
    encode_master(master, "noise", seconds=3.0, gain_db=gain)
    lufs2, tp2 = loudnorm_measure(master)
    expect("B13-2 calibration lands in the ratified band",
           -15.5 <= lufs2 <= -14.5 and tp2 <= -1.0,
           f"LUFS={lufs2} TP={tp2}")
    r = final_gates(master, 90)
    expect("B13-2 conforming master PASSes final_gates "
           "(shipped spec)", r.returncode == 0,
           r.stdout[-300:] + r.stderr[-200:])
    expect("B13-2 summary names the check ids",
           "checks:" in r.stdout and all(
               f"{c}=" in r.stdout for c in
               ("frame_count", "av_parity", "silence", "black",
                "loudness", "media", "flash")),
           r.stdout[-300:])
    # B17-4 migration: the loudness band and the
    # parity bound are code constants — a spec
    # carrying those groups refuses at load, so the
    # old "retune the bound via spec" mutations are
    # now load refusals (the gate cannot be retuned
    # by a spec at all).
    def legacy_spec(name, group, values):
        doc = json.loads(SPEC_PATH.read_text())
        doc[group] = values
        out = Path(td) / name
        out.write_text(json.dumps(doc))
        return out

    m = legacy_spec("spec-legacy-band.json", "loudness",
                    {"integrated_min_lufs": -14.2,
                     "integrated_max_lufs": -14.5,
                     "true_peak_max_dbtp": -1.0})
    r = final_gates(master, 90, spec=m)
    expect("B13-2 mutation: a spec carrying the "
           "loudness group is REFUSED at load (the "
           "band is a code constant since B17-4)",
           r.returncode == 1
           and "cannot load deliverable spec" in r.stdout
           and "loudness" in r.stdout,
           r.stdout[-300:])
    m = legacy_spec("spec-legacy-tp.json", "loudness",
                    {"integrated_min_lufs": -15.5,
                     "integrated_max_lufs": -14.5,
                     "true_peak_max_dbtp": -6.0})
    r = final_gates(master, 90, spec=m)
    expect("B13-2 mutation: a spec carrying a lowered "
           "TP ceiling is REFUSED at load",
           r.returncode == 1
           and "cannot load deliverable spec" in r.stdout
           and "loudness" in r.stdout,
           r.stdout[-300:])
    m = mutated_spec(td, **{"media.video_bitrate_floor_kbps":
                             20000})
    r = final_gates(master, 90, spec=m)
    expect("B13-2 mutation: raised bitrate floor FAILs media",
           r.returncode == 1 and "media" in r.stdout,
           r.stdout[-300:])
    # parity probe: audio 30 ms short — PASSes at the
    # (code-constant) 50 ms bound; a spec cannot
    # tighten it to 10 ms any more.
    short = Path(td) / "short.mp4"
    encode_master(short, "noise", seconds=3.0, gain_db=gain,
                  audio_s=2.97)
    r = final_gates(short, 90)
    expect("B13-2 30 ms parity PASSes at the 50 ms bound",
           r.returncode == 0, r.stdout[-300:])
    m = legacy_spec("spec-legacy-parity.json", "av_parity",
                    {"max_abs_s": 0.01})
    r = final_gates(short, 90, spec=m)
    expect("B13-2 mutation: a spec carrying a 10 ms "
           "parity bound is REFUSED at load (the bound "
           "is a code constant since B17-4)",
           r.returncode == 1
           and "cannot load deliverable spec" in r.stdout
           and "av_parity" in r.stdout, r.stdout[-300:])
    return gain


def b13_3(td):
    seg = Path(td) / "seg.mp4"
    r = run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
             "-i", "color=c=0x1E1E1E:s=1920x1080:r=30:d=2",
             "-c:v", "libx264", "-pix_fmt", "yuv420p",
             str(seg)])
    expect("B13-3 segment encodes", r.returncode == 0,
           r.stderr[-200:])
    shotlist = {"shots": [{
        "shot_id": "T1", "template": "KineticStatement",
        "duration_s": 2.0,
        "props": {"statement": "Hello world"}}]}
    manifest = {"env": {"width": 1920, "height": 1080,
                        "fps": 30},
                "shots": [{"shot_id": "T1", "elements": [
                    {"id": "T1:matte", "kind": "matte",
                     "bbox": {"x": 0, "y": 0, "w": 1920,
                              "h": 1080},
                     "frames": {"from": 0, "to": 60}},
                    {"id": "T1:statement", "kind": "text",
                     "role": "statement",
                     "bbox": {"x": 660, "y": 490, "w": 600,
                              "h": 100},
                     "frames": {"from": 0, "to": 60}},
                ]}]}
    segments = [{"video": str(seg), "fps": 30,
                 "shots": [{"shot_id": "T1",
                            "start_frame": 0}]}]
    sl_p, man_p = Path(td) / "sl.json", Path(td) / "man.json"
    seg_p = Path(td) / "segs.json"
    sl_p.write_text(json.dumps(shotlist))
    man_p.write_text(json.dumps(manifest))
    seg_p.write_text(json.dumps(segments))

    def check(spec=None):
        out_p = Path(td) / "oc.json"
        cmd = [sys.executable, str(TOOLS / "check_render.py"),
               "--shotlist", str(sl_p), "--manifest", str(man_p),
               "--segments", str(seg_p),
               "--outcomes-out", str(out_p)]
        if spec is not None:
            cmd += ["--spec", str(spec)]
        r = run(cmd)
        oc = (json.loads(out_p.read_text())
              if out_p.exists() else {})
        return r, oc

    # midpoint mean is 30 (0x1E): at the shipped spec's
    # blackscreen_mean_max 26.0 the statistic does NOT trip
    # (30 > 26); at a mutated 40.0 it does.
    r, oc = check()
    c_out = (oc.get("sections", {}).get("C", {})
             .get("outcome"))
    expect("B13-3 shipped spec: section C passes the "
           "mean-30 matte shot", c_out == "PASS",
           f"C={c_out} overall={oc.get('overall')} "
           + r.stdout[-200:])
    m = mutated_spec(td, **{"render_checks.blackscreen_mean_max":
                             40.0})
    r, oc = check(spec=m)
    c_out = (oc.get("sections", {}).get("C", {})
             .get("outcome"))
    fails = json.dumps(oc.get("failures", []))
    expect("B13-3 mutated spec (40.0): section C FAILs the "
           "same shot", c_out == "FAIL"
           and "black-screen" in fails,
           f"C={c_out} fails={fails[:200]}")


def b13_4(td, gain):
    cases = []
    p = Path(td) / "v-srgb.mp4"
    encode_master(p, "noise", gain_db=gain, trc="iec61966-2-1")
    cases.append(("sRGB transfer tag", p, "color_transfer"))
    p = Path(td) / "v-lowbr.mp4"
    encode_master(p, "flat", gain_db=gain, bitrate="2M",
                  maxrate="2M")
    cases.append(("average bitrate below floor", p, "bitrate"))
    p = Path(td) / "v-nofaststart.mp4"
    encode_master(p, "noise", gain_db=gain, faststart=False)
    cases.append(("moov at end (no faststart)", p, "faststart"))
    p = Path(td) / "v-stereo.mp4"
    encode_master(p, "noise", gain_db=gain, stereo=True)
    cases.append(("stereo audio", p, "channels"))
    p = Path(td) / "v-elst.mp4"
    encode_master(p, "noise", gain_db=gain, editlist=True)
    cases.append(("edit list present", p, "edit list"))
    for name, path, needle in cases:
        r = final_gates(path, 90)
        media_lines = [l for l in r.stdout.splitlines()
                       if "media" in l]
        expect(f"B13-4 media refuses: {name}",
               r.returncode == 1
               and any(needle in l for l in media_lines),
               r.stdout[-300:])


def b13_5(td, gain):
    cases = [("strobe", False, "6 Hz full-frame strobe FAILs"),
             ("twoflash", True, "two flashes in 1 s PASS"),
             ("redstrobe", False,
              "saturated-red strobe FAILs (chroma leg)"),
             ("slowflash", True,
              "400 ms-separated flashes PASS (exemption)"),
             ("areastrobe", True,
              "20%-area strobe PASSes (area leg)")]
    for kind, should_pass, name in cases:
        p = Path(td) / f"f-{kind}.mp4"
        encode_master(p, kind, gain_db=gain)
        r = final_gates(p, 90)
        if should_pass:
            expect(f"B13-5 {name}", r.returncode == 0,
                   r.stdout[-300:])
        else:
            expect(f"B13-5 {name}",
                   r.returncode == 1 and "flash" in r.stdout,
                   r.stdout[-300:])


# ----------------------------------------------------------------
def b13_6(td):
    rc = load_module("render_chunks_b13",
                     TOOLS / "render_chunks.py")
    expect("B13-6 render_command builder exists",
           hasattr(rc, "render_command"))
    if hasattr(rc, "render_command"):
        argv = rc.render_command(
            "remotion", "http://serve/", {"segment": "SegA",
            "start": 0, "end": 29}, Path(td) / "c.mp4", 4)
        joined = " ".join(argv)
        for flag, val in (("--codec", "h264"),
                          ("--video-bitrate", "8M"),
                          ("--max-rate", "25M"),
                          ("--buffer-size", "25M"),
                          ("--pixel-format", "yuv420p"),
                          ("--color-space", "bt709"),
                          ("--x264-preset", "medium")):
            expect(f"B13-6 pin carries {flag} {val}",
                   flag in argv
                   and argv[argv.index(flag) + 1] == val,
                   joined)
    # chunk-evidence pair at the contract seam
    def make_chunk(name, trc):
        dest = Path(td) / name
        r = run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
                 "-i", "testsrc2=s=320x180:r=30:d=1",
                 "-vf", f"setparams=color_primaries=bt709:"
                        f"color_trc={trc}:colorspace=bt709",
                 "-c:v", "libx264", "-profile:v", "high",
                 "-pix_fmt", "yuv420p",
                 str(dest)])
        assert r.returncode == 0, r.stderr[-200:]
        return dest
    item = {"segment": "SegA", "start": 0, "end": 29,
            "frames": 30}
    good = make_chunk("good.mp4", "bt709")
    try:
        rc.write_chunk_evidence(good, item, (320, 180), 30, 30)
        ok = Path(str(good) + ".evidence.json").is_file()
        detail = ""
    except SystemExit as e:
        ok, detail = False, str(e)
    expect("B13-6 bt709 chunk evidence verifies", ok, detail)
    bad = make_chunk("bad.mp4", "iec61966-2-1")
    try:
        rc.write_chunk_evidence(bad, item, (320, 180), 30, 30)
        refused = False
    except SystemExit:
        refused = True
    expect("B13-6 srgb-transfer chunk evidence REFUSED",
           refused and not Path(
               str(bad) + ".evidence.json").exists())


# ----------------------------------------------------------------
def _record(rc_mod, task_id, kind, attempt, outcome, cause=None,
            episode_s=10.0):
    # attempts of one task start in distinct hours so
    # run_id (sha of task+artifact+started) is unique
    # per attempt, as in production.
    started = f"2026-11-27T{13 + attempt:02d}:00:00Z"
    finished = f"2026-11-27T{13 + attempt:02d}:00:10Z"
    rec = {
        "schema": "tal-run-record", "schema_version": 1,
        "task_id": task_id, "kind": kind,
        "artifact_sha256": "a" * 64,
        "inputs_sha256": {},
        "attempt": attempt, "rerun_cause": cause,
        "ready_at": started, "started_at": started,
        "finished_at": finished, "wall_s": episode_s,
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
    import hashlib
    rec["run_id"] = hashlib.sha256(canon).hexdigest()
    rec["record_sha256"] = rc_mod.record_self_hash(rec)
    return rec


def _write_rec(td, name, rec):
    p = Path(td) / name
    p.write_text(json.dumps(rec, indent=1))
    return p


def rollup(*paths):
    cmd = [sys.executable, str(TOOLS / "run_rollup.py")]
    cmd += [str(p) for p in paths]
    return run(cmd)


def b13_7(td):
    rc_mod = load_module("render_chunks_for_hash",
                         TOOLS / "render_chunks.py")
    d = Path(td) / "recs"
    d.mkdir()
    recs = [
        _record(rc_mod, "e99/voice", "stage", 1, "PASS"),
        _record(rc_mod, "e99/voice", "stage", 2, "PASS",
                cause="defect"),
        _record(rc_mod, "e99/music", "stage", 1, "FAIL"),
        _record(rc_mod, "e99/music", "stage", 2, "PASS",
                cause="operator"),
        _record(rc_mod, "e99/art", "stage", 1, "PASS"),
        _record(rc_mod, "gates:check_render", "check", 1,
                "PASS"),
    ]
    for i, rec in enumerate(recs):
        _write_rec(d, f"r{i}.json", rec)
    out = Path(td) / "report.json"
    r = run([sys.executable, str(TOOLS / "run_rollup.py"),
             str(d), "--out", str(out)])
    expect("B13-7 roll-up exits 0 on a valid set",
           r.returncode == 0, r.stdout[-300:] + r.stderr[-200:])
    rep = json.loads(out.read_text()) if out.exists() else {}
    st = rep.get("stages", {})
    ep = rep.get("episodes", {})
    expect("B13-7 first-pass yield per stage (hand-computed)",
           st.get("voice", {}).get("first_pass_yield") == 1.0
           and st.get("music", {}).get("first_pass_yield") == 0.0
           and st.get("art", {}).get("first_pass_yield") == 1.0
           and st.get("voice", {}).get("total_attempts") == 2,
           json.dumps(st)[:300])
    expect("B13-7 escaped-defect rate per episode "
           "(hand-computed)",
           abs(ep.get("e99", {}).get("escaped_defect_rate", -1)
               - 1 / 3) < 1e-9
           and ep.get("e99", {}).get("escaped_defects") == 1,
           json.dumps(ep)[:300])
    expect("B13-7 report names its population",
           len(rep.get("population", [])) == 6,
           json.dumps(rep.get("population"))[:200])
    # format-break plants: each rejected by name, exit 1
    plants = []
    bad = _record(rc_mod, "e99/voice", "stage", 1, "PASS")
    del bad["outcome"]
    plants.append(("missing required field", bad, "outcome"))
    bad = _record(rc_mod, "e99/voice", "stage", 1, "PASS")
    bad["schema_version"] = 99
    bad["record_sha256"] = rc_mod.record_self_hash(bad)
    plants.append(("schema_version 99", bad, "schema_version"))
    bad = _record(rc_mod, "e99/voice", "stage", 2, "PASS",
                  cause=None)
    plants.append(("attempt 2 with null rerun_cause", bad,
                   "rerun_cause"))
    bad = _record(rc_mod, "e99/voice", "stage", 1, "PASS")
    bad["wall_s"] = 999.0
    bad["record_sha256"] = rc_mod.record_self_hash(bad)
    plants.append(("wall_s disagrees with stamps", bad,
                   "wall_s"))
    for name, rec, needle in plants:
        pd = Path(td) / ("plant-" + name.split()[0])
        pd.mkdir(exist_ok=True)
        _write_rec(pd, "bad.json", rec)
        r = rollup(pd)
        expect(f"B13-7 plant rejected: {name}",
               r.returncode == 1 and "bad.json" in r.stdout
               and needle in r.stdout,
               r.stdout[-300:])
    r = rollup(Path(td) / "empty-dir")
    expect("B13-7 no records -> INCOMPLETE exit 3",
           r.returncode == 3, f"rc={r.returncode}")


def b13_8(td):
    rc_mod = load_module("render_chunks_for_hash8",
                         TOOLS / "render_chunks.py")
    d = Path(td) / "contra"
    d.mkdir()
    a = _record(rc_mod, "e99/voice", "stage", 1, "PASS")
    b = _record(rc_mod, "e99/voice", "stage", 1, "FAIL")
    b["started_at"] = "2026-11-27T15:00:00Z"
    b["finished_at"] = "2026-11-27T15:00:10Z"
    b["ready_at"] = b["started_at"]
    import hashlib
    canon = json.dumps(
        {"task_id": b["task_id"],
         "artifact_sha256": b["artifact_sha256"],
         "started_at": b["started_at"]},
        sort_keys=True, separators=(",", ":")).encode()
    b["run_id"] = hashlib.sha256(canon).hexdigest()
    b["record_sha256"] = rc_mod.record_self_hash(b)
    _write_rec(d, "one.json", a)
    _write_rec(d, "two.json", b)
    r = rollup(d)
    expect("B13-8 contradictory records FAIL validation "
           "naming both", r.returncode == 1
           and "one.json" in r.stdout
           and "two.json" in r.stdout, r.stdout[-300:])
    d2 = Path(td) / "dupe"
    d2.mkdir()
    _write_rec(d2, "one.json", a)
    _write_rec(d2, "two.json", a)
    r = rollup(d2)
    expect("B13-8 identical duplicates validate (control)",
           r.returncode == 0, r.stdout[-300:])


# ----------------------------------------------------------------
FIVE = [
    ROOT / "scripts" / "test_v211_batch1.py",
    ROOT / "scripts" / "test_v211_batch5.py",
    ROOT / "scripts" / "test_v211_batch6.py",
    ROOT / "scripts" / "test_v211_batch7.py",
    TOOLS / "fix3_crossfade_negative_tests.py",
]


def b13_9(td):
    for f in FIVE:
        text = f.read_text()
        expect(f"B13-9 {f.name}: TAL_CORPUS_ROOT rule present",
               "TAL_CORPUS_ROOT" in text)
    t5 = (ROOT / "scripts" / "test_v211_batch5.py").read_text()
    t6 = (ROOT / "scripts" / "test_v211_batch6.py").read_text()
    t1 = (ROOT / "scripts" / "test_v211_batch1.py").read_text()
    tx = (TOOLS / "fix3_crossfade_negative_tests.py").read_text()
    expect("B13-9 batch5/6: STUDIO = ROOT.parent gone",
           "STUDIO = ROOT.parent" not in t5
           and "STUDIO = ROOT.parent" not in t6)
    expect("B13-9 batch1: ROOT.parent lab derivation gone",
           not re.search(r"ROOT\.parent[^\n]*lab-v29", t1))
    expect("B13-9 fix3_crossfade: parents[3] derivation gone",
           "parents[3]" not in tx)
    # functional probe: the env override steers resolution —
    # a nonsense root makes the crossfade suite fail loudly,
    # the standing root makes it pass.
    env = dict(**__import__("os").environ)
    env["TAL_CORPUS_ROOT"] = str(Path(td) / "nowhere")
    r = run([sys.executable,
             str(TOOLS / "fix3_crossfade_negative_tests.py")],
            env=env)
    expect("B13-9 nonsense TAL_CORPUS_ROOT fails loudly",
           r.returncode != 0, f"rc={r.returncode}")
    env["TAL_CORPUS_ROOT"] = str(
        Path.home() / "workspace" / "studio-work")
    r = run([sys.executable,
             str(TOOLS / "fix3_crossfade_negative_tests.py")],
            env=env)
    expect("B13-9 standing TAL_CORPUS_ROOT passes",
           r.returncode == 0, r.stdout[-200:] + r.stderr[-200:])


# ----------------------------------------------------------------
ROW_IDS = ("A1a A1b A1c A1d M1 M2 M3 DATE B1 B2 B3 B4 B5 B6 "
           "B7 C1 C2 N1 N2 N3 N4 F1 F2 F3 G1 G2 G3 H1 H2 H3 "
           "I1 J1 J2 K1 K2a K2b S31 S42 S43 R1 R2 R3 R4").split()


def enumerate_gates():
    gates = set()
    es = (ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"
          / "episode_state.py").read_text()
    for fn in re.findall(r"_stage_check_(\w+)", es):
        gates.add(f"seal:{fn}")
    cr = (TOOLS / "check_render.py").read_text()
    gates.add("check_render:A")
    for s in re.findall(r'sections_run\.add\("([B-J])"\)', cr):
        gates.add(f"check_render:{s}")
    fg = (TOOLS / "final_gates.py").read_text()
    m = re.search(r"CHECK_IDS\s*=\s*\(([^)]*)\)", fg)
    if m:
        for cid in re.findall(r'"(\w+)"', m.group(1)):
            gates.add(f"final_gates:{cid}")
    sp = (TOOLS / "still_preflight.py").read_text()
    for fn in re.findall(r"def (run_\w+_layer)", sp):
        gates.add("still_preflight:"
                  + fn[4:-6].replace("_", "-"))
    for tool in ("validate_shotlist", "word_sync_audit",
                 "face_overlap", "determinism_check",
                 "small_speaker_check", "pixel_oracle",
                 "window_gates", "text_scan"):
        gates.add(f"tool:{tool}")
    gates.add("tool:youtube_upload_captions")
    return gates


def mapping_problems(plan_text, gates):
    m = re.search(r"```json\s*\n(\{.*?\})\s*\n```",
                  plan_text, re.S)
    if not m:
        return ["no mapping block found"]
    mapping = json.loads(m.group(1))
    problems = []
    mapped_gates = set(mapping.keys())
    for g in sorted(gates - mapped_gates):
        problems.append(f"gate not in mapping: {g}")
    rows_in_plan = set(re.findall(
        r"^\|\s*(DATE|[A-Z]+\d+[a-z]?)\s*\|", plan_text, re.M))
    covered = set()
    for g, rows in mapping.items():
        for row in rows:
            if row.startswith("spec:"):
                continue
            covered.add(row)
            if row not in rows_in_plan:
                problems.append(
                    f"mapping names nonexistent row {row} "
                    f"(gate {g})")
    for row in ROW_IDS:
        if row not in covered and row not in rows_in_plan:
            problems.append(f"row {row} absent from plan")
    return problems


def b13_10():
    plan_path = ROOT / "docs" / "CONTROL-PLAN.md"
    if not plan_path.exists():
        expect("B13-10 control plan exists", False,
               str(plan_path))
        return
    plan = plan_path.read_text()
    gates = enumerate_gates()
    problems = mapping_problems(plan, gates)
    expect("B13-10 control plan mapping covers every gate "
           "and row", not problems, "; ".join(problems[:4]))
    probs = mapping_problems(plan, gates | {"tool:bogus_gate"})
    expect("B13-10 plant: unmapped gate fails the check",
           any("bogus_gate" in p for p in probs))
    m = re.search(r"```json\s*\n(\{.*?\})\s*\n```", plan, re.S)
    mapping = json.loads(m.group(1))
    victim = sorted(mapping)[0]
    del mapping[victim]
    broken = plan[:m.start(1)] + json.dumps(mapping) \
        + plan[m.end(1):]
    probs = mapping_problems(broken, gates)
    expect("B13-10 plant: removed gate fails the check",
           any(victim in p for p in probs))
    mapping[victim] = ["ZZ9"]
    broken = plan[:m.start(1)] + json.dumps(mapping) \
        + plan[m.end(1):]
    probs = mapping_problems(broken, gates)
    expect("B13-10 plant: nonexistent row fails the check",
           any("ZZ9" in p for p in probs))


# ----------------------------------------------------------------
def main():
    with tempfile.TemporaryDirectory() as td:
        b13_1()
        gain = b13_2(td)
        b13_3(td)
        b13_4(td, gain)
        b13_5(td, gain)
        b13_6(td)
        b13_7(td)
        b13_8(td)
        b13_9(td)
        b13_10()
    print()
    if FAILURES:
        print(f"BATCH13 FIXTURES FAIL ({len(FAILURES)}):")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("BATCH13 FIXTURES PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
