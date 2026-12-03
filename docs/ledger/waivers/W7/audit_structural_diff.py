#!/usr/bin/env python3
"""W7 evidence bundle: structural-diff audit of the AnimatedLineChart
admission's changes to the two D6 receipt-bound files.

Claim under audit: between the pre-admission revision and the
admission revision, the changes to

  TOOLCHAIN/FROZEN_FORMAT_V1/tools/validate_shotlist.py
  TOOLCHAIN/FROZEN_FORMAT_V1/src/limits.json

consist ONLY of additions specific to the new template
AnimatedLineChart:

  (a) the AnimatedLineChart validation grammar (a new
      ``elif tpl == "AnimatedLineChart"`` dispatch branch, the
      template's name added to the ASSET_REQUIRED / CHART_TEMPLATES /
      real-image template sets, and the ``import re`` the new code
      uses);
  (b) one property-whitelist entry, ``band_none``, inside that new
      branch's prop whitelist (friction-258 fix);
  (c) one limits entry, ``templates.AnimatedLineChart``;
  (d) the E13+ BarChart ban block that shipped in the same admission
      commit: a new, self-contained block whose violations are added
      ONLY under the guard ``episode number >= 13`` parsed from the
      shotlist's own declared episode field. It modifies no existing
      statement. (Class (d) is enumerated separately because it is
      not AnimatedLineChart grammar; its non-applicability to E11/E12
      is proven by the guard itself plus the dual-version replay in
      this bundle.)

Method (structural, not line counts): the admission revision's
validator is parsed to an AST; exactly the additions above are
removed; the resulting AST must be IDENTICAL (ast.dump) to the
pre-admission AST. limits.json is compared as parsed JSON: removing
the single added key must make the two documents deep-equal.

Usage:
  audit_structural_diff.py --repo ROOT --pre SHA --post SHA \
      [--out audit-output.json]

Exit 0 = the claim holds exactly; exit 1 = it does not (details in
the output document). Nothing is written except --out.
"""

import argparse
import ast
import hashlib
import json
import subprocess
import sys

VALIDATOR = "TOOLCHAIN/FROZEN_FORMAT_V1/tools/validate_shotlist.py"
LIMITS = "TOOLCHAIN/FROZEN_FORMAT_V1/src/limits.json"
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


class AdditionRemover(ast.NodeTransformer):
    """Remove exactly the enumerated admission additions."""

    def __init__(self):
        self.removed = {
            "import_re": 0,
            "set_memberships": [],       # (target, value) pairs
            "barchart_ban_statements": 0,
            "barchart_ban_guard": None,  # source of the guard test
            "alc_elif_branches": 0,
            "band_none_in_alc_branch": 0,
        }

    # -- module level: drop the added `import re` -------------------
    def visit_Module(self, node):
        kept = []
        for stmt in node.body:
            if isinstance(stmt, ast.Import) and any(
                    a.name == "re" and a.asname is None
                    for a in stmt.names) and len(stmt.names) == 1:
                self.removed["import_re"] += 1
                continue
            kept.append(stmt)
        node.body = kept
        return self.generic_visit(node)

    # -- set literals: drop the added template name -----------------
    def _strip_template(self, node, target_name):
        if isinstance(node, (ast.Set, ast.Tuple, ast.List)):
            kept = []
            for elt in node.elts:
                if isinstance(elt, ast.Constant) \
                        and elt.value == NEW_TEMPLATE:
                    self.removed["set_memberships"].append(
                        [target_name, NEW_TEMPLATE])
                    continue
                kept.append(elt)
            node.elts = kept
        return node

    def visit_Assign(self, node):
        # Template-name memberships are stripped in pass 2
        # (strip_template_memberships), which also reaches the
        # real-image tuple nested inside a BoolOp value.
        return self.generic_visit(node)

    # -- the E13+ BarChart ban block --------------------------------
    def _is_ban_statement(self, stmt):
        seg = ast.dump(stmt)
        if isinstance(stmt, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id in
                ("_ep_raw", "_ep_num", "_ep_m")
                for t in stmt.targets):
            return True
        if isinstance(stmt, ast.If):
            # the episode-parse if and the ban if both key on _ep_*
            if "_ep_m" in seg or "_ep_num" in seg:
                return True
        return False

    def _ban_guard_source(self, stmt):
        """If stmt is the ban If, return evidence of its >=13 guard."""
        if not isinstance(stmt, ast.If):
            return None
        for sub in ast.walk(stmt.test):
            if isinstance(sub, ast.Compare) and len(sub.ops) == 1 \
                    and isinstance(sub.ops[0], ast.GtE) \
                    and len(sub.comparators) == 1 \
                    and isinstance(sub.comparators[0], ast.Constant) \
                    and sub.comparators[0].value == 13 \
                    and isinstance(sub.left, ast.Name) \
                    and sub.left.id == "_ep_num":
                return "_ep_num >= 13"
        return None

    # -- the AnimatedLineChart elif branch --------------------------
    def _is_alc_test(self, test):
        return isinstance(test, ast.Compare) \
            and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq) \
            and len(test.comparators) == 1 \
            and isinstance(test.comparators[0], ast.Constant) \
            and test.comparators[0].value == NEW_TEMPLATE

    def visit_If(self, node):
        # Splice out an `elif tpl == "AnimatedLineChart":` link:
        # an If in the orelse position whose test is the ALC test.
        if self._is_alc_test(node.test):
            self.removed["alc_elif_branches"] += 1
            seg = ast.dump(node)
            self.removed["band_none_in_alc_branch"] += \
                seg.count("'band_none'")
            # Replace this link with its own orelse chain.
            if len(node.orelse) == 1 and isinstance(
                    node.orelse[0], ast.If):
                return self.visit_If(node.orelse[0])
            if node.orelse:
                return node.orelse
            return None
        return self.generic_visit(node)

    # -- statement lists: drop the ban block -------------------------
    def generic_visit(self, node):
        for field, value in list(ast.iter_fields(node)):
            if isinstance(value, list) and value and all(
                    isinstance(v, ast.stmt) for v in value):
                kept = []
                for stmt in value:
                    if self._is_ban_statement(stmt):
                        guard = self._ban_guard_source(stmt)
                        if guard:
                            self.removed["barchart_ban_guard"] = guard
                        self.removed["barchart_ban_statements"] += 1
                        continue
                    kept.append(stmt)
                setattr(node, field, kept)
        return super().generic_visit(node)


def strip_template_memberships(tree):
    """Pass 2: remove the added template name from every set/tuple
    literal that still contains it (ASSET_REQUIRED, CHART_TEMPLATES
    and the real-image template tuple). Returns the removal list."""
    removed = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Set, ast.Tuple, ast.List)):
            kept = []
            for elt in node.elts:
                if isinstance(elt, ast.Constant) \
                        and elt.value == NEW_TEMPLATE:
                    removed.append(NEW_TEMPLATE)
                    continue
                kept.append(elt)
            node.elts = kept
    return removed


def audit_validator(pre_src, post_src):
    pre_tree = ast.parse(pre_src)
    post_tree = ast.parse(post_src)
    remover = AdditionRemover()
    post_stripped = remover.visit(post_tree)
    memberships = strip_template_memberships(post_stripped)
    remover.removed["set_memberships"] = memberships
    ast.fix_missing_locations(post_stripped)
    identical = ast.dump(post_stripped) == ast.dump(pre_tree)
    return {
        "ast_identical_after_removing_enumerated_additions": identical,
        "removed": remover.removed,
        "pre_contains_new_template_name":
            NEW_TEMPLATE in pre_src,
        "pre_contains_band_none": "band_none" in pre_src,
    }


def audit_limits(pre_bytes, post_bytes):
    pre = json.loads(pre_bytes)
    post = json.loads(post_bytes)
    post_templates = dict(post.get("templates") or {})
    added = sorted(set(post_templates) - set((pre.get("templates")
                                              or {}).keys()))
    removed_keys = sorted(set((pre.get("templates") or {}).keys())
                          - set(post_templates.keys()))
    entry = post_templates.pop(NEW_TEMPLATE, None)
    post_stripped = dict(post)
    post_stripped["templates"] = post_templates
    return {
        "added_template_keys": added,
        "removed_template_keys": removed_keys,
        "deep_equal_after_removing_added_key": post_stripped == pre,
        "added_entry": entry,
        "added_entry_sha256": sha256(json.dumps(
            entry, sort_keys=True).encode()) if entry else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--pre", required=True)
    ap.add_argument("--post", required=True)
    ap.add_argument("--out")
    args = ap.parse_args()

    pre_v = git_show(args.repo, args.pre, VALIDATOR)
    post_v = git_show(args.repo, args.post, VALIDATOR)
    pre_l = git_show(args.repo, args.pre, LIMITS)
    post_l = git_show(args.repo, args.post, LIMITS)

    v = audit_validator(pre_v.decode(), post_v.decode())
    lim = audit_limits(pre_l, post_l)

    checks = {
        "validator_ast_identical_after_removals":
            v["ast_identical_after_removing_enumerated_additions"],
        "validator_exactly_one_alc_elif_removed":
            v["removed"]["alc_elif_branches"] == 1,
        "validator_band_none_whitelist_inside_alc_branch":
            v["removed"]["band_none_in_alc_branch"] >= 1,
        "validator_barchart_ban_guard_is_episode_ge_13":
            v["removed"]["barchart_ban_guard"] == "_ep_num >= 13",
        "validator_template_added_to_three_sets":
            len(v["removed"]["set_memberships"]) == 3,
        "validator_pre_has_no_new_template":
            not v["pre_contains_new_template_name"],
        "limits_only_added_key_is_new_template":
            lim["added_template_keys"] == [NEW_TEMPLATE]
            and lim["removed_template_keys"] == [],
        "limits_deep_equal_after_removing_added_key":
            lim["deep_equal_after_removing_added_key"],
    }
    out = {
        "claim": "admission changes to the two D6-bound files are "
                 "only the enumerated AnimatedLineChart additions",
        "pre_revision": args.pre,
        "post_revision": args.post,
        "files": {
            VALIDATOR: {"pre_sha256": sha256(pre_v),
                        "post_sha256": sha256(post_v)},
            LIMITS: {"pre_sha256": sha256(pre_l),
                     "post_sha256": sha256(post_l)},
        },
        "validator": v,
        "limits": lim,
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
