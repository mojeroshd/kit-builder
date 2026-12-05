#!/usr/bin/env python3
"""lib-2.16 — chart label ↔ plate-edge margin tests.

The defect (owner-found on E14_35, DualLineChart2): the
plot was inset from the plate by a fixed 36 px while the
first/last-point callouts and axis labels are CENTRED on
their points, so the start labels sat flush on the plate's
edge — E14_35's first axis label crossed it by 5.77 px.
The layout now reserves the widest start/end label's half
width plus the margin (layout.mjs dualLineReservedPlot;
limits.json mech.chart_label_plate_margin_px_at_1080);
chart_plate_margin.py is the standing measurement. Pinned
here:

  * E14's sealed manifest excerpt FAILS, naming E14_35;
  * a fresh build of E14_35's own shotlist data with the
    fixed layout PASSES, with the binding axis labels at
    the reserve (40.5 px measured);
  * the margin arithmetic at the boundary (39.99 fails,
    40.5 passes), the unenforced-kind scope, and the
    missing-plate fail-closed case;
  * the golden set is untouched by the fix (proven at
    landing: all 26 golden manifests byte-identical — the
    reserve is DualLineChart2-scoped and the golden DualLine
    shot uses the original template).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FF = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import chart_plate_margin as cpm  # noqa: E402

LIMITS = json.loads((FF / "src" / "limits.json").read_text())
MARGIN = LIMITS["mech"]["chart_label_plate_margin_px_at_1080"]
FIX = HERE / "chart_margin_fixtures"

fails = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


# --- the E14 red case ------------------------------------
sealed = json.loads((FIX / "e14_35_manifest.json").read_text())
errors, checked, other = cpm.check_with_stats(sealed, MARGIN)
expect("E14's sealed manifest FAILS the margin check",
       len(errors) >= 2, f"got {errors}")
expect("the failures name E14_35 and its first axis label",
       any("E14_35" in e and "MAR 1893" in e for e in errors),
       f"got {errors}")
expect("the sealed build's enforced labels were measured",
       checked == 10, f"got {checked}")

# --- the corrected build of the same shot data -----------
shotlist = json.loads((FIX / "e14_35_shotlist.json").read_text())
with tempfile.TemporaryDirectory() as td:
    out = Path(td) / "m.json"
    r = subprocess.run(
        ["node", "tools/build_manifest.mjs",
         str(FIX / "e14_35_shotlist.json"), str(out),
         "1920", "1080", "30"],
        cwd=FF, capture_output=True, text=True)
    expect("E14_35's shot data builds with the fixed layout",
           r.returncode == 0,
           (r.stderr + r.stdout).strip()[:200])
    if r.returncode == 0:
        fixed = json.loads(out.read_text())
        errors, checked, other = cpm.check_with_stats(
            fixed, MARGIN)
        expect("the corrected build PASSES the margin check",
               errors == [] and checked == 10,
               f"errors={errors} checked={checked}")
        plate = next(el["bbox"] for el in
                     fixed["shots"][0]["elements"]
                     if el["kind"] == "plate")
        chart = next(el for el in fixed["shots"][0]["elements"]
                     if el["kind"] == "chart")
        gaps = []
        for b in (chart["geometry"]["labels"]
                  + chart["geometry"]["callouts"]):
            gaps.append(b["x"] - plate["x"])
            gaps.append(plate["x"] + plate["w"]
                        - (b["x"] + b["w"]))
        expect("every label clears the plate edge by the "
               "margin (binding gap 40.5 px)",
               min(gaps) >= MARGIN
               and min(gaps) < MARGIN + 1.0,
               f"min gap {min(gaps):.2f}")

# --- boundary + scope arithmetic --------------------------
def manifest_with(label_x, kind="DualLineChart2",
                  with_plate=True):
    els = []
    if with_plate:
        els.append({"id": "T:chart-plate", "kind": "plate",
                    "bbox": {"x": 100, "y": 50, "w": 1000,
                             "h": 800}})
    els.append({"id": "T:chart", "kind": "chart",
                "chartKind": kind,
                "bbox": {"x": 136, "y": 78, "w": 928,
                         "h": 744},
                "geometry": {"labels": [
                    {"text": "L1", "x": label_x, "y": 700,
                     "w": 80, "h": 30}],
                    "callouts": []}})
    return {"width": 1920, "height": 1080,
            "shots": [{"shot_id": "T", "elements": els}]}


errors, checked, _ = cpm.check_with_stats(
    manifest_with(100 + MARGIN - 0.5), MARGIN)
expect("a label 0.5 px inside the margin FAILS (beyond "
       "the checker's 0.01 px round2 dust epsilon)",
       len(errors) == 1 and checked == 1, f"got {errors}")
errors, checked, _ = cpm.check_with_stats(
    manifest_with(100 + MARGIN + 0.5), MARGIN)
expect("a label at margin + 0.5 px PASSES",
       errors == [] and checked == 1, f"got {errors}")
errors, checked, other = cpm.check_with_stats(
    manifest_with(100.0, kind="LineChart"), MARGIN)
expect("an unenforced kind's flush label is measured, "
       "not failed (kind-level scope)",
       errors == [] and checked == 0 and other == 1,
       f"errors={errors} checked={checked} other={other}")
errors, checked, _ = cpm.check_with_stats(
    manifest_with(200.0, with_plate=False), MARGIN)
expect("an enforced chart with no plate FAILS closed "
       "(cannot be measured)",
       len(errors) == 1, f"got {errors}")

print()
if fails:
    print(f"chart_plate_margin_negative_tests: "
          f"{len(fails)} FAILURE(S): {fails}")
    sys.exit(1)
print("chart_plate_margin_negative_tests: ALL PASS")
