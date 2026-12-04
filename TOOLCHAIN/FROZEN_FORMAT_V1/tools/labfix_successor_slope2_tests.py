#!/usr/bin/env python3
"""Lab template-fix (fix-design v2, Stage 2) — SlopeChart2
successor tests.

  * M14: LAB_07's coincident endpoints — after values 6,6
    and 40,40 (and before values 20,20) paint as single
    dots while two labels claim them. The successor draws
    a leader from every coincident-group member's dot to
    its label's edge and proves at build time that the
    group's labels are pairwise disjoint.
  * Non-coincident data gets NO leaders and line geometry
    identical to the original's.
  * A3: SlopeChart refused at Episode 14 (table pinned in
    the validator negative tests; the alias is pinned here).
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


def slope_shot(template, lines, highlight="OUTSIDERS"):
    return {"shots": [{
        "shot_id": "T-SL", "template": template, "start": 0.0,
        "duration_s": 17.5, "asset": {"file": "a1.jpg"},
        "props": {"chart": {
            "beforeLabel": "1910", "afterLabel": "1913",
            "lines": lines, "highlight": highlight,
            "reveal": [0.5, 15.8], "out": 17.5},
            "title": {"text": "THE BOARD CHANGED HANDS",
                      "reveal": [0.25, 0.95], "out": 17.5},
            "source": "Fixture Census"}}]}


LAB07 = [
    {"label": "INSIDERS", "before": 4, "beforeText": "4",
     "after": 6, "afterText": "6"},
    {"label": "MEMBER BANKS", "before": 20, "beforeText": "20",
     "after": 6, "afterText": "6"},
    {"label": "CLEARING HOUSE", "before": 20, "beforeText": "20",
     "after": 40, "afterText": "40"},
    {"label": "OUTSIDERS", "before": 50, "beforeText": "50",
     "after": 40, "afterText": "40"}]

SPREAD = [
    {"label": "ALPHA", "before": 4, "beforeText": "4",
     "after": 12, "afterText": "12"},
    {"label": "BETA", "before": 22, "beforeText": "22",
     "after": 30, "afterText": "30"},
    {"label": "GAMMA", "before": 41, "beforeText": "41",
     "after": 48, "afterText": "48"}]


def chart_el(m):
    for s in m["shots"]:
        for el in s["elements"]:
            if el.get("kind") == "chart":
                return el
    return None


ok, m = manifest(slope_shot("SlopeChart2", LAB07))
expect("SlopeChart2 LAB_07 specimen builds", ok, str(m)[:300])
if ok:
    g = chart_el(m)["geometry"]
    leaders = g.get("leaders") or []
    left = [ld for ld in leaders if ld["x1"] == g["axis"]["x1"]]
    right = [ld for ld in leaders if ld["x1"] == g["axis"]["x2"]]
    expect("M14: leaders for the before-side coincident pair (20,20)",
           len(left) == 2, f"left={len(left)}")
    expect("M14: leaders for both after-side pairs (6,6 / 40,40)",
           len(right) == 4, f"right={len(right)}")
    # Every leader starts exactly on a line endpoint and ends
    # on a label edge (a label box's right edge on the left
    # side, left edge on the right side).
    ends = {(ln["x1"], ln["y1"]) for ln in g["lines"]} | \
           {(ln["x2"], ln["y2"]) for ln in g["lines"]}
    expect("M14: every leader starts on a real endpoint",
           all((ld["x1"], ld["y1"]) in ends for ld in leaders))
    lab_edges = set()
    for lab in g["labels"]:
        lab_edges.add(round(lab["x"] + lab["w"], 2))
        lab_edges.add(round(lab["x"], 2))
    expect("M14: every leader ends on a label edge",
           all(round(ld["x2"], 2) in lab_edges for ld in leaders))

ok2, m2 = manifest(slope_shot("SlopeChart2", SPREAD, "GAMMA"))
ok1, m1 = manifest(slope_shot("SlopeChart", SPREAD, "GAMMA"))
expect("SlopeChart2 spread specimen builds", ok2, str(m2)[:200])
expect("original SlopeChart still builds the same data", ok1)
if ok2 and ok1:
    g2, g1 = chart_el(m2)["geometry"], chart_el(m1)["geometry"]
    expect("M14: no coincidence -> no leaders",
           (g2.get("leaders") or []) == [])
    expect("line geometry identical to the original's",
           g2["lines"] == g1["lines"]
           and g2["labels"] == g1["labels"])

expect("A3 table: SlopeChart -> (SlopeChart2, 14)",
       vs.SUPERSEDED_TEMPLATES.get("SlopeChart")
       == ("SlopeChart2", 14))
expect("limits alias: SlopeChart2 -> SlopeChart",
       vs.SUCCESSOR_BASE.get("SlopeChart2") == "SlopeChart")

print("ALL PASS" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
