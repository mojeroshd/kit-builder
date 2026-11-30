#!/usr/bin/env python3
"""Fast face-layer check for a SUBSET of shots: builds filtered
shotlist/manifest docs and runs the frozen run_face_layer on
just those backings, printing compact per-face verdicts."""
import json
import sys
from pathlib import Path

TOOLS = Path.home() / "workspace/studio-work/kit-wt-e12/TOOLCHAIN/FROZEN_FORMAT_V1/tools"
sys.path.insert(0, str(TOOLS))
import still_preflight as sp  # noqa: E402
import build_stills_pack as bsp  # noqa: E402

ROOT = Path.home() / "workspace/studio-work"
PACKET = ROOT / "kit-wt-e12/docs/ledger/task/e12-jekyll-island"
FPS = 30
want = sys.argv[1:]

shotlist_full = json.loads((PACKET / "shotlist.json").read_text())
manifest_full = json.loads(
    (ROOT / "runtime/e12/scenes/preflight-work/manifest.json").read_text())
shotlist = dict(shotlist_full)
shotlist["shots"] = [s for s in shotlist_full["shots"]
                     if s["shot_id"] in want]
manifest_doc = dict(manifest_full)
manifest_doc["shots"] = [s for s in manifest_full.get("shots", [])
                         if s["shot_id"] in want]

by_shot = bsp.shot_stills(ROOT / "runtime/e12/scenes/stills", want)
probe_stills = {}
for shot in shotlist["shots"]:
    sid = shot["shot_id"]
    stills = by_shot[sid]
    frames_total = int(round(shot["duration_s"] * FPS))
    chosen = {}
    if stills:
        chosen[stills[0][1]] = min(int(round(0.4 * FPS)), frames_total - 1)
    chosen[bsp.key_still(stills)] = frames_total - 1
    if len(stills) >= 3:
        mid_path = stills[len(stills) // 2][1]
        if mid_path not in chosen:
            chosen[mid_path] = frames_total // 2
    probe_stills[sid] = sorted(chosen.items(), key=lambda kv: kv[1])

env = manifest_doc.get("env") or {}
adj_path = PACKET / "face-adjudications.json"
adj_rows = (json.loads(adj_path.read_text())
            if adj_path.exists() else [])
face_check = sp.run_face_layer(
    shotlist, manifest_doc, ROOT / "runtime/e12/scenes/assets",
    probe_stills, adj_rows, env, FPS)

for entry in face_check["shots"]:
    print(f"== {entry['shot_id']}: {entry['state']}")
    for f in entry.get("faces", []):
        d0 = f.get("derived_at", {}).get("0", {})
        print(f"   face src={f['source']} score={f.get('raw', {}).get('score')} "
              f"review={f.get('review')} protected={f.get('protected')} "
              f"max_cov={f.get('max_coverage')} derived@0={d0} "
              f"raw={f.get('raw')}")
        for v in f.get("violations", []):
            print(f"     VIOLATION {v['rule']} frame={v.get('frame')} "
                  f"cov={v.get('coverage')} eye={v.get('eye')}")
    for v in entry.get("violations", []):
        print(f"   SHOT VIOLATION {v}")
    for a in entry.get("adjudicated", []):
        print(f"   ADJUDICATED {a}")
print("status:", face_check.get("status"))
