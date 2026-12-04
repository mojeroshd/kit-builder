#!/usr/bin/env python3
"""Lab template-fix (fix-design v2, Stage 2) — WaterfallChart2
successor tests.

  * S4: LAB_09's few-column bridge on a wide plot painted
    slabs. The successor caps the column width at
    MECH.WATERFALL_COL_MAX_PX (260 at 1080p scale) and
    centres the capped group in the plot; each connector
    carries the index of the column it leads into (the
    painter ties the bridge to that column's growth).
  * The uncapped case (many columns) is the original's
    arithmetic exactly — rect geometry identical.
  * A13: the plate hugs columns + labels on the LAB_09
    shape (single-unit data; the lab-1 specimen's $B/$M
    mix is refused by A4 on every name).
  * A3: WaterfallChart refused at Episode 14 (table pinned
    in the validator negative tests; alias pinned here).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FF = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_shotlist as vs  # noqa: E402

fails = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


def manifest(doc):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "s.json"
        p.write_text(json.dumps(doc))
        out = Path(td) / "m.json"
        r = subprocess.run(
            ["node", "tools/build_manifest.mjs", str(p), str(out),
             "1920", "1080", "30"],
            cwd=FF, capture_output=True, text=True)
        if r.returncode == 0:
            return True, json.loads(out.read_text())
        return False, (r.stderr + r.stdout).strip()


def wf_shot(template, start, steps, total):
    return {"shots": [{
        "shot_id": "T-WF", "template": template, "start": 0.0,
        "duration_s": 16.0, "asset": {"file": "a1.jpg"},
        "props": {"chart": {"start": start, "steps": steps,
                            "total": total,
                            "reveal": [0.5, 14.0], "out": 16.0},
                  "title": {"text": "THE RESERVE EMPTIED",
                            "reveal": [0.25, 0.95], "out": 16.0},
                  "source": "Fixture Census"}}]}


FEW = ({"label": "RESERVE", "value": 2800, "valueText": "$2,800M"},
       [{"label": "PAID OUT", "value": -2000,
         "valueText": "-$2,000M"}],
       {"label": "REMAINING", "value": 800, "valueText": "$800M"})

MANY = ({"label": "START", "value": 100, "valueText": "100"},
        [{"label": f"STEP {i}", "value": v, "valueText": str(v)}
         for i, v in enumerate([10, -20, 30, -10, 5], start=1)],
        {"label": "END", "value": 115, "valueText": "115"})


def chart_el(m):
    for s in m["shots"]:
        for el in s["elements"]:
            if el.get("kind") == "chart":
                return el
    return None


def plate_el(m):
    for s in m["shots"]:
        for el in s["elements"]:
            if el.get("id", "").endswith(":chart-plate"):
                return el
    return None


ok, m = manifest(wf_shot("WaterfallChart2", *FEW))
expect("WaterfallChart2 few-column specimen builds", ok,
       str(m)[:300])
ok1f0, m1f0 = manifest(wf_shot("WaterfallChart", *FEW))
if ok:
    el = chart_el(m)
    g = el["geometry"]
    plot = el["bbox"]
    widths = {r["w"] for r in g["rects"]}
    orig_w = chart_el(m1f0)["geometry"]["rects"][0]["w"] \
        if ok1f0 else 0
    expect("S4: column width capped at 260 (1080p scale) — "
           "the original paints slabs on the same data",
           all(w <= 260 for w in widths) and orig_w > 260,
           f"succ {widths} vs orig {orig_w}")
    left_margin = g["rects"][0]["x"] - plot["x"]
    right_margin = (plot["x"] + plot["w"]) - \
        (g["rects"][-1]["x"] + g["rects"][-1]["w"])
    expect("S4: the capped group is centred in the plot",
           abs(left_margin - right_margin) <= 1.0,
           f"left {left_margin} vs right {right_margin}")
    cols = [c.get("col") for c in g["connectors"]]
    expect("S4: connectors carry their column indices",
           cols == [1, 2], str(cols))

ok2, m2 = manifest(wf_shot("WaterfallChart2", *MANY))
ok1, m1 = manifest(wf_shot("WaterfallChart", *MANY))
expect("WaterfallChart2 many-column specimen builds", ok2)
expect("original WaterfallChart still builds the same data", ok1)
if ok1 and ok2:
    g2, g1 = chart_el(m2)["geometry"], chart_el(m1)["geometry"]
    expect("uncapped case: rect geometry identical to the "
           "original's", g2["rects"] == g1["rects"])

ok1f, m1f = manifest(wf_shot("WaterfallChart", *FEW))
if ok and ok1f:
    p2, p1 = plate_el(m)["bbox"], plate_el(m1f)["bbox"]
    expect("A13: successor plate hugs the bridge (smaller)",
           p2["w"] * p2["h"] <= p1["w"] * p1["h"],
           f"succ {p2} vs orig {p1}")

expect("A3 table: WaterfallChart -> (WaterfallChart2, 14)",
       vs.SUPERSEDED_TEMPLATES.get("WaterfallChart")
       == ("WaterfallChart2", 14))
expect("limits alias: WaterfallChart2 -> WaterfallChart",
       vs.SUCCESSOR_BASE.get("WaterfallChart2")
       == "WaterfallChart")

print("ALL PASS" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
