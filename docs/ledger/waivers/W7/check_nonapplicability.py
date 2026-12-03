#!/usr/bin/env python3
"""W7 evidence bundle: non-applicability proof.

Enumerates every template identifier used by E11's and E12's sealed
shotlists and shows neither shotlist references AnimatedLineChart
or any alias resolving to it. Template identity in this format is
the exact `template` string of each shot; there is no alias layer
(the validator dispatches on the exact string), so the check is:
every template string used appears in the PRE-admission validator's
known template sets (read from its AST), and none equals
AnimatedLineChart.

band_none needs care: it is NOT an admission-era name. The
pre-admission validator already contains it (the F4 document
policy requires document-class assets in non-DocPage templates to
declare props.band_none), and both sealed shotlists declare it
under OTHER templates. The admission only admitted the same name
inside the new AnimatedLineChart branch's whitelist. So the check
records, per episode, which templates carry band_none declarations
and asserts none of them is AnimatedLineChart; the semantic
identity of those pre-existing uses is proven by the structural
audit (their code paths are AST-identical) and the replay.

The shotlist files are the sealed ones: their SHA-256 values match
the shotlist_sha256 bound in each packet's preflight record
(recorded in the output).

Usage:
  check_nonapplicability.py --repo ROOT --pre SHA \
      --shotlist E11.json --shotlist E12.json \
      [--out nonapplicability.json]
"""

import argparse
import ast
import hashlib
import json
import subprocess
import sys
from pathlib import Path

VALIDATOR = "TOOLCHAIN/FROZEN_FORMAT_V1/tools/validate_shotlist.py"
NEW_TEMPLATE = "AnimatedLineChart"


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def pre_admission_templates(repo, rev):
    """Every template name the pre-admission validator knows: the
    union of its ASSET_REQUIRED / ASSET_OPTIONAL / CHART_TEMPLATES
    literals and the templates keys of its limits are dispatched by
    exact string; the sets are the registry the dispatch reads."""
    src = subprocess.run(["git", "-C", repo, "show",
                          f"{rev}:{VALIDATOR}"],
                         capture_output=True, check=True).stdout
    tree = ast.parse(src.decode())
    known = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id in (
                    "ASSET_REQUIRED", "ASSET_OPTIONAL",
                    "CHART_TEMPLATES")
                for t in node.targets):
            for elt in ast.walk(node.value):
                if isinstance(elt, ast.Constant) \
                        and isinstance(elt.value, str):
                    known.add(elt.value)
    return known, ("band_none" in src.decode())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--pre", required=True)
    ap.add_argument("--shotlist", action="append", required=True)
    ap.add_argument("--out")
    args = ap.parse_args()

    known, pre_has_band_none = pre_admission_templates(
        args.repo, args.pre)
    episodes = []
    ok = pre_has_band_none and NEW_TEMPLATE not in known
    for path in args.shotlist:
        raw = Path(path).read_bytes()
        doc = json.loads(raw)
        shots = [s for s in doc.get("shots", [])
                 if isinstance(s, dict)]
        templates = sorted({s.get("template") for s in shots})
        unknown = [t for t in templates if t not in known]
        band_none_templates = sorted({
            s.get("template") for s in shots
            if isinstance(s.get("props"), dict)
            and "band_none" in s["props"]})
        ep_ok = not unknown \
            and NEW_TEMPLATE not in templates \
            and NEW_TEMPLATE not in band_none_templates
        ok = ok and ep_ok
        episodes.append({
            "shotlist": path,
            "shotlist_sha256": sha256(raw),
            "episode_field": doc.get("episode"),
            "shot_count": len(shots),
            "templates_used": templates,
            "templates_unknown_to_pre_admission_validator": unknown,
            "templates_carrying_band_none": band_none_templates,
            "non_applicable": ep_ok,
        })
    out = {"pre_admission_revision": args.pre,
           "pre_admission_validator_knows_band_none":
               pre_has_band_none,
           "pre_admission_known_templates": sorted(known),
           "episodes": episodes,
           "verdict": "PASS" if ok else "FAIL"}
    text = json.dumps(out, indent=2, sort_keys=True) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
