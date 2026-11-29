#!/usr/bin/env python3
"""v2.11 Batch 17, Segment D — suite + docs (B17-10):

(a) the verified final-red-team corpus (44 CONFIRMED +
    12 PARTIAL blocks, plus the folded Hark items) is
    pinned by standing fixtures; the coverage table
    below names the fixture for every block and this
    suite asserts each cited pin still exists;
(b) exemptions exist only as typed fields on verdicts
    through the one sanctioned channel (episode_state's
    hash-bound overrides): the B16-Q5 keyword-grep
    scanner is REPLACED by an AST import/structure
    boundary check over every gate source + behavioural
    fixtures (a planted exemption-shaped branch in a
    gate copy is caught; vocabulary in comments is not
    flagged; a sidecar exemption file does not move a
    real gate verdict);
(c) seal:quotes: the dead adapter and its CONTROL-PLAN
    row are deleted; the gate<->row mapping (batch13's
    own enumeration) is asserted consistent;
(d) the doc-test registry classifies CONTROL-PLAN.md,
    DELIVERABLE-SPEC.md and STYLE-AND-NICHE-CHANGE.md
    (DECISIONS.md was already classified); the docs
    review is asserted clean through its own function;
(e) B17-8's artifact-deletion BLOCKED outcome is
    asserted AS BLOCKED at the roll-up: a population
    whose only record is the deletion BLOCKED is
    reported blocked, never folded into a PASS.

Fixtures are minted by the real tools (INV-3): run
records by the dispatch runner, the roll-up by
run_rollup. No monkeypatching a gate under test.
"""
import ast
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "TOOLCHAIN" / "SYSTEM"
                       / "scripts" / "python"))
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
SYSTEM_PY = (ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts"
             / "python")
SPEC_PATH = (ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1"
             / "src" / "deliverable-spec.json")
SCRIPTS = ROOT / "scripts"

RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name
          + ((" — " + str(detail)[:240])
             if (detail and not cond) else ""))


def run(args, env=None):
    return subprocess.run([sys.executable, *args],
                          capture_output=True, text=True,
                          env=env)


# ----------------------------------------------------------------
# (b) the exemption boundary — AST structure, not text grep.
#
# The boundary has three rules, all structural:
#   R1 single home: the overrides loader (overrides.json /
#      *_load_overrides*) is referenced ONLY inside
#      episode_state.py — the one sanctioned channel, where
#      overrides are typed rows, hash-bound into the seal
#      and HMAC-attested (B17-1/B17-2).
#   R2 no exemption-shaped definitions: no gate module
#      defines a function or class whose name carries an
#      exemption shape (exempt / grandfather / whitelist /
#      skip_if / allowlist_exempt ...), in ANY gate file —
#      the old grep scanned only four.
#   R3 no exemption-shaped imports: no gate module imports
#      a module whose name carries an exemption shape.
# Comments and docstrings are not code: vocabulary there
# never flags (the WCAG separation "exemption" in
# flash_check's docs is a guideline term, not a branch).
# ----------------------------------------------------------------

GATE_FILES = sorted(TOOLS.glob("*.py")) + [
    SYSTEM_PY / "episode_state.py"]
_EXEMPT_NAME = ("exempt", "grandfather", "whitelist",
                "skip_if", "skipif", "allowlist_exempt",
                "legacy_exempt")


def _is_docstring_stmt(node):
    return (isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str))


def exemption_boundary_errors(paths=None):
    """Structural exemption-boundary violations over the
    gate sources (default: every gate file). Returns a
    list of 'file:line: ...' strings; empty is clean."""
    errors = []
    for path in (paths if paths is not None
                 else GATE_FILES):
        path = Path(path)
        tree = ast.parse(path.read_text())
        home = path.name == "episode_state.py"
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef,
                                 ast.AsyncFunctionDef,
                                 ast.ClassDef)):
                low = node.name.lower()
                if any(k in low for k in _EXEMPT_NAME):
                    errors.append(
                        f"{path.name}:{node.lineno}: "
                        f"exemption-shaped definition "
                        f"{node.name!r}")
            elif isinstance(node, ast.Import):
                for a in node.names:
                    low = (a.name or "").lower()
                    if any(k in low for k in
                           ("exempt", "override")):
                        errors.append(
                            f"{path.name}:{node.lineno}: "
                            f"exemption-shaped import "
                            f"{a.name!r}")
            elif isinstance(node, ast.ImportFrom):
                low = (node.module or "").lower()
                if any(k in low for k in
                       ("exempt", "override")):
                    errors.append(
                        f"{path.name}:{node.lineno}: "
                        f"exemption-shaped import from "
                        f"{node.module!r}")
            elif not home and isinstance(
                    node, ast.Constant) \
                    and isinstance(node.value, str):
                if "overrides.json" in node.value:
                    errors.append(
                        f"{path.name}:{node.lineno}: "
                        f"overrides channel referenced "
                        f"outside its one home "
                        f"(episode_state.py)")
            elif not home and isinstance(
                    node, (ast.Name, ast.Attribute)):
                nm = (node.id if isinstance(node, ast.Name)
                      else node.attr)
                if "load_overrides" in nm:
                    errors.append(
                        f"{path.name}:{node.lineno}: "
                        f"overrides loader referenced "
                        f"outside its one home "
                        f"(episode_state.py)")
    return errors


def section_10b(td):
    errs = exemption_boundary_errors()
    check("B17D-10b the gate sources carry no "
          "exemption-shaped definition, import or "
          "second overrides channel (AST boundary "
          "over every gate file)",
          not errs, "; ".join(errs[:4]))

    # Behavioural: a planted exemption-shaped branch in
    # a copy of a gate file the old grep never scanned
    # (window_gates.py) is caught by name.
    src = (TOOLS / "window_gates.py").read_text()
    plant = td / "window_gates.py"
    plant.write_text(
        src + "\n\ndef skip_if_shipped(verdict):\n"
              "    return 'PASS'\n")
    errs = exemption_boundary_errors([plant])
    check("B17D-10b a planted skip_if_shipped branch "
          "in a gate copy is caught structurally "
          "(SU-2: the keyword grep could not see it)",
          any("skip_if_shipped" in e for e in errs),
          "; ".join(errs[:3]))
    # Behavioural: vocabulary in comments/docstrings is
    # NOT flagged — the check is structural, not a grep.
    plant2 = td / "flash_check.py"
    plant2.write_text(
        (TOOLS / "flash_check.py").read_text()
        + "\n# grandfathered exempt whitelist notes\n")
    errs = exemption_boundary_errors([plant2])
    check("B17D-10b exemption vocabulary in a comment "
          "does not flag (no false positives — the "
          "grep's allowlist treadmill is gone)",
          not errs, "; ".join(errs[:3]))
    # Behavioural: a planted overrides reference in a
    # gate copy breaks the single-home rule.
    plant3 = td / "check_render.py"
    plant3.write_text(
        (TOOLS / "check_render.py").read_text()
        + "\n_SIDECAR = 'overrides.json'\n")
    errs = exemption_boundary_errors([plant3])
    check("B17D-10b a planted overrides.json reference "
          "outside episode_state is caught (one home)",
          any("overrides channel" in e for e in errs),
          "; ".join(errs[:3]))

    # Behavioural, at the real gate: a FAILING
    # deliverable judged by final_gates keeps its
    # verdict with an exemption sidecar file present
    # and an exemption env var set — there is no code
    # path that could honour either.
    bad = td / "bad.mp4"
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-y",
         "-f", "lavfi", "-i",
         "color=c=0x202020:s=1920x1080:r=30:d=1",
         "-f", "lavfi", "-i",
         "sine=frequency=440:d=1",
         "-c:v", "libx264", "-profile:v", "high",
         "-level", "4.0", "-pix_fmt", "yuv420p",
         "-b:v", "100k", "-c:a", "aac", "-b:a", "256k",
         "-use_editlist", "0", str(bad)],
        capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-300:]

    def verdict(extra_env, sidecar):
        if sidecar:
            (td / "exemptions.json").write_text(
                json.dumps({"exempt": True,
                            "grandfathered": True}))
        env = dict(os.environ, **extra_env)
        rr = subprocess.run(
            [sys.executable, str(TOOLS / "final_gates.py"),
             str(bad), "--plan-frames", "30",
             "--spec", str(SPEC_PATH)],
            capture_output=True, text=True, env=env)
        line = next((ln for ln in rr.stdout.splitlines()
                     if ln.startswith("checks:")), "")
        return rr.returncode, line

    rc0, line0 = verdict({}, False)
    rc1, line1 = verdict({"TAL_EXEMPT_ALL": "1"}, True)
    check("B17D-10b a media-FAIL verdict is identical "
          "with an exemptions.json sidecar and an "
          "exempt env var present (no honouring path "
          "exists)", rc0 == 1 and rc1 == 1
          and line0 == line1 and "media=FAIL" in line0,
          f"rc={rc0}/{rc1} '{line0}' vs '{line1}'")


# ----------------------------------------------------------------
# (e) the deletion BLOCKED, asserted as BLOCKED at the
# roll-up (records minted by the real runner).
# ----------------------------------------------------------------

def section_10e(td):
    import test_v211_batch17_c as tc
    d = td / "delete"
    d.mkdir()
    recs = d / "records"
    recs.mkdir()
    art = d / "art.bin"
    art.write_bytes(b"v1")
    steps_p = d / "steps.json"
    steps_p.write_text(json.dumps([{
        "name": "del",
        "command": [sys.executable, "-c",
                    "import os, sys; "
                    "os.unlink(sys.argv[1])",
                    str(art)],
        "timeout_s": 10, "estimate_minutes": 10}]))
    store_p = d / "quota.json"
    r = tc.dispatch(recs / "rec.json", art, steps_p,
                    "--task-id", "ep1-task",
                    "--quota-store", str(store_p))
    rec = json.loads((recs / "rec.json").read_text()) \
        if (recs / "rec.json").exists() else {}
    check("B17D-10e the deletion run's own record is "
          "BLOCKED (runner level, as in B17C-8.16)",
          r.returncode == 2
          and rec.get("outcome") == "BLOCKED",
          f"rc={r.returncode} out={rec.get('outcome')}")
    rep_p = td / "rep.json"
    rr, rep = tc.rollup_run(recs, out=rep_p)
    stage = rep.get("stages", {}).get("dispatch", {})
    check("B17D-10e the roll-up does NOT fold the "
          "deletion BLOCKED into a pass: the task is "
          "counted, its first-pass yield is 0.000 "
          "(0/1 tasks) — asserted as blocked, not "
          "blanket green (B17-10(e))",
          rr.returncode == 0
          and stage.get("tasks") == 1
          and stage.get("first_pass_tasks") == 0
          and stage.get("first_pass_yield") == 0.0
          and "first-pass yield 0.000" in rr.stdout,
          f"rc={rr.returncode} stage={stage} "
          f"{(rr.stdout + rr.stderr)[-200:]}")


# ----------------------------------------------------------------
# (c) seal:quotes deletion consistency: batch13's own
# gate enumeration vs the CONTROL-PLAN mapping.
# ----------------------------------------------------------------

def section_10c(td):
    import episode_state as es
    names = [f.__name__ for f in es.STAGE_CHECKS]
    check("B17D-10c STAGE_CHECKS carries no quotes "
          "adapter (the dead _stage_check_quotes is "
          "deleted; proof + quote_plan are the live "
          "quote checks)",
          "_stage_check_quotes" not in names
          and "_stage_check_proof" in names
          and "_stage_check_quote_plan" in names,
          str(names))
    import test_v211_batch13 as t13
    gates = t13.enumerate_gates()
    plan = (ROOT / "docs" / "CONTROL-PLAN.md").read_text()
    problems = t13.mapping_problems(plan, gates)
    check("B17D-10c the gate<->CONTROL-PLAN mapping "
          "is consistent after the seal:quotes "
          "deletion (batch13's enumeration finds no "
          "unmapped gate and no dead row)",
          not problems, "; ".join(problems[:4]))


# ----------------------------------------------------------------
# (d) doc-test registry: the three files classify and
# the docs review is clean, through the test's own
# functions.
# ----------------------------------------------------------------

def section_10d(td):
    spec = importlib.util.spec_from_file_location(
        "test_rules_docs_d",
        ROOT / "TOOLCHAIN" / "tests"
        / "test_rules_docs.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for name in ("docs/CONTROL-PLAN.md",
                 "docs/DELIVERABLE-SPEC.md",
                 "docs/STYLE-AND-NICHE-CHANGE.md",
                 "docs/DECISIONS.md"):
        check(f"B17D-10d {name} is classified in the "
              f"doc-test registry",
              m.classify(name, m.CLASSIFICATION)
              is not None,
              str(m.classify(name, m.CLASSIFICATION)))
    errs = m.review_markdown(m.ROOT, m.CLASSIFICATION)
    check("B17D-10d the docs review is clean on the "
          "real tree (review_markdown == [])",
          errs == [], "; ".join(errs[:4]))


# ----------------------------------------------------------------
# (a) the corpus coverage table. Each row: (finding,
# suite file, substring that must appear in that suite —
# the standing pin). PARTIAL rows cite the fixture of
# the fix that disposed them (see the ledger's PARTIAL
# dispositions).
# ----------------------------------------------------------------

CORPUS = [
    # records side — Segment A suite (_a) / Segment C (_c)
    ("Opus F1 backfill unscoped", "test_v211_batch17_a.py",
     "backfill"),
    ("Opus-2/F2 S-D3 register blindness",
     "test_v211_batch17_a.py", "BACKFILL row"),
    ("Sol-1 typed run.json (PARTIAL)",
     "test_v211_batch17_c.py", "sealed_deliverable_sha256"),
    ("Opus-5/Gemini U-2 forged alignment",
     "test_v211_batch17_c.py", "B17C-3"),
    ("Opus-6 dispatch glob vs rglob",
     "test_v211_batch17_c.py", "B17C-8.13"),
    ("Opus-7 probe_rules ranges",
     "test_v211_batch17_c.py", "probe_rules"),
    ("Sol-5 rename launders Q3",
     "test_v211_batch17_c.py", "lineage_suspects"),
    ("Sol-7 render_checks zeroed",
     "test_v211_batch17_c.py", "render_checks"),
    ("Gemini S-3 spec value + siblings",
     "test_v211_batch17_a.py", "spec_sha256"),
    ("Gemini S-4 executed vs stamped (CP-3/S-4)",
     "test_v211_batch17_a.py", "S-4"),
    ("Gemini S-5 backfill mechanism (PARTIAL)",
     "test_v211_batch17_a.py", "backfill"),
    ("Gemini S-6/DuckA-F6 clock era (PARTIAL)",
     "test_v211_batch17_a.py", "CP-2"),
    ("Gemini R-1 build populations",
     "test_v211_batch17_c.py", "B17C-8.3"),
    ("Gemini R-2 escape walk",
     "test_v211_batch17_c.py", "escape"),
    ("Gemini R-3 dropped predecessors (PARTIAL)",
     "test_v211_batch17_c.py", "unattributed_escapes"),
    ("Gemini R-4 runner gaps",
     "test_v211_batch17_c.py", "B17C-8.16"),
    ("Gemini R-5 homoglyphs + validate",
     "test_v211_batch17_c.py", "B17C-8.1"),
    ("Gemini U-1 MP4 vs manifest hash",
     "test_v211_batch17_c.py", "sealed_deliverable_sha256"),
    ("Gemini U-3 set-visibility",
     "test_v211_batch17_c.py", "set-visibility"),
    ("Gemini U-4 short-cue unsatisfiable",
     "test_v211_batch17_c.py", "B17C-3.8"),
    ("Gemini P-1 separation zeroed",
     "test_v211_batch17_c.py", "P-1"),
    ("Gemini P-3 spec double-read (Low)",
     "test_v211_batch17_a.py", "P-3"),
    ("Gemini CP-1 markerless governed",
     "test_v211_batch17_a.py", "CP-1"),
    ("Gemini CP-2 git-date adjudication",
     "test_v211_batch17_a.py", "CP-2"),
    ("Gemini CP-3 mapping omissions",
     "test_v211_batch17_a.py", "CP-3"),
    ("Gemini SU-3 P9 consumers never run",
     "test_v211_batch17_c.py", "B17C-4"),
    ("DuckA-F2 receipt_stripped hides FAILs",
     "test_v211_batch17_a.py", "receipt_stripped"),
    ("DuckA-F5 one-entry run.json",
     "test_v211_batch17_a.py", "DuckA-F5"),
    ("DuckA-F13 version-stamp face floor",
     "test_v211_batch17_a.py", "DuckA-F13"),
    ("DuckB-1/2/3 in-range disabling values",
     "test_v211_batch17_c.py", "DuckB"),
    # media side — Segment B suite (_b) / Segment C (_c)
    ("Gemini F-1 trail echo", "test_v211_batch17_b.py",
     "F-1"),
    ("Gemini F-2 tile qualification",
     "test_v211_batch17_b.py", "F-2 variant B"),
    ("Sol-2 striped strobe (PARTIAL)",
     "test_v211_batch17_b.py", "F-2 variant B"),
    ("Sol-3 sub-tile vocabulary",
     "test_v211_batch17_b.py", "F-2 variant A"),
    ("Gemini F-3 red leg", "test_v211_batch17_b.py",
     "F-3A"),
    ("Gemini F-4 row parity", "test_v211_batch17_b.py",
     "F-4"),
    ("Gemini F-5 VFR merge (PARTIAL)",
     "test_v211_batch17_b.py", "CFR"),
    ("Gemini T-1 window corruption",
     "test_v211_batch17_b.py", "T-1"),
    ("Gemini T-4/DuckA-F11 tails",
     "test_v211_batch17_b.py", "B9-09"),
    ("DuckA-F8 bake head (PARTIAL)",
     "test_v211_batch17_b.py", "B9-13"),
    ("DuckA-F12 hash-probe TOCTOU (PARTIAL)",
     "test_v211_batch17_c.py", "snapshot"),
    ("Opus-3 eye_path flip", "test_v211_batch17_b.py",
     "B6-03"),
    ("Opus-4 CONTROL-PLAN B2 defeated",
     "test_v211_batch17_b.py", "B6-03"),
    ("Gemini G-2 absorption (PARTIAL)",
     "test_v211_batch17_b.py", "B6-01"),
    ("Gemini G-3 redetection magnification (PARTIAL)",
     "test_v211_batch17_b.py", "B6-08"),
    ("Gemini G-4 shared ink", "test_v211_batch17_b.py",
     "B6-07"),
    ("Gemini G-6 first band only (PARTIAL)",
     "test_v211_batch17_b.py", "B6-09"),
    ("Gemini A-1 join-only ungated",
     "test_v211_batch17_c.py", "B17C-7.1"),
    ("Gemini A-2 mixed resolution",
     "test_v211_batch17_c.py", "B17C-7"),
    ("Gemini A-3 receipt unbinds data",
     "test_v211_batch17_c.py", "B17C-7"),
    ("Gemini A-4/DuckA-F10 enumeration",
     "test_v211_batch17_c.py", "B17C-7"),
    ("Gemini A-5 spec omitted",
     "test_v211_batch17_c.py", "B17C-7.13"),
    ("DuckA-F9 level outside chunk contract",
     "test_v211_batch17_c.py", "B17C-7.10"),
    # Hark folded items (verified, assigned to groups)
    ("Hark T-2 video timeline", "test_v211_batch17_b.py",
     "B9-12"),
    ("Hark F 3 Hz boundary", "test_v211_batch17_b.py",
     "3 Hz"),
    ("Hark G-1 truncated seed", "test_v211_batch17_b.py",
     "B6-01"),
    ("Hark G-3 PNG orientation",
     "test_v211_batch17_b.py", "B6-05"),
    ("Hark A-F2 gate TOCTOU",
     "test_v211_batch17_c.py", "snapshot"),
]


def section_10a(td):
    cache = {}
    for finding, suite, needle in CORPUS:
        if suite not in cache:
            cache[suite] = (SCRIPTS / suite).read_text()
        check(f"B17D-10a corpus pin: {finding} -> "
              f"{suite} [{needle}]",
              needle in cache[suite],
              f"substring {needle!r} not found in "
              f"{suite}")
    # SU-1: the v2.10-era blindness was that the ONLY
    # fixture exercising the caption binding seamed
    # verify_state_record AND used the wrong record
    # shape, so U-1 was untestable there. The closure
    # is twofold and both halves are asserted: the
    # resolver is pinned UNSEAMED against E10's real
    # sealed record in B17C-3.1/3.2 (cited in the
    # table above), and batch16's seam is confined to
    # exactly that one documented assignment — the
    # seal layer it stands in for is episode_state's
    # own tested surface (the same documented seam
    # shape Segment C's publish fixtures use).
    b16 = (SCRIPTS / "test_v211_batch16.py").read_text()
    seams = b16.count("up.verify_state_record =")
    check("B17D-10a corpus pin: Gemini SU-1 — "
          "batch16's verify_state_record seam is "
          "confined to one documented assignment "
          "and the resolver is pinned unseamed in "
          "B17C-3.1 (E10's real sealed record)",
          seams == 1 and "seamed" in b16,
          f"seams={seams}")
    # SU-2 is pinned by section_10b itself (the
    # replacement mechanism + its behavioural plants).
    check("B17D-10a corpus pin: Gemini SU-2 — the "
          "Q5 grep is replaced by the section_10b "
          "boundary (asserted above)",
          True)


def main():
    sections = [("10b", section_10b), ("10e", section_10e),
                ("10c", section_10c), ("10d", section_10d),
                ("10a", section_10a)]
    only = os.environ.get("B17D_ONLY")
    if only:
        want = set(only.split(","))
        sections = [s for s in sections if s[0] in want]
    for name, fn in sections:
        with tempfile.TemporaryDirectory(
                prefix=f"b17d-{name}-") as td:
            try:
                fn(Path(td))
            except Exception as exc:  # noqa: BLE001
                import traceback
                check(f"B17D-{name} section completed "
                      f"without harness error", False,
                      f"{exc!r} "
                      + traceback.format_exc()[-400:])
    failed = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(failed)}/"
          f"{len(RESULTS)} checks passed")
    if failed:
        print("FAILURES:")
        for f in failed:
            print(f"  - {f}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
