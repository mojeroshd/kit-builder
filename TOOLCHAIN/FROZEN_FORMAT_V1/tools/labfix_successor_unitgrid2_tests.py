#!/usr/bin/env python3
"""Lab template-fix (fix-design v2, Stage 2) — UnitGrid2
successor tests.

  * M13: the LAB_06 defect — one highlight count for a
    narration with two beats. The successor's `states` carry
    one windowed state per beat; the settled cells show the
    LAST state; exactly one count label per state, the
    non-settled ones marked as time-multiplexed alternatives.
  * A10 (validator): bound elements spanning >= 2 cues with
    no >= 2-entry states list is a violation; with the
    states declared, the same shot is admitted.
  * M12: A13 plate fit — the successor's plate is smaller
    than the original's full plate on the LAB_06 data.
  * A3: UnitGrid refused at Episode 14 (table pinned in the
    validator negative tests; the alias is pinned here).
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


def ug_shot(template, states=None):
    chart = {"total": 25, "reveal": [0.6, 14.3], "out": 15.5}
    if states is None:
        chart.update({"highlighted": 5, "countText": "5 OF 25"})
    else:
        chart["states"] = states
    return {"shots": [{
        "shot_id": "T-UG", "template": template, "start": 0.0,
        "duration_s": 15.5, "asset": {"file": "a1.jpg"},
        "props": {"chart": chart,
                  "caption": {"text": "FIVE OF EVERY TWENTY-FIVE",
                              "reveal": [3.7, 5.3], "out": 15.5},
                  "title": {"text": "ONE FIFTH OF EVERY BANK",
                            "reveal": [0.25, 0.95], "out": 15.5},
                  "source": "Fixture Census"}}]}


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


STATES = [
    {"highlighted": 5, "countText": "5 OF 25", "cue": "C01",
     "anchor": "five of twenty-five", "anchor_onset_s": 1.0,
     "reveal": [1.0, 3.0]},
    {"highlighted": 9, "countText": "9 OF 25", "cue": "C02",
     "anchor": "nine after the merger", "anchor_onset_s": 5.0,
     "reveal": [5.0, 7.0]}]

ok, m = manifest(ug_shot("UnitGrid2", states=STATES))
expect("UnitGrid2 two-state specimen builds", ok, str(m)[:300])
if ok:
    el = chart_el(m)
    g = el["geometry"]
    sts = g.get("states") or []
    expect("M13: geometry carries both states with their windows",
           len(sts) == 2
           and sts[0]["win"] == {"from": 30, "to": 90}
           and sts[1]["win"] == {"from": 150, "to": 210},
           json.dumps(sts))
    on = sum(1 for c in g["cells"] if c["on"])
    expect("M13: settled cells show the last state (9 lit)",
           on == 9, f"on={on}")
    counts = [l for l in g["labels"]
              if l.get("stateIdx") is not None]
    expect("M13: one count label per state; earlier is alt",
           len(counts) == 2
           and counts[0].get("alt") is True
           and counts[1].get("alt") is None,
           json.dumps(counts))
    mech = el.get("mech") or {}
    keys = {e["key"] for e in mech.get("elements", [])}
    expect("M13: mech record carries both state keys",
           "UnitGrid2:state:0" in keys
           and "UnitGrid2:state:1" in keys, str(keys))

ok1s, m1s = manifest(ug_shot("UnitGrid2"))
expect("UnitGrid2 legacy single-state form builds", ok1s)
if ok1s:
    g = chart_el(m1s)["geometry"]
    expect("legacy form: one state, win null, 5 cells lit",
           len(g.get("states") or []) == 1
           and g["states"][0]["win"] is None
           and sum(1 for c in g["cells"] if c["on"]) == 5)

# A10: two bound cues, no states -> violation; with states -> clean.
shot_bad = {"shot_id": "T-UG", "template": "UnitGrid2",
            "props": {"chart": {
                "total": 25, "highlighted": 5,
                "countText": "5 OF 25",
                "beats": [
                    {"cue": "C01", "anchor": "five",
                     "anchor_onset_s": 1.0, "reveal": [1.0, 2.0]},
                    {"cue": "C02", "anchor": "nine",
                     "anchor_onset_s": 5.0, "reveal": [5.0, 6.0]}]}}}
v = vs.Violations()
vs.check_mandatory_by_condition(v, shot_bad, {})
expect("A10: two bound cues without states is a violation",
       any("LABFIX-A10" in it for it in v.items),
       str(v.items))
shot_good = {"shot_id": "T-UG", "template": "UnitGrid2",
             "props": {"chart": {"total": 25, "states": STATES}}}
v = vs.Violations()
vs.check_mandatory_by_condition(v, shot_good, {})
expect("A10: the same beats with states declared is admitted",
       not v.items, str(v.items))

ok1, m1 = manifest(ug_shot("UnitGrid"))
expect("original UnitGrid still builds the same data", ok1)
if ok1 and ok1s:
    p2, p1 = plate_el(m1s)["bbox"], plate_el(m1)["bbox"]
    expect("M12: successor plate hugs grid + readout (smaller)",
           p2["w"] * p2["h"] <= p1["w"] * p1["h"],
           f"succ {p2} vs orig {p1}")

expect("A3 table: UnitGrid -> (UnitGrid2, 14)",
       vs.SUPERSEDED_TEMPLATES.get("UnitGrid")
       == ("UnitGrid2", 14))
expect("limits alias: UnitGrid2 -> UnitGrid",
       vs.SUCCESSOR_BASE.get("UnitGrid2") == "UnitGrid")
expect("A7: UnitGrid2 shares the caption-scaffold envelope",
       "UnitGrid2" in vs.CAPTION_SCAFFOLD_TEMPLATES)

print("ALL PASS" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
