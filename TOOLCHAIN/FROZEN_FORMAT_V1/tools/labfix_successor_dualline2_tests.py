#!/usr/bin/env python3
"""Lab template-fix (fix-design v2, Stage 2) — DualLineChart2
successor tests.

  * M6: the LAB_03 specimen shape — one series flat at a
    constant while the other moves. On the successor, no
    label of the flat series may sit on its own line: every
    flat-series callout/name box is separated from the flat
    line's band. (On the original the same data builds with
    labels on the line — the defect this successor closes.)
  * M5: bound series carry their own windows on the
    geometry; callouts carry dl2 front fractions (first point
    0, last point 1).
  * A3: DualLineChart refused at Episode 14, admitted at 13.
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


def dl_shot(template, bind=False):
    a = {"name": "FULL", "points": [
        {"label": "1900", "value": 100, "valueText": "$100M"},
        {"label": "1901", "value": 100, "valueText": "$100M"},
        {"label": "1902", "value": 100, "valueText": "$100M"}]}
    b = {"name": "SPOT", "points": [
        {"label": "1900", "value": 20, "valueText": "$20M"},
        {"label": "1901", "value": 55, "valueText": "$55M"},
        {"label": "1902", "value": 35, "valueText": "$35M"}]}
    if bind:
        a.update({"cue": "C01", "anchor": "stayed full",
                  "anchor_onset_s": 1.0, "reveal": [1.0, 3.0]})
        b.update({"cue": "C01", "anchor": "the spot price",
                  "anchor_onset_s": 3.0, "reveal": [3.0, 5.0]})
    return {"shots": [{
        "shot_id": "T-DL", "template": template, "start": 0.0,
        "duration_s": 10.0, "asset": {"file": "a1.jpg"},
        "props": {"chart": {"reveal": [0.4, 2.2], "out": 9.8,
                            "series": [a, b]},
                  "title": {"text": "TWO SERIES", "reveal": [0.3, 0.9],
                            "out": 9.8},
                  "source": "Fixture Census"}}]}


def chart_el(m):
    for s in m["shots"]:
        for el in s["elements"]:
            if el.get("kind") == "chart":
                return el
    return None


ok, m = manifest(dl_shot("DualLineChart2", bind=True))
expect("DualLineChart2 flat-series shot builds", ok, str(m)[:200])
el = chart_el(m) if ok else None
if el:
    g = el["geometry"]
    line_y = g["series"][0]["line"][0][1]
    flat_labels = [c for c in g["callouts"]
                   if (c.get("dl2") or {}).get("si") == 0]
    expect("M6: flat series has callouts + name placed",
           len(flat_labels) >= 3, f"got {len(flat_labels)}")
    on_line = []
    for c in flat_labels:
        # separated from the flat line's band: the box must
        # clear the line y by the 4px convention on one side
        # whenever it x-overlaps the line's span.
        xs = [p[0] for p in g["series"][0]["line"]]
        if c["x"] + c["w"] >= min(xs) - 4 and c["x"] <= max(xs) + 4:
            if not (c["y"] + c["h"] + 4 <= line_y + 0.01
                    or line_y + 4 <= c["y"] + 0.01):
                on_line.append(c["text"])
    expect("M6: no flat-series label sits on its own line",
           not on_line, f"on line: {on_line}")
    expect("M5: series carry their binding windows",
           g["series"][0]["win"] == {"from": 30, "to": 90}
           and g["series"][1]["win"] == {"from": 90, "to": 150},
           json.dumps([s.get("win") for s in g["series"]]))
    fracs = {(c["dl2"]["si"], c["dl2"]["i"]): c["dl2"]["frontFrac"]
             for c in g["callouts"] if c.get("dl2")}
    expect("M5: callout front fractions span 0..1 per series",
           fracs.get((0, 0)) == 0 and fracs.get((0, 2)) == 1
           and fracs.get((1, 0)) == 0 and fracs.get((1, 2)) == 1,
           str(fracs))
    mech = el.get("mech") or {}
    keys = {e["key"] for e in mech.get("elements", [])}
    expect("mech record under DualLineChart2 keys",
           "DualLineChart2:series:0" in keys
           and "DualLineChart2:series:1" in keys, str(keys))

ok1, _ = manifest(dl_shot("DualLineChart"))
expect("original DualLineChart still builds the same data", ok1)

# Item G (library remainder, 2026-12-05): the painter's
# front-frac ramp. A front-1 label's natural window
# [1, 1.05] lies past the end of the draw, so the last
# point's callout — and the series name anchored there —
# painted at opacity 0 on every frame. The ramp now lives
# in chart.mjs (dl2LabelOpacity), the one implementation
# templates.tsx paints with; sample it directly.
_ramp_js = """
import { dl2LabelOpacity } from %s;
const legacy = (p, f) => Math.min(1, Math.max(0, (p - f) / 0.05));
let bad = [];
// every fraction stands at full opacity when the draw completes
for (const f of [0, 0.25, 0.5, 0.9, 0.95, 0.98, 1]) {
  if (dl2LabelOpacity(1, f) !== 1) bad.push(`incomplete f=${f}`);
}
// the front-1 window runs over the draw's last 0.05
if (dl2LabelOpacity(0.94, 1) !== 0) bad.push('front-1 early');
if (Math.abs(dl2LabelOpacity(0.975, 1) - 0.5) > 1e-9) bad.push('front-1 mid');
if (dl2LabelOpacity(0, 1) !== 0) bad.push('front-1 at 0');
// fractions up to 0.95 keep the legacy window exactly
for (const f of [0, 0.3, 0.55, 0.9, 0.95]) {
  for (const p of [0, 0.2, 0.5, 0.8, 0.94, 1]) {
    if (dl2LabelOpacity(p, f) !== legacy(p, f)) bad.push(`legacy drift f=${f} p=${p}`);
  }
}
// nothing appears before its window opens
for (const f of [0.2, 0.6, 1]) {
  if (dl2LabelOpacity(0, f) !== 0) bad.push(`appears at 0 f=${f}`);
}
console.log(bad.length ? 'BAD ' + bad.join('; ') : 'RAMP OK');
""" % json.dumps(str(FF / "src" / "chart.mjs"))
with tempfile.TemporaryDirectory() as td:
    rp = Path(td) / "ramp.mjs"
    rp.write_text(_ramp_js)
    r = subprocess.run(["node", str(rp)], capture_output=True,
                       text=True)
expect("item G: dl2LabelOpacity ramp completes for every "
       "front fraction (front-1 included), legacy window "
       "unchanged up to 0.95",
       r.returncode == 0 and "RAMP OK" in r.stdout,
       (r.stdout + r.stderr)[:200])

expect("A3 table: DualLineChart -> (DualLineChart2, 14)",
       vs.SUPERSEDED_TEMPLATES.get("DualLineChart")
       == ("DualLineChart2", 14))
expect("limits alias: DualLineChart2 -> DualLineChart",
       vs.SUCCESSOR_BASE.get("DualLineChart2") == "DualLineChart")

print("ALL PASS" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
