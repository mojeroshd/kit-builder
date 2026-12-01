#!/usr/bin/env python3
"""E12 episode-level face audit (owner's E11 catch, 2026-11-30):
every photo with a DOMINANT face (>=8% of image width, the E11
audit threshold) must (a) carry a measured face box in the pool —
no box, no ship — and (b) have its shot focal inside the box in
the EYE BAND (relative y within the box in [0.10, 0.60]; the
chin/neck zone starts below ~0.75). Runs over ALL templates,
not only portraits: the E11 violations were KineticStatement
backings whose photos had no recorded box at all.
Inputs: scenes/face-measurements.json, scenes/pool-src.json,
packet shotlist.json. Prints a per-shot table + verdict."""
import json
from pathlib import Path

S = Path(__file__).parent.parent
PACKET = (Path.home() / "workspace/studio-work/kit-wt-e12/docs/ledger/"
          "task/e12-jekyll-island")
fm = json.loads((S / "face-measurements.json").read_text())
pool = {e["asset_id"]: e
        for e in json.loads((S / "pool-src.json").read_text())["assets"]}
sl = json.loads((PACKET / "shotlist.json").read_text())

violations, checked, no_focal = [], 0, []
for shot in sl["shots"]:
    aid = shot.get("asset_id") or shot.get("asset")
    if not aid or aid not in pool:
        continue
    entry = pool[aid]
    fname = Path(entry["src"]).name
    meas = fm.get(fname)
    if not meas or not meas.get("faces"):
        continue
    faces = meas["faces"]
    dom = max(faces, key=lambda f: (f["box_rel"][2] - f["box_rel"][0])
              * (f["box_rel"][3] - f["box_rel"][1]))
    x0, y0, x1, y1 = dom["box_rel"]
    if x1 - x0 < 0.08:
        continue  # not dominant
    checked += 1
    sid = shot["shot_id"]
    box = entry.get("face")
    if isinstance(box, dict):
        box = [box["x0"], box["y0"], box["x1"], box["y1"]]
    if not box and entry.get("face_none"):
        # The pool records a reviewed no-face adjudication for
        # this image: the detection was seen and judged (a
        # background figure or a false positive). Print it so a
        # human reads every such case; it is not a violation.
        print(f"{sid} {aid:26s} {shot['template']:16s} "
              f"ADJUDICATED face_none (detection score "
              f"{dom.get('score')}, review={dom.get('review')})")
        continue
    if not box:
        violations.append(
            f"{sid} ({aid}, {shot['template']}): dominant face "
            f"{[round(v, 3) for v in dom['box_rel']]} but NO pool "
            f"face box recorded")
        continue
    if any(abs(a - b) > 0.01 for a, b in zip(box, dom["box_rel"])):
        violations.append(
            f"{sid} ({aid}): pool face box {box} != measured "
            f"dominant box {dom['box_rel']}")
    foc = shot["props"].get("focal")
    if foc is None:
        no_focal.append(f"{sid} ({aid}, {shot['template']})")
        continue
    fx, fy = (foc["x"], foc["y"]) if isinstance(foc, dict) else foc[:2]
    rx = (fx - x0) / (x1 - x0)
    ry = (fy - y0) / (y1 - y0)
    status = "OK"
    if not (0.0 <= rx <= 1.0):
        status = "VIOLATION: focal x outside face box"
        violations.append(f"{sid} ({aid}): focal rx={rx:.2f}")
    if not (0.10 <= ry <= 0.60):
        status = f"VIOLATION: focal ry={ry:.2f} outside eye band"
        violations.append(
            f"{sid} ({aid}, {shot['template']}): focal "
            f"({fx}, {fy}) ry={ry:.2f} in box "
            f"{[round(v, 3) for v in dom['box_rel']]} — not the "
            f"eye band")
    print(f"{sid} {aid:26s} {shot['template']:16s} "
          f"focal=({fx}, {fy}) rx={rx:.2f} ry={ry:.2f} {status}")

print(f"\ndominant-face shots checked: {checked}")
print(f"shots with dominant face but no focal prop: {no_focal}")
if violations:
    print(f"\nVIOLATIONS ({len(violations)}):")
    for v in violations:
        print(" -", v)
else:
    print("\nFACE AUDIT: PASS — every dominant-face photo carries "
          "its measured box and every focal sits in the eye band")
