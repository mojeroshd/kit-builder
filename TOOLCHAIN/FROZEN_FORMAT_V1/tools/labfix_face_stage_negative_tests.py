#!/usr/bin/env python3
"""Lab template-fix (fix-design v2) — A6 pre-layout face stage
negative tests for tools/still_preflight.py.

The stage's disposition logic is pure and tested directly;
the stage itself is run against the lab-1 packet (shotlist +
pool + the lab host's real assets): every used backing must
come back with a record bound to its sha256 + the detector
identity, the Morgan portrait must carry faces, and a missing
asset must raise FaceCheckUnavailable (no record = refusal,
never a silent pass).
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent.parent.parent  # repo root (kit-wt-*)
LAB = KIT / "docs/ledger/task/lab-screen-2026-12"
ASSETS = (Path.home() / "workspace/studio-work/front-projects/"
          "lab-screen-2026-12/06_FROZEN_PILOT/public/img")

sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location(
    "still_preflight", HERE / "still_preflight.py")
sp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sp)
fo = sp.fo

fails = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


# --- disposition (pure) -------------------------------------
check("disposition: no faces -> legal",
      sp.face_stage_disposition([]) is None)
check("disposition: one small face -> legal",
      sp.face_stage_disposition(
          [{"x0": 0.4, "y0": 0.3, "x1": 0.55, "y1": 0.55}]) is None)
full = [{"x0": 0.0, "y0": 0.0, "x1": 1.0, "y1": 1.0}]
d = sp.face_stage_disposition(full)
check("disposition: full-coverage face -> NO_LEGAL_PLACEMENT",
      d is not None and d["verdict"] == "NO_LEGAL_PLACEMENT")
check("disposition: routes name the three A6 routes",
      d is not None and len(d["routes"]) == 3
      and d["attempts"] and d["attempts"][0]["result"].startswith("blocked"))

# --- the stage on the real lab packet -----------------------
shotlist = json.loads((LAB / "shotlist.json").read_text())
pool = json.loads((LAB / "pool.json").read_text())
records, dispositions = sp.run_face_stage(shotlist, pool, ASSETS)
used = {(s.get("asset") or {}).get("file")
        for s in shotlist["shots"]} - {None}
check("stage: a record for every used backing",
      used <= set(records), f"missing: {used - set(records)}")
check("stage: records bind sha256 + detector",
      all(r["asset_sha256"] and r["detector"] == fo.TOOL_ID
          and r["model_sha256"] for r in records.values()))
morgan = records.get("photo-morgan.jpg")
check("stage: the Morgan portrait carries >= 1 face",
      morgan is not None and len(morgan["faces"]) >= 1,
      f"got {None if morgan is None else len(morgan['faces'])}")
check("stage: no NO_LEGAL_PLACEMENT on the lab packet",
      dispositions == [], f"got {dispositions}")

# --- missing asset = refusal --------------------------------
bad = json.loads(json.dumps(shotlist))
bad["shots"] = [dict(bad["shots"][0],
                     asset={"file": "does-not-exist.jpg"})]
try:
    sp.run_face_stage(bad, pool, ASSETS)
    check("stage: missing asset raises (no record = refusal)", False)
except fo.FaceCheckUnavailable:
    check("stage: missing asset raises (no record = refusal)", True)

print("ALL PASS" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
