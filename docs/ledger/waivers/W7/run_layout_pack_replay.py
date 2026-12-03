#!/usr/bin/env python3
"""W7 evidence bundle, part 2: dual-version layout + stills-pack
replay.

The validator replay (run_replay.py) proves the validator's
verdicts are unchanged. This replay proves the same for the two
OTHER changed receipt-bound tools:

  - layout.mjs (driven exactly as still_preflight.py drives it:
    `node build_manifest.mjs <shotlist> <out>` at 1920x1080 and
    again at 960x540 — build_manifest.mjs is itself unchanged by
    the admission and imports its own tree's layout.mjs, so each
    revision's manifest is that revision's layout output);
  - build_stills_pack.py (driven with each revision's own
    manifest, the sealed shotlist + cues and the seal-time stills
    directory — the exact inputs still_preflight.py passes).

For both episodes the pre-admission outputs must equal the
admission outputs BYTE FOR BYTE (manifest JSON files compared by
SHA-256; every file in the pack output tree compared by SHA-256).
As a faithfulness check, the PRE-admission outputs are also
compared against the hashes sealed in the episodes' preflight
records (manifest_sha256, manifest_540p_sha256, pack_sha256):
reproducing the sealed hashes proves the replay really is the
seal-time computation, not a look-alike.

Usage:
  run_layout_pack_replay.py --repo ROOT --pre SHA --post SHA \
      --case NAME:SHOTLIST:CUES:STILLS_DIR:SEALED_MANIFEST_SHA:\
SEALED_MANIFEST540_SHA:SEALED_PACK_SHA (repeatable) \
      [--out-dir replay] [--summary layout-pack-summary.json]
"""

import argparse
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

TREE = "TOOLCHAIN/FROZEN_FORMAT_V1"


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def extract(repo, rev, dest):
    dest.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["git", "-C", repo, "archive", rev, TREE],
                       capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git archive {rev} failed: "
                         f"{r.stderr.decode(errors='replace')}")
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tf:
        tf.extractall(dest)
    return dest / TREE


def tree_hashes(root):
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            out[p.relative_to(root).as_posix()] = sha256(
                p.read_bytes())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--pre", required=True)
    ap.add_argument("--post", required=True)
    ap.add_argument("--case", action="append", required=True)
    ap.add_argument("--out-dir", default="replay")
    ap.add_argument("--summary")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cases = []
    for spec in args.case:
        parts = spec.split(":")
        if len(parts) != 7:
            raise SystemExit(f"bad --case {spec!r}")
        cases.append(tuple(parts))

    scratch_ctx = tempfile.TemporaryDirectory(
        prefix="w7-lp-replay-", dir="/home/hatch/workspace/"
        "studio-work/runtime/tmp")
    scratch = Path(scratch_ctx.name)
    trees = {}
    for label, rev in (("pre", args.pre), ("post", args.post)):
        trees[label] = extract(args.repo, rev, scratch / label)

    results = []
    all_ok = True
    for case in cases:
        (name, shotlist, cues, stills_dir, sealed_manifest,
         sealed_manifest540, sealed_pack) = case
        entry = {"case": name, "inputs_sha256": {
            "shotlist": sha256(Path(shotlist).read_bytes()),
            "cues": sha256(Path(cues).read_bytes())}}
        runs = {}
        for label in ("pre", "post"):
            tree = trees[label]
            work = scratch / f"{name}-{label}"
            work.mkdir(parents=True, exist_ok=True)
            man = work / "manifest.json"
            r = subprocess.run(
                ["node", str(tree / "tools" / "build_manifest.mjs"),
                 shotlist, str(man)], capture_output=True, text=True)
            if r.returncode != 0:
                raise SystemExit(
                    f"{name}/{label} build_manifest failed: "
                    + (r.stdout + r.stderr)[-1000:])
            man540 = work / "manifest-540p.json"
            r = subprocess.run(
                ["node", str(tree / "tools" / "build_manifest.mjs"),
                 shotlist, str(man540), "960", "540"],
                capture_output=True, text=True)
            if r.returncode != 0:
                raise SystemExit(
                    f"{name}/{label} build_manifest 540p failed: "
                    + (r.stdout + r.stderr)[-1000:])
            pack_out = work / "stills-pack"
            r = subprocess.run(
                [sys.executable,
                 str(tree / "tools" / "build_stills_pack.py"),
                 "--manifest", str(man), "--shotlist", shotlist,
                 "--cues", cues, "--stills-dir", stills_dir,
                 "--out", str(pack_out)],
                capture_output=True, text=True)
            if r.returncode != 0:
                raise SystemExit(
                    f"{name}/{label} build_stills_pack failed: "
                    + (r.stdout + r.stderr)[-1000:])
            runs[label] = {
                "manifest_sha256": sha256(man.read_bytes()),
                "manifest_540p_sha256": sha256(man540.read_bytes()),
                "pack_files": tree_hashes(pack_out),
                "pack_json_sha256": sha256(
                    (pack_out / "pack.json").read_bytes()),
            }
        pre, post = runs["pre"], runs["post"]
        entry["manifest_identical"] = \
            pre["manifest_sha256"] == post["manifest_sha256"]
        entry["manifest_540p_identical"] = \
            pre["manifest_540p_sha256"] == post["manifest_540p_sha256"]
        entry["pack_tree_identical"] = \
            pre["pack_files"] == post["pack_files"]
        entry["pre_reproduces_sealed_manifest"] = \
            pre["manifest_sha256"] == sealed_manifest
        entry["pre_reproduces_sealed_manifest_540p"] = \
            pre["manifest_540p_sha256"] == sealed_manifest540
        entry["pre_reproduces_sealed_pack"] = \
            pre["pack_json_sha256"] == sealed_pack
        entry["manifest_sha256"] = pre["manifest_sha256"]
        entry["manifest_540p_sha256"] = pre["manifest_540p_sha256"]
        entry["pack_json_sha256"] = pre["pack_json_sha256"]
        entry["pack_file_count"] = len(pre["pack_files"])
        ok = all(entry[k] for k in (
            "manifest_identical", "manifest_540p_identical",
            "pack_tree_identical", "pre_reproduces_sealed_manifest",
            "pre_reproduces_sealed_manifest_540p",
            "pre_reproduces_sealed_pack"))
        entry["ok"] = ok
        all_ok = all_ok and ok
        results.append(entry)

    summary = {"pre_revision": args.pre, "post_revision": args.post,
               "cases": results,
               "verdict": "PASS" if all_ok else "FAIL"}
    text = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.summary:
        Path(args.summary).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    scratch_ctx.cleanup()
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
