#!/usr/bin/env python3
"""One-shot probe: for each SHOT_ID=ZONE arg, build a
one-shot manifest + face layer and report violations.
A zone that the layout refuses reports MANIFEST-FAIL."""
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
FULL = {s["shot_id"]: s for s in
        json.loads((PKT / "shotlist.json").read_bytes())["shots"]}

for arg in sys.argv[1:]:
    sid, zone = arg.split("=", 1)
    shot = json.loads(json.dumps(FULL[sid]))
    st = (shot.get("props") or {}).get("statement")
    if st is None:
        print(f"{sid} zone={zone}: no statement")
        continue
    st["zone"] = zone
    doc = {"shots": [shot]}
    cand = TMP / "probe1-shotlist.json"
    cand.write_text(json.dumps(doc))
    manifest_p = TMP / "probe1-manifest.json"
    r = subprocess.run(["node", str(HERE / "build_manifest.mjs"),
                        str(cand), str(manifest_p)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"{sid} zone={zone}: MANIFEST-FAIL "
              f"{(r.stdout or r.stderr).strip()[:90]}")
        continue
    manifest = json.loads(manifest_p.read_bytes())
    fc = sp.run_face_layer(doc, manifest, RT / "scenes/assets",
                           {}, [], {"width": 1920, "height": 1080},
                           30)
    vs = fc["violations"]
    print(f"{sid} zone={zone}: {len(vs)} violation(s)")
    for v in vs[:4]:
        print("   ", v.get("rule"), "frame", v.get("frame"))
