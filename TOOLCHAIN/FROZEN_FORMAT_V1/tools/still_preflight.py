#!/usr/bin/env python3
"""FROZEN FORMAT — still-preflight BEFORE the full render
(stability build, 2026-11-24; shora #4 item 3).

The episode still-preflight: every data layer and the stills
pack run BEFORE any full render is packaged or started, and
the run is bound into a preflight record the render entry
points demand:

    validate_shotlist.py        (contracts + limits + audits)
    build_manifest.mjs          (the layout record)
    tools/geometry_check.mjs    (resolved boxes, no pixels)
    build_stills_pack.py        (the cold-review pack)

The stills themselves are rendered by the host project between
the geometry check and the pack (the library has no renderer);
this tool takes --stills-dir as an input and binds the key
still of every shot into the record:

    preflight-record.json {
      shotlist_sha256, pool_sha256, cues_sha256,
      manifest_sha256, pack_sha256,
      probes: [{shot_id, key_still, key_still_sha256,
                frame_in_shot}]   <- the shot's LAST frame:
                the held end state the key still shows, and
                the frame tools/determinism_check.py compares
                against the joined render
    }

package_render_inputs.py and render_chunks.py (full mode)
refuse a shotlist whose hash no record matches: a full render
can no longer start from data no preflight ever saw.

Usage:
  python3 tools/still_preflight.py --shotlist S --pool P \
      --cues C --assets-dir A --stills-dir D \
      --out preflight-record.json [--work-dir W] [--fps 30]
Exit 0 and the record written when every layer passes;
exit 1 (and NO record) on the first failing layer.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_stills_pack as bsp  # noqa: E402  (key-still rules)

VALIDATOR = HERE / "validate_shotlist.py"
MANIFEST = HERE / "build_manifest.mjs"
GEOMETRY = HERE / "geometry_check.mjs"
PACKER = HERE / "build_stills_pack.py"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run(cmd):
    return subprocess.run([str(c) for c in cmd],
                          capture_output=True, text=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shotlist", required=True)
    ap.add_argument("--pool", required=True)
    ap.add_argument("--cues", required=True)
    ap.add_argument("--assets-dir", required=True)
    ap.add_argument("--stills-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work-dir", default=None)
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()

    shotlist_p = Path(a.shotlist)
    out_p = Path(a.out)
    work = Path(a.work_dir) if a.work_dir else out_p.parent / "preflight-work"
    work.mkdir(parents=True, exist_ok=True)

    def fail(layer, r):
        print(f"PREFLIGHT FAIL at {layer}:")
        print((r.stdout + r.stderr)[-2000:])
        print("no preflight record written — the full render "
              "must not start")
        return 1

    r = run([sys.executable, VALIDATOR, "--shotlist", shotlist_p,
             "--pool", a.pool, "--cues", a.cues,
             "--assets-dir", a.assets_dir])
    if r.returncode != 0:
        return fail("validator", r)
    print("preflight: validator PASS")

    manifest_p = work / "manifest.json"
    r = run(["node", MANIFEST, shotlist_p, manifest_p])
    if r.returncode != 0:
        return fail("layout/manifest", r)
    print("preflight: layout PASS")

    r = run(["node", GEOMETRY, shotlist_p,
             "--assets-dir", a.assets_dir])
    if r.returncode != 0:
        return fail("geometry", r)
    print("preflight: geometry PASS")

    pack_dir = work / "stills-pack"
    r = run([sys.executable, PACKER, "--manifest", manifest_p,
             "--shotlist", shotlist_p, "--cues", a.cues,
             "--stills-dir", a.stills_dir, "--out", pack_dir])
    if r.returncode != 0:
        return fail("stills pack", r)
    print("preflight: stills pack PASS")

    shotlist_raw = shotlist_p.read_bytes()
    manifest_raw = manifest_p.read_bytes()
    pack_raw = (pack_dir / "pack.json").read_bytes()
    pack = json.loads(pack_raw)
    # Chain integrity: the pack must describe THESE inputs.
    if pack["inputs"]["shotlist_sha256"] != sha256_bytes(shotlist_raw) \
            or pack["inputs"]["manifest_sha256"] != sha256_bytes(manifest_raw):
        print("PREFLIGHT FAIL: the pack's input hashes do not "
              "match the shotlist/manifest this run produced")
        return 1

    shotlist = json.loads(shotlist_raw)
    ids = [s["shot_id"] for s in shotlist["shots"]]
    by_shot = bsp.shot_stills(Path(a.stills_dir), ids)
    probes = []
    for shot in shotlist["shots"]:
        sid = shot["shot_id"]
        key = bsp.key_still(by_shot[sid])
        dur = shot.get("duration_s")
        if dur is None:
            dur = float(shot["end"]) - float(shot["start"])
        frames = int(round(dur * a.fps))
        probes.append({
            "shot_id": sid,
            "key_still": key.name,
            "key_still_sha256": sha256_bytes(key.read_bytes()),
            "frame_in_shot": frames - 1,
            "fps": a.fps,
        })

    record = {
        "tool": "still_preflight.py",
        "version": "2.2",
        "created": datetime.now(timezone.utc).isoformat(),
        "shotlist_sha256": sha256_bytes(shotlist_raw),
        "pool_sha256": sha256_bytes(Path(a.pool).read_bytes()),
        "cues_sha256": sha256_bytes(Path(a.cues).read_bytes()),
        "manifest_sha256": sha256_bytes(manifest_raw),
        "pack_sha256": sha256_bytes(pack_raw),
        "pack_dir": str(pack_dir.resolve()),
        "stills_dir": str(Path(a.stills_dir).resolve()),
        "fps": a.fps,
        "layers": {"validator": "PASS", "layout": "PASS",
                   "geometry": "PASS", "stills_pack": "PASS"},
        "probes": probes,
    }
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(record, indent=1) + "\n")
    print(f"preflight record -> {out_p} "
          f"({len(probes)} probes bound; shotlist "
          f"{record['shotlist_sha256'][:12]}…)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
