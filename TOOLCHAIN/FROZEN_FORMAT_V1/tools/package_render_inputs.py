#!/usr/bin/env python3
"""FROZEN FORMAT — package a prepped host project as render inputs
for the GitHub Actions render workflow (render-speed build).

The package is a zip holding exactly what a render worker needs and
nothing else:

  project/src/**            the host project sources + data.json
  project/public/img/*      ONLY the baked images data.json names
                            (plus grain.png), never the whole public/
  project/package.json      the project's own, or --package-json
  project/package-lock.json when the project has one
  gates/shotlist.json       when --shotlist is given
  gates/manifest.json       when --manifest is given
  plan.json                 segments + frame counts from data.json,
                            plus the final_gates target when
                            --plan-frames names a single segment

Delivery route (decided in the render-speed build): the zip is
attached to a prerelease of the KIT repo itself, so the workflow
downloads it with the built-in GITHUB_TOKEN of the same repo — no
extra credential anywhere. (A Studio-repo prerelease would need a
cross-repo token; that route was rejected on exactly that ground.)

Usage:
  python3 tools/package_render_inputs.py --project DIR --out F.zip \
      [--shotlist F] [--manifest F] [--package-json F] \
      [--plan-frames SEG=N]
"""
import argparse
import json
import shutil
import zipfile
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--shotlist")
    ap.add_argument("--manifest")
    ap.add_argument("--package-json")
    ap.add_argument("--package-lock", help="package-lock.json to include "
                    "(default: the project's own, when present)")
    ap.add_argument("--plan-frames", help="SEG=N — final_gates target segment")
    args = ap.parse_args()

    project = Path(args.project).expanduser().resolve()
    data = json.loads((project / "src" / "data.json").read_text())
    needed = {"grain.png"}
    for seg in data["segments"]:
        for s in seg["shots"]:
            if s["shot"].get("asset"):
                needed.add(s["shot"]["asset"]["file"])
    for g in data.get("goldens", []):
        if g["shot"].get("asset"):
            needed.add(g["shot"]["asset"]["file"])
    plan = {"fps": data.get("fps", 30),
            "segments": [{"id": s["id"], "frames": s["frames"]}
                         for s in data["segments"]]}
    if args.plan_frames:
        seg_id, _, n = args.plan_frames.partition("=")
        plan["final_gates"] = {"segment": seg_id, "plan_frames": int(n)}

    out = Path(args.out).expanduser().resolve()
    n_files = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted((project / "src").rglob("*")):
            if p.is_file():
                z.write(p, f"project/src/{p.relative_to(project / 'src')}")
                n_files += 1
        img_dir = project / "public" / "img"
        for name in sorted(needed):
            p = img_dir / name
            if not p.exists():
                raise SystemExit(f"data.json names a missing baked image: {name}")
            z.write(p, f"project/public/img/{name}")
            n_files += 1
        pkg = Path(args.package_json) if args.package_json else project / "package.json"
        z.write(pkg, "project/package.json")
        lock = Path(args.package_lock) if args.package_lock else project / "package-lock.json"
        if lock.exists():
            z.write(lock, "project/package-lock.json")
        if args.shotlist:
            z.write(args.shotlist, "gates/shotlist.json")
        if args.manifest:
            z.write(args.manifest, "gates/manifest.json")
        z.writestr("plan.json", json.dumps(plan, indent=1) + "\n")
    print(f"packaged {n_files} project files + plan.json "
          f"({', '.join(s['id'] for s in plan['segments'])}) -> {out} "
          f"({out.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
