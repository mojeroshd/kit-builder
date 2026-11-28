#!/usr/bin/env python3
"""FROZEN FORMAT — the synchronous dispatch runner
(v2.11, W3-lite — Batch 12).

The de-scoped W3 (BUILD-BRIEF-v3 row 21): the
event-driven dispatch engine was CUT. What ships is
this: a synchronous, timeout-guarded runner that
executes the REGISTERED review/audit/fix steps for
one artifact, sequentially, when invoked. No event
listener, no automatic firing, no parallelism —
steps run in registered order and the runner stops
at the first step that does not commit a PASS.

Contract:

  * Hash binding. The job is bound to the artifact's
    SHA-256, taken before the first step. After EVERY
    step the artifact is re-hashed (the pre-commit
    hash check): if the hash moved — the artifact
    was superseded mid-run — the step's result is
    DISCARDED (recorded with `discarded: true`,
    never committed), the job records BLOCKED, later
    steps do not run, exit 2. A successor attempt
    names the event with `--rerun-cause superseded`
    (the W4 schema's vocabulary for exactly this).
  * Timeouts. Every step carries a timeout — a
    registration invariant, not a default: a step
    without `timeout_s` is refused before anything
    runs. A step runs in its own process group; on
    timeout the WHOLE group is killed (SIGTERM,
    then SIGKILL), so no child the step spawned
    leaks. A timed-out step records INCOMPLETE and
    the runner exits 3.
  * Quota. A step carrying `estimate_minutes` is a
    DISPATCH and consumes Singleton 42's reservation
    store (`quota_guard.py`, Batch 1 — consumed,
    never re-implemented): `decide_route` (boxes by
    default; Actions only when `--allow-actions`
    asks for it by name), `reserve` before the run,
    `commit` on a committed PASS (actual = measured
    wall, rounded up to whole minutes), `release`
    on failure / timeout / discard. No pool fits →
    the step never runs, outcome BLOCKED, exit 2.
    An estimate without `--quota-store` is refused
    at registration — dispatch without the guard
    re-opens 42 (addendum-sol #7).
  * Outcomes are the shared vocabulary
    (check_runner's PASS / FAIL / INCOMPLETE and
    the run record's BLOCKED — imported, never
    copied). Exit codes: 0 = every step committed
    PASS; 1 = a committed step FAILed; 3 =
    INCOMPLETE (timeout); 2 = BLOCKED (superseded
    artifact, quota refusal) or a registration
    refusal (which writes NO record — a malformed
    registration is a caller error, not a run).

The run record is a Batch 0 W4 `tal-run-record`
(schema version 1), self-hashed with the codebase
_seal pattern, so Batch 13's W4 roll-up can
consume it. Steps are data (a JSON registry:
{name, command: [argv...], timeout_s,
estimate_minutes?}) — registering a step never
means editing this module.

Usage:
  python3 tools/dispatch_runner.py --artifact FILE \
      --steps STEPS.json --record RECORD.json \
      [--quota-store PATH] [--allow-actions] \
      [--attempt N] [--rerun-cause CAUSE] \
      [--task-id ID]
"""
import argparse
import hashlib
import json
import math
import os
import re
import signal
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_runner
import quota_guard
from render_chunks import record_self_hash, sha256_file
from run_rollup import (RERUN_CAUSES, canonical_task_id,
                        collect_records,
                        declare_task_in_manifest)

# v2.11 Batch 17 (B17-8): the rerun cause is DERIVED
# ("defect") only after a VERDICT failure — an
# attempt that judged the artifact and failed it.
# BLOCKED (quota) and INCOMPLETE (timeout / kill)
# never judged it, so a rerun after one declares
# its cause. Mirrors run_rollup's DERIVED_PREV.
DERIVED_PREV = ("FAIL", "ERROR")

# Task ids are CREATED here, so creation is where
# the charset is enforced (B17-8): a canonical id
# outside ^[a-z0-9][a-z0-9._-]{0,63}$ is refused —
# the homoglyph/confusable machinery exists only
# on the roll-up's READ path, for legacy records.
TASK_ID_CHARSET = re.compile(
    r"^[a-z0-9][a-z0-9._-]{0,63}$")

EXIT_BLOCKED = 2
BLOCKED = "BLOCKED"  # render_chunks.OUTCOME_VOCABULARY


def _stamp(dt):
    return dt.astimezone(timezone.utc).isoformat(
        timespec="milliseconds").replace("+00:00", "Z")


def _canonical(obj):
    return (json.dumps(obj, sort_keys=True,
                       ensure_ascii=False, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def _refuse(msg):
    print(f"dispatch_runner: registration refused: {msg}",
          file=sys.stderr)
    return EXIT_BLOCKED


def load_steps(path):
    """The validated step registry, or (None, refusal).
    Validation is total and happens before the artifact
    is touched: a malformed registry is a caller error,
    not a run."""
    try:
        steps = json.loads(Path(path).read_text())
    except (OSError, ValueError) as exc:
        return None, f"steps file unreadable: {exc}"
    if not isinstance(steps, list) or not steps:
        return None, "steps file must be a non-empty JSON list"
    for i, step in enumerate(steps):
        if not isinstance(step, dict):
            return None, f"step {i} is not an object"
        if not isinstance(step.get("name"), str) \
                or not step["name"]:
            return None, f"step {i} has no name"
        cmd = step.get("command")
        if not isinstance(cmd, list) or not cmd \
                or not all(isinstance(c, str) for c in cmd):
            return None, (f"step {step['name']}: command "
                          f"must be a non-empty argv list")
        timeout = step.get("timeout_s")
        if not isinstance(timeout, (int, float)) \
                or isinstance(timeout, bool) or timeout <= 0:
            return None, (f"step {step['name']}: every step "
                          f"carries a timeout — timeout_s "
                          f"must be a positive number "
                          f"(registration invariant, W3-lite)")
        est = step.get("estimate_minutes")
        if est is not None and (not isinstance(est, int)
                                or isinstance(est, bool)
                                or est < 0):
            return None, (f"step {step['name']}: "
                          f"estimate_minutes must be a "
                          f"non-negative integer")
    return steps, None


def run_step(command, timeout_s):
    """Run one step in its own process group. Returns
    (exit_code | None, timed_out, wall_s). On timeout
    the whole group is killed — SIGTERM, a short
    grace, then SIGKILL — so no child the step
    spawned leaks past the runner."""
    t0 = time.perf_counter()
    proc = subprocess.Popen(command, start_new_session=True,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    try:
        out, err = proc.communicate(timeout=timeout_s)
        timed_out = False
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            pass
        try:
            out, err = proc.communicate(timeout=2)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            out, err = proc.communicate()
    wall = round(time.perf_counter() - t0, 3)
    if out:
        print(out[-4000:], end="" if out.endswith("\n")
              else "\n")
    if err:
        print(err[-4000:], file=sys.stderr,
              end="" if err.endswith("\n") else "\n")
    return (None if timed_out else proc.returncode), \
        timed_out, wall


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifact", required=True,
                    help="the artifact every job is bound to "
                    "by SHA-256")
    ap.add_argument("--steps", required=True,
                    help="the step registry (JSON list)")
    ap.add_argument("--record", required=True,
                    help="where the tal-run-record is written")
    ap.add_argument("--quota-store",
                    help="Singleton 42's reservation store "
                    "(quota_guard.QuotaStore); REQUIRED when "
                    "any step carries estimate_minutes")
    ap.add_argument("--allow-actions", action="store_true",
                    help="ask the quota guard for the "
                    "Actions pool by name (boxes stay the "
                    "default route)")
    # v2.11 Batch 17 (B17-8): --attempt is DELETED.
    # The attempt is always derived from the sibling
    # records (H21) and claimed atomically (O_EXCL
    # claim file) — a caller-chosen attempt number
    # let `--attempt 3` land over an existing
    # attempt 1 and mint a population with a hole
    # (R-4(B)).
    ap.add_argument("--rerun-cause",
                    help="required when --attempt > 1; one "
                    "of the W4 vocabulary: "
                    + "/".join(RERUN_CAUSES))
    ap.add_argument("--task-id",
                    help="default: <steps stem>-<artifact "
                    "name>, sanitised into the creation "
                    "charset")
    ap.add_argument("--supersedes-task-id",
                    help="the earlier task this run "
                    "supersedes (a rename / rerun link): "
                    "recorded as the record's lineage at "
                    "dispatch time and treated as "
                    "authoritative by the roll-up "
                    "(v2.11 Batch 16, Class R, D-B16-R1)")
    args = ap.parse_args()

    artifact = Path(args.artifact).expanduser()
    if not artifact.is_file():
        return _refuse(f"artifact {artifact} does not exist")
    steps, refusal = load_steps(args.steps)
    if refusal is not None:
        return _refuse(refusal)
    if args.rerun_cause is not None \
            and args.rerun_cause not in RERUN_CAUSES:
        return _refuse("--rerun-cause "
                       f"{args.rerun_cause!r} not in the "
                       "W4 vocabulary ("
                       + "/".join(RERUN_CAUSES) + ")")
    # Task identity (Batch 15, D; Batch 16, Class R;
    # Batch 17, B17-8): the id is stored CANONICAL,
    # and creation enforces the charset — an id that
    # canonicalises to nothing, or to anything
    # outside ^[a-z0-9][a-z0-9._-]{0,63}$, is refused
    # here, at the one place ids are born. An
    # EXPLICIT --task-id outside the charset refuses.
    # The DEFAULT id is constructed by the tool
    # itself, so it is constructed IN the charset
    # ("<steps stem>-<artifact name>", sanitised):
    # refusing every default dispatch broke the
    # standing dispatch pattern the Batch 12 suite
    # pins — the charset binds the id's form, and a
    # tool-made default must satisfy it, not die on
    # it (Segment C regression, recorded in the
    # batch-17 ledger).
    if args.task_id is not None:
        task_id = canonical_task_id(args.task_id)
    else:
        task_id = re.sub(
            r"[^a-z0-9._-]+", "-",
            canonical_task_id(
                f"{Path(args.steps).stem}-"
                f"{Path(args.artifact).name}")).strip(
                    "-.")
        if not task_id or not task_id[0].isalnum():
            task_id = "t" + task_id
        task_id = task_id[:64]
    if not TASK_ID_CHARSET.match(task_id or ""):
        return _refuse(
            f"task id {task_id!r} is outside the "
            "creation charset ^[a-z0-9][a-z0-9._-]"
            "{0,63}$ — pass --task-id in that charset "
            "(v2.11 Batch 17, B17-8)")
    if any(s.get("estimate_minutes") is not None
           for s in steps) and not args.quota_store:
        return _refuse(
            "a step carries estimate_minutes but no "
            "--quota-store was given — dispatch without "
            "Singleton 42's guard re-opens 42 "
            "(addendum-sol #7)")
    store = quota_guard.QuotaStore(args.quota_store) \
        if args.quota_store else None

    bound = sha256_file(artifact)
    # H21: derive the attempt from the sibling records
    # beside the record path — a rerun that omits the
    # attempt NEVER silently mints a second attempt-1.
    #
    # Batch 16 (Class R, شورا Q3 hybrid): the runner
    # NEVER invents a cause from artifact bytes — the
    # Batch 15 inference (artifact moved -> "superseded")
    # auto-labelled a plain rerun after REPAIR
    # "superseded" and hid the defect from the escape
    # metric (report #4). The hybrid rule: when the
    # previous attempt FAILED, the cause is DERIVED —
    # "defect", authoritative, recorded as derived; a
    # declared cause contradicting the failed verdict
    # refuses. When the previous attempt did not fail,
    # the cause must be DECLARED from the closed
    # vocabulary; a declared "defect" there is the
    # escaped-defect declaration itself and is accepted
    # as such (the roll-up counts it, by name).
    # v2.11 Batch 17 (B17-8, R-4(A)): the sibling scan
    # is the roll-up's own collector — RECURSIVE, one
    # discovery rule for writer and reader (the
    # runner's non-recursive glob used to miss nested
    # records the roll-up counted, and derive attempts
    # against a smaller population than the one being
    # judged).
    rec_dir = Path(args.record).expanduser().parent
    _collected, _rejected = collect_records([rec_dir]) \
        if rec_dir.is_dir() else ([], [])
    all_records = [rec for _, rec in _collected]
    siblings = [rec for rec in all_records
                if canonical_task_id(
                    rec.get("task_id", "")) == task_id]
    # Stale-reservation reconciliation (B17-8, R-4):
    # a started record whose reap_after has passed
    # belongs to a runner that died mid-loop. Reap it
    # HERE, at the next start: release the reservation
    # it names (when this run has the store), rewrite
    # it as a finished ERROR (record_complete) naming
    # the reap — the population stops being poisoned
    # and the quota stops leaking.
    _now = datetime.now(timezone.utc)
    for _f, _rec in _collected:
        if _rec.get("outcome") != "INCOMPLETE" \
                or _rec.get("record_complete"):
            continue
        _reap_raw = _rec.get("reap_after")
        if not _reap_raw:
            continue
        try:
            _reap_at = datetime.fromisoformat(
                str(_reap_raw).replace("Z", "+00:00"))
        except ValueError:
            continue
        if _now <= _reap_at:
            continue
        _pend = _rec.get("pending_reservation")
        if store is not None \
                and isinstance(_pend, dict) \
                and _pend.get("pool") \
                and _pend.get("estimate_minutes") \
                is not None:
            store.release(_pend["pool"],
                          _pend["estimate_minutes"])
        _rec = dict(_rec)
        _rec["outcome"] = "ERROR"
        _rec["record_complete"] = True
        _rec["finished_at"] = _stamp(_now)
        try:
            _rec["wall_s"] = round(
                (_now - datetime.fromisoformat(
                    str(_rec["started_at"]).replace(
                        "Z", "+00:00"))).total_seconds(),
                3)
        except (ValueError, KeyError):
            pass
        _rec["detail"] = (
            str(_rec.get("detail") or "")
            + " [reaped at the next dispatch start: "
              "the runner that wrote this started "
              "record never finished; its pending "
              "reservation was released and the record "
              "closed as ERROR (v2.11 Batch 17, "
              "B17-8)]")
        _rec["record_sha256"] = record_self_hash(_rec)
        Path(_f).write_bytes(_canonical(_rec))
        # the reaped record is this run's derivation
        # evidence too — refresh the in-memory copies.
        all_records = [_rec if r.get("run_id")
                       == _rec.get("run_id") else r
                       for r in all_records]
        siblings = [rec for rec in all_records
                    if canonical_task_id(
                        rec.get("task_id", "")) == task_id]
    max_attempt = max((int(s.get("attempt") or 0)
                       for s in siblings), default=0)
    latest = max(siblings,
                 key=lambda s: int(s.get("attempt") or 0),
                 default=None)
    # Lineage (Batch 16, D-B16-R1): a declared
    # supersedes link is resolved NOW, at dispatch
    # time, against the records beside the record
    # path — the runner is the actor who knows. A
    # link naming no existing record refuses (a
    # lineage to nothing is a fabrication). When the
    # new task_id has no records of its own, the
    # superseded task's records are the derivation
    # base: the continuation carries the lineage's
    # attempt numbering and its cause is derived
    # against the superseded task's last verdict —
    # a renamed defect rerun is attempt n+1 with the
    # derived/declared cause, never a fresh
    # attempt-1 that launders the escape.
    lineage = None
    if args.supersedes_task_id:
        _target = canonical_task_id(
            args.supersedes_task_id)
        _cands = [r for r in all_records
                  if canonical_task_id(
                      r.get("task_id", "")) == _target]
        if not _cands:
            return _refuse(
                "--supersedes-task-id "
                f"{args.supersedes_task_id!r} names no "
                "record beside the record path — a "
                "lineage link is written only against a "
                "real prior run (v2.11 Batch 16, "
                "D-B16-R1)")
        _prev = max(_cands,
                    key=lambda s: int(s.get("attempt")
                                      or 0))
        lineage = {
            "supersedes_task_id": _target,
            "supersedes_run_id": _prev.get("run_id")}
        if not siblings:
            siblings = _cands
            max_attempt = max(
                (int(s.get("attempt") or 0)
                 for s in siblings), default=0)
            latest = _prev

    def _cause_for_rerun():
        """("ok", cause, derived) or ("refuse", msg)."""
        declared = args.rerun_cause
        if latest is not None \
                and latest.get("outcome") in DERIVED_PREV:
            if declared is None:
                return ("ok", "defect", True)
            if declared == "defect":
                return ("ok", "defect", False)
            return ("refuse",
                    "the previous attempt "
                    f"{latest.get('attempt')} finished "
                    f"{latest.get('outcome')} — after a "
                    "verdict failure the rerun cause is "
                    "the derived 'defect'; the declared "
                    f"{declared!r} contradicts the "
                    "verdict it follows (Q3 hybrid, "
                    "v2.11 Batch 16; B17-8 scope)")
        if declared is None:
            return ("refuse",
                    "prior records for this task exist "
                    f"(max attempt {max_attempt}) — a "
                    "rerun must declare --rerun-cause "
                    "from the W4 vocabulary ("
                    + "/".join(RERUN_CAUSES) + "); the "
                    "runner never invents one (v2.11 "
                    "Batch 16, Class R)")
        return ("ok", declared, False)

    # The attempt is ALWAYS derived (B17-8: the
    # --attempt flag is deleted) and then CLAIMED
    # atomically below, once the run_id exists.
    cause_derived = False
    if not siblings:
        attempt, cause = 1, None
    else:
        attempt = max_attempt + 1
        _c = _cause_for_rerun()
        if _c[0] == "refuse":
            return _refuse(_c[1])
        _, cause, cause_derived = _c
    # Build identity (Batch 16, Class R): the tree
    # hash of the toolchain that produced the record,
    # written into EVERY record — the roll-up never
    # merges lineages across builds.
    try:
        _git = subprocess.run(
            ["git", "-C", str(Path(__file__).resolve()
                              .parent),
             "rev-parse", "HEAD^{tree}"],
            capture_output=True, text=True, timeout=10)
        build_id = _git.stdout.strip() \
            if _git.returncode == 0 and _git.stdout.strip() \
            else None
    except Exception:
        build_id = None
    if not build_id:
        build_id = "file:" + sha256_file(
            Path(__file__).resolve())
    started = datetime.now(timezone.utc)
    # The attempt CLAIM (B17-8): the derived attempt
    # is claimed atomically — an O_EXCL claim file per
    # (task, attempt) in the record directory. Two
    # racing runners deriving the same attempt collide
    # on the claim; the loser re-derives against the
    # winner's started record (or refuses when its
    # reap_after has not passed and no new derivation
    # is possible). A claim whose reap_after passed
    # belongs to a dead runner and is taken over.
    reap_after = started + timedelta(
        seconds=sum(int(s["timeout_s"]) for s in steps)
        + 60)
    rec_path = Path(args.record).expanduser()
    rec_path.parent.mkdir(parents=True, exist_ok=True)
    run_id = hashlib.sha256(_canonical({
        "task_id": task_id,
        "artifact_sha256": bound,
        "started_at": _stamp(started)})).hexdigest()
    claim_path = None
    for _try in range(5):
        claim_path = rec_dir / (
            f".claim-{task_id}-{attempt}.claim")
        try:
            _fd = os.open(
                claim_path,
                os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            _stale = False
            try:
                _cdoc = json.loads(
                    claim_path.read_text())
                _stale = datetime.now(timezone.utc) \
                    > datetime.fromisoformat(
                        str(_cdoc["reap_after"]).replace(
                            "Z", "+00:00"))
            except Exception:
                _stale = False
            if _stale:
                claim_path.unlink(missing_ok=True)
                continue
            # live claim: re-derive against the
            # freshest sibling set and try the next
            # attempt number.
            _collected, _ = collect_records([rec_dir])
            siblings = [
                rec for _, rec in _collected
                if canonical_task_id(
                    rec.get("task_id", "")) == task_id]
            max_attempt = max(
                (int(s.get("attempt") or 0)
                 for s in siblings), default=0)
            latest = max(
                siblings,
                key=lambda s: int(s.get("attempt") or 0),
                default=None)
            if not siblings:
                attempt = max(attempt + 1, 2)
                if args.rerun_cause is None:
                    return _refuse(
                        "a concurrent dispatch holds "
                        f"the claim for {task_id} "
                        f"attempt {attempt - 1} and no "
                        "records exist yet — a rerun "
                        "must declare --rerun-cause "
                        "(B17-8 claim collision)")
                cause = args.rerun_cause
                cause_derived = False
            else:
                attempt = max_attempt + 1
                _c = _cause_for_rerun()
                if _c[0] == "refuse":
                    return _refuse(_c[1])
                _, cause, cause_derived = _c
            continue
        with os.fdopen(_fd, "w") as _fh:
            _fh.write(json.dumps(
                {"run_id": run_id,
                 "reap_after": _stamp(reap_after)}))
        break
    else:
        return _refuse(
            f"could not claim an attempt for task "
            f"{task_id} after 5 tries — concurrent "
            f"dispatches are contending for it (B17-8)")
    # H20: the started record — written BEFORE the step
    # loop, with the run's final run_id, outcome
    # INCOMPLETE; the outcome write at the end replaces
    # it. A runner killed mid-loop leaves this record,
    # and the roll-up counts the task. B17-8: it also
    # carries reap_after + pending_reservation, so the
    # next start can reap it and release its quota.
    started_record = {
        "schema": "tal-run-record",
        "schema_version": 1,
        "task_id": task_id,
        "kind": "dispatch",
        "artifact_sha256": bound,
        "inputs_sha256": {
            "steps_file": sha256_file(args.steps)},
        "attempt": attempt,
        "rerun_cause": cause,
        "rerun_cause_derived": cause_derived,
        "lineage": lineage,
        "build_id": build_id,
        "ready_at": _stamp(started),
        "started_at": _stamp(started),
        "finished_at": _stamp(started),
        "wall_s": 0,
        "outcome": check_runner.INCOMPLETE,
        "reap_after": _stamp(reap_after),
        "pending_reservation": None,
        "detail": "started — the outcome has not been "
                  "recorded yet (a kill mid-loop leaves "
                  "this record; v2.11 Batch 15, H20)",
        "phases": [],
        "host": {"route": "local", "box": None,
                 "workflow_run": None},
    }
    started_record["run_id"] = run_id
    started_record["record_sha256"] = \
        record_self_hash(started_record)
    rec_path.write_bytes(_canonical(started_record))
    # Closed task manifest (B17-8): declare this task
    # in the record directory's manifest — the
    # roll-up refuses undeclared task ids.
    _problem = declare_task_in_manifest(rec_dir,
                                        task_id)
    if _problem is not None:
        rec_path.unlink(missing_ok=True)
        claim_path.unlink(missing_ok=True)
        return _refuse(_problem)
    phases = []
    job_outcome = check_runner.PASS
    exit_code = 0
    route_used = "local"
    detail = ""
    # Quota safety (B17-8, R-4(C)): the live
    # reservation is tracked outside the loop; the
    # try/finally around the loop releases it on ANY
    # exit path the per-step handling did not reach
    # (a step that deletes the artifact used to crash
    # the hash check after reserve and leak the
    # reservation for good). The started record's
    # pending_reservation mirrors it on disk, so a
    # killed runner's reservation is reapable.
    _reserved = [None]

    def _set_pending(value):
        started_record["pending_reservation"] = value
        started_record["record_sha256"] = \
            record_self_hash(started_record)
        rec_path.write_bytes(_canonical(started_record))

    try:
        for step in steps:
            name = step["name"]
            est = step.get("estimate_minutes")
            phase = {"name": name, "ran": False,
                     "discarded": False, "pool": None,
                     "timeout_s": step["timeout_s"],
                     "estimate_minutes": est}
            pool = None
            if est is not None:
                pool = store.decide_route(
                    est, allow_actions=args.allow_actions)
                if pool is None or not store.reserve(pool, est):
                    phase["outcome"] = BLOCKED
                    phase["detail"] = (
                        f"no pool can carry the {est}-minute "
                        f"estimate (boxes are the default route; "
                        f"Actions "
                        f"{'requested' if args.allow_actions else 'not requested'}"
                        f") — the dispatch is refused by the "
                        f"quota guard and the step does not run")
                    phases.append(phase)
                    job_outcome = BLOCKED
                    exit_code = EXIT_BLOCKED
                    detail = phase["detail"]
                    break
                phase["pool"] = pool
                route_used = pool
                _reserved[0] = (pool, est)
                _set_pending({"pool": pool,
                              "estimate_minutes": est})
            phase["started_at"] = _stamp(
                datetime.now(timezone.utc))
            rc, timed_out, wall = run_step(step["command"],
                                           step["timeout_s"])
            phase["finished_at"] = _stamp(
                datetime.now(timezone.utc))
            phase["wall_s"] = wall
            phase["ran"] = True
            phase["exit"] = rc
            # The pre-commit hash check: the step's result is
            # committed only if the artifact is still the
            # artifact the job was bound to. A step that
            # DELETES its artifact is the superseded case
            # (B17-8, R-4(C)): the missing file used to
            # raise here — after the quota reserve, before
            # its release — and leak the reservation.
            try:
                superseded = sha256_file(artifact) != bound
            except OSError:
                superseded = True
            if pool is not None:
                if timed_out or superseded or rc != 0:
                    store.release(pool, est)
                else:
                    store.commit(pool, est,
                                 max(1, math.ceil(wall / 60)))
                _reserved[0] = None
                _set_pending(None)
            if timed_out:
                phase["outcome"] = check_runner.INCOMPLETE
                phase["detail"] = (
                    f"step overran its {step['timeout_s']}s "
                    f"timeout and was killed with its whole "
                    f"process group; no result is committed")
                phases.append(phase)
                job_outcome = check_runner.INCOMPLETE
                exit_code = check_runner.EXIT_INCOMPLETE
                detail = phase["detail"]
                break
            phase["outcome"] = check_runner.PASS if rc == 0 \
                else check_runner.FAIL
            if superseded:
                phase["discarded"] = True
                phase["detail"] = (
                    "the artifact's SHA-256 moved during this "
                    "step — the artifact was superseded "
                    "mid-run; this result is DISCARDED, never "
                    "committed (pre-commit hash check), and "
                    "later steps do not run")
                phases.append(phase)
                job_outcome = BLOCKED
                exit_code = EXIT_BLOCKED
                detail = phase["detail"]
                break
            phases.append(phase)
            if rc != 0:
                job_outcome = check_runner.FAIL
                exit_code = check_runner.EXIT_FAIL
                detail = f"step {name} exited {rc}"
                break
    finally:
        if _reserved[0] is not None and store is not None:
            store.release(_reserved[0][0],
                          _reserved[0][1])
            _reserved[0] = None
    finished = datetime.now(timezone.utc)
    record = {
        "schema": "tal-run-record",
        "schema_version": 1,
        "task_id": task_id,
        "kind": "dispatch",
        "artifact_sha256": bound,
        "inputs_sha256": {
            "steps_file": sha256_file(args.steps)},
        "attempt": attempt,
        "rerun_cause": cause,
        "rerun_cause_derived": cause_derived,
        "lineage": lineage,
        "build_id": build_id,
        "ready_at": _stamp(started),
        "started_at": _stamp(started),
        "finished_at": _stamp(finished),
        "wall_s": round(
            (finished - started).total_seconds(), 3),
        "outcome": job_outcome,
        "detail": detail,
        "phases": phases,
        "record_complete": True,
        "host": {"route": route_used, "box": None,
                 "workflow_run": None},
    }
    record["run_id"] = run_id
    record["record_sha256"] = record_self_hash(record)
    rec_path.write_bytes(_canonical(record))
    claim_path.unlink(missing_ok=True)
    print(f"dispatch_runner: {job_outcome} — "
          f"{len(phases)} step(s) recorded at {rec_path}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
