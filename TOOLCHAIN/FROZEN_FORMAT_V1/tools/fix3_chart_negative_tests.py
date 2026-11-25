#!/usr/bin/env python3
"""v2.10 fix round (task/v210-fix3) — DualLineChart placement:
the same-value-at-the-minimum corner (D2) and label/marker
clearance (D4).

D2 (lab F-CHART-1): a DualLineChart whose two series end at
the SAME value at the axis minimum was unrepresentable in
v2.9 — the in-loop series-name search (offsets {0, +h, -h,
+2h}, then clamp) threw "series name cannot be placed clear
of the callouts" for whichever series was declared second,
before the post-loop joint stagger could run. Five
configurations attempted in the lab; the control (both
series ending mid-range) laid out. The fixture below is the
lab's S14 with the futures line ending at the spot close
($10.80 = the shared axis minimum), in both declaration
orders, at both resolutions.

D4 (lab LF-COLD-1, cold-review accepted + the lab's own S14
catch): callout placement never tested the OTHER series'
point markers — on the lab's original S14 the SPOT start
dot painted over the FUTURES start callout "$46.80", hiding
its middle digits, and the shipped chart's endpoint cluster
still crowds (the SPOT name sits on its endpoint marker).
Placement now treats every point disc as an obstacle, and
this suite asserts the invariant on the built manifest:
every callout/name box clears every point disc (4 px
clearance, the layout's own convention) and every other
callout/name box.

The base shot is the lab's sealed S14 (Silver Thursday
exercise), embedded verbatim; variants mutate only the
series values named above.

Run: python3 TOOLCHAIN/FROZEN_FORMAT_V1/tools/\
fix3_chart_negative_tests.py
"""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "build_manifest.mjs"

FAILS = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


S14 = {
    "shot_id": "S14", "start": 0.0, "end": 6.633,
    "duration_s": 6.633,
    "narration": {"cue_ids": ["LAB_027", "LAB_028"]},
    "template": "DualLineChart",
    "props": {
        "chart": {"reveal": [0.4, 2.4], "out": 6.633, "series": [
            {"name": "SPOT", "points": [
                {"label": "JAN 17", "value": 50.0,
                 "valueText": "$50.00"},
                {"label": "JAN 22", "value": 34.0},
                {"label": "MAR 10", "value": 29.75,
                 "valueText": "$29.75"},
                {"label": "MAR 25", "value": 20.2},
                {"label": "MAR 26", "value": 15.8},
                {"label": "MAR 27", "value": 10.8,
                 "valueText": "$10.80"}]},
            {"name": "FUTURES", "points": [
                {"label": "JAN 17", "value": 44.0,
                 "valueText": "$44.00"},
                {"label": "JAN 22", "value": 33.5},
                {"label": "MAR 10", "value": 27.9},
                {"label": "MAR 25", "value": 18.6},
                {"label": "MAR 26", "value": 15.1},
                {"label": "MAR 27", "value": 14.0,
                 "valueText": "$14.00"}]}]},
        "source": "SPOT: SEC STAFF REPORT (1982) · FUTURES: "
                  "ILLUSTRATIVE CONVERGENCE",
        "title": {"text": "SILVER — SPOT VS FUTURES, 1980",
                  "reveal": [0.25, 0.95], "out": 6.633},
        "focal": {"x": 0.5, "y": 0.3}},
    "asset_id": "photo-bar-jm100",
    "asset": {"file": "photo-bar-jm100.jpg"},
}


def build(shot, w, h, tmp):
    sp = Path(tmp) / "sl.json"
    sp.write_text(json.dumps({"shots": [shot]}))
    out = Path(tmp) / "m.json"
    r = subprocess.run(
        ["node", str(MANIFEST), str(sp), str(out),
         str(w), str(h), "30"],
        capture_output=True, text=True)
    if r.returncode != 0:
        return None, (r.stdout + r.stderr).strip()
    return json.loads(out.read_text()), ""


def clearance_problems(manifest, s):
    """Every callout/name box must clear every point disc
    and every other callout/name box by the layout's 4 px
    convention (scaled). Returns a list of problems."""
    problems = []
    for sh in manifest["shots"]:
        for el in sh["elements"]:
            if el.get("chartKind") != "DualLineChart":
                continue
            g = el["geometry"]
            discs = []
            for ser in g["series"]:
                pts = ser["line"]
                for i, (cx, cy) in enumerate(pts):
                    r = (10 if i == len(pts) - 1 else 5.5) * s
                    discs.append((cx, cy, r))
            boxes = g["callouts"]
            clear = 4 * s
            # Name boxes are placed under the layout's
            # value-height discipline (their painted height
            # is smaller); judge them at that height.
            name_h = max(b["h"] for b in boxes)
            names = {ser["name"] for ser in g["series"]}

            def eff_h(b):
                return name_h if b["text"] in names else b["h"]
            # A designed placement can sit at exactly the
            # 4 px clearance; allow float dust under it.
            eps = 0.01
            for b in boxes:
                for (cx, cy, r) in discs:
                    if not (b["x"] + b["w"] + clear <= cx - r + eps
                            or cx + r + clear <= b["x"] + eps
                            or b["y"] + eff_h(b) + clear <= cy - r + eps
                            or cy + r + clear <= b["y"] + eps):
                        problems.append(
                            f"label {b['text']!r} at "
                            f"({b['x']},{b['y']}) touches the "
                            f"marker at ({cx},{cy}) r={r}")
            for i, a in enumerate(boxes):
                for b in boxes[i + 1:]:
                    if not (a["x"] + a["w"] + clear <= b["x"] + eps
                            or b["x"] + b["w"] + clear <= a["x"] + eps
                            or a["y"] + eff_h(a) + clear <= b["y"] + eps
                            or b["y"] + eff_h(b) + clear <= a["y"] + eps):
                        problems.append(
                            f"labels {a['text']!r} and "
                            f"{b['text']!r} overlap")
    return problems


def variant(**kw):
    shot = copy.deepcopy(S14)
    series = shot["props"]["chart"]["series"]
    if "futures_end" in kw:
        v = kw["futures_end"]
        series[1]["points"][-1]["value"] = v
        series[1]["points"][-1]["valueText"] = f"${v:.2f}"
    if "spot_end" in kw:
        v = kw["spot_end"]
        series[0]["points"][-1]["value"] = v
        series[0]["points"][-1]["valueText"] = f"${v:.2f}"
    if "futures_start" in kw:
        v = kw["futures_start"]
        series[1]["points"][0]["value"] = v
        series[1]["points"][0]["valueText"] = f"${v:.2f}"
    if kw.get("swap"):
        series.reverse()
    return shot


with tempfile.TemporaryDirectory() as tmp:
    # Control: the shipped S14 builds and clears at both
    # resolutions.
    for (w, h) in ((1920, 1080), (960, 540)):
        m, err = build(S14, w, h, tmp)
        expect(f"control shipped S14 builds at {w}x{h}",
               m is not None, err)
        if m:
            probs = clearance_problems(m, h / 1080)
            expect(f"control shipped S14 clearance at {w}x{h}",
                   probs == [], "; ".join(probs[:3]))

    # D2: both series end at the same value at the axis
    # minimum — the lab's unrepresentable shape, both
    # declaration orders, both resolutions.
    for swap in (False, True):
        for (w, h) in ((1920, 1080), (960, 540)):
            shot = variant(futures_end=10.8, swap=swap)
            m, err = build(shot, w, h, tmp)
            order = "FUTURES-first" if swap else "SPOT-first"
            expect(f"D2 same-value-at-minimum builds "
                   f"({order}, {w}x{h})", m is not None, err)
            if m:
                probs = clearance_problems(m, h / 1080)
                expect(f"D2 clearance ({order}, {w}x{h})",
                       probs == [], "; ".join(probs[:3]))

    # D2 control: both series ending mid-range laid out in
    # v2.9 and must still lay out.
    shot = variant(spot_end=25.0, futures_end=25.0)
    m, err = build(shot, 1920, 1080, tmp)
    expect("D2 control same-value mid-range builds",
           m is not None, err)
    if m:
        probs = clearance_problems(m, 1.0)
        expect("D2 control clearance", probs == [],
               "; ".join(probs[:3]))

    # D4: the original lab shape — FUTURES starts at $46.80,
    # its start callout above its point, the SPOT start dot
    # inside the callout box at 540p under v2.9 placement.
    for (w, h) in ((1920, 1080), (960, 540)):
        shot = variant(futures_start=46.8)
        m, err = build(shot, w, h, tmp)
        expect(f"D4 $46.80 start builds at {w}x{h}",
               m is not None, err)
        if m:
            probs = clearance_problems(m, h / 1080)
            expect(f"D4 no label touches a marker at {w}x{h}",
                   probs == [], "; ".join(probs[:3]))

print()
if FAILS:
    print(f"{len(FAILS)} FAILING: {FAILS}")
    sys.exit(1)
print("ALL PASS")
