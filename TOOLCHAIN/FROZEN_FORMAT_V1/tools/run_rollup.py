#!/usr/bin/env python3
"""FROZEN FORMAT v1 — the W4 run-record roll-up
(v2.11 Batch 13; Batch 0 §6 schema, ERRATA E-6).

Consumes tal-run-record v1 files (named files and/or
directories, searched for *.json) and:

  * VALIDATES every record (Batch 0 §6.1): required
    fields present; schema == "tal-run-record";
    schema_version == 1 (an unknown version is
    rejected, never parsed as valid); attempt > 1
    requires a non-null rerun_cause in the schema's
    vocabulary; wall_s agrees with the stamps within
    1.5 s (stamps are second-precision, wall_s is
    3 dp — the tolerance is recorded in the Batch 13
    ledger §3.4, not hidden); record_sha256 verifies
    when present (records produced by the round's
    tools always carry it). A rejected record is
    reported BY NAME with its reason and fails the
    roll-up — never silently skipped, never silently
    parsed.
  * DETECTS CONTRADICTIONS (E-6): two records with
    the same (task_id, attempt) under DIFFERENT
    run_ids, or the same run_id with different
    content, fail validation, naming both records —
    a (task, attempt) pair carries exactly one
    record, so a second run claiming it contradicts
    the first whatever its outcome says (Batch 14;
    before, only differing OUTCOMES contradicted,
    and a same-outcome re-run silently inflated
    total_attempts). Identical duplicates validate
    (the same record filed twice is one record).
  * COMPUTES the metrics — definitions (E-6):
    a record's STAGE is the component of its task_id
    after the final "/" for kind=stage records;
    other kinds group under their kind. A TASK is
    one task_id. FIRST-PASS YIELD (per stage) =
    tasks whose attempt-1 outcome is PASS / tasks
    with an attempt-1 record (reruns count as
    attempts OF their task; total attempts are
    reported beside the yield). A task with records
    but NO attempt-1 record makes the population
    partial: the roll-up reports INCOMPLETE (exit
    3) naming the task and computes no metrics —
    metrics are never silently computed over the
    tasks that happen to carry an attempt-1
    (Batch 14). An ESCAPED DEFECT is a task that
    carries an attempt with outcome PASS followed
    by a LATER attempt with rerun_cause "defect"
    (Batch 14 redefinition; before, only an
    attempt-1 PASS counted, so a task that failed
    attempt 1, passed attempt 2 and was then
    re-run for a defect escaped the metric).
    ESCAPED-DEFECT RATE (per episode) = such
    tasks / tasks with an attempt-1 record,
    grouped by the task_id's episode component
    (before the "/"); kinds whose task_ids carry no
    episode component group under their kind.

Report: JSON, schema "tal-rollup/1", naming its
population (every record file + run_id). Printed
summary on stdout. Exits 0 (valid, metrics
computed), 1 (validation failure / contradiction),
3 (no records found, or a task with no attempt-1
record — INCOMPLETE, check_runner's vocabulary).

Usage: python3 tools/run_rollup.py PATH... [--out R.json]
"""
import argparse
import hashlib
import json
import math
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from render_chunks import record_self_hash  # noqa: E402

REQUIRED = ("schema", "schema_version", "run_id",
            "task_id", "kind", "artifact_sha256",
            "attempt", "rerun_cause", "ready_at",
            "started_at", "finished_at", "wall_s",
            "outcome", "host", "record_sha256")
KINDS = ("batch", "stage", "chunk", "join", "check",
         "dispatch")
RERUN_CAUSES = ("defect", "superseded", "timeout",
                "crash", "environment", "operator",
                "input_changed", "spec_change")
# Batch 16 (Class R, شورا Q3 hybrid): the causes a
# rerun may DECLARE when the previous attempt did not
# fail — "defect" is not declarable there by choice
# alone: after a failure the cause is DERIVED
# ("defect", authoritative); after a PASS a declared
# "defect" is the escaped-defect signal itself and is
# counted, never silently relabelled.
FAILURE_OUTCOMES = ("FAIL", "INCOMPLETE", "ERROR",
                    "BLOCKED")
OUTCOMES = ("PASS", "FAIL", "ADJUDICATED",
            "NOT_APPLICABLE", "BLOCKED", "ERROR",
            "INCOMPLETE")
WALL_TOLERANCE_S = 1.5


def _stamp(s):
    return datetime.fromisoformat(
        str(s).replace("Z", "+00:00"))


def validate(rec):
    """A list of rejection reasons ([] = valid)."""
    reasons = []
    if not isinstance(rec, dict):
        return ["record is not a JSON object"]
    for field in REQUIRED:
        if field not in rec:
            reasons.append(f"missing required field: "
                           f"{field}")
    if reasons:
        return reasons
    if rec["schema"] != "tal-run-record":
        reasons.append(f"schema {rec['schema']!r} != "
                       f"'tal-run-record'")
    # v2.11 Batch 17 (B17-8, R-5): type-strict
    # numerics — JSON true == 1 in Python, so a bool
    # schema_version / attempt / wall_s used to pass
    # every comparison below; a string wall_s parsed
    # through float() in the tolerance check. A bool
    # is not an int here, a numeric string is not a
    # number, and a non-finite or negative duration
    # is not a duration.
    if type(rec["schema_version"]) is not int \
            or rec["schema_version"] != 1:
        reasons.append(f"schema_version "
                       f"{rec['schema_version']!r} != 1 "
                       f"(unknown version rejected, never "
                       f"parsed as valid)")
    if rec["kind"] not in KINDS:
        reasons.append(f"kind {rec['kind']!r} not in "
                       f"{KINDS}")
    if type(rec["attempt"]) is not int \
            or rec["attempt"] < 1:
        reasons.append(f"attempt {rec['attempt']!r} is "
                       f"not an integer >= 1")
    _wall = rec["wall_s"]
    if isinstance(_wall, bool) \
            or not isinstance(_wall, (int, float)) \
            or not math.isfinite(float(_wall)) \
            or float(_wall) < 0:
        reasons.append(f"wall_s {_wall!r} is not a "
                       f"finite, non-negative number")
    if isinstance(rec["attempt"], int) \
            and rec["attempt"] > 1:
        if rec.get("rerun_cause") is None:
            reasons.append("attempt > 1 with null "
                           "rerun_cause (a rerun without "
                           "a cause is a format break)")
        elif rec["rerun_cause"] not in RERUN_CAUSES:
            reasons.append(f"rerun_cause "
                           f"{rec['rerun_cause']!r} not "
                           f"in {RERUN_CAUSES}")
    if isinstance(rec["attempt"], int) \
            and rec["attempt"] == 1 \
            and rec.get("rerun_cause") is not None:
        reasons.append("attempt 1 with a non-null "
                       "rerun_cause")
    if rec["outcome"] not in OUTCOMES:
        reasons.append(f"outcome {rec['outcome']!r} "
                       f"not in the vocabulary")
    if rec["kind"] == "join":
        if "uninstrumented_s" not in rec:
            reasons.append("kind=join record missing "
                           "uninstrumented_s")
        else:
            _un = rec["uninstrumented_s"]
            if isinstance(_un, bool) \
                    or not isinstance(_un, (int, float)) \
                    or not math.isfinite(float(_un)) \
                    or float(_un) < 0:
                reasons.append(
                    f"uninstrumented_s {_un!r} is not "
                    f"a finite, non-negative number "
                    f"(B17-8, R-5)")
    if isinstance(_wall, (int, float)) \
            and not isinstance(_wall, bool):
        try:
            delta = (_stamp(rec["finished_at"])
                     - _stamp(rec["started_at"])
                     ).total_seconds()
            if abs(delta - float(rec["wall_s"])) \
                    > WALL_TOLERANCE_S:
                reasons.append(
                    f"wall_s {rec['wall_s']} disagrees "
                    f"with stamps ({delta:.3f}s) by "
                    f"more than {WALL_TOLERANCE_S}s")
        except (ValueError, TypeError) as e:
            reasons.append(f"stamps unparseable: {e}")
    # §H (F7.1): the writer always writes a real
    # self-hash — a missing/null/empty one is a FAILED
    # record, never an unverifiable one that skips the
    # check (nulling the hash and flipping the outcome
    # used to launder a FAIL into the population).
    if not rec.get("record_sha256"):
        reasons.append("record_sha256 missing or empty "
                       "— a failed record, not an "
                       "unverifiable one")
    else:
        try:
            if record_self_hash(rec) \
                    != rec["record_sha256"]:
                reasons.append("record_sha256 does not "
                               "verify")
        except Exception as e:
            reasons.append(f"record_sha256 check "
                           f"failed: {e}")
    return reasons


# UTS #39 Latin-lookalike subset, keyed on the
# CASEFOLDED forms (v2.11 Batch 17, B17-8): the
# Batch 16 map ran BEFORE casefold and carried the
# uppercase Cyrillic letters, so a lowercase к/м/т
# spelling — and Greek omicron, which was absent —
# survived canonicalisation and split one task into
# two populations with exit 0. The map now runs
# AFTER casefold, so one key set covers both cases.
_HOMOGLYPHS = {
    "а": "a", "е": "e", "о": "o", "р": "p",
    "с": "c", "х": "x", "у": "y", "і": "i",
    "ј": "j", "ѕ": "s", "ԁ": "d", "һ": "h",
    "в": "b", "к": "k", "м": "m", "н": "h",
    "т": "t",
    # Greek lookalikes (UTS #39): omicron, rho, chi.
    "ο": "o", "ρ": "p", "χ": "x",
}

# Characters that render as blank space but are not
# whitespace: HANGUL FILLER, BRAILLE PATTERN BLANK,
# HANGUL CHOSEONG/JUNGSEONG FILLER. They act as
# separators, so they canonicalise to a space (and
# then collapse like any whitespace).
_BLANKS = {"\u115f", "\u1160", "\u2800", "\u3164"}


def canonical_task_id(task_id):
    """THE canonical task identity (v2.11 Batch 16,
    Class R — verify-a A8, report #4; Batch 17 B17-8
    idempotence): NFKC, backslash folded to "/",
    casefold, homoglyph map (post-casefold keys),
    format (Cf) and combining-mark (Mn) characters
    stripped, blank-rendering filler characters
    deleted, whitespace collapsed, and the "/" path
    lexically cleaned (empty and "." components
    dropped, ".." pops the previous component).
    Written by the dispatch runner at record time
    and applied again here at read time. The order
    is load-bearing: casefold BEFORE the map (the
    map's keys are casefolded forms), marks stripped
    AFTER casefold (Turkish İ casefolds to i +
    U+0307, and the mark must go). The function is
    IDEMPOTENT — canon(canon(x)) == canon(x) — so a
    legacy record re-read any number of times keeps
    one identity. The literal id is kept for
    display."""
    s = unicodedata.normalize("NFKC", str(task_id))
    s = s.replace("\\", "/")
    s = s.casefold()
    s = "".join(_HOMOGLYPHS.get(ch, ch) for ch in s)
    # The blank-rendering fillers (U+115F, U+1160,
    # U+2800, U+3164) are DELETED, not folded to
    # spaces: folded, "ta\u3164sk" canonicalised to
    # "ta sk" and the filler spelling still split
    # the identity (Hark R) — deleted, it converges
    # with the plain spelling, as the Cf strip does.
    s = "".join(
        ch for ch in s
        if unicodedata.category(ch) not in ("Cf", "Mn")
        and ch not in _BLANKS)
    parts = []
    for comp in s.split("/"):
        comp = " ".join(comp.split())
        if comp in ("", "."):
            continue
        if comp == "..":
            if parts:
                parts.pop()
            continue
        parts.append(comp)
    return "/".join(parts)


def _norm_task(task_id):
    """Task identity for grouping = the canonical id
    (Batch 16; Batch 15's case/whitespace rule is the
    subset of it that did not need Unicode or path
    cleaning)."""
    return canonical_task_id(task_id)


def collect_records(paths):
    """THE record collector (v2.11 Batch 17, B17-8,
    R-4(A)): recursive discovery (rglob, suffix match
    case-insensitive — H22) + parse + validate,
    shared by the roll-up and the dispatch runner.
    The runner used to scan its record directory
    NON-recursively (glob) while the roll-up read
    recursively, so the two disagreed about the
    sibling set the attempt derivation reads.
    Returns (records, rejected): records is a list
    of (file, rec) that validate; rejected a list of
    {"file", "reason"} for everything else found.
    Manifest files are not records and are skipped
    here (see load_manifest)."""
    files = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            files += sorted(
                f for f in p.rglob("*")
                if f.is_file()
                and f.suffix.lower() == ".json"
                and f.name != MANIFEST_NAME)
        elif p.is_file() and p.name != MANIFEST_NAME:
            files.append(p)
    records = []
    rejected = []
    for f in files:
        try:
            rec = json.loads(f.read_text())
        except Exception as e:
            rejected.append({"file": str(f),
                             "reason": f"unparseable: {e}"})
            continue
        reasons = validate(rec)
        if reasons:
            for r in reasons:
                rejected.append({"file": str(f),
                                 "reason": r})
            continue
        records.append((f, rec))
    return records, rejected


# ---- the closed task manifest (B17-8) ----
# A run directory is CLOSED: the dispatch runner
# declares every task it dispatches in the
# directory's manifest (written at dispatch time,
# self-hashed like a record). The roll-up refuses a
# record whose canonical task id the manifest does
# not declare — a lineage link or a population can
# no longer be introduced by dropping an undeclared
# record file into the directory. Directories
# without a manifest predate the rule and are read
# as before (their records are the legacy
# populations); a manifest that fails its own
# self-hash is a rejection, never ignored.
MANIFEST_NAME = "run-manifest.json"
MANIFEST_SCHEMA = "tal-run-manifest/1"


def load_manifest(directory):
    """(task_id set, problem) — (None, None) when the
    directory carries no manifest."""
    p = Path(directory) / MANIFEST_NAME
    if not p.is_file():
        return None, None
    try:
        doc = json.loads(p.read_text())
    except Exception as e:
        return None, f"manifest {p} unparseable: {e}"
    if not isinstance(doc, dict) \
            or doc.get("schema") != MANIFEST_SCHEMA \
            or not isinstance(doc.get("task_ids"), list):
        return None, f"manifest {p} is not a " \
                     f"{MANIFEST_SCHEMA} document"
    try:
        if record_self_hash(doc) \
                != doc.get("record_sha256"):
            return None, f"manifest {p} self-hash " \
                         f"does not verify"
    except Exception as e:
        return None, f"manifest {p} self-hash check " \
                     f"failed: {e}"
    return {canonical_task_id(t)
            for t in doc["task_ids"]}, None


def declare_task_in_manifest(directory, task_id):
    """Add one canonical task id to the directory's
    manifest, creating it when absent. Returns a
    refusal string or None. The write is atomic
    (tmp + replace) and re-sealed on every change."""
    directory = Path(directory)
    existing, problem = load_manifest(directory)
    if problem is not None:
        return problem
    ids = set(existing or ())
    ids.add(canonical_task_id(task_id))
    doc = {"schema": MANIFEST_SCHEMA,
           "task_ids": sorted(ids)}
    doc["record_sha256"] = record_self_hash(doc)
    tmp = directory / (MANIFEST_NAME + ".tmp")
    tmp.write_text(json.dumps(doc, indent=1) + "\n")
    tmp.replace(directory / MANIFEST_NAME)
    return None


def stage_of(rec):
    # §H (F7.3): an episode/stage-shaped task_id files
    # under its stage regardless of the record's kind —
    # relabelling the kind must not move a task off its
    # stage line. Batch 16: the split runs on the
    # CANONICAL id — grouping by the literal spelling
    # filed case/lookalike variants on different lines
    # (the Opus minor).
    tid = canonical_task_id(rec["task_id"])
    if "/" in tid:
        return tid.rsplit("/", 1)[1]
    return rec["kind"]


def episode_of(rec):
    tid = canonical_task_id(rec["task_id"])
    if "/" in tid:
        return tid.split("/", 1)[0]
    return rec["kind"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out")
    args = ap.parse_args()
    records, rejected = collect_records(args.paths)
    if not records and not rejected:
        print("roll-up: no records found — INCOMPLETE")
        return 3
    # Closed-manifest enforcement (B17-8): a record
    # filed in a directory whose manifest does not
    # declare its task is rejected by name.
    _manifest_cache = {}

    def _manifest_for(directory):
        if directory not in _manifest_cache:
            _manifest_cache[directory] =                 load_manifest(directory)
        return _manifest_cache[directory]

    kept = []
    for f, rec in records:
        declared, problem = _manifest_for(f.parent)
        if problem is not None:
            rejected.append({"file": str(f),
                             "reason": problem})
            continue
        if declared is not None and _norm_task(
                rec["task_id"]) not in declared:
            rejected.append({
                "file": str(f),
                "reason": "task "
                          f"{rec['task_id']!r} is not "
                          "declared in the directory's "
                          "run manifest — the population "
                          "is closed (B17-8)"})
            continue
        kept.append((f, rec))
    records = kept
    # Dedup + contradictions. v2.11 Batch 17 (B17-8,
    # R-1): populations are keyed by (task, build) —
    # the same task attempted under two builds is two
    # populations, never silently merged, and two
    # builds both carrying attempt 1 is not a
    # contradiction (the Batch 16 keying by task
    # alone produced both failure shapes).
    seen_content = {}     # run_id -> (file, canon)
    by_task_attempt = {}  # (task, attempt, build)
    contradictions = []
    unique = []
    for f, rec in records:
        canon = json.dumps(rec, sort_keys=True).encode()
        prior = seen_content.get(rec["run_id"])
        if prior is not None:
            if prior[1] != canon:
                contradictions.append(
                    f"run_id {rec['run_id'][:12]}… "
                    f"carries different content in "
                    f"{prior[0]} and {f}")
            continue
        seen_content[rec["run_id"]] = (str(f), canon)
        key = (_norm_task(rec["task_id"]),
               rec["attempt"], rec.get("build_id"))
        prior_ta = by_task_attempt.get(key)
        if prior_ta is not None:
            if prior_ta[2] != rec["run_id"]:
                contradictions.append(
                    f"task {rec['task_id']} attempt "
                    f"{rec['attempt']}: two records "
                    f"under different run_ids "
                    f"({prior_ta[0]} and {f}) — a "
                    f"(task, attempt) pair carries "
                    f"exactly one record per build")
            elif prior_ta[1] != rec["outcome"]:
                contradictions.append(
                    f"task {rec['task_id']} attempt "
                    f"{rec['attempt']}: outcome "
                    f"{prior_ta[1]} in {prior_ta[0]} vs "
                    f"{rec['outcome']} in {f}")
        else:
            by_task_attempt[key] = (str(f),
                                    rec["outcome"],
                                    rec["run_id"])
        unique.append((f, rec))
    records = unique
    # Populations keyed (task, build).
    pops = {}
    for _, rec in records:
        pops.setdefault(
            (_norm_task(rec["task_id"]),
             rec.get("build_id")), []).append(rec)
    # Lineage (Batch 16 D-B16-R1 + Batch 17 B17-8):
    # ONLY the runner-declared link merges
    # populations. The Batch 15 artifact-hash
    # backstop no longer merges anything (R-2(B): it
    # charged one task's repair to an unrelated task
    # that happened to share an attempt-1 artifact);
    # a shared attempt-1 artifact hash across
    # populations is reported as a lineage SUSPECT —
    # named evidence for a human, never a silent
    # merge. The build guard compares the ACCUMULATED
    # component build sets (R-1(C): a build-less
    # bridge task used to merge two builds
    # transitively because the guard compared only
    # the two tasks' own sets).
    _parent = {k: k for k in pops}
    _comp_builds = {
        k: ({k[1]} if k[1] is not None else set())
        for k in pops}
    _mismatches = []

    def _find(x):
        while _parent[x] != x:
            _parent[x] = _parent[_parent[x]]
            x = _parent[x]
        return x

    def _union(a, b, why):
        ra, rb = _find(a), _find(b)
        if ra == rb:
            return
        sa, sb = _comp_builds[ra], _comp_builds[rb]
        if sa and sb and sa.isdisjoint(sb):
            _mismatches.append(
                {"tasks": sorted({a[0], b[0]}),
                 "via": why,
                 "build_ids": sorted(sa | sb)})
            return
        _parent[rb] = ra
        _comp_builds[ra] = sa | sb

    for _pop, _recs in pops.items():
        for _r in _recs:
            _lin = _r.get("lineage")
            if isinstance(_lin, dict) \
                    and _lin.get("supersedes_task_id"):
                _target = _norm_task(
                    _lin["supersedes_task_id"])
                for _other in pops:
                    if _other[0] == _target \
                            and _other != _pop:
                        _union(_pop, _other,
                               "runner-declared lineage")
    _groups = {}
    for _pop in pops:
        _groups.setdefault(_find(_pop), []).append(_pop)
    # Q3 hybrid contradictions (Batch 16 شورا Q3;
    # Batch 17 B17-8 scope): the DERIVED cause
    # "defect" is authoritative after a VERDICT
    # failure (FAIL / ERROR — the attempt judged the
    # artifact and it failed). A BLOCKED attempt
    # (quota) or an INCOMPLETE one (timeout / kill)
    # never judged the artifact: a rerun after one
    # DECLARES its cause (Hark R: a quota BLOCKED
    # after a PASS used to become a derived defect
    # and a false escape). The loop runs over the
    # LINEAGE-UNIONED groups (Sol-5: grouping by the
    # bare task id first split a FAIL → renamed
    # "superseded" pair across the rename and the
    # pair was never compared).
    DERIVED_PREV = ("FAIL", "ERROR")
    for _root, _members in sorted(_groups.items()):
        _recs = [r for _pop in _members
                 for r in pops[_pop]]
        _ordered = sorted(_recs,
                          key=lambda r: r["attempt"])
        for _prev, _cur in zip(_ordered, _ordered[1:]):
            if _cur["attempt"] != _prev["attempt"] + 1:
                continue
            if _prev["outcome"] in DERIVED_PREV \
                    and _cur.get("rerun_cause") != "defect":
                contradictions.append(
                    f"task {_cur['task_id']} attempt "
                    f"{_cur['attempt']}: rerun_cause "
                    f"{_cur.get('rerun_cause')!r} follows "
                    f"a {_prev['outcome']} attempt — "
                    f"after a verdict failure the cause "
                    f"is the derived 'defect', not a "
                    f"declared label (Q3 hybrid)")
    if rejected or contradictions:
        for r in rejected:
            print(f"roll-up REJECTED {r['file']}: "
                  f"{r['reason']}")
        for c in contradictions:
            print(f"roll-up CONTRADICTION: {c}")
        print(f"roll-up: FAIL — {len(rejected)} "
              f"rejection(s), {len(contradictions)} "
              f"contradiction(s)")
        return 1
    for _mm in _mismatches:
        print(f"roll-up LINEAGE NOT MERGED: tasks "
              f"{_mm['tasks']} link via {_mm['via']} "
              f"but carry different build ids "
              f"{_mm['build_ids']} — separate "
              f"populations (B17-8, R-1)")
    # Completeness (Batch 14/16 + B17-8): within a
    # lineage group the attempts are exactly 1..n,
    # and an UNFINISHED record (outcome INCOMPLETE
    # without record_complete — a started record the
    # runner never replaced) makes the population
    # INCOMPLETE. A FINISHED record carrying
    # INCOMPLETE (the runner's own timeout verdict,
    # record_complete set) is a terminal failure
    # outcome, not an unfinished run: one timeout no
    # longer poisons the roll-up for good (Hark R).
    incomplete = []
    for _root, _members in sorted(_groups.items()):
        _recs = [r for _pop in _members
                 for r in pops[_pop]]
        for r in _recs:
            if r["outcome"] == "INCOMPLETE" \
                    and not r.get("record_complete"):
                incomplete.append(
                    (r["task_id"],
                     f"attempt {r['attempt']} "
                     f"(run {r['run_id'][:12]}…) "
                     f"finished INCOMPLETE — the "
                     f"population contains an "
                     f"unfinished run"))
        _attempts = sorted(r["attempt"] for r in _recs)
        if _attempts != list(range(1, len(_attempts)
                                   + 1)):
            incomplete.append(
                ("/".join(sorted({m[0]
                                   for m in _members})),
                 f"attempts {_attempts} are not "
                 f"contiguous from 1 across the "
                 f"lineage"))
    if incomplete:
        for tid, why in incomplete:
            print(f"roll-up INCOMPLETE: task {tid}: "
                  f"{why}")
        print("roll-up: INCOMPLETE — partial "
              "population; no metrics computed")
        return 3
    # Lineage suspects (B17-8, R-2(B)): attempt-1
    # artifact hashes shared across populations the
    # declared lineage did NOT merge — reported,
    # never charged.
    _by_art = {}
    for _pop, _recs in pops.items():
        _f = next((r for r in _recs
                   if r["attempt"] == 1), None)
        if _f is not None and _f.get("artifact_sha256"):
            _by_art.setdefault(
                _f["artifact_sha256"], set()).add(_pop)
    _suspects = []
    for _art, _members in sorted(_by_art.items()):
        if len({_find(m) for m in _members}) > 1:
            _suspects.append({
                "artifact_sha256": _art,
                "tasks": sorted({m[0]
                                 for m in _members})})
    for _s in _suspects:
        print(f"roll-up LINEAGE SUSPECT: tasks "
              f"{_s['tasks']} share attempt-1 artifact "
              f"{_s['artifact_sha256'][:12]}… but no "
              f"runner-declared lineage merges them — "
              f"reported, not merged, and no escape is "
              f"charged across them (B17-8, R-2)")
    # Metrics (definitions in the module docstring;
    # yield per DECLARED lineage group).
    stages = {}
    episodes = {}
    _unattributed = []

    def _episode_bucket(rec):
        return episodes.setdefault(
            episode_of(rec),
            {"tasks": 0, "escaped_defects": 0,
             "unattributed_escapes": 0})

    for _root, _members in sorted(_groups.items()):
        _recs = [r for _pop in _members
                 for r in pops[_pop]]
        _firsts = [r for r in _recs if r["attempt"] == 1]
        _first = min(_firsts,
                     key=lambda r: r["started_at"])
        st = stages.setdefault(
            stage_of(_first),
            {"tasks": 0, "first_pass_tasks": 0,
             "total_attempts": 0})
        st["tasks"] += 1
        st["total_attempts"] += len(_recs)
        if _first["outcome"] == "PASS":
            st["first_pass_tasks"] += 1
        _episode_bucket(_first)["tasks"] += 1
    # Escapes: scan each declared group ordered by
    # (attempt, started_at) (B17-8: attempt is the
    # causal order; timestamps alone let a
    # later-attempt record sort before its own
    # predecessor — Hark R). A defect record charges
    # the latest still-uncharged PASS before it; a
    # verdict failure (FAIL / ERROR / BLOCKED /
    # INCOMPLETE) CLEARS the chargeable pass (R-2(A):
    # PASS → FAIL → defect-cause PASS used to charge
    # the first PASS, but the defect cause there is
    # derived from the FAIL — it testifies about the
    # failure, not the pass). An ADJUDICATED /
    # NOT_APPLICABLE record also clears it and is
    # remembered: a defect record that follows one
    # with nothing chargeable is an unattributed
    # escape NAMING that predecessor (R-3: it used
    # to be silently dropped because a prior record
    # existed).
    for _root, _members in sorted(_groups.items()):
        _recs = [r for _pop in _members
                 for r in pops[_pop]]
        _ordered = sorted(
            _recs, key=lambda r: (r["attempt"],
                                  r["started_at"]))
        _last_pass = None
        _last_adjudicated = None
        _seen_prior = False
        for _r in _ordered:
            if _r.get("rerun_cause") == "defect":
                if _last_pass is not None:
                    _episode_bucket(
                        _last_pass)["escaped_defects"] += 1
                    _last_pass = None
                elif _last_adjudicated is not None:
                    _ep = _episode_bucket(_r)
                    _ep["unattributed_escapes"] += 1
                    _unattributed.append({
                        "task": _r["task_id"],
                        "attempt": _r["attempt"],
                        "run_id": _r["run_id"],
                        "episode": episode_of(_r),
                        "predecessor_outcome":
                            _last_adjudicated["outcome"],
                        "predecessor_run_id":
                            _last_adjudicated["run_id"]})
                elif not _seen_prior:
                    _ep = _episode_bucket(_r)
                    _ep["unattributed_escapes"] += 1
                    _unattributed.append({
                        "task": _r["task_id"],
                        "attempt": _r["attempt"],
                        "run_id": _r["run_id"],
                        "episode": episode_of(_r)})
            if _r["outcome"] == "PASS":
                _last_pass = _r
            elif _r["outcome"] in FAILURE_OUTCOMES:
                _last_pass = None
            elif _r["outcome"] in ("ADJUDICATED",
                                   "NOT_APPLICABLE"):
                _last_pass = None
                _last_adjudicated = _r
            _seen_prior = True
    _lineage_groups = [
        {"root_task": _root[0], "build_id": _root[1],
         "tasks": sorted({m[0] for m in _members})}
        for _root, _members in sorted(_groups.items())
        if len(_members) > 1]
    for st in stages.values():
        st["first_pass_yield"] = (
            st["first_pass_tasks"] / st["tasks"]
            if st["tasks"] else None)
    for ep in episodes.values():
        ep["escaped_defect_rate"] = (
            ep["escaped_defects"] / ep["tasks"]
            if ep["tasks"] else None)
    report = {
        "schema": "tal-rollup/1",
        "population": [
            {"file": str(f), "run_id": rec["run_id"]}
            for f, rec in records],
        "stages": stages,
        "episodes": episodes,
        "lineage_groups": _lineage_groups,
        "lineage_build_mismatches": _mismatches,
        "lineage_suspects": _suspects,
        "unattributed_escapes": _unattributed,
        "validation": {"ok": True, "rejected": [],
                       "contradictions": []},
    }
    for _u in _unattributed:
        _pred = (f" — predecessor "
                 f"{_u['predecessor_outcome']} (run "
                 f"{_u['predecessor_run_id'][:12]}…)"
                 if "predecessor_run_id" in _u else "")
        print(f"roll-up UNATTRIBUTED ESCAPE: task "
              f"{_u['task']} attempt {_u['attempt']} "
              f"(run {_u['run_id'][:12]}…) — a defect "
              f"record no PASS precedes in its lineage; "
              f"counted, not hidden (Q4){_pred}")
    if args.out:
        Path(args.out).write_text(
            json.dumps(report, indent=1) + "\n")
    print(f"roll-up: {len(records)} record(s), "
          f"{len(pops)} population(s) — validation ok")
    for name, st in sorted(stages.items()):
        print(f"  stage {name}: first-pass yield "
              f"{st['first_pass_yield']:.3f} "
              f"({st['first_pass_tasks']}/{st['tasks']} "
              f"tasks, {st['total_attempts']} attempts)")
    for name, ep in sorted(episodes.items()):
        _rate = ep["escaped_defect_rate"]
        _rate_s = f"{_rate:.3f}" if _rate is not None \
            else "n/a"
        print(f"  episode {name}: escaped-defect rate "
              f"{_rate_s} "
              f"({ep['escaped_defects']}/{ep['tasks']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
