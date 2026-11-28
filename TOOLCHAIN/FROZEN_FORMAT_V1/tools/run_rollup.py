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
    if rec["schema_version"] != 1:
        reasons.append(f"schema_version "
                       f"{rec['schema_version']!r} != 1 "
                       f"(unknown version rejected, never "
                       f"parsed as valid)")
    if rec["kind"] not in KINDS:
        reasons.append(f"kind {rec['kind']!r} not in "
                       f"{KINDS}")
    if not isinstance(rec["attempt"], int) \
            or rec["attempt"] < 1:
        reasons.append(f"attempt {rec['attempt']!r} is "
                       f"not an integer >= 1")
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
    if rec["kind"] == "join" \
            and "uninstrumented_s" not in rec:
        reasons.append("kind=join record missing "
                       "uninstrumented_s")
    try:
        delta = (_stamp(rec["finished_at"])
                 - _stamp(rec["started_at"])
                 ).total_seconds()
        if abs(delta - float(rec["wall_s"])) \
                > WALL_TOLERANCE_S:
            reasons.append(
                f"wall_s {rec['wall_s']} disagrees "
                f"with stamps ({delta:.3f}s) by more "
                f"than {WALL_TOLERANCE_S}s")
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


_HOMOGLYPHS = {
    "а": "a", "А": "a", "е": "e", "Е": "e",
    "о": "o", "О": "o", "р": "p", "Р": "p",
    "с": "c", "С": "c", "х": "x", "Х": "x",
    "у": "y", "і": "i", "І": "i", "ј": "j",
    "Ј": "j", "ѕ": "s", "ԁ": "d", "һ": "h",
    "В": "b", "К": "k", "М": "m", "Н": "h",
    "Т": "t",
}


def canonical_task_id(task_id):
    """THE canonical task identity (v2.11 Batch 16,
    Class R — verify-a A8, report #4): NFKC-normalised,
    Unicode format characters (category Cf — zero-width
    spaces, joiners, BOM) stripped, casefolded,
    whitespace collapsed, and the "/" path lexically
    cleaned (empty and "." components dropped, ".."
    pops the previous component). Written by the
    dispatch runner at record time and applied again
    here at read time, so ZWSP/Cyrillic-lookalike/NFD
    spellings, "a//b", "a/./b" and "a/x/../b" are ONE
    task in every population, contradiction and
    metric. The literal id is kept for display."""
    s = unicodedata.normalize("NFKC", str(task_id))
    s = "".join(ch for ch in s
                if unicodedata.category(ch) != "Cf")
    # Cyrillic homoglyphs (UTS #39's Latin-lookalike
    # subset): a task spelled with Cyrillic а/е/о/р/с
    # is the same task, not a population of its own.
    s = "".join(_HOMOGLYPHS.get(ch, ch) for ch in s)
    s = s.casefold()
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
    files = []
    for p in args.paths:
        p = Path(p)
        if p.is_dir():
            # H22: discovery is RECURSIVE (the runner's
            # own nested layout included) and the suffix
            # match is case-insensitive — a record one
            # directory down used to be silently absent
            # from the population.
            files += sorted(
                f for f in p.rglob("*")
                if f.is_file()
                and f.suffix.lower() == ".json")
        elif p.is_file():
            files.append(p)
    if not files:
        print("roll-up: no records found — INCOMPLETE")
        return 3
    rejected = []
    records = []          # (file, rec) valid + unique
    seen_content = {}     # run_id -> (file, canon bytes)
    by_task_attempt = {}  # (task_id, attempt) -> (file, outcome, run_id)
    contradictions = []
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
        canon = json.dumps(rec, sort_keys=True).encode()
        prior = seen_content.get(rec["run_id"])
        if prior is not None:
            if prior[1] != canon:
                contradictions.append(
                    f"run_id {rec['run_id'][:12]}… "
                    f"carries different content in "
                    f"{prior[0]} and {f}")
            # identical duplicate: one record, filed
            # twice — validates, counted once.
            continue
        seen_content[rec["run_id"]] = (str(f), canon)
        key = (_norm_task(rec["task_id"]), rec["attempt"])
        prior_ta = by_task_attempt.get(key)
        if prior_ta is not None:
            if prior_ta[2] != rec["run_id"]:
                contradictions.append(
                    f"task {rec['task_id']} attempt "
                    f"{rec['attempt']}: two records "
                    f"under different run_ids "
                    f"({prior_ta[0]} and {f}) — a "
                    f"(task, attempt) pair carries "
                    f"exactly one record")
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
        records.append((f, rec))
    # Q3 hybrid contradictions (Batch 16, Class R): a
    # rerun whose previous attempt FAILED carries the
    # DERIVED cause "defect", authoritatively — a
    # record declaring any other cause after a failure
    # contradicts the verdict it follows (the H21
    # shape: a repair rerun auto-labelled "superseded"
    # hid the defect from the escape metric).
    _by_task = {}
    for _, _rec in records:
        _by_task.setdefault(_norm_task(_rec["task_id"]),
                            []).append(_rec)
    for _tid, _recs in sorted(_by_task.items()):
        _ordered = sorted(_recs,
                          key=lambda r: r["attempt"])
        for _prev, _cur in zip(_ordered, _ordered[1:]):
            if _cur["attempt"] != _prev["attempt"] + 1:
                continue
            if _prev["outcome"] in FAILURE_OUTCOMES \
                    and _cur.get("rerun_cause") != "defect":
                contradictions.append(
                    f"task {_tid} attempt "
                    f"{_cur['attempt']}: rerun_cause "
                    f"{_cur.get('rerun_cause')!r} follows "
                    f"a {_prev['outcome']} attempt — "
                    f"after a failure the cause is the "
                    f"derived 'defect', not a declared "
                    f"label (Q3 hybrid, Batch 16)")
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
    # population completeness (Batch 14, extended
    # Batch 16): a task with records but no attempt-1
    # record is a partial population — INCOMPLETE, no
    # metrics. Batch 16 (verify-a A6/A7): attempt
    # numbers must be CONTIGUOUS from 1 (a {1,3}
    # population exited 0 with metrics), and a FINISHED
    # record carrying outcome INCOMPLETE (a started
    # record the runner never replaced — a killed run)
    # makes the population INCOMPLETE too: a lone
    # INCOMPLETE attempt-1 exited 0 with metrics.
    _all_tasks = {}
    for _, rec in records:
        _all_tasks.setdefault(_norm_task(rec["task_id"]),
                              []).append(rec)
    incomplete = []
    for tid, recs in sorted(_all_tasks.items()):
        for r in recs:
            if r["outcome"] == "INCOMPLETE":
                incomplete.append(
                    (tid, f"attempt {r['attempt']} "
                          f"(run {r['run_id'][:12]}…) "
                          f"finished INCOMPLETE — the "
                          f"population contains an "
                          f"unfinished run"))
    tasks = _all_tasks
    # Lineage (Batch 16, Class R + Hark addendum item
    # 3; design decision D-B16-R1 in the batch ledger):
    # tasks are grouped into LINEAGES — a renamed
    # rerun is the same task. The AUTHORITATIVE link
    # is the one the DISPATCH RUNNER wrote at dispatch
    # time (record.lineage.supersedes_task_id): the
    # actor who knows a rerun supersedes an earlier
    # task declares it, because byte inference can
    # never see a byte-changing rename. The Batch 15
    # artifact-hash link stays as the BACKSTOP for
    # records the runner did not write. Guards (the
    # synthesis's "never silently merges"): null/empty
    # artifact hashes never group; two tasks whose
    # records carry DIFFERENT build ids are separate
    # populations and are never merged — the mismatch
    # is surfaced in the report, not smoothed over.
    def _builds(tid):
        return {r.get("build_id")
                for r in tasks[tid] if r.get("build_id")}

    _mismatches = []

    def _make_union(parent):
        def _find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def _union(a, b, why):
            ba, bb = _builds(a), _builds(b)
            if ba and bb and ba.isdisjoint(bb):
                _mismatches.append(
                    {"tasks": [a, b], "via": why,
                     "build_ids": sorted(ba | bb)})
                return
            ra, rb = _find(a), _find(b)
            if ra != rb:
                parent[rb] = ra

        return _find, _union

    # Declared lineage groups (population identity):
    # canonical task + runner-declared links ONLY.
    _parent = {tid: tid for tid in tasks}
    _find, _union = _make_union(_parent)
    for _tid, _recs in tasks.items():
        for _r in _recs:
            _lin = _r.get("lineage")
            if isinstance(_lin, dict) \
                    and _lin.get("supersedes_task_id"):
                _target = _norm_task(
                    _lin["supersedes_task_id"])
                if _target in tasks and _target != _tid:
                    _union(_tid, _target,
                           "runner-declared lineage")
    _groups = {}
    for _tid in tasks:
        _groups.setdefault(_find(_tid), []).append(_tid)
    # Extended groups (escape attribution ONLY): the
    # declared groups plus the artifact-hash backstop.
    # The backstop never merges populations — two
    # unrelated tasks that happen to share an artifact
    # stay two tasks for yield; it only lets a defect
    # record see the PASS it escaped from (Batch 15's
    # additive rule, kept).
    _xparent = dict(_parent)
    _xfind, _xunion = _make_union(_xparent)
    _first_art = {}
    for _tid, _recs in tasks.items():
        _f = next((r for r in _recs
                   if r["attempt"] == 1), None)
        if _f is not None and _f.get("artifact_sha256"):
            _first_art[_tid] = _f["artifact_sha256"]
    _by_art = {}
    for _tid, _art in _first_art.items():
        _by_art.setdefault(_art, []).append(_tid)
    for _art, _members in sorted(_by_art.items()):
        for _other in _members[1:]:
            _xunion(_members[0], _other,
                    "attempt-1 artifact hash (backstop)")
    _xgroups = {}
    for _tid in tasks:
        _xgroups.setdefault(_xfind(_tid), []).append(_tid)
    for _mm in _mismatches:
        print(f"roll-up LINEAGE NOT MERGED: tasks "
              f"{_mm['tasks']} link via {_mm['via']} "
              f"but carry different build ids "
              f"{_mm['build_ids']} — separate "
              f"populations (Batch 16, Class R)")
    # Group completeness (Batch 16, A6/A7): within a
    # declared group the attempt numbers are exactly
    # 1..n — a {1,3} population, or a lone attempt-2
    # with no attempt-1 anywhere in its lineage, is
    # INCOMPLETE and computes no metrics. (Per-task
    # before Batch 16; a runner-renamed continuation
    # legitimately carries its numbering across the
    # rename, so the unit is the group.)
    for _root, _members in sorted(_groups.items()):
        _attempts = sorted(
            r["attempt"] for _tid in _members
            for r in tasks[_tid])
        if _attempts != list(range(1, len(_attempts)
                                   + 1)):
            incomplete.append(
                ("/".join(sorted(_members)),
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
    # metrics (definitions in the module docstring;
    # Batch 16: yield per DECLARED lineage group — a
    # renamed rerun's continuation mints no new task;
    # escapes counted PER DEFECT RECORD — one escape
    # no longer hides a second).
    stages = {}
    episodes = {}
    _unattributed = []

    def _episode_bucket(rec):
        return episodes.setdefault(
            episode_of(rec),
            {"tasks": 0, "escaped_defects": 0,
             "unattributed_escapes": 0})

    for _root, _members in sorted(_groups.items()):
        _recs = [r for _tid in _members
                 for r in tasks[_tid]]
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
    # escapes: scan each EXTENDED group in time order;
    # a defect record with a PASS anywhere before it
    # in its extended group is an escape, attributed
    # to the episode of the PASS it escaped (Batch 15
    # rule); a defect record nothing precedes is
    # unattributed (Q4); one following only failures
    # is a repair and counts nothing.
    for _xroot, _members in sorted(_xgroups.items()):
        _recs = [r for _tid in _members
                 for r in tasks[_tid]]
        _ordered = sorted(
            _recs, key=lambda r: (r["started_at"],
                                  r["attempt"]))
        _last_pass = None
        _seen_prior = False
        for _r in _ordered:
            # Two independent steps per record (Batch 16
            # run18 finding): a defect-cause record
            # CHARGES the latest still-uncharged PASS
            # before it — including when the defect
            # record itself PASSes (it is the testimony
            # that the earlier pass escaped a defect) —
            # and a PASSing record then becomes the new
            # chargeable pass. The old elif form let a
            # PASS+defect record do neither, so a chain
            # PASS->defect(PASS)->defect(PASS) counted
            # zero escapes.
            if _r.get("rerun_cause") == "defect":
                if _last_pass is not None:
                    _episode_bucket(
                        _last_pass)["escaped_defects"] += 1
                    _last_pass = None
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
            _seen_prior = True
    _lineage_groups = {
        _root: sorted(_members)
        for _root, _members in sorted(_groups.items())
        if len(_members) > 1}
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
        "unattributed_escapes": _unattributed,
        "validation": {"ok": True, "rejected": [],
                       "contradictions": []},
    }
    for _u in _unattributed:
        print(f"roll-up UNATTRIBUTED ESCAPE: task "
              f"{_u['task']} attempt {_u['attempt']} "
              f"(run {_u['run_id'][:12]}…) — a defect "
              f"record no PASS precedes in its lineage; "
              f"counted, not hidden (Q4)")
    if args.out:
        Path(args.out).write_text(
            json.dumps(report, indent=1) + "\n")
    print(f"roll-up: {len(records)} record(s), "
          f"{len(tasks)} task(s) — validation ok")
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
