#!/usr/bin/env python3
"""Render the prose ruling document from a run record's
machine-readable gate outcomes (programme item (b)).

The ruling document is a RENDERING, never the source:
the source is the run record itself — its gate_outcomes
entries, the releases bound into them, and the
``gate_outcome_classes`` table the apply tool recorded
at landing. This tool reads a (post-adjudication) run
record and writes the markdown a human reads: one
section per class (its key, root cause, register ids and
every covered check with the original FAIL detail quoted
from the record), then any individually released checks,
then the checks still standing at FAIL.

Usage:
  render_gate_ruling.py --run-record RUN_RECORD.json
      --out RULING.md [--title "..."]
"""
import argparse
import json
from pathlib import Path


def render(record, title=None):
    lines = [f"# {title or 'Gate ruling'}", ""]
    outcomes = [e for e in record.get("gate_outcomes", [])
                if isinstance(e, dict)]
    by_id = {}
    for e in outcomes:
        by_id[(e.get("gate"), e.get("check_id"))] = e
    classes = [c for c in
               record.get("gate_outcome_classes", [])
               if isinstance(c, dict)]
    class_of = {}
    for c in classes:
        for cid in c.get("covers") or []:
            class_of[(c.get("gate"), cid)] = c
    if classes:
        lines += ["## Released by class", ""]
        for c in classes:
            lines.append(
                f"### {c.get('class_key')} "
                f"(registers: "
                f"{', '.join(c.get('register_ids') or [])})")
            lines.append("")
            lines.append(f"Root cause: {c.get('root_cause')}")
            lines.append("")
            for cid in c.get("covers") or []:
                e = by_id.get((c.get("gate"), cid), {})
                lines.append(
                    f"- `{c.get('gate')}:{cid}` — "
                    f"original outcome "
                    f"{e.get('original_outcome', 'FAIL')}: "
                    f"{e.get('detail', '')}")
            lines.append("")
    singles = [e for e in outcomes
               if e.get("outcome") == "released_by_ruling"
               and (e.get("gate"), e.get("check_id"))
               not in class_of]
    if singles:
        lines += ["## Released individually", ""]
        for e in singles:
            rel = e.get("release") or {}
            lines.append(
                f"- `{e.get('gate')}:{e.get('check_id')}` "
                f"(register {rel.get('register_id')}): "
                f"{rel.get('root_cause', '')} — original "
                f"detail: {e.get('detail', '')}")
        lines.append("")
    standing = [e for e in outcomes
                if e.get("outcome") == "FAIL"]
    lines += ["## Still standing at FAIL", ""]
    if standing:
        for e in standing:
            lines.append(
                f"- `{e.get('gate')}:{e.get('check_id')}` "
                f"— {e.get('detail', '')}")
    else:
        lines.append("None.")
    lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-record", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title")
    args = ap.parse_args()
    record = json.loads(
        Path(args.run_record).read_text(encoding="utf-8"))
    Path(args.out).write_text(
        render(record, args.title), encoding="utf-8")
    print(f"ruling rendered -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
