#!/usr/bin/env python3
"""W7 evidence bundle: dual-version validator replay.

Runs E11's and E12's sealed shotlists through validate_shotlist.py
at the pre-admission revision and at the admission revision, with
byte-identical inputs, and compares verdicts and normalised outputs.

Inputs (identical for both revisions; hashes recorded in the
summary): the sealed packet shotlist.json + pool.json, the cues file
whose SHA-256 equals the cues_sha256 bound in the packet's
preflight record, the episode's assets directory, and the packet
narration.md (the same optional input the seal-time preflight
passes). Each revision's validator runs from its own extracted
frozen tree, so each reads its own revision's src/limits.json (the
validator's default --limits path is beside the tool).

Extraction: `git archive <rev> TOOLCHAIN/FROZEN_FORMAT_V1` into a
scratch dir (kept when --keep-scratch is given). Raw outputs are
saved beside this script under replay/; normalisation is only
line-ending/whitespace trimming and sorting of violation lines, so
any real difference in verdicts or violation identity survives it.

Usage:
  run_replay.py --repo ROOT --pre SHA --post SHA \
      --case NAME:SHOTLIST:POOL:CUES:ASSETS:NARRATION (repeatable) \
      [--out-dir replay] [--summary replay-summary.json]
"""

import argparse
import hashlib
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
    import io
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tf:
        tf.extractall(dest)
    return dest / TREE


def run_validator(tree, case):
    name, shotlist, pool, cues, assets, narration = case
    cmd = [sys.executable, str(tree / "tools" / "validate_shotlist.py"),
           "--shotlist", shotlist, "--pool", pool, "--cues", cues,
           "--assets-dir", assets]
    if narration:
        cmd += ["--narration", narration]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def normalised(text):
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n")
             .split("\n")]
    verdict = [ln for ln in lines if "VALIDATOR" in ln]
    rest = sorted(ln for ln in lines if ln and "VALIDATOR" not in ln)
    return verdict, rest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--pre", required=True)
    ap.add_argument("--post", required=True)
    ap.add_argument("--case", action="append", required=True,
                    help="NAME:SHOTLIST:POOL:CUES:ASSETS:NARRATION")
    ap.add_argument("--out-dir", default="replay")
    ap.add_argument("--summary")
    ap.add_argument("--keep-scratch", action="store_true")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cases = []
    for spec in args.case:
        parts = spec.split(":")
        if len(parts) != 6:
            raise SystemExit(f"bad --case {spec!r}")
        cases.append(tuple(parts))

    scratch_ctx = tempfile.TemporaryDirectory(
        prefix="w7-replay-", dir="/home/hatch/workspace/studio-work/"
        "runtime/tmp")
    scratch = Path(scratch_ctx.name)
    trees = {}
    for label, rev in (("pre", args.pre), ("post", args.post)):
        trees[label] = extract(args.repo, rev, scratch / label)

    results = []
    all_ok = True
    for case in cases:
        name = case[0]
        entry = {"case": name, "inputs_sha256": {}}
        for label, path in zip(
                ("shotlist", "pool", "cues"),
                (case[1], case[2], case[3])):
            entry["inputs_sha256"][label] = sha256(
                Path(path).read_bytes())
        verdicts = {}
        for label in ("pre", "post"):
            rc, out = run_validator(trees[label], case)
            (out_dir / f"{name}-{label}.txt").write_text(
                out, encoding="utf-8")
            verdicts[label] = {"exit_code": rc,
                               "output_sha256": sha256(
                                   out.encode()),
                               "normalised": normalised(out)}
        same = verdicts["pre"]["exit_code"] == verdicts["post"]["exit_code"] \
            and verdicts["pre"]["normalised"] == verdicts["post"]["normalised"]
        entry["pre_exit_code"] = verdicts["pre"]["exit_code"]
        entry["post_exit_code"] = verdicts["post"]["exit_code"]
        entry["pre_output_sha256"] = verdicts["pre"]["output_sha256"]
        entry["post_output_sha256"] = verdicts["post"]["output_sha256"]
        entry["byte_identical_output"] = \
            verdicts["pre"]["output_sha256"] == verdicts["post"]["output_sha256"]
        entry["identical_verdict_and_normalised_output"] = same
        all_ok = all_ok and same
        results.append(entry)

    summary = {"pre_revision": args.pre, "post_revision": args.post,
               "cases": results,
               "verdict": "PASS" if all_ok else "FAIL"}
    text = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.summary:
        Path(args.summary).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    if not args.keep_scratch:
        scratch_ctx.cleanup()
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
