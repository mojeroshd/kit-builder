#!/usr/bin/env python3
"""face_check_shots — the toolchain fast face-layer check
(programme item (n), 2026-12-05): builds filtered
shotlist/manifest docs and runs the frozen run_face_layer on
just the named shots' backings, printing compact per-face
verdicts.

Promoted from the per-episode face_check_shots.py copies
(E12/E13/E14 — identical except paths). Diagnostic only: it
writes nothing; the full still_preflight remains the verdict.
Note the standing lesson (2026-12-01): run_face_layer reads
the manifest still_preflight last generated — regenerate the
preflight manifest before trusting a subset check after a
rebuild.

Run: python3 -B face_check_shots.py --packet <packet dir>
     --scenes <runtime scenes dir> [--kit <kit root>]
     [--fps 30] SHOT_ID [SHOT_ID ...]
"""
import argparse
import json
import sys
from pathlib import Path

KIT_DEFAULT = Path(__file__).resolve().parents[4]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--packet", required=True, type=Path)
    ap.add_argument("--scenes", required=True, type=Path)
    ap.add_argument("--kit", type=Path, default=KIT_DEFAULT)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("shots", nargs="+")
    a = ap.parse_args(argv)
    packet, scenes = a.packet, a.scenes
    want = a.shots

    tools = a.kit / "TOOLCHAIN/FROZEN_FORMAT_V1/tools"
    sys.path.insert(0, str(tools))
    import still_preflight as sp  # noqa: E402
    import build_stills_pack as bsp  # noqa: E402

    shotlist_full = json.loads((packet / "shotlist.json").read_text())
    manifest_full = json.loads(
        (scenes / "preflight-work" / "manifest.json").read_text())
    shotlist = dict(shotlist_full)
    shotlist["shots"] = [s for s in shotlist_full["shots"]
                         if s["shot_id"] in want]
    manifest_doc = dict(manifest_full)
    manifest_doc["shots"] = [s for s in manifest_full.get("shots", [])
                             if s["shot_id"] in want]

    by_shot = bsp.shot_stills(scenes / "stills", want)
    probe_stills = {}
    for shot in shotlist["shots"]:
        sid = shot["shot_id"]
        stills = by_shot[sid]
        frames_total = int(round(shot["duration_s"] * a.fps))
        chosen = {}
        if stills:
            chosen[stills[0][1]] = min(int(round(0.4 * a.fps)),
                                       frames_total - 1)
        chosen[bsp.key_still(stills)] = frames_total - 1
        if len(stills) >= 3:
            mid_path = stills[len(stills) // 2][1]
            if mid_path not in chosen:
                chosen[mid_path] = frames_total // 2
        probe_stills[sid] = sorted(chosen.items(), key=lambda kv: kv[1])

    env = manifest_doc.get("env") or {}
    adj_path = packet / "face-adjudications.json"
    adj_rows = (json.loads(adj_path.read_text())
                if adj_path.exists() else [])
    face_check = sp.run_face_layer(
        shotlist, manifest_doc, scenes / "assets",
        probe_stills, adj_rows, env, a.fps)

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
        for adj in entry.get("adjudicated", []):
            print(f"   ADJUDICATED {adj}")
    print("status:", face_check.get("status"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
