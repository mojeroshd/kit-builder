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
                "crash", "environment", "operator")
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


def _norm_task(task_id):
    """Task identity for grouping (Batch 15, D): case
    and whitespace variants of a task_id are ONE task —
    they must not split the population or dodge a
    contradiction. The literal id is kept for display."""
    return " ".join(str(task_id).split()).casefold()


def stage_of(rec):
    # §H (F7.3): an episode/stage-shaped task_id files
    # under its stage regardless of the record's kind —
    # relabelling the kind must not move a task off its
    # stage line.
    if "/" in rec["task_id"]:
        return rec["task_id"].rsplit("/", 1)[1]
    return rec["kind"]


def episode_of(rec):
    if "/" in rec["task_id"]:
        return rec["task_id"].split("/", 1)[0]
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
    # population completeness (Batch 14): a task
    # with records but no attempt-1 record is a
    # partial population — INCOMPLETE, no metrics.
    _all_tasks = {}
    for _, rec in records:
        _all_tasks.setdefault(_norm_task(rec["task_id"]),
                              []).append(rec)
    incomplete = [(tid, len(recs))
                  for tid, recs in sorted(
                      _all_tasks.items())
                  if not any(r["attempt"] == 1
                             for r in recs)]
    if incomplete:
        for tid, n in incomplete:
            print(f"roll-up INCOMPLETE: task {tid} "
                  f"has {n} record(s) but no "
                  f"attempt-1 record")
        print("roll-up: INCOMPLETE — partial "
              "population; no metrics computed")
        return 3
    # metrics (definitions in the module docstring)
    tasks = {}
    for _, rec in records:
        tasks.setdefault(_norm_task(rec["task_id"]),
                         []).append(rec)
    stages = {}
    episodes = {}
    for task_id, recs in tasks.items():
        first = next((r for r in recs
                      if r["attempt"] == 1), None)
        if first is None:
            continue
        st = stages.setdefault(
            stage_of(first),
            {"tasks": 0, "first_pass_tasks": 0,
             "total_attempts": 0})
        st["tasks"] += 1
        st["total_attempts"] += len(recs)
        if first["outcome"] == "PASS":
            st["first_pass_tasks"] += 1
        ep = episodes.setdefault(
            episode_of(first),
            {"tasks": 0, "escaped_defects": 0})
        ep["tasks"] += 1
        ordered = sorted(recs,
                         key=lambda r: r["attempt"])
        if any(r["outcome"] == "PASS" and any(
                s["attempt"] > r["attempt"]
                and s.get("rerun_cause") == "defect"
                for s in ordered)
                for r in ordered):
            ep["escaped_defects"] += 1
    # Lineage escapes (§H-2, report-3 F9b): a defect
    # rerun RENAMED to a fresh task_id used to escape
    # attribution — escapes counted within one task_id
    # string, and the renamed task's fabricated
    # attempt-1 hid the original task's escape. The
    # mechanical link is artifact_sha256 (a REQUIRED
    # field for every record kind). This block is
    # ADDITIVE: the within-task rule above is untouched;
    # a lineage (tasks sharing an attempt-1 artifact)
    # with a PASS in one task and a defect-cause record
    # bound to the lineage artifact in ANOTHER task —
    # and no within-task escape already counted for any
    # member — adds exactly one escape, under the
    # episode of the PASS-holding task.
    _own_escaped = set()
    for _tid, _recs in tasks.items():
        _ordered = sorted(_recs, key=lambda r: r["attempt"])
        if any(r["outcome"] == "PASS" and any(
                s["attempt"] > r["attempt"]
                and s.get("rerun_cause") == "defect"
                for s in _ordered) for r in _ordered):
            _own_escaped.add(_tid)
    _lineage_of = {}
    for _tid, _recs in tasks.items():
        _f = next((r for r in _recs if r["attempt"] == 1),
                  None)
        if _f is not None:
            _lineage_of[_tid] = _f["artifact_sha256"]
    _by_art = {}
    for _tid, _art in _lineage_of.items():
        _by_art.setdefault(_art, []).append(_tid)
    for _art, _members in _by_art.items():
        if len(_members) < 2:
            continue
        if any(m in _own_escaped for m in _members):
            continue
        _passes = [(t2, r) for t2 in _members
                   for r in tasks[t2]
                   if r["outcome"] == "PASS"]
        _defects = [(t2, r) for t2 in _members
                    for r in tasks[t2]
                    if r.get("rerun_cause") == "defect"
                    and r["artifact_sha256"] == _art]
        if any(dt != pt for (pt, _pr) in _passes
               for (dt, _dr) in _defects):
            _anchor = _passes[0][0]
            _first = next(r for r in tasks[_anchor]
                          if r["attempt"] == 1)
            episodes[episode_of(_first)][
                "escaped_defects"] += 1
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
        "validation": {"ok": True, "rejected": [],
                       "contradictions": []},
    }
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
        print(f"  episode {name}: escaped-defect rate "
              f"{ep['escaped_defect_rate']:.3f} "
              f"({ep['escaped_defects']}/{ep['tasks']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
