#!/usr/bin/env python3
"""FROZEN FORMAT — truthful completion markers (programme
item (h); FRICTION 257).

THE DEFECT THIS CLOSES: a batch harness's completion marker
meant "the loop exited", not "every step succeeded". In the
v2.12 golden admission render, all five DocPage goldens
failed (LimitError: props.band is deleted) and the render
loop still wrote its ALLDONE marker and exited 0 — and the
false green was relied on downstream. The v2.12 round fixed
that one ad-hoc script by convention ("the marker now means
every render returned rc=0"); this module is the shared
implementation the convention pointed at, so no harness
hand-rolls the marker again.

THE CONTRACT:
  * A harness records one step per unit of work it ran
    (a render, a chunk, a case) with its outcome.
  * finalize() writes the success marker (ALLDONE.json)
    ONLY when every recorded step succeeded AND every
    expected output exists on disk. The marker is JSON and
    carries the full per-step inventory — counts and the
    outcome of every step — never a bare boolean or an
    empty touch file.
  * On any failed step or missing expected output,
    finalize() writes FAILURES.json naming the failed
    steps and the missing outputs, REMOVES any ALLDONE.json
    (a stale success marker from an earlier run must not
    survive a failed re-run), and returns nonzero.
  * verify() is the consumer side: it re-derives the truth
    from the marker's own recorded steps AND the live file
    inventory. A bare touched ALLDONE file, a marker whose
    steps disagree with its counts, a FAILURES.json sitting
    beside a success marker, or an expected output that has
    since vanished are all refused. A consumer that checks
    only for the marker's existence is the F257 failure
    shape; verify() is the check to use instead.

DRIVER CONTRACT (shell harnesses — the Gate 5 driver.sh
pattern): a driver records its steps as it goes and, at the
end, calls this module's CLI instead of touching a bare
done file:

    python3 tools/completion_marker.py finalize --dir RUN \
        --step deps=ok --step render=fail:"LimitError ..." \
        --expect RUN/out/final.mp4

Watchers key on the pair: ALLDONE.json present = finished
and complete; FAILURES.json present = finished with the
failures named inside; neither = still running. The old
`touch driver.done` on every exit path — including the
dependency-failure path — is the shape this replaces.

Used by tools/render_goldens.py and
tools/completion_marker_negative_tests.py. Pure stdlib.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SUCCESS_NAME = "ALLDONE.json"
FAILURE_NAME = "FAILURES.json"
KIND = "completion-marker"
VERSION = 1


def _now():
    return datetime.now(timezone.utc).isoformat()


def _marker_doc(status, steps, expected, missing):
    ok = sum(1 for s in steps if s["ok"])
    return {
        "kind": KIND,
        "version": VERSION,
        "status": status,
        "written_at": _now(),
        "counts": {"steps": len(steps), "ok": ok,
                   "failed": len(steps) - ok},
        "steps": [{"name": s["name"], "ok": bool(s["ok"]),
                   "detail": s.get("detail", "")}
                  for s in steps],
        "expected_outputs": [str(p) for p in expected],
        "missing_outputs": [str(p) for p in missing],
    }


def finalize(directory, steps, expected_outputs=()):
    """Write the truthful marker for a finished batch.

    steps: [{name, ok, detail}] — one per unit of work.
    expected_outputs: paths that must exist for the batch
    to count as complete (the output inventory).

    Returns 0 when the success marker was written, 1 when
    the failure marker was written. A batch with NO steps
    recorded is a failure (it summarised nothing — the
    absence-is-never-a-pass rule)."""
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    expected = [Path(p) for p in expected_outputs]
    missing = [p for p in expected if not p.is_file()]
    failed = [s for s in steps if not s["ok"]]
    success = d / SUCCESS_NAME
    failure = d / FAILURE_NAME
    if steps and not failed and not missing:
        failure.unlink(missing_ok=True)
        doc = _marker_doc("complete", steps, expected, [])
        success.write_text(json.dumps(doc, indent=1) + "\n")
        return 0
    success.unlink(missing_ok=True)
    doc = _marker_doc("failed", steps, expected, missing)
    if not steps:
        doc["counts"]["note"] = ("no steps were recorded — "
                                 "the marker summarised "
                                 "nothing")
    failure.write_text(json.dumps(doc, indent=1) + "\n")
    return 1


def verify(directory, expected_outputs=()):
    """Consumer side. Returns a list of errors (empty =
    the batch's completion is truthful and current).

    Re-derives everything: the marker must be the JSON
    document finalize() writes, its steps must all be ok,
    its counts must agree with its step list, no failure
    marker may sit beside it, and every expected output
    (the caller's, plus the ones the marker itself names)
    must exist now."""
    d = Path(directory)
    errors = []
    failure = d / FAILURE_NAME
    if failure.is_file():
        try:
            fdoc = json.loads(failure.read_text())
            names = [s.get("name", "?")
                     for s in fdoc.get("steps", [])
                     if not s.get("ok")]
            errors.append(
                f"{d}: a FAILURES marker is present — the "
                f"batch finished with failures (failed "
                f"steps: {', '.join(names) or 'none recorded'}; "
                f"missing outputs: "
                f"{', '.join(fdoc.get('missing_outputs', [])) or 'none'})")
        except (ValueError, OSError):
            errors.append(f"{d}: a FAILURES marker is "
                          f"present and unreadable")
    success = d / SUCCESS_NAME
    if not success.is_file():
        errors.append(f"{d}: no {SUCCESS_NAME} — the batch "
                      f"has not recorded a complete run")
        return errors
    try:
        doc = json.loads(success.read_text())
    except (ValueError, OSError):
        errors.append(f"{d}: {SUCCESS_NAME} is not the JSON "
                      f"completion marker — a bare or foreign "
                      f"file at the marker path proves nothing "
                      f"(FRICTION 257)")
        return errors
    if doc.get("kind") != KIND or doc.get("status") != "complete":
        errors.append(f"{d}: {SUCCESS_NAME} does not record "
                      f"a complete run (kind/status: "
                      f"{doc.get('kind')!r}/{doc.get('status')!r})")
        return errors
    steps = doc.get("steps")
    if not isinstance(steps, list) or not steps:
        errors.append(f"{d}: the completion marker records "
                      f"no steps — it summarised nothing")
        return errors
    bad = [s.get("name", "?") for s in steps if not s.get("ok")]
    if bad:
        errors.append(f"{d}: the completion marker itself "
                      f"records failed steps: {', '.join(bad)}")
    counts = doc.get("counts") or {}
    if (counts.get("steps") != len(steps)
            or counts.get("ok") != sum(1 for s in steps
                                       if s.get("ok"))
            or counts.get("failed") != len(bad)):
        errors.append(f"{d}: the completion marker's counts "
                      f"disagree with its own step list")
    named = [Path(p) for p in doc.get("expected_outputs", [])]
    for p in list(expected_outputs) + named:
        if not Path(p).is_file():
            errors.append(f"{d}: expected output {p} named "
                          f"by the completion record is "
                          f"missing now")
    return errors


def _parse_step(text):
    name, eq, rest = text.partition("=")
    if not eq or not name:
        raise SystemExit(f"completion_marker: bad --step "
                         f"{text!r} (want name=ok or "
                         f"name=fail[:detail])")
    if rest == "ok":
        return {"name": name, "ok": True, "detail": ""}
    if rest == "fail" or rest.startswith("fail:"):
        return {"name": name, "ok": False,
                "detail": rest[5:] if rest.startswith("fail:")
                else ""}
    raise SystemExit(f"completion_marker: bad --step "
                     f"{text!r} (want name=ok or "
                     f"name=fail[:detail])")


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("finalize")
    f.add_argument("--dir", required=True)
    f.add_argument("--step", action="append", default=[],
                   help="name=ok or name=fail[:detail]; "
                        "repeat per unit of work")
    f.add_argument("--expect", action="append", default=[],
                   help="an output file that must exist; "
                        "repeat per expected output")
    v = sub.add_parser("verify")
    v.add_argument("--dir", required=True)
    v.add_argument("--expect", action="append", default=[])
    args = ap.parse_args(argv)
    if args.cmd == "finalize":
        steps = [_parse_step(s) for s in args.step]
        rc = finalize(args.dir, steps, args.expect)
        doc = json.loads((Path(args.dir)
                          / (SUCCESS_NAME if rc == 0
                             else FAILURE_NAME)).read_text())
        c = doc["counts"]
        print(f"completion marker: {doc['status']} — "
              f"{c['ok']}/{c['steps']} steps ok, "
              f"{len(doc['missing_outputs'])} missing "
              f"output(s); marker at "
              f"{Path(args.dir) / (SUCCESS_NAME if rc == 0 else FAILURE_NAME)}")
        return rc
    errors = verify(args.dir, args.expect)
    for e in errors:
        print(f"FAIL {e}")
    print(f"completion verify: {'FAIL' if errors else 'PASS'} "
          f"({args.dir})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
