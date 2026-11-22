#!/usr/bin/env python3
"""FROZEN FORMAT — image-layer grade bake (library v1.8, iteration -08).

The channel grade (WARM UNIFIED, owner decision 2026-11-22, adopted
from the grade test's V3) is applied HERE, at asset-prep time, to the
IMAGE LAYER ONLY — archival photos, documents, maps, coins. Graphics,
charts and typography never pass through this tool and the render-time
GRADE_FILTER in src/theme.ts is neutralized so nothing double-grades.

Recipe (single source of truth: the "grade" block of src/limits.json):
per class — saturation retention around luminance, then a per-channel
endpoint remap whose endpoints ARE the split-tone (brown-black
shadows, cream highlights; documents/maps use near-neutral endpoints
and the lightest touch), then monochrome Gaussian grain. The class of
each asset is DATA, supplied by the caller as a JSON map
{filename: class}; unlisted files take grade.default_class.

Usage:
  python3 tools/bake_grade.py --src DIR --dst DIR --classes classes.json \
      [--stats stats.json] [--files a.jpg,b.jpg]

Every baked file is written to --dst under its source name (JPEG
quality 92). The stats JSON records per-asset before/after mean
saturation and luminance percentiles — the grade must be measurable,
never eyeballed (lesson L374 method).
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

LIMITS = Path(__file__).resolve().parent.parent / "src" / "limits.json"
IMG_EXT = {".jpg", ".jpeg", ".png"}


def stats(arr):
    mx = arr.max(axis=2)
    mn = arr.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0.0)
    lum = arr @ np.array([0.299, 0.587, 0.114])
    return {
        "mean_sat": round(float(sat.mean()), 4),
        "lum_p0.5": round(float(np.percentile(lum, 0.5)), 1),
        "lum_p99.5": round(float(np.percentile(lum, 99.5)), 1),
    }


def bake(src_path, dst_path, cls, recipe, rng):
    spec = recipe["classes"][cls]
    black = np.array(spec.get("endpoints", recipe["endpoints"])["black"], dtype=np.float64)
    white = np.array(spec.get("endpoints", recipe["endpoints"])["white"], dtype=np.float64)
    retain = spec["retain"]
    sigma = spec["grain_sigma"]
    im = Image.open(src_path).convert("RGB")
    a = np.asarray(im).astype(np.float64)
    before = stats(a)
    lum = (a @ np.array([0.299, 0.587, 0.114]))[..., None]
    a = lum + (a - lum) * retain
    a = black + np.clip(a, 0, 255) / 255.0 * (white - black)
    if sigma > 0:
        noise = rng.normal(0.0, sigma, a.shape[:2])[..., None]
        a = a + noise
    a = np.clip(a, 0, 255)
    after = stats(a)
    Image.fromarray(a.astype(np.uint8)).save(dst_path, quality=92)
    return {"asset": src_path.name, "class": cls, "retain": retain,
            "grain_sigma": sigma, "before": before, "after": after}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--classes", required=True, help="JSON {filename: class}")
    ap.add_argument("--stats")
    ap.add_argument("--files", help="comma-separated subset (default: all images in --src)")
    args = ap.parse_args()

    recipe = json.loads(LIMITS.read_text())["grade"]
    classes = json.loads(Path(args.classes).read_text())
    src, dst = Path(args.src), Path(args.dst)
    dst.mkdir(parents=True, exist_ok=True)
    if args.files:
        names = [n.strip() for n in args.files.split(",") if n.strip()]
    else:
        names = sorted(p.name for p in src.iterdir() if p.suffix.lower() in IMG_EXT)
    rng = np.random.default_rng(recipe["seed"])
    rows = []
    for name in names:
        cls = classes.get(name, recipe["default_class"])
        if cls not in recipe["classes"]:
            raise SystemExit(f"{name}: unknown grade class {cls!r}")
        rows.append(bake(src / name, dst / name, cls, recipe, rng))
        r = rows[-1]
        print(r["asset"], r["class"],
              "sat", r["before"]["mean_sat"], "->", r["after"]["mean_sat"],
              "| black", r["before"]["lum_p0.5"], "->", r["after"]["lum_p0.5"],
              "| white", r["before"]["lum_p99.5"], "->", r["after"]["lum_p99.5"])
    if args.stats:
        Path(args.stats).write_text(json.dumps(rows, indent=1) + "\n")
    print(f"baked {len(rows)} assets")


if __name__ == "__main__":
    main()
