#!/usr/bin/env python3
"""Negative tests from red-team harvest 7 (2026-11-25).

Owner's-pack audit §1 (coordinator-verified, exact repro in
tools/redteam_fixtures/harvest7/repro1, copied verbatim from
runtime/red-team/harvest7-owner-audit/repro1):

  A DocPage band dict missing one key ('y1') raised KeyError at
  the validator's direct-index bounds check; main()'s catch-all
  (v2.6, red-team G6) printed ONE generic "malformed input"
  violation and discarded every violation the accumulator had
  already collected — shot 1's five real violations vanished
  behind the generic line, and no later shot was checked.

The fix (v2.7 fix round 1): band/focus/crop geometry is
shape-checked per shot — a missing or non-numeric key is a
NAMED malformed-geometry violation for that shot and the run
continues; the same treatment covers the pool text_block in
check_band_fit and the pool face box in check_focal_face; and
the catch-all no longer substitutes — violations collected
before an unexpected error are still reported, with the
malformed note added.

Cases:
  both  — S1's violations AND a named band violation for
          S2-DocPage; never the single generic line.
  s1    — unchanged: exactly the 5 pre-fix violations.
  s2    — the named band violation, no generic KeyError line.
  focus/crop/text_block mutations of the same class, built in
  a temp dir from the repro inputs: named per-shot violation,
  run continues, no traceback anywhere.

Run: python3 tools/harvest7_negative_tests.py  (exit 0 = green)
"""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "redteam_fixtures" / "harvest7" / "repro1"
VALIDATOR = HERE / "validate_shotlist.py"

S1_VIOLATIONS = [
    "S1-BarChart: BarChart requires an asset",
    "S1-BarChart: chart title over 56 chars",
    "S1-BarChart: chart-title hold 4.90s < required 6.00s (D6)",
    "S1-BarChart: no real-image backing and no text element"
    " — empty shot",
]


def run_validate(shotlist, pool, cues, assets):
    return subprocess.run(
        [sys.executable, str(VALIDATOR), "--shotlist", str(shotlist),
         "--pool", str(pool), "--cues", str(cues),
         "--assets-dir", str(assets)],
        capture_output=True, text=True)


def main() -> int:
    fails = 0

    def expect(name, cond, detail=""):
        nonlocal fails
        print(("PASS " if cond else "FAIL ") + name
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails += 1

    pool = FIX / "pool.json"
    cues = FIX / "cues.json"
    assets = FIX / "assets"

    # --- both shots: nothing swallowed -------------------------
    r = run_validate(FIX / "shotlist-both.json", pool, cues, assets)
    out = r.stdout + r.stderr
    expect("harvest7 both: exit 1", r.returncode == 1,
           f"exit {r.returncode}")
    for text in S1_VIOLATIONS:
        expect(f"harvest7 both: S1 violation kept ({text[:44]}…)",
               text in out, out[:300])
    # v2.11 Batch 8 (CE-B8-1): the authored band is a
    # deleted key — S2's malformed band dict is refused
    # by name as an authored band, never a KeyError.
    expect("harvest7 both: named band violation for S2-DocPage",
           any("S2-DocPage" in line and "band" in line
               and "deleted" in line
               for line in out.splitlines()), out[:300])
    expect("harvest7 both: not the single generic line",
           "VALIDATOR FAIL (1 violations)" not in out
           and "malformed input: KeyError" not in out, out[:300])
    expect("harvest7 both: no traceback", "Traceback" not in out)

    # --- shot 1 alone: behaviour unchanged ----------------------
    r = run_validate(FIX / "shotlist-s1.json", pool, cues, assets)
    out = r.stdout + r.stderr
    expect("harvest7 s1: exit 1 with exactly 5 violations",
           r.returncode == 1 and "VALIDATOR FAIL (5 violations):"
           in out, out[:300])
    for text in S1_VIOLATIONS + [
            "narration coverage broken: cue C2 is not covered"]:
        expect(f"harvest7 s1: violation kept ({text[:44]}…)",
               text in out, out[:300])

    # --- shot 2 alone: named violation, no generic line ---------
    r = run_validate(FIX / "shotlist-s2.json", pool, cues, assets)
    out = r.stdout + r.stderr
    expect("harvest7 s2: exit 1", r.returncode == 1,
           f"exit {r.returncode}")
    expect("harvest7 s2: named band violation",
           any("S2-DocPage" in line and "band" in line
               and "deleted" in line
               for line in out.splitlines()), out[:300])
    expect("harvest7 s2: no generic KeyError line",
           "malformed input: KeyError" not in out, out[:300])
    expect("harvest7 s2: no traceback", "Traceback" not in out)

    # --- same-class mutations: focus / crop / text_block --------
    base_sl = json.loads((FIX / "shotlist-s2.json").read_text())
    base_pool = json.loads(pool.read_text())

    def mutated(name, edit_sl=None, edit_pool=None,
                fragment="malformed"):
        sl = copy.deepcopy(base_sl)
        pl = copy.deepcopy(base_pool)
        if edit_sl:
            edit_sl(sl["shots"][0])
        if edit_pool:
            edit_pool(pl)
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / "sl.json").write_text(json.dumps(sl))
            (td / "pl.json").write_text(json.dumps(pl))
            r = run_validate(td / "sl.json", td / "pl.json",
                             cues, assets)
        out = r.stdout + r.stderr
        expect(f"harvest7 {name}: exit 1, named violation, "
               f"no generic line, no traceback",
               r.returncode == 1
               and "malformed input: KeyError" not in out
               and "Traceback" not in out
               and any("S2-DocPage" in line and fragment in line
                       for line in out.splitlines()),
               out[:300])

    def fix_band(shot):
        # v2.11 Batch 8 (CE-B8-1): the Class I "fix" for
        # an authored band is its deletion — the shot
        # becomes a focus-only DocPage and the mutation
        # under test is the only defect left.
        shot["props"].pop("band", None)
        shot["props"].pop("bandWindow", None)

    mutated("focus-missing-key",
            lambda s: (fix_band(s), s["props"].__setitem__(
                "focus", {"x0": 0.2, "y0": 0.2, "y1": 0.8})))
    mutated("crop-non-numeric",
            lambda s: (fix_band(s), s["props"].__setitem__(
                "crop", {"x0": "0.1", "y0": 0.1,
                         "x1": 0.9, "y1": 0.9})))
    mutated("band-not-an-object",
            lambda s: s["props"].__setitem__("band", [0.15, 0.3]),
            fragment="deleted")
    mutated("text_block-non-numeric",
            lambda s: (fix_band(s), s["props"].__setitem__(
                "passage", {"lines": [0, 1]})),
            lambda pl: pl["assets"]["A1"].__setitem__(
                "text_block", {"x0": "0.1", "y0": 0.1,
                               "x1": 0.9, "y1": 0.9}),
            fragment="text_block")

    print(f"harvest7_negative_tests: "
          f"{'FAIL' if fails else 'PASS'} ({fails} failing)")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
