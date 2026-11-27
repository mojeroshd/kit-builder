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


def main():
    td = Path(tempfile.mkdtemp(prefix="b16-"))
    print(f"scratch: {td}")
    section_p(td)
    print()
    if FAILURES:
        print(f"BATCH16: {len(FAILURES)} FAILURE(S): "
              + ", ".join(FAILURES))
        return 1
    print("BATCH16 (sections built so far): ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
