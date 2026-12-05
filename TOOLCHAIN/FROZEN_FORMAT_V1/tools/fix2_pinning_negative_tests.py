#!/usr/bin/env python3
"""Pinning suite for fix round 2 item 18 (harvest-7 audit-5
D-2/D-5): the red-team fixture directories NO suite loaded —
a check could be deleted and every suite stayed green (33/48
fix-site mutants survived v2.7's battery). Every fixture here
is asserted at VIOLATION-KIND level (presence/absence of a
kind or a named message), never exact counts, so legitimate
verdict growth elsewhere does not false-fire it.

Sections:
  A. harvest-5 validator fixtures F1/F2/F3/F27/F27ctl.
  B. harvest-5 window-gates fixtures F17–F22 (+ctl variants).
  C. harvest-6 window-gates fixtures (f1 parity, f4 bounds).
  D. harvest-6 word-sync fixtures (f5 number forms, the
     bE/bL tolerance boundary pairs, fE_groups RT-01).
  E. harvest-6 validator boundary pair bD6_1599/bD6_1600.
  F. harvest-6 f7: window gates over E8's sealed data (the
     stored expectation predates the credit-hold rule; the
     auditors' own v2.7 verification records the 4 credit
     holds — pinned as the current truth).
  G. harvest-6 SRT fixtures (f6 reading-speed ceiling,
     ov332/ov333 overlap boundary) + the extra-words SRT
     (audit-5 lead: IndexError -> named ValueError, item 22).
  H. Mutation spot-checks: six of the auditors' 48 exact
     mutations (bundle rt-harvest/mutations.json) applied to
     a COPY of the tool must LOSE the pinned verdict — the
     suite proves the pins bite.

Run: python3 tools/fix2_pinning_negative_tests.py
"""
import atexit
import contextlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FX5 = HERE / "redteam_fixtures" / "harvest5"
FX6 = HERE / "redteam_fixtures" / "harvest6"
VALIDATOR = HERE / "validate_shotlist.py"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts"))
import window_gates as wg  # noqa: E402
import word_sync_audit as wsa  # noqa: E402
import publication_step as pub  # noqa: E402

LIMITS = json.loads(
    (HERE.parent / "src" / "limits.json").read_text())
FAILS = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def run_validator(d, s="s.json", p="p.json", c="c.json",
                  assets=None):
    cmd = [sys.executable, "-B", str(VALIDATOR),
           "--shotlist", str(d / s), "--pool", str(d / p),
           "--cues", str(d / c)]
    if assets is not None:
        cmd += ["--assets-dir", str(assets)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def wg_kinds(d, s="s.json", m="m.json"):
    sl = json.loads((d / s).read_text())
    mf = json.loads((d / m).read_text())
    out = wg.compute(sl, mf, LIMITS)["window_gates"]
    return {g: (sec["status"],
                [v.get("kind") for v in sec.get("violations", [])])
            for g, sec in out.items()}


def kinds_of(kmap, gate):
    return kmap.get(gate, (None, []))[1]


# --- A. harvest-5 validator fixtures -------------------------
rc, out = run_validator(FX5 / "F1")
expect("pin F1 merged-cue span caught",
       rc == 1 and "merged cue" in out, out[:200])
rc, out = run_validator(FX5 / "F2")
expect("pin F2 merged-cue tiling caught",
       rc == 1 and "merged cue" in out, out[:200])
rc, out = run_validator(FX5 / "F3")
expect("pin F3 fidelity caught (also trips A3 by design)",
       rc == 1 and "text fidelity" in out, out[:200])
rc, out = run_validator(FX5 / "F27", assets=FX5 / "F27" / "assets")
expect("pin F27 one-shared-word binding caught",
       rc == 1 and "share 1 content word(s)" in out
       and "binding threshold" in out, out[:200])
rc, out = run_validator(FX5 / "F27ctl")
expect("pin F27ctl zero-shared-word binding caught (v2.9 "
       "absolute threshold)",
       rc == 1 and "share 0 content word(s)" in out
       and "binding threshold" in out, out[:200])

# --- B. harvest-5 window-gates fixtures ----------------------
k = wg_kinds(FX5 / "F17")
expect("pin F17 negative plate lead caught",
       "plate_lead" in kinds_of(k, "plate_lead"), str(k))
k = wg_kinds(FX5 / "F17ctl")
expect("pin F17ctl plate lead caught",
       "plate_lead" in kinds_of(k, "plate_lead"), str(k))
k = wg_kinds(FX5 / "F18")
expect("pin F18 unbound text caught as text_hold_unbound",
       "text_hold_unbound" in kinds_of(k, "text_hold"), str(k))
k = wg_kinds(FX5 / "F18ctl")
expect("pin F18ctl ordinary hold failure (not unbound)",
       "text_hold" in kinds_of(k, "text_hold")
       and "text_hold_unbound" not in kinds_of(k, "text_hold"),
       str(k))
k = wg_kinds(FX5 / "F19")
expect("pin F19 statement without wordTimes caught",
       "statement_no_wordtimes" in kinds_of(k, "text_hold"),
       str(k))
k = wg_kinds(FX5 / "F20")
expect("pin F20 unanchored count caught",
       "count_unanchored" in kinds_of(k, "count_window")
       and "text_hold_unbound" in kinds_of(k, "text_hold"),
       str(k))
k = wg_kinds(FX5 / "F21")
expect("pin F21 band draw start caught",
       "band_draw_start" in kinds_of(k, "band_draw"), str(k))
k = wg_kinds(FX5 / "F21ctl")
expect("pin F21ctl ordinary band draw failure",
       "band_draw" in kinds_of(k, "band_draw")
       and "band_draw_start" not in kinds_of(k, "band_draw"),
       str(k))
for name in ("F22", "F22ctl"):
    k = wg_kinds(FX5 / name)
    expect(f"pin {name} first_reveal caught",
           "first_reveal" in kinds_of(k, "first_reveal"), str(k))

# --- C. harvest-6 window-gates fixtures ----------------------
f1 = FX6 / "f1"
sl = json.loads((f1 / "wg-base.shotlist.json").read_text())
mf = json.loads((f1 / "wg-base.manifest.json").read_text())
out = wg.compute(sl, mf, LIMITS)["window_gates"]
expect("pin h6 f1 base passes",
       # v2.11 (CE-6, F-42): the base fixture carries
       # subjects only for text_hold + first_reveal; the
       # other gates' verdict is the derived NOT_APPLICABLE,
       # not the v2.10 vacuous "pass" over zero checked.
       all(s["status"] in ("pass", "not_applicable")
           for s in out.values())
       and out["text_hold"]["status"] == "pass"
       and out["first_reveal"]["status"] == "pass",
       str({g: s["status"] for g, s in out.items()}))
for tag in ("wg-m3-manifest-only-shot.manifest.json",
            "wg-only47b.manifest.json"):
    mf = json.loads((f1 / tag).read_text())
    out = wg.compute(sl, mf, LIMITS)["window_gates"]
    allk = [v.get("kind") for s in out.values()
            for v in s.get("violations", [])]
    expect(f"pin h6 f1 {tag} shot-set mismatch caught (parity)",
           "manifest_parity" in allk, str(allk))
f4 = FX6 / "f4"
mf = json.loads((f4 / "wg-base.manifest.json").read_text())
for tag in ("wg-m1-reversed.shotlist.json",
            "wg-m2-out-past-end.shotlist.json"):
    sl = json.loads((f4 / tag).read_text())
    out = wg.compute(sl, mf, LIMITS)["window_gates"]
    expect(f"pin h6 f4 {tag} window bounds caught",
           "window_bounds" in kinds_of(
               {g: (s["status"], [v.get("kind") for v in
                                  s.get("violations", [])])
                for g, s in out.items()}, "text_hold"),
           str(out["text_hold"]))

# --- D. harvest-6 word-sync fixtures -------------------------
f5 = FX6 / "f5"
sl = json.loads((f5 / "number.shotlist.json").read_text())
for tag in ("number.asr.json", "number-control.asr.json"):
    asr = json.loads((f5 / tag).read_text())
    atoms = asr if isinstance(asr, list) else asr.get("words", [])
    v, _st = wsa.audit(sl, atoms, 0.05, 0.20)
    expect(f"pin h6 f5 {tag} value-equal number forms pass",
           v == [], str(v[:2]))
RT = FX6 / "rt"
for name, want in (("bE050", 0), ("bE051", 1),
                   ("bL200", 0), ("bL201", 1)):
    d = RT / name
    sl = json.loads((d / "shotlist.json").read_text())
    asr = json.loads((d / "asr.json").read_text())
    atoms = asr if isinstance(asr, list) else asr.get("words", [])
    v, _st = wsa.audit(sl, atoms, 0.05, 0.20)
    expect(f"pin h6 {name} tolerance boundary ({want} violation)",
           len(v) == want, str(v[:2]))
d = RT / "fE_groups"
sl = json.loads((d / "shotlist.json").read_text())
asr = json.loads((d / "asr.json").read_text())
atoms = asr if isinstance(asr, list) else asr.get("words", [])
v, _st = wsa.audit(sl, atoms, 0.05, 0.20)
expect("pin h6 RT-01 groups-mode early reveal caught",
       any("group" in x and "BEFORE its spoken onset" in x
           for x in v), str(v[:3]))

# --- E. harvest-6 validator D6 boundary pair -----------------
for name, want in (("base", False), ("bD6_1599", True),
                   ("bD6_1600", False)):
    rc, out = run_validator(RT / name, s="shotlist.json",
                            p="pool.json", c="cues.json")
    non_fidelity = [ln for ln in out.splitlines()
                    if "text fidelity" not in ln
                    and "VALIDATOR" not in ln]
    expect(f"pin h6 {name} D6 quote-hold boundary "
           f"(violation={want})",
           any("quote hold" in ln for ln in non_fidelity) == want,
           str(non_fidelity[:2]))

# --- F. harvest-6 f7: E8 sealed-data window gates ------------
packet = ROOT / "docs" / "ledger" / "task" / "e8-panic-1792"
sl = json.loads((packet / "shotlist.json").read_text())
mf = json.loads((packet / "manifest.json").read_text())
out = wg.compute(sl, mf, LIMITS)["window_gates"]
credit_ids = sorted(v.get("shot_id") for v in
                    out["text_hold"].get("violations", [])
                    if v.get("kind") == "credit_hold")
expect("pin h6 f7 E8 text_hold fails on the 4 known credits",
       out["text_hold"]["status"] == "fail"
       and credit_ids == ["E8_04", "E8_08", "E8_13", "E8_21"],
       str(credit_ids))
expect("pin h6 f7 E8 plate_lead fails (1), other gates pass",
       out["plate_lead"]["status"] == "fail"
       and len(out["plate_lead"].get("violations", [])) == 1
       and all(out[g]["status"] == "pass" for g in
               ("count_window", "first_reveal"))
       # v2.11 (CE-6, F-42): E8's sealed data has no band
       # subjects (zero kind="band" elements, zero
       # bandWindow props), so band_draw derives
       # NOT_APPLICABLE instead of the vacuous "pass".
       and out["band_draw"]["status"] in ("pass",
                                          "not_applicable"),
       str({g: s["status"] for g, s in out.items()}))

# --- G. harvest-6 SRT fixtures -------------------------------
SRTD = FX6 / "srt"
for name, narr in (("f6_1000.srt", "f6_narration.txt"),
                   ("f6_1001.srt", "f6_narration.txt"),
                   ("f6b_10w.srt", "f6b_narration.txt")):
    try:
        pub.validate_srt((SRTD / name).read_bytes(),
                         (SRTD / narr).read_text(), [])
        got = "passed"
    except ValueError as e:
        got = str(e)
    expect(f"pin h6 {name} reading-speed ceiling bites",
           "reading-speed" in got, got[:120])
for name in ("ov332.srt", "ov333.srt"):
    try:
        pub.validate_srt((SRTD / name).read_bytes(),
                         (SRTD / "rt_narration.txt").read_text(),
                         [])
        got = True
    except ValueError:
        got = False
    expect(f"pin h6 {name} overlap boundary passes", got)
# extra-words SRT: a legal-speed SRT carrying MORE words than
# the narration, with a timing record — v2.7 died with an
# uncaught IndexError (audit-5 lead); v2.9 names it.
narr = "one two three four"
wt = [(0, 400), (500, 900), (1000, 1400), (1500, 1900)]
extra = ("1\n00:00:00,000 --> 00:00:02,000\none two three\n\n"
         "2\n00:00:02,000 --> 00:00:04,000\nfour five six\n")
try:
    pub.validate_srt(extra.encode(), narr, [], word_times=wt)
    got = "passed"
except ValueError as e:
    got = "ValueError: " + str(e)
except IndexError:
    got = "IndexError"
expect("pin extra-words SRT is a named ValueError, not "
       "IndexError", got.startswith("ValueError"), got[:120])

# --- H. mutation spot-checks ---------------------------------
MUTS = {
    "h6_RT01_groups_mode": (
        "word_sync_audit.py",
        [["        if shot[\"template\"] == \"KineticStatement\" "
          "and st.get(\"groups\") \\\n                and not "
          "st.get(\"words\"):",
          "        if False and shot[\"template\"] == "
          "\"KineticStatement\" and st.get(\"groups\") \\\n"
          "                and not st.get(\"words\"):"]]),
    "h5_F27_binding_threshold": (
        "validate_shotlist.py",
        [["BINDING_MIN_SHARED_WORDS = 2  #",
          "BINDING_MIN_SHARED_WORDS = 1  #"]]),
    "h5_F1F2_merged_cue_sanity": (
        "validate_shotlist.py",
        [["            for j, cid in enumerate(cue_ids):\n"
          "                cspan = cues[cid]",
          "            for j, cid in enumerate([]):\n"
          "                cspan = cues[cid]"]]),
    "h5_F17_negative_lead": (
        "window_gates.py",
        [["                elif lead < -max_lead - EPS:",
          "                elif False and lead < -max_lead - EPS:"]]),
    "h5_F21_band_draw_start": (
        "window_gates.py",
        [["            if float(draw[\"from\"]) < 0 - EPS:",
          "            if False:"]]),
    "h6_F6_wps_ceiling": (
        "publication_step.py",
        [["        if (end - start) < rate_need_ms - 1e-9:",
          "        if (end - start) < rate_need_ms - "
          "TIMING_TOLERANCE_MS:"]]),
}


def load_mutated(fname, edits):
    src_path = (HERE / fname) if (HERE / fname).is_file() \
        else (ROOT / "scripts" / fname)
    text = src_path.read_text()
    for old, new in edits:
        assert text.count(old) == 1, \
            f"mutation anchor not unique in {fname}: {old[:60]}"
        text = text.replace(old, new)
    td = tempfile.mkdtemp()
    # Suites clean their own scratch on exit (2026-12-05): the
    # mutated-module directory is registered for removal at
    # process exit; the module stays loaded and usable until then.
    atexit.register(shutil.rmtree, td, ignore_errors=True)
    p = Path(td) / fname
    p.write_text(text)
    spec = importlib.util.spec_from_file_location(
        "mutated_" + fname.replace(".py", ""), p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# RT-01: groups branch disabled -> the group-timing violation
# must disappear (the liveness guard may fire instead — a
# different verdict, which is the point of the guard).
mut = load_mutated(*MUTS["h6_RT01_groups_mode"])
d = RT / "fE_groups"
sl = json.loads((d / "shotlist.json").read_text())
asr = json.loads((d / "asr.json").read_text())
atoms = asr if isinstance(asr, list) else asr.get("words", [])
v, _st = mut.audit(sl, atoms, 0.05, 0.20)
expect("mutation RT-01 loses the groups-mode verdict",
       not any("BEFORE its spoken onset" in x for x in v),
       str(v[:3]))

# F27: threshold 2 -> 1 -> the one-shared-word binding passes.
mut = load_mutated(*MUTS["h5_F27_binding_threshold"])
with tempfile.TemporaryDirectory() as td:
    argv = ["validate_shotlist.py", "--shotlist",
            str(FX5 / "F27" / "s.json"), "--pool",
            str(FX5 / "F27" / "p.json"), "--cues",
            str(FX5 / "F27" / "c.json"), "--assets-dir",
            str(FX5 / "F27" / "assets"), "--limits",
            str(HERE.parent / "src" / "limits.json"),
            "--spec",
            str(HERE.parent / "src"
                / "deliverable-spec.json")]
    old_argv = sys.argv
    sys.argv = argv
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), \
                contextlib.redirect_stderr(buf):
            mut.main()
    except SystemExit:
        pass
    finally:
        sys.argv = old_argv
    out = buf.getvalue()
expect("mutation F27 threshold loses the binding verdict",
       "binding threshold" not in out, out[:200])

# F1/F2: merged-cue loop emptied -> the merged-cue violation
# must disappear.
mut = load_mutated(*MUTS["h5_F1F2_merged_cue_sanity"])
with tempfile.TemporaryDirectory() as td:
    argv = ["validate_shotlist.py", "--shotlist",
            str(FX5 / "F1" / "s.json"), "--pool",
            str(FX5 / "F1" / "p.json"), "--cues",
            str(FX5 / "F1" / "c.json"), "--limits",
            str(HERE.parent / "src" / "limits.json"),
            "--spec",
            str(HERE.parent / "src"
                / "deliverable-spec.json")]
    old_argv = sys.argv
    sys.argv = argv
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), \
                contextlib.redirect_stderr(buf):
            mut.main()
    except SystemExit:
        pass
    finally:
        sys.argv = old_argv
    out = buf.getvalue()
expect("mutation F1/F2 loses the merged-cue verdict",
       "merged cue" not in out, out[:200])

# F17: negative-lead branch disabled -> plate_lead passes.
# PM-B13-5 addendum: the mutated window_gates copies are
# staged in /tmp, so compute()'s fail-closed default spec
# load cannot resolve there; the harness passes the
# shipped spec explicitly, as production callers do.
SPEC_DOC = json.loads(
    (HERE.parent / "src" / "deliverable-spec.json")
    .read_text())
mut = load_mutated(*MUTS["h5_F17_negative_lead"])
k = mut.compute(json.loads((FX5 / "F17" / "s.json").read_text()),
                json.loads((FX5 / "F17" / "m.json").read_text()),
                LIMITS, SPEC_DOC)["window_gates"]
expect("mutation F17 loses the plate_lead verdict",
       "plate_lead" not in [v.get("kind") for v in
                            k["plate_lead"].get("violations", [])],
       str(k["plate_lead"]))

# F21: band-draw start branch disabled -> band_draw_start gone.
mut = load_mutated(*MUTS["h5_F21_band_draw_start"])
k = mut.compute(json.loads((FX5 / "F21" / "s.json").read_text()),
                json.loads((FX5 / "F21" / "m.json").read_text()),
                LIMITS, SPEC_DOC)["window_gates"]
expect("mutation F21 loses the band_draw_start verdict",
       "band_draw_start" not in [v.get("kind") for v in
                                 k["band_draw"].get("violations",
                                                    [])],
       str(k["band_draw"]))

# F6: ceiling discounted by the tolerance -> the 1001 ms
# boundary fixture passes (1001 < 1333.33 - 333 is false
# only in the mutated comparison; the real ceiling bites).
mut = load_mutated(*MUTS["h6_F6_wps_ceiling"])
try:
    mut.validate_srt((SRTD / "f6_1001.srt").read_bytes(),
                     (SRTD / "f6_narration.txt").read_text(), [])
    got = "passed"
except ValueError as e:
    got = str(e)
expect("mutation F6 loses the reading-speed verdict",
       got == "passed", got[:120])

print()
if FAILS:
    print(f"{len(FAILS)} pinning case(s) FAILED")
    sys.exit(1)
print("all pinning cases pass")
