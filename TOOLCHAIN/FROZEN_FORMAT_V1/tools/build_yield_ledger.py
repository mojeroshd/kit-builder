#!/usr/bin/env python3
"""WS2 yield-ledger builder (lean-contract migration,
2026-12-10).

Reconciles the append-only preflight run records written by
still_preflight.py (one JSON object per line in
preflight-runs.jsonl files) into docs/ledger/yield-ledger.md:
per check, per episode — verdict counts, real exposures,
critical-path minutes, and catches.

The ledger's rules (the migration's hard condition: no
retirement or demotion lands without a completed row):

- A catch counts ONLY when a human confirmed it in the
  confirmations file (--confirmations: a JSON list of
  {"run_id": ..., "check": ..., "catch": true|false}).
  An unconfirmed FAIL is reported as an unconfirmed FAIL,
  never as a catch. Editing content to please a checker is
  not a catch; a knowingly shipped defect is not evidence
  of miscalibration either — both judgements are the human
  confirmation's, not this script's.
- An exposure is a PRODUCTION run in which the check
  actually judged content: verdict PASS or FAIL.
  INCOMPLETE and NOT_APPLICABLE verdicts are recorded but
  are not exposures; replay runs are never exposures and
  are reported in their own section.
- Minutes are critical-path minutes: the sum of the check's
  measured seconds over the episode's production runs. If
  any production run that carries a verdict for the check
  lacks timing, the minutes render as "unknown" — missing
  data is unknown, never 0.
- A row's evidence is "complete" only when its exposures
  and minutes are both known. Claim/licence checks are
  exempt from the five-episode retirement rule; the ledger
  reports their rows the same way regardless.

Usage:
  python3 tools/build_yield_ledger.py \
      --records PACKET_DIR [MORE_PATHS...] \
      [--confirmations CONFIRMATIONS.json] \
      --out docs/ledger/yield-ledger.md

--records accepts run-log files and directories (searched
recursively for preflight-runs.jsonl).
"""
import argparse
import json
import sys
from pathlib import Path

RUN_LOG_NAME = "preflight-runs.jsonl"
VERDICTS = ("PASS", "FAIL", "INCOMPLETE", "NOT_APPLICABLE")
# The preflight's layer order (still_preflight.RUN_LAYERS);
# checks outside it sort after, alphabetically.
CHECK_ORDER = [
    "input_gate", "asr_binding", "face_stage", "validator",
    "layout", "layout_540p", "geometry", "word_sync",
    "assembly", "window_gates", "chart_plate_margin",
    "spec_parity", "stills_pack", "band_fit", "face_overlap",
    "zoom_framing", "endcard", "audio_denylist",
]
UNKNOWN = "unknown"


def load_records(paths):
    """Read every preflight_run line from the given files /
    directories. Returns (records, skipped_lines)."""
    files = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            files += sorted(p.rglob(RUN_LOG_NAME))
        elif p.is_file():
            files.append(p)
        else:
            raise SystemExit(
                f"build_yield_ledger: no such path: {p}")
    records, skipped = [], 0
    for f in files:
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                doc = json.loads(line)
            except ValueError:
                skipped += 1
                continue
            if not isinstance(doc, dict) \
                    or doc.get("kind") != "preflight_run":
                skipped += 1
                continue
            records.append(doc)
    records.sort(key=lambda r: r.get("started") or "")
    return records, skipped


def load_confirmations(path):
    """{(run_id, check): bool} from the confirmations file;
    empty when no file is given. A confirmation is a human's
    judgement that a FAIL was (true) or was not (false) a
    real catch — the only route by which a catch counts."""
    if not path:
        return {}
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    out = {}
    for row in doc:
        out[(row["run_id"], row["check"])] = bool(row["catch"])
    return out


def _episode_key(record):
    ep = record.get("episode")
    return ep if isinstance(ep, int) else None


def aggregate(records, confirmations):
    """Per (episode, check) tallies, split by source.

    Returns {episode: {check: row}} for production runs and
    the same shape for replay runs (verdict counts only).
    A row: {verdicts: {v: n}, runs: n, exposures: n,
    minutes: float|None, confirmed_catches: n,
    unconfirmed_fails: n}."""
    prod, replay = {}, {}
    for rec in records:
        ep = _episode_key(rec)
        target = replay if rec.get("source") == "replay" \
            else prod
        checks = rec.get("checks") or {}
        for name, entry in checks.items():
            row = target.setdefault(ep, {}).setdefault(name, {
                "verdicts": {v: 0 for v in VERDICTS},
                "other_verdicts": {},
                "runs": 0, "exposures": 0,
                "seconds": 0.0, "timed": 0, "judged": 0,
                "confirmed_catches": 0, "unconfirmed_fails": 0,
            })
            verdict = (entry or {}).get("verdict")
            row["runs"] += 1
            if verdict in VERDICTS:
                row["verdicts"][verdict] += 1
            else:
                row["other_verdicts"][verdict] = \
                    row["other_verdicts"].get(verdict, 0) + 1
            if verdict in ("PASS", "FAIL"):
                row["exposures"] += 1
                row["judged"] += 1
                seconds = (entry or {}).get("seconds")
                if isinstance(seconds, (int, float)):
                    row["seconds"] += float(seconds)
                    row["timed"] += 1
                if verdict == "FAIL" and target is prod:
                    key = (rec.get("run_id"), name)
                    if confirmations.get(key) is True:
                        row["confirmed_catches"] += 1
                    else:
                        row["unconfirmed_fails"] += 1
    for table in (prod, replay):
        for checks in table.values():
            for row in checks.values():
                # Minutes are known only when EVERY judged
                # production run carried timing; a partial sum
                # would understate, so it renders unknown.
                row["minutes"] = (
                    round(row["seconds"] / 60.0, 2)
                    if row["judged"] and row["timed"]
                    == row["judged"] else None)
    return prod, replay


def _check_sort(name):
    return (CHECK_ORDER.index(name) if name in CHECK_ORDER
            else len(CHECK_ORDER), name)


def _episode_sort(ep):
    return (ep is None, ep if ep is not None else 0)


def _minutes_cell(row):
    return UNKNOWN if row["minutes"] is None \
        else f"{row['minutes']:.2f}"


def _evidence_cell(row):
    return "complete" if row["minutes"] is not None \
        and row["exposures"] else "incomplete"


def render(prod, replay, n_records, n_skipped):
    lines = [
        "# Yield ledger",
        "",
        "Generated by `TOOLCHAIN/FROZEN_FORMAT_V1/tools/"
        "build_yield_ledger.py` (WS2, 2026-12-10) from the "
        "append-only preflight run records "
        "(`preflight-runs.jsonl`). Do not edit by hand — "
        "regenerate.",
        "",
        f"Run records reconciled: {n_records} "
        f"(skipped lines: {n_skipped}).",
        "",
        "Rules: a catch counts only when a human confirmed "
        "it in the confirmations file — an unconfirmed FAIL "
        "is listed as unconfirmed, never as a catch, and "
        "editing content to please a checker is not a catch. "
        "Exposures count production runs where the check "
        "judged content (verdict PASS or FAIL); INCOMPLETE "
        "and NOT_APPLICABLE are recorded but are not "
        "exposures. Minutes are critical-path minutes over "
        "production runs; missing timing renders as "
        "\"unknown\", never 0. A row's evidence is complete "
        "only when exposures and minutes are both known — no "
        "retirement or demotion may land on an incomplete "
        "row (claim/licence checks are exempt from the "
        "five-episode rule).",
        "",
    ]
    if not prod and not replay:
        lines += ["No run records yet: every cell is "
                  "unknown, not zero.", ""]
    for ep in sorted(prod, key=_episode_sort):
        title = (f"Episode {ep}" if ep is not None
                 else "Episode unknown")
        lines += [f"## {title} — production", "",
                  "| Check | Runs | PASS | FAIL | INCOMPLETE "
                  "| NOT_APPLICABLE | Exposures | Minutes "
                  "| Confirmed catches | Unconfirmed FAILs "
                  "| Evidence |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for name in sorted(prod[ep], key=_check_sort):
            row = prod[ep][name]
            v = row["verdicts"]
            lines.append(
                f"| {name} | {row['runs']} | {v['PASS']} "
                f"| {v['FAIL']} | {v['INCOMPLETE']} "
                f"| {v['NOT_APPLICABLE']} | {row['exposures']} "
                f"| {_minutes_cell(row)} "
                f"| {row['confirmed_catches']} "
                f"| {row['unconfirmed_fails']} "
                f"| {_evidence_cell(row)} |")
        lines.append("")
    for ep in sorted(replay, key=_episode_sort):
        title = (f"Episode {ep}" if ep is not None
                 else "Episode unknown")
        lines += [f"## {title} — replay (not counted above)",
                  "",
                  "| Check | Runs | PASS | FAIL | INCOMPLETE "
                  "| NOT_APPLICABLE |",
                  "|---|---|---|---|---|---|"]
        for name in sorted(replay[ep], key=_check_sort):
            row = replay[ep][name]
            v = row["verdicts"]
            lines.append(
                f"| {name} | {row['runs']} | {v['PASS']} "
                f"| {v['FAIL']} | {v['INCOMPLETE']} "
                f"| {v['NOT_APPLICABLE']} |")
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", nargs="+", required=True,
                    help="run-log files and/or directories "
                         "searched recursively for "
                         + RUN_LOG_NAME)
    ap.add_argument("--confirmations", default=None,
                    help="JSON list of human catch judgements: "
                         "[{\"run_id\": ..., \"check\": ..., "
                         "\"catch\": true|false}]")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    records, skipped = load_records(a.records)
    confirmations = load_confirmations(a.confirmations)
    prod, replay = aggregate(records, confirmations)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(prod, replay, len(records), skipped),
                   encoding="utf-8")
    print(f"yield ledger -> {out} ({len(records)} run "
          f"record(s), {skipped} skipped line(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
