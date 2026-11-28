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
      [--stats stats.json] [--files a.jpg,b.jpg] [--force] \
      [--record run-record.json]

Every baked file is written to --dst under its source name (JPEG
quality 92). The stats JSON records per-asset before/after mean
saturation and luminance percentiles — the grade must be measurable,
never eyeballed (lesson L374 method).

Grain seeding (render-speed build, 2026-11-22): each file's grain
stream is seeded from the recipe seed AND the file name
(GRAIN_SCHEME below), so a file's baked bytes depend only on the
file, its class and the recipe — never on which other files bake
with it. The pre-fix tool drew every file's grain from ONE run-wide
stream, so the same file baked in two different sets differed
(the v2.0 golden-diff observation). A bake manifest in --dst
(bake-manifest.json) records source/recipe hashes per file; a
re-run skips files whose entry still matches (the iteration preps
re-staged and re-baked the whole pool every time). --force
rebakes regardless. --record appends the bake phase (wall clock,
per-file seconds) to a render run record shared with
tools/render_chunks.py.
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seal_key  # noqa: E402

# The pool holds trusted archival scans, several over 100 MP
# (a 268 MP map stopped the first full-episode bake). The safety
# limit is lifted for THIS tool only, and processing is strip-wise
# so memory stays bounded regardless of image size.
Image.MAX_IMAGE_PIXELS = None
STRIP_ROWS = 512

LIMITS = Path(__file__).resolve().parent.parent / "src" / "limits.json"
IMG_EXT = {".jpg", ".jpeg", ".png"}
# Grain seed scheme: the per-file stream is seeded from
# sha256("<recipe seed>:<filename>"). Bumping this string (with the
# matching manifest invalidation) is how a future scheme change is
# recorded; the manifest stores it per bake directory.
GRAIN_SCHEME = "per-file-v1"
MANIFEST_NAME = "bake-manifest.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def file_rng(recipe_seed: int, name: str) -> np.random.Generator:
    digest = hashlib.sha256(f"{recipe_seed}:{name}".encode("utf-8")).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "little"))


def append_phase(record_path: Path, phase: dict) -> None:
    """Append one phase to a render run record (shared format with
    tools/render_chunks.py): {"phases": [{name, seconds, ...}]}.
    A phase with the same name is replaced, so re-running one step
    of a run updates its own line instead of duplicating it."""
    record = {"phases": []}
    if record_path.exists():
        record = json.loads(record_path.read_text())
    record["phases"] = [p for p in record.get("phases", [])
                         if p.get("name") != phase["name"]]
    record["phases"].append(phase)
    # v2.11 Batch 17 (B17-1e): the shared run record is
    # HMAC-signed at every write (see render_chunks'
    # _write_run_record and tools/seal_key.py).
    seal_key.sign_record(record)
    record_path.write_bytes((json.dumps(record, indent=1) + "\n").encode("utf-8"))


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


def bake(src_path, dst_path, cls, recipe):
    rng = file_rng(recipe["seed"], src_path.name)
    spec = recipe["classes"][cls]
    black = np.array(spec.get("endpoints", recipe["endpoints"])["black"], dtype=np.float64)
    white = np.array(spec.get("endpoints", recipe["endpoints"])["white"], dtype=np.float64)
    retain = spec["retain"]
    sigma = spec["grain_sigma"]
    # v2.11 Batch 15 (Hark H15): bake the DISPLAYED
    # orientation — a rotated-stored file bakes to the
    # upright geometry, and the output carries no
    # orientation tag (the pixels are the orientation).
    from PIL import ImageOps
    im = ImageOps.exif_transpose(
        Image.open(src_path)).convert("RGB")
    # uint8 master (a 268 MP scan is 0.8 GB as uint8 but 6.4 GB as
    # float64 — never materialize the whole image as float).
    au = np.asarray(im)
    # Stats from a strided sample (reporting only; the recipe itself
    # is exact per pixel).
    before = stats(au[::4, ::4].astype(np.float64))
    out = np.empty_like(au)
    for y0 in range(0, au.shape[0], STRIP_ROWS):
        s = au[y0:y0 + STRIP_ROWS].astype(np.float64)
        lum = (s @ np.array([0.299, 0.587, 0.114]))[..., None]
        s = lum + (s - lum) * retain
        s = black + np.clip(s, 0, 255) / 255.0 * (white - black)
        if sigma > 0:
            noise = rng.normal(0.0, sigma, s.shape[:2])[..., None]
            s = s + noise
        out[y0:y0 + STRIP_ROWS] = np.clip(s, 0, 255).astype(np.uint8)
    after = stats(out[::4, ::4].astype(np.float64))
    Image.fromarray(out).save(dst_path, quality=92)
    return {"asset": src_path.name, "class": cls, "retain": retain,
            "grain_sigma": sigma, "before": before, "after": after}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--classes", required=True, help="JSON {filename: class}")
    ap.add_argument("--stats")
    ap.add_argument("--files", help="comma-separated subset (default: all images in --src)")
    ap.add_argument("--force", action="store_true",
                    help="rebake even when the bake manifest entry still matches")
    ap.add_argument("--record", help="render run-record JSON to append the bake phase to")
    args = ap.parse_args()

    recipe = json.loads(LIMITS.read_text())["grade"]
    recipe_hash = hashlib.sha256(
        json.dumps(recipe, sort_keys=True).encode("utf-8")).hexdigest()
    classes = json.loads(Path(args.classes).read_text())
    src, dst = Path(args.src), Path(args.dst)
    dst.mkdir(parents=True, exist_ok=True)
    if args.files:
        names = [n.strip() for n in args.files.split(",") if n.strip()]
    else:
        names = sorted(p.name for p in src.iterdir() if p.suffix.lower() in IMG_EXT)
    manifest_path = dst / MANIFEST_NAME
    manifest = {"scheme": GRAIN_SCHEME, "recipe_sha256": recipe_hash, "files": {}}
    if manifest_path.exists():
        old = json.loads(manifest_path.read_text())
        if old.get("scheme") == GRAIN_SCHEME and old.get("recipe_sha256") == recipe_hash:
            manifest = old
    rows = []
    per_file = []
    n_baked = n_cached = 0
    t_all = time.perf_counter()
    for name in names:
        cls = classes.get(name, recipe["default_class"])
        if cls not in recipe["classes"]:
            raise SystemExit(f"{name}: unknown grade class {cls!r}")
        src_hash = sha256_file(src / name)
        entry = manifest["files"].get(name)
        dst_path = dst / name
        if (not args.force and entry and dst_path.exists()
                and entry.get("src_sha256") == src_hash
                and entry.get("class") == cls
                and entry.get("dst_sha256") == sha256_file(dst_path)):
            rows.append(entry["row"])
            per_file.append({"asset": name, "seconds": 0.0, "cached": True})
            n_cached += 1
            print(name, cls, "cached (source, class and recipe unchanged)")
            continue
        t0 = time.perf_counter()
        row = bake(src / name, dst_path, cls, recipe)
        secs = round(time.perf_counter() - t0, 3)
        manifest["files"][name] = {"src_sha256": src_hash, "class": cls,
                                   "dst_sha256": sha256_file(dst_path),
                                   "row": row}
        rows.append(row)
        per_file.append({"asset": name, "seconds": secs, "cached": False})
        n_baked += 1
        print(row["asset"], row["class"],
              "sat", row["before"]["mean_sat"], "->", row["after"]["mean_sat"],
              "| black", row["before"]["lum_p0.5"], "->", row["after"]["lum_p0.5"],
              "| white", row["before"]["lum_p99.5"], "->", row["after"]["lum_p99.5"],
              f"| {secs}s")
    manifest_path.write_bytes((json.dumps(manifest, indent=1) + "\n").encode("utf-8"))
    total = round(time.perf_counter() - t_all, 3)
    if args.stats:
        Path(args.stats).write_bytes((json.dumps(rows, indent=1) + "\n").encode("utf-8"))
    print(f"baked {n_baked} assets, {n_cached} cached, {total}s total")
    if args.record:
        append_phase(Path(args.record),
                     {"name": "bake", "seconds": total,
                      "baked": n_baked, "cached": n_cached, "files": per_file})


if __name__ == "__main__":
    main()
