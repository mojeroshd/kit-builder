#!/usr/bin/env python3
"""Apply a named-FAIL adjudication to a signed run record
(v2.12 item 6 remainder; شورا synthesis item 6).

Usage:
  adjudicate_run_record.py --run-record RUN_RECORD.json
      --adjudication ADJUDICATION.json --packet PACKET_DIR
      --episode-record EPISODE_STATE.json
      [--register REGISTER.json] [--stage-rules STAGE_RULES.md]
      [--ticket-dir DIR]

The adjudication record names the releases:

  {"episode": "E13",
   "releases": [{"gate": "check_render",
                 "check_id": "D:E13_20:highlight",
                 "checker": {"tool": "check_render.py",
                             "sha256": "<checker file hash>"},
                 "film_sha256": "<final_gates file hash>",
                 "shot_id": "E13_20",
                 "evidence": [{"artifact": "frame.png",
                               "sha256": "..."}],
                 "root_cause": "...",
                 "regression_case": {"artifact": "...",
                                     "sha256": "..."},
                 "seated_voices": ["Xingchi", "Duck", ...],
                 "sign_off": {"owner": "ACCEPT",
                              "voices": {"Xingchi": "ACCEPT",
                                         ...}},
                 "recorded_on": "2026-12-04",
                 "expires": "2027-03-04"}]}

For each release this tool verifies, IN ORDER, before
writing anything: the run record's seal signature; the
named entry exists with outcome FAIL; the release is
well-formed and releasable (adjudication.validate_release
— final_gates and hash/signature checks can never be
released); the checker version named is the checker file
as it stands NOW (a changed checker refuses — the ruling
was made about a specific checker's behaviour); the film
hash equals the run record's final_gates file hash; the
evidence and regression case are present in the packet BY
HASH (the hash is the trust, never the name); the
sign-off is complete; the release is unexpired.

Only when EVERY release validates does anything land:
a checker-defect ticket per controlled-metric release
(docs/ledger/checker-defects/), the exceptions-register
rows (JSON + the STAGE_RULES.md table, written from one
string so the two cannot drift), and finally the run
record itself — each released entry's outcome becomes
``released_by_ruling`` with the original FAIL preserved
(``original_outcome`` + the untouched detail) and the
full release bound in — re-signed LAST, because the
signature covers the mutation.

ORDERING RULE: apply the adjudication BEFORE the
full-render record binds the run record's hash — the
re-signed record has new bytes, and a binding taken
earlier would name a record that no longer exists.
"""
import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import adjudication  # noqa: E402
import render_chunks  # noqa: E402
import seal_key  # noqa: E402

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parents[2]


def find_in_packet_by_hash(packet, want_sha):
    """Locate a packet file by content hash — the seal's
    own semantics (episode_state._find_packet_file_by_hash):
    recursive, extension-free, and never following a
    candidate out of the packet."""
    try:
        root = Path(packet).resolve()
        candidates = sorted(p for p in root.rglob("*")
                            if p.is_file())
    except OSError:
        return None
    for p in candidates:
        try:
            if not p.resolve().is_relative_to(root):
                continue
            if hashlib.sha256(p.read_bytes()).hexdigest() \
                    == want_sha:
                return p
        except OSError:
            continue
    return None


def _parse_day(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def _smallest_free(prefix, taken):
    n = 1
    while f"{prefix}{n}" in taken:
        n += 1
    return f"{prefix}{n}"


def append_stage_rules_row(stage_rules_path, row):
    """Append one row to the Exceptions register table in
    STAGE_RULES.md, after the table's last row. The row is
    rendered from the same values as the JSON row so the
    docs-match test sees one truth."""
    lines = stage_rules_path.read_text(
        encoding="utf-8").splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith("| ID | Rule | Path | Reason |"):
            start = i
            break
    if start is None:
        raise SystemExit(
            f"{stage_rules_path}: the Exceptions register "
            f"table was not found — refusing to guess where "
            f"the row belongs")
    last = start
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("|"):
            last = i
        else:
            break
    rendered = (f"| {row['id']} | {row['rule']} | "
                f"{row['path']} | {row['reason']} | "
                f"{row['owner']} | {row['expires']} |")
    lines.insert(last + 1, rendered)
    stage_rules_path.write_text(
        "\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-record", required=True)
    ap.add_argument("--adjudication", required=True)
    ap.add_argument("--packet", required=True,
                    help="the episode packet directory — "
                         "evidence and regression files are "
                         "found in it by hash")
    ap.add_argument("--episode-record", required=True,
                    help="the episode-state.json the register "
                         "rows will name")
    ap.add_argument("--register",
                    default=str(REPO_ROOT / "docs"
                                / "exceptions-register.json"))
    ap.add_argument("--stage-rules",
                    default=str(REPO_ROOT / "docs"
                                / "STAGE_RULES.md"))
    ap.add_argument("--ticket-dir",
                    default=str(REPO_ROOT / "docs" / "ledger"
                                / "checker-defects"))
    args = ap.parse_args()

    run_record_path = Path(args.run_record)
    record = json.loads(run_record_path.read_text())
    # The signature is verified FIRST (the B17-1 order):
    # an unsigned or tampered record is refused before
    # any of its content is read.
    ok, why = seal_key.verify_record(record)
    if not ok:
        raise SystemExit(
            f"the run record fails seal signature "
            f"verification — {why}; an adjudication never "
            f"lands on an unverified record")
    adj = json.loads(Path(args.adjudication).read_text())
    episode = adj.get("episode")
    releases = adj.get("releases")
    if not isinstance(episode, str) or not episode \
            or not isinstance(releases, list) or not releases:
        raise SystemExit(
            "the adjudication record must carry an episode "
            "and a non-empty releases list")
    fg = [e for e in record.get("gate_outcomes", [])
          if isinstance(e, dict)
          and e.get("gate") == "final_gates"
          and e.get("check_id") == "final_gates:final"]
    if len(fg) != 1:
        raise SystemExit(
            "the run record carries no unique "
            "final_gates:final entry — the film hash a "
            "release must bind cannot be read from it")
    film_sha = fg[0].get("file_sha256")

    register_path = Path(args.register)
    register = json.loads(register_path.read_text())
    rows = register.get("exceptions")
    if not isinstance(rows, list):
        raise SystemExit("the exceptions register holds no "
                         "exceptions list")
    root = register_path.resolve().parents[1]
    try:
        record_relpath = Path(
            args.episode_record).resolve().relative_to(
                root).as_posix()
    except ValueError:
        raise SystemExit(
            "the episode record is not inside the register's "
            "repository — its register-relative path cannot "
            "be named")

    ticket_dir = Path(args.ticket_dir)
    taken_register = {r.get("id") for r in rows
                      if isinstance(r, dict)}
    taken_tickets = set()
    if ticket_dir.is_dir():
        taken_tickets = {p.stem for p in
                         ticket_dir.glob("*.json")}

    # ---- validate EVERYTHING before writing anything ----
    prepared = []
    seen = set()
    today = date.today()
    for release in releases:
        name = adjudication.check_name(release) \
            if isinstance(release, dict) else "?"
        problems = adjudication.validate_release(
            release, film_sha256=film_sha)
        if problems:
            raise SystemExit(f"release {name}: "
                             + "; ".join(problems))
        key = (release["gate"], release["check_id"])
        if key in seen:
            raise SystemExit(
                f"release {name}: the same check is "
                f"released twice in one adjudication")
        seen.add(key)
        entries = [e for e in record.get("gate_outcomes", [])
                   if isinstance(e, dict)
                   and e.get("gate") == key[0]
                   and e.get("check_id") == key[1]]
        if len(entries) != 1:
            raise SystemExit(
                f"release {name}: the run record carries "
                f"{len(entries)} entries for this check, "
                f"not exactly one")
        entry = entries[0]
        if entry.get("outcome") != "FAIL":
            raise SystemExit(
                f"release {name}: the entry's outcome is "
                f"{entry.get('outcome')!r}, not FAIL — only "
                f"a FAIL can be released, and releasing X "
                f"never releases Y")
        # Checker version: the ruling was made about THIS
        # checker's behaviour; if the checker file has
        # changed since, the record must be re-issued
        # against the new version.
        checker_file = TOOLS_DIR / release["checker"]["tool"]
        if not checker_file.is_file() \
                or render_chunks.sha256_file(checker_file) \
                != release["checker"]["sha256"]:
            raise SystemExit(
                f"release {name}: the checker version it "
                f"names is not the checker file as it "
                f"stands now — re-issue the adjudication "
                f"against the current checker")
        for binding in list(release["evidence"]) \
                + [release["regression_case"]]:
            if find_in_packet_by_hash(
                    args.packet, binding["sha256"]) is None:
                raise SystemExit(
                    f"release {name}: the bound file "
                    f"{binding['artifact']} (sha256 "
                    f"{binding['sha256'][:12]}…) is not "
                    f"present in the packet by hash")
        expires = _parse_day(release["expires"])
        if expires is None or expires < today:
            raise SystemExit(
                f"release {name}: the release is expired "
                f"({release['expires']}) — an expired "
                f"release is rejected, never applied")
        root_cause = release["root_cause"]
        if "|" in root_cause or "\n" in root_cause:
            raise SystemExit(
                f"release {name}: the root cause carries a "
                f"'|' or a newline — it cannot be rendered "
                f"in the register table")
        prepared.append((release, entry))

    # ---- land: tickets, register rows, then the record ----
    landed = []
    for release, entry in prepared:
        register_id = _smallest_free(f"{episode}-ADJ",
                                     taken_register)
        taken_register.add(register_id)
        stored = dict(release)
        stored["register_id"] = register_id
        ticket_binding = None
        if adjudication.is_controlled(release["check_id"]):
            ticket_id = _smallest_free(f"{episode}-CD",
                                       taken_tickets)
            taken_tickets.add(ticket_id)
            ticket = {
                "id": ticket_id,
                "episode": episode,
                "episode_record": record_relpath,
                "check": adjudication.check_name(release),
                "checker": release["checker"],
                "root_cause": release["root_cause"],
                "regression_case": release["regression_case"],
                "register_id": register_id,
                "status": "open",
                "opened_on": release["recorded_on"],
            }
            ticket_dir.mkdir(parents=True, exist_ok=True)
            ticket_path = ticket_dir / f"{ticket_id}.json"
            ticket_bytes = (json.dumps(
                ticket, indent=1, sort_keys=True)
                + "\n").encode("utf-8")
            ticket_path.write_bytes(ticket_bytes)
            try:
                artifact = ticket_path.resolve().relative_to(
                    root).as_posix()
            except ValueError:
                artifact = str(ticket_path)
            ticket_binding = {
                "id": ticket_id,
                "artifact": artifact,
                "sha256": hashlib.sha256(
                    ticket_bytes).hexdigest(),
            }
        stored["checker_defect_ticket"] = ticket_binding
        row = {
            "id": register_id,
            "rule": adjudication.check_name(release),
            "path": record_relpath,
            "reason": (f"Checker false positive released "
                       f"by ruling ({register_id}): "
                       f"{release['root_cause']}"),
            "owner": "Nikita",
            "expires": release["expires"],
        }
        rows.append(row)
        append_stage_rules_row(Path(args.stage_rules), row)
        entry["original_outcome"] = "FAIL"
        entry["outcome"] = adjudication.RELEASED_OUTCOME
        entry["release"] = stored
        landed.append(register_id)
    # The register's own byte format: one compact line,
    # sorted keys, no trailing newline — matched so an
    # appended row diffs as an appended row.
    register_path.write_text(
        json.dumps(register, separators=(",", ":"),
                   sort_keys=True, ensure_ascii=False),
        encoding="utf-8")
    render_chunks._write_run_record(run_record_path, record)
    print(f"adjudication applied: {len(landed)} release(s) "
          f"({', '.join(landed)}); the run record is "
          f"re-signed with the releases inside it")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
