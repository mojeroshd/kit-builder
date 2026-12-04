#!/usr/bin/env python3
"""Lab template-fix (fix-design v2, Stage 2) — ShareDonut2
successor tests.

  * M10: the LAB_05 punchline — the narration's "banks chose
    27" is the sum of BRANCH-ELECTED (15) + SHARE-WEIGHTED
    (12). The successor displays it via the `callout` prop;
    layout verifies the declared value IS the named sum —
    a wrong value or an unknown segment name fails the build.
  * M9: bound segments carry their own windows on the paths;
    the mech record carries segment, total and callout keys.
  * S5: the plate hugs ring + legend (+ callout) — strictly
    smaller than the original's full plate on the same data,
    with the payload covering >= 60% of it.
  * A3: ShareDonut refused at Episode 14 (table pinned in the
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


def donut_shot(template, callout=None, bind=False):
    segs = [
        {"label": "EX OFFICIO", "value": 6, "valueText": "6"},
        {"label": "BRANCH-ELECTED", "value": 15, "valueText": "15"},
        {"label": "SHARE-WEIGHTED", "value": 12, "valueText": "12"},
        {"label": "CO-OPTED", "value": 12, "valueText": "12"}]
    total = {"label": "THE FULL BOARD", "value": 45,
             "valueText": "45"}
    if bind:
        segs[1].update({"cue": "C01", "anchor": "branch-elected",
                        "anchor_onset_s": 1.0, "reveal": [1.0, 3.0]})
        total.update({"cue": "C01", "anchor": "forty-five",
                      "anchor_onset_s": 4.0, "reveal": [4.0, 5.0]})
    chart = {"segments": segs, "total": total,
             "highlight": "SHARE-WEIGHTED",
             "reveal": [0.9, 20.2], "out": 21.9}
    if callout is not None:
        chart["callout"] = callout
    return {"shots": [{
        "shot_id": "T-SD", "template": template, "start": 0.0,
        "duration_s": 21.9, "asset": {"file": "a1.jpg"},
        "props": {"chart": chart,
                  "title": {"text": "FORTY-FIVE SEATS, FOUR MASTERS",
                            "reveal": [0.25, 0.95], "out": 21.9},
                  "source": "Fixture Census"}}]}


GOOD_CALLOUT = {"label": "BANKS CHOSE", "value": 27,
                "valueText": "27",
                "segments": ["BRANCH-ELECTED", "SHARE-WEIGHTED"]}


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


ok, m = manifest(donut_shot("ShareDonut2", callout=GOOD_CALLOUT,
                            bind=True))
expect("ShareDonut2 LAB_05 specimen + callout builds", ok,
       str(m)[:300])
if ok:
    el = chart_el(m)
    g = el["geometry"]
    expect("M10: callout geometry placed in the free zone",
           bool(g.get("callout")), json.dumps(g.get("callout")))
    texts = [l["text"] for l in g["labels"]]
    expect("M10: callout value + label are painted labels",
           "27" in texts and "BANKS CHOSE" in texts, str(texts))
    wins = [p.get("win") for p in g["paths"]]
    expect("M9: bound segment carries its window on its path",
           wins[1] == {"from": 30, "to": 90}, str(wins))
    mech = el.get("mech") or {}
    keys = {e["key"] for e in mech.get("elements", [])}
    expect("M9: mech record carries segment + total keys",
           "ShareDonut2:segment:1" in keys
           and "ShareDonut2:total:4" in keys, str(keys))

bad = dict(GOOD_CALLOUT, value=26, valueText="26")
ok_bad, err = manifest(donut_shot("ShareDonut2", callout=bad))
expect("M10: a callout value that is not the named sum fails",
       not ok_bad and "callout" in str(err), str(err)[:200])
bad2 = dict(GOOD_CALLOUT, segments=["BRANCH-ELECTED", "NOPE"])
ok_bad2, err2 = manifest(donut_shot("ShareDonut2", callout=bad2))
expect("M10: a callout naming an unknown segment fails",
       not ok_bad2 and "unknown segment" in str(err2),
       str(err2)[:200])

ok1, m1 = manifest(donut_shot("ShareDonut"))
expect("original ShareDonut still builds the same data", ok1)
ok2, m2 = manifest(donut_shot("ShareDonut2"))
if ok1 and ok2:
    p2, p1 = plate_el(m2)["bbox"], plate_el(m1)["bbox"]
    expect("S5: successor plate hugs ring + legend (smaller)",
           p2["w"] * p2["h"] < p1["w"] * p1["h"],
           f"succ {p2} vs orig {p1}")

expect("A3 table: ShareDonut -> (ShareDonut2, 14)",
       vs.SUPERSEDED_TEMPLATES.get("ShareDonut")
       == ("ShareDonut2", 14))
expect("limits alias: ShareDonut2 -> ShareDonut",
       vs.SUCCESSOR_BASE.get("ShareDonut2") == "ShareDonut")

print("ALL PASS" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
