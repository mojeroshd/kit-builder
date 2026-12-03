#!/usr/bin/env python3
"""Diagnostic: run the frozen face layer (still_preflight.
run_face_layer, unmodified) on LAB_01 and LAB_07 only.

The full still_preflight stops at its layout layer on LAB_06's
UnitGrid caption LimitError, so the face layer never runs in
the full pass. This driver builds one-shot layout manifests
with the toolchain's own build_manifest.mjs and calls the
layer exactly as still_preflight.main does (same arguments:
shotlist, manifest_doc, assets_dir, probe_stills, face_rows=[],
env, fps=30). No library code is changed."""
import json
import subprocess
import sys
from pathlib import Path

TOOLS = Path.home() / "workspace/studio-work/kit-wt-labscreen/TOOLCHAIN/FROZEN_FORMAT_V1/tools"
sys.path.insert(0, str(TOOLS))
import still_preflight as sp  # noqa: E402

PACKET = Path.home() / "workspace/studio-work/kit-wt-labscreen/docs/ledger/task/lab-screen-2026-12"
SCENES = Path.home() / "workspace/studio-work/runtime/lab-screen/scenes"
FPS = 30

shotlist = json.loads((PACKET / "shotlist.json").read_bytes())
want = ["LAB_01", "LAB_07"]
shots = [s for s in shotlist["shots"] if s["shot_id"] in want]

manifest_shots = []
env = {}
for s in shots:
    one = dict(shotlist)
    one["shots"] = [s]
    inp = SCENES / f"oneshot-{s['shot_id']}.json"
    outp = SCENES / f"manifest-{s['shot_id']}.json"
    inp.write_text(json.dumps(one))
    r = subprocess.run(["node", str(TOOLS / "build_manifest.mjs"),
                        str(inp), str(outp)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"MANIFEST FAIL {s['shot_id']}: {r.stdout} {r.stderr}")
        sys.exit(1)
    doc = json.loads(outp.read_bytes())
    manifest_shots.extend(doc["shots"])
    env = doc.get("env") or env
manifest_doc = {"shots": manifest_shots, "env": env}

probe_stills = {}
for s in shots:
    sid = s["shot_id"]
    frames_total = int(round((s["end"] - s["start"]) * FPS))
    paths = {lbl: SCENES / "stills" / f"{sid}__{lbl}.png"
             for lbl in ("start", "mid", "final")}
    chosen = {paths["start"]: min(int(round(0.4 * FPS)), frames_total - 1),
              paths["final"]: frames_total - 1,
              paths["mid"]: frames_total // 2}
    probe_stills[sid] = sorted(chosen.items(), key=lambda kv: kv[1])

sub = {"shots": shots}
face_check = sp.run_face_layer(
    sub, manifest_doc, SCENES / "assets", probe_stills, [], env, FPS)
print(json.dumps(face_check, indent=1))
print("FACE LAYER STATUS:", face_check["status"])
print("shots_checked:", face_check["shots_checked"],
      "subject_faces:", face_check["subject_faces"])
