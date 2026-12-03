#!/usr/bin/env python3
"""W7 evidence bundle, part 2: structural-diff audit of the two
FURTHER D6 receipt-bound files the AnimatedLineChart admission
changed — the files the checker's first-mismatch break hid behind
validate_shotlist.py / limits.json:

  TOOLCHAIN/FROZEN_FORMAT_V1/tools/build_stills_pack.py
  TOOLCHAIN/FROZEN_FORMAT_V1/src/layout.mjs

Claim under audit: between the pre-admission revision and the
admission revision, the changes to these two files consist ONLY
of additions specific to the new template AnimatedLineChart:

  build_stills_pack.py
    (a) the name "AnimatedLineChart" added to the CHART_TEMPLATES
        set literal — nothing else.

  layout.mjs
    (b) one import line for the new template's builder module
        (./animated-line-chart.mjs, itself a NEW file);
    (c) the CHART_TEMPLATES Set gaining exactly one member,
        "AnimatedLineChart" (the comment above it updated to say
        so — comment text only);
    (d) one module-level builder binding for the new template
        (createAnimatedLineChartBuilder with injected helpers);
    (e) one new `case 'AnimatedLineChart':` block in
        chartRegistration;
    (f) one new `case 'AnimatedLineChart':` block in layoutShot.

Method (structural, not line counts):
  - build_stills_pack.py is parsed to an AST; the single added
    set member is removed; the resulting AST must be IDENTICAL
    (ast.dump) to the pre-admission AST.
  - layout.mjs has no stdlib JS parser, so the audit works on
    exact anchored segments: each enumerated addition is located
    by its unique anchor text, extracted and checked (the Set
    member lists are parsed and compared as lists; each case
    block must be labelled 'AnimatedLineChart' and closed before
    the next case), then removed — the CHART_TEMPLATES block is
    replaced by the pre-admission block — and the reconstructed
    text must equal the pre-admission file BYTE FOR BYTE
    (SHA-256). Any other change anywhere in the file, however
    small, breaks the reconstruction and fails the audit.

Usage:
  audit_structural_diff_2.py --repo ROOT --pre SHA --post SHA \
      [--out audit-output-2.json]

Exit 0 = the claim holds exactly; exit 1 = it does not.
Nothing is written except --out.
"""

import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys

PACK = "TOOLCHAIN/FROZEN_FORMAT_V1/tools/build_stills_pack.py"
LAYOUT = "TOOLCHAIN/FROZEN_FORMAT_V1/src/layout.mjs"
NEW_TEMPLATE = "AnimatedLineChart"


def git_show(repo, rev, path):
    r = subprocess.run(["git", "-C", repo, "show", f"{rev}:{path}"],
                       capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git show {rev}:{path} failed: "
                         f"{r.stderr.decode(errors='replace')}")
    return r.stdout


def sha256(b):
    return hashlib.sha256(b).hexdigest()


# --- build_stills_pack.py: AST audit ------------------------------

def audit_pack(pre_src, post_src):
    pre_tree = ast.parse(pre_src)
    post_tree = ast.parse(post_src)
    removed = []

    class Remover(ast.NodeTransformer):
        def visit_Set(self, node):
            kept = []
            for elt in node.elts:
                if isinstance(elt, ast.Constant) \
                        and elt.value == NEW_TEMPLATE:
                    removed.append(NEW_TEMPLATE)
                    continue
                kept.append(elt)
            node.elts = kept
            return node

    stripped = Remover().visit(post_tree)
    ast.fix_missing_locations(stripped)
    return {
        "ast_identical_after_removing_added_set_member":
            ast.dump(stripped) == ast.dump(pre_tree),
        "removed_set_members": removed,
        "pre_contains_new_template_name": NEW_TEMPLATE in pre_src,
    }


# --- layout.mjs: anchored-segment audit ---------------------------

IMPORT_LINE = ("import { createAnimatedLineChartBuilder } from "
               "'./animated-line-chart.mjs';\n")

BUILDER_BLOCK = (
    "// AnimatedLineChart's builder (v2.12 template expansion): the\n"
    "// geometry core lives in its own module "
    "(src/animated-line-chart.mjs)\n"
    "// and receives this module's measureText / LimitError / "
    "chartLabel\n"
    "// by injection — the lab core's zero-layout-import design, so "
    "the\n"
    "// module never imports layout.mjs back (no cycle).\n"
    "const { buildAnimatedLineChart } = "
    "createAnimatedLineChartBuilder({ measureText, LimitError, "
    "chartLabel });\n")


def _set_members(line):
    m = re.search(r"new Set\(\[(.*)\]\)", line)
    if not m:
        return None
    return re.findall(r"'([^']+)'", m.group(1))


def _chart_templates_block(text):
    """The comment run + const CHART_TEMPLATES line, as one block.
    Returns (start, end, members) or None."""
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith("const CHART_TEMPLATES = new Set(["):
            start = i
            while start > 0 and lines[start - 1].startswith("//"):
                start -= 1
            block = "\n".join(lines[start:i + 1]) + "\n"
            return start, i + 1, _set_members(ln), block
    return None


def _case_block(text, occurrence):
    """The `case 'AnimatedLineChart': { ... }` block: from its
    case line through the closing `    }` line that precedes the
    next `    case ` line. Returns (start_idx, end_idx, block)
    for the occurrence-th (0-based) case, or None."""
    needle = "    case 'AnimatedLineChart': {"
    idxs = []
    pos = text.find(needle)
    while pos != -1:
        idxs.append(pos)
        pos = text.find(needle, pos + 1)
    if occurrence >= len(idxs):
        return None
    start = idxs[occurrence]
    nxt = text.find("\n    case '", start + len(needle))
    if nxt == -1:
        return None
    # the block ends with the `    }` line right before the next
    # case; include everything up to (not including) that newline.
    end = nxt + 1  # start of the next case line
    block = text[start:end]
    if not block.rstrip("\n").endswith("    }"):
        return None
    return start, end, block


def audit_layout(pre_text, post_text):
    detail = {}
    text = post_text

    # (b) import line: exactly one, removed.
    detail["import_line_count"] = text.count(IMPORT_LINE)
    text = text.replace(IMPORT_LINE, "", 1)

    # (d) builder binding block: exactly one, removed together
    # with the blank separator line that followed it (the pair
    # is the added segment; the blank line before the block is
    # the pre-existing separator after chartLabel).
    detail["builder_block_count"] = text.count(BUILDER_BLOCK)
    text = text.replace(BUILDER_BLOCK + "\n", "", 1)

    # (e)+(f) the two case blocks: removed, second first so the
    # first block's offsets stay valid.
    blocks = []
    for occ in (1, 0):
        found = _case_block(text, occ)
        if found is None:
            blocks.append(None)
            continue
        start, end, block = found
        blocks.append({
            "chars": len(block),
            "sha256": sha256(block.encode()),
            "names_only_new_template_case":
                block.count("case '") == 1
                and "case 'AnimatedLineChart'" in block,
        })
        text = text[:start] + text[end:]
    detail["case_blocks"] = blocks[::-1]
    detail["case_block_count"] = sum(1 for b in blocks if b)

    # (c) CHART_TEMPLATES block: member lists compared as lists;
    # the whole post block is replaced by the pre block (the
    # comment wording above the const is part of the block).
    pre_blk = _chart_templates_block(pre_text)
    post_blk = _chart_templates_block(text)
    if pre_blk and post_blk:
        detail["set_members_pre"] = pre_blk[2]
        detail["set_members_post"] = post_blk[2]
        detail["set_members_added"] = [
            m for m in post_blk[2] if m not in pre_blk[2]]
        detail["set_members_removed"] = [
            m for m in pre_blk[2] if m not in post_blk[2]]
        pre_lines = pre_text.split("\n")
        pre_block_lines = pre_lines[pre_blk[0]:pre_blk[1]]
        lines = text.split("\n")
        lines = lines[:post_blk[0]] + pre_block_lines \
            + lines[post_blk[1]:]
        text = "\n".join(lines)
        detail["chart_templates_block_replaced"] = True
    else:
        detail["chart_templates_block_replaced"] = False

    detail["reconstructed_equals_pre_bytes"] = \
        text.encode() == pre_text.encode()
    detail["reconstructed_sha256"] = sha256(text.encode())
    return detail, text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--pre", required=True)
    ap.add_argument("--post", required=True)
    ap.add_argument("--out")
    args = ap.parse_args()

    pre_p = git_show(args.repo, args.pre, PACK)
    post_p = git_show(args.repo, args.post, PACK)
    pre_l = git_show(args.repo, args.pre, LAYOUT)
    post_l = git_show(args.repo, args.post, LAYOUT)

    pack = audit_pack(pre_p.decode(), post_p.decode())
    layout, _recon = audit_layout(pre_l.decode(), post_l.decode())

    case_ok = layout["case_block_count"] == 2 and all(
        b and b["names_only_new_template_case"]
        for b in layout["case_blocks"])
    checks = {
        "pack_ast_identical_after_removal":
            pack["ast_identical_after_removing_added_set_member"],
        "pack_exactly_one_set_member_removed":
            pack["removed_set_members"] == [NEW_TEMPLATE],
        "pack_pre_has_no_new_template":
            not pack["pre_contains_new_template_name"],
        "layout_exactly_one_import_line":
            layout["import_line_count"] == 1,
        "layout_exactly_one_builder_block":
            layout["builder_block_count"] == 1,
        "layout_exactly_two_alc_case_blocks": case_ok,
        "layout_set_members_added_only_new_template":
            layout.get("set_members_added") == [NEW_TEMPLATE]
            and layout.get("set_members_removed") == [],
        "layout_reconstructed_equals_pre_bytes":
            layout["reconstructed_equals_pre_bytes"],
    }
    out = {
        "claim": "admission changes to build_stills_pack.py and "
                 "layout.mjs are only the enumerated "
                 "AnimatedLineChart additions",
        "pre_revision": args.pre,
        "post_revision": args.post,
        "files": {
            PACK: {"pre_sha256": sha256(pre_p),
                   "post_sha256": sha256(post_p)},
            LAYOUT: {"pre_sha256": sha256(pre_l),
                     "post_sha256": sha256(post_l)},
        },
        "build_stills_pack": pack,
        "layout": layout,
        "checks": checks,
        "verdict": "PASS" if all(checks.values()) else "FAIL",
    }
    text = json.dumps(out, indent=2, sort_keys=True) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    sys.stdout.write(text)
    return 0 if out["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
