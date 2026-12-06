#!/usr/bin/env python3
"""Probe: run still_preflight's OWN layout + face layer on a
candidate shotlist (zones edited in memory) and report the
face-overlap violations per shot. Usage:
  face_zone_probe.py SHOT_ID=ZONE [SHOT_ID=ZONE ...]
Zones apply on top of the packet shotlist; unlisted shots
keep their baked zone."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path.home() / "workspace/studio-work/kit-wt-e15" / \
    "TOOLCHAIN/FROZEN_FORMAT_V1/tools"
sys.path.insert(0, str(HERE))
import still_preflight as sp  # noqa: E402

PKT = Path.home() / "workspace/studio-work/kit-wt-e15" / \
    "docs/ledger/task/e15-bank-holiday"
RT = Path.home() / "workspace/studio-work/runtime/e15"
TMP = Path.home() / "workspace/studio-work/runtime/tmp"

shotlist = json.loads((PKT / "shotlist.json").read_bytes())
zones = {}
for arg in sys.argv[1:]:
    sid, zone = arg.split("=", 1)
    zones[sid] = zone
for s in shotlist["shots"]:
    if s["shot_id"] in zones:
        st = (s.get("props") or {}).get("statement")
        if st is None:
            print(f"{s['shot_id']}: no statement — zone skipped")
            continue
        st["zone"] = zones[s["shot_id"]]
shotlist["shots"] = [s for s in shotlist["shots"]
                     if s["shot_id"] in zones]

cand = TMP / "probe-shotlist.json"
cand.write_text(json.dumps(shotlist))
manifest_p = TMP / "probe-manifest.json"
r = subprocess.run(["node", str(HERE / "build_manifest.mjs"),
                    str(cand), str(manifest_p)],
                   capture_output=True, text=True)
if r.returncode != 0:
    print("MANIFEST FAILED:", r.stdout[-500:], r.stderr[-500:])
    sys.exit(2)
manifest = json.loads(manifest_p.read_bytes())
env = {"width": 1920, "height": 1080}
fc = sp.run_face_layer(shotlist, manifest, RT / "scenes/assets",
                       {}, [], env, 30)
by_shot = {}
for v in fc["violations"]:
    by_shot.setdefault(v["shot_id"], []).append(v)
for sid in sorted(zones):
    vs = by_shot.get(sid, [])
    print(f"{sid} zone={zones[sid]}: {len(vs)} violation(s)")
    for v in vs[:3]:
        print("   ", v.get("rule"), "frame", v.get("frame"),
              str(v.get("detail"))[:110])
print("total violations:", len(fc["violations"]),
      "| status:", fc["status"])
