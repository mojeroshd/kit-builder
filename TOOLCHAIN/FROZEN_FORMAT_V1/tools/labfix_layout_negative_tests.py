#!/usr/bin/env python3
"""Lab template-fix (fix-design v2) — layout mechanism negative
tests: the Stage 1 shared machinery in src/layout.mjs.

Drives tools/build_manifest.mjs on planted shotlists:
  * a fully bound MoneyFlow shot carries a mech record on its
    chart element (elements with cue/anchor/onset/reveal, draw
    + label frame windows, the pinned cue-span manifest);
  * a PARTIALLY bound element refuses (A1: all-or-nothing);
  * a draw window longer than the A2 cap refuses;
  * A5: a positive TimeBreakdown segment painting under the
    540p pixel floor refuses; a zero segment does not;
  * A11: the distinguishability gate refuses a near-equal
    UNLABELLED pair and admits the labelled pair (direct,
    via the exported helper).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FF = Path(__file__).resolve().parent.parent
fails = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


def manifest(doc, w=1920, h=1080):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "s.json"
        p.write_text(json.dumps(doc))
        out = Path(td) / "m.json"
        r = subprocess.run(
            ["node", "tools/build_manifest.mjs", str(p), str(out),
             str(w), str(h), "30"],
            cwd=FF, capture_output=True, text=True)
        if r.returncode == 0:
            return True, json.loads(out.read_text())
        return False, (r.stderr + r.stdout).strip()


BASE_SHOT = {
    "shot_id": "T1", "template": "MoneyFlow", "start": 0.0,
    "duration_s": 12.0,
    "narration": {"cues": [{"id": "c1"}],
                  "cue_spans": [{"id": "c1", "start": 0.0, "end": 11.0}]},
    "asset": {"file": "photo-x.jpg"},
    "props": {
        "flow": {
            "out": 11.0, "reveal": [0.4, 2.2],
            "sources": [{"label": "Treasury", "value": 100,
                         "valueText": "$100",
                         "cue": "c1", "anchor": "the Treasury paid",
                         "anchor_onset_s": 1.0, "reveal": [1.0, 2.2]},
                        {"label": "Mint", "value": 50,
                         "valueText": "$50"}],
            "target": {"label": "Gold reserve", "value": 150,
                       "valueText": "$150",
                       "cue": "c1", "anchor": "the reserve held",
                       "anchor_onset_s": 3.0, "reveal": [3.0, 4.2]},
        },
        "title": {"out": 11.0, "reveal": [0.3, 0.9], "text": "THE FLOW"},
        "source": "Annual Report",
    },
}


def doc(shot):
    return {"env": {"width": 1920, "height": 1080, "fps": 30},
            "shots": [shot]}


ok, m = manifest(doc(BASE_SHOT))
check("bound MoneyFlow builds", ok, str(m)[:200])
mech = None
if ok:
    for s in m["shots"]:
        for el in s["elements"]:
            if el.get("kind") == "chart" and el.get("mech"):
                mech = el["mech"]
check("mech record rides the chart element", mech is not None)
if mech:
    keys = {e["key"] for e in mech["elements"]}
    check("mech elements cover source + target",
          any(k.startswith("MoneyFlow:source:") for k in keys)
          and any(k.startswith("MoneyFlow:target:") for k in keys),
          str(keys))
    e0 = mech["elements"][0]
    check("mech element carries cue/anchor/onset/reveal + frames",
          e0["cue"] == "c1" and e0["anchor"] == "the Treasury paid"
          and e0["anchor_onset_s"] == 1.0
          and e0["reveal"] == [1.0, 2.2]
          and e0["draw_frames"] == [30, 66]
          and "label_frames" in e0 and "bbox" in e0)
    check("cue-span manifest pinned from the shot",
          mech["cue_span_manifest"] == [
              {"cue": "c1", "span": [0.0, 11.0], "anchor_onset_s": 1.0}],
          str(mech.get("cue_span_manifest")))

import copy
partial = copy.deepcopy(BASE_SHOT)
del partial["props"]["flow"]["sources"][0]["anchor"]
ok, msg = manifest(doc(partial))
check("partial binding refuses (A1 all-or-nothing)",
      not ok and "partial mechanism binding" in msg, msg[:200])

long_draw = copy.deepcopy(BASE_SHOT)
long_draw["props"]["flow"]["sources"][0]["reveal"] = [1.0, 4.5]
ok, msg = manifest(doc(long_draw))
check("draw window over the A2 cap refuses",
      not ok and "draw cap" in msg, msg[:200])

tb = {
    "shot_id": "T2", "template": "TimeBreakdown", "start": 0.0,
    "duration_s": 10.0, "asset": {"file": "photo-x.jpg"},
    "props": {"chart": {
                  "out": 9.0, "reveal": [0.4, 2.2],
                  "beforeLabel": "Before", "afterLabel": "After",
                  "beforeTotal": 100, "afterTotal": 100,
                  "segments": [
                      {"label": "A", "before": 99.999, "after": 99.999,
                       "beforeText": "99.999%", "afterText": "99.999%"},
                      {"label": "B", "before": 0.001, "after": 0.001,
                       "beforeText": "0.001%", "afterText": "0.001%"}]},
              "title": {"out": 9.0, "reveal": [0.3, 0.9], "text": "TB"},
              "source": "Report"},
}
ok, msg = manifest(doc(tb))
check("A5: sub-floor positive segment refuses",
      not ok and "3px floor" in msg, msg[:200])
tb["props"]["chart"]["segments"][1] = {
    "label": "B", "before": 0, "after": 0,
    "beforeText": "0%", "afterText": "0%"}
tb["props"]["chart"]["segments"][0] = {
    "label": "A", "before": 100, "after": 100,
    "beforeText": "100%", "afterText": "100%"}
tb["props"]["chart"]["beforeTotal"] = 100
tb["props"]["chart"]["afterTotal"] = 100
ok, msg = manifest(doc(tb))
check("A5: zero segment keeps its zero-width rect", ok, str(msg)[:200])

# A11 via the exported helper, exercised in node directly.
node_test = r"""
import {assertDistinguishable} from './src/layout.mjs';
const shot = {shot_id: 'T3'};
let threw = false;
try {
  assertDistinguishable(shot, 'probe pair', [
    {label: 'a', value: 100, extentPx: 200, hasLabel: false},
    {label: 'b', value: 105, extentPx: 202, hasLabel: false}], 1);
} catch (e) { threw = /A11/.test(e.message); }
console.log(threw ? 'THREW' : 'NO-THROW');
assertDistinguishable(shot, 'probe pair', [
  {label: 'a', value: 100, extentPx: 200, hasLabel: true},
  {label: 'b', value: 105, extentPx: 202, hasLabel: true}], 1);
console.log('LABELLED-OK');
"""
r = subprocess.run(["node", "--input-type=module", "-e", node_test],
                   cwd=FF, capture_output=True, text=True)
check("A11: near-equal unlabelled pair refuses",
      "THREW" in r.stdout, r.stdout + r.stderr[:200])
check("A11: near-equal labelled pair admitted",
      "LABELLED-OK" in r.stdout, r.stdout + r.stderr[:200])

print("ALL PASS" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
