#!/usr/bin/env python3
"""Apply a named-FAIL adjudication to a signed run record
(v2.12 item 6 remainder; شورا synthesis item 6).

Usage:
  adjudicate_run_record.py --run-record RUN_RECORD.json
      --adjudication ADJUDICATION.json --packet PACKET_DIR
      --episode-record EPISODE_STATE.json
      [--register REGISTER.json] [--stage-rules STAGE_RULES.md]
      [--ticket-dir DIR]

Programme item (b): the adjudication record may instead
(or additionally) carry ``gate_outcomes`` CLASS entries —
one entry per failure class, with ``covers`` naming the
check_ids it discharges (omit ``covers`` to cover every
FAIL of the class in the record). Each class is validated
once (adjudication.validate_class_entry), expanded into
ordinary releases below, and recorded in the run record's
``gate_outcome_classes`` table with its register ids and
class hash; render_gate_ruling.py renders the prose
ruling FROM the record.

The adjudication record names the releases:

  {"episode": "E13",
   "releases": [{"gate": "check_render",
                 "check_id": "D:E13_20:highlight",
                 "checker": {"tool": "check_render.py",
                             "sha256": "<checker file hash>"},
                 "checker_run": {"shotlist": "...",
                                 "manifest": "..."},
                 "film_sha256": "<final_gates file hash>",
                 "shot_id": "E13_20",
                 "evidence": [{"artifact": "E13_20-frame.png",
                               "sha256": "..."}],
                 "root_cause": "...",
                 "regression_case": {
                     "artifact": "<test file>::<test name>",
                     "sha256": "<test file hash>"},
                 "seated_voices": [<every roster seat>],
                 "sign_off": {"owner": "ACCEPT",
                              "voices": {<every seat>:
                                         "ACCEPT"}},
                 "recorded_on": "2026-12-04",
                 "expires": "2027-03-04"}]}

Hardened 2026-12-03 (red-team constructions 1–5): the
releasable set is adjudication.py's allowlist; the shot
must be the check's own; the checker must be the fixed
map's canonical file; evidence must include a
checker-produced artifact and may not be the film or
this record; the regression case must name a repo test;
the seats must be exactly council_roster.json's roster;
expiry is at most recorded_on + 90 days; --ticket-dir
must resolve to the canonical checker-defects directory;
and the stored release binds the FAIL entry's detail
hash (detail_sha256).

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
import os
import subprocess
import sys
import tempfile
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
    releases = adj.get("releases") or []
    classes = adj.get("gate_outcomes") or []
    if not isinstance(episode, str) or not episode \
            or not isinstance(releases, list) \
            or not isinstance(classes, list) \
            or not (releases or classes):
        raise SystemExit(
            "the adjudication record must carry an episode "
            "and a non-empty releases list and/or "
            "gate_outcomes class list")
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

    # HARDENING fix 11 — the ticket's episode binding is
    # derived from --episode-record, and the first build
    # never checked it against the episode being
    # adjudicated (forward 3, construction 4-2): applying
    # episode A's release with episode B's record made
    # the ticket read as B's, and B's seal exempted it as
    # B's own. Now: the run record AND the episode record
    # must both live inside the packet being adjudicated
    # (B's record is never inside A's packet), and the
    # episode record's own episode slug must name the
    # adjudication's episode (the slug is the short id,
    # lowercased, optionally followed by '-<title>').
    packet_root = Path(args.packet).resolve()
    if not run_record_path.resolve().is_relative_to(
            packet_root):
        raise SystemExit(
            "the run record is not inside the packet — "
            "an adjudication binds one episode's packet, "
            "run record and episode record together "
            "(v2.12 item 6 hardening, fix 11)")
    episode_record_path = Path(args.episode_record).resolve()
    if not episode_record_path.is_relative_to(packet_root):
        raise SystemExit(
            "the --episode-record is not inside the "
            "packet — another episode's record would make "
            "the checker-defect ticket read as that "
            "episode's own at its seal (v2.12 item 6 "
            "hardening, fix 11)")
    try:
        ep_doc = json.loads(
            episode_record_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        ep_doc = None
    ep_slug = ep_doc.get("episode") if isinstance(
        ep_doc, dict) else None
    short = episode.lower()
    if not isinstance(ep_slug, str) or not ep_slug \
            or not (ep_slug.lower() == short
                    or ep_slug.lower().startswith(
                        short + "-")):
        raise SystemExit(
            "the --episode-record names episode "
            f"{ep_slug!r}, not the adjudication's "
            f"episode {episode!r} — the ticket it would "
            f"open must belong to the episode whose FAIL "
            f"is released (v2.12 item 6 hardening, fix 11)")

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
    # HARDENING fix 7 — a ticket the seal cannot see is a
    # hidden ticket (construction 4a wrote one to /tmp and
    # no later seal ever scanned it). The ticket directory
    # must be EXACTLY the canonical checker-defects
    # directory the seal scans — derived from the register
    # path, never from the caller.
    canonical_ticket_dir = (register_path.resolve().parent
                            / "ledger" / "checker-defects")
    if ticket_dir.resolve() != canonical_ticket_dir:
        raise SystemExit(
            "the --ticket-dir does not resolve to the "
            "canonical checker-defects directory the seal "
            "scans (" + str(canonical_ticket_dir) + ") — a "
            "ticket outside the scanned tree is a hidden "
            "ticket (v2.12 item 6 hardening, fix 7)")
    owner_name = adjudication.roster_owner()
    if owner_name is None:
        raise SystemExit(
            "the council roster (council_roster.json) "
            "cannot be read — no release can be judged "
            "against an authoritative roster")
    run_record_sha = hashlib.sha256(
        run_record_path.read_bytes()).hexdigest()
    taken_register = {r.get("id") for r in rows
                      if isinstance(r, dict)}
    taken_tickets = set()
    if ticket_dir.is_dir():
        taken_tickets = {p.stem for p in
                         ticket_dir.glob("*.json")}

    # ---- programme item (b): expand gate_outcomes classes
    # into instance releases. The class is validated ONCE
    # (adjudication.validate_class_entry), its cover set is
    # resolved against THIS record's FAIL entries, and each
    # covered check becomes an ordinary release that then
    # travels the entire per-instance pipeline below —
    # validation, checker-version, reproduction, evidence,
    # register, ticket. A same-class FAIL the class does
    # not cover is reported as still standing, never
    # silently left.
    class_meta = {}
    for centry in classes:
        ckey = centry.get("class_key") \
            if isinstance(centry, dict) else "?"
        problems = adjudication.validate_class_entry(
            centry, film_sha256=film_sha)
        if problems:
            raise SystemExit(f"class {ckey}: "
                             + "; ".join(problems))
        if ckey in class_meta:
            raise SystemExit(
                f"class {ckey}: the same class key is "
                f"declared twice in one adjudication")
        gate = centry["gate"]
        metric = centry["metric"]
        class_fails = [
            e for e in record.get("gate_outcomes", [])
            if isinstance(e, dict)
            and e.get("gate") == gate
            and adjudication.metric_of(e.get("check_id"))
            == metric
            and e.get("outcome") == "FAIL"]
        if centry.get("covers") is None:
            covered = [e["check_id"] for e in class_fails]
        else:
            covered = list(centry["covers"])
            by_id = {e["check_id"]: e for e in class_fails}
            for cid in covered:
                if cid not in by_id:
                    raise SystemExit(
                        f"class {ckey}: covers {cid}, "
                        f"which is not a FAIL entry of "
                        f"{gate}:{metric} in this record — "
                        f"a class discharges only FAILs "
                        f"that stand in the record")
            uncovered = [e["check_id"] for e in class_fails
                         if e["check_id"] not in covered]
            if uncovered:
                print(f"class {ckey}: {len(uncovered)} "
                      f"same-class FAIL(s) NOT covered and "
                      f"still standing: "
                      f"{', '.join(uncovered)}")
        if not covered:
            raise SystemExit(
                f"class {ckey}: it covers no FAIL entry "
                f"of {gate}:{metric} in this record — an "
                f"empty class discharges nothing")
        resolved = dict(centry)
        resolved["covers"] = covered
        digest = adjudication.class_sha256(resolved)
        class_meta[ckey] = {
            "class_key": ckey, "gate": gate,
            "metric": metric, "covers": covered,
            "root_cause": centry["root_cause"],
            "class_sha256": digest}
        for cid in covered:
            releases.append({
                "gate": gate, "check_id": cid,
                "checker": centry["checker"],
                "checker_run": centry["checker_run"],
                "film_sha256": centry["film_sha256"],
                "shot_id": adjudication.shot_of(cid),
                "evidence": centry["evidence"],
                "root_cause": centry["root_cause"],
                "regression_case":
                    centry["regression_case"],
                "seated_voices": centry["seated_voices"],
                "sign_off": centry["sign_off"],
                "recorded_on": centry["recorded_on"],
                "expires": centry["expires"],
                "class_key": ckey,
                "class_covers": covered,
                "class_sha256": digest})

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
        # against the new version. HARDENING fix 3: the
        # file must be the fixed map's canonical checker,
        # resolved inside the tools directory — another
        # tool, an absolute path or a traversal refuses
        # (construction 1c named seal_key.py and passed).
        checker_file = TOOLS_DIR / release["checker"]["tool"]
        canonical_checker = (
            TOOLS_DIR
            / adjudication.GATE_CHECKER[release["gate"]])
        if checker_file.resolve() != canonical_checker.resolve() \
                or not checker_file.is_file() \
                or render_chunks.sha256_file(checker_file) \
                != release["checker"]["sha256"]:
            raise SystemExit(
                f"release {name}: the checker version it "
                f"names is not the canonical checker file "
                f"as it stands now — re-issue the "
                f"adjudication against the current checker")
        # HARDENING fix 13 — reproduction: the canonical
        # checker is re-run NOW, scoped by the release's
        # own checker_run inputs (packet-relative paths
        # to the shotlist/manifest — and segments /
        # band-off map / spec when the check needs them),
        # and the released check must FAIL again in the
        # fresh outcomes. A fabricated FAIL entry (or a
        # fabricated checker) cannot reproduce: the entry
        # in the record is no longer taken on trust.
        cr = release.get("checker_run")
        if not isinstance(cr, dict) \
                or not isinstance(cr.get("shotlist"), str) \
                or not isinstance(cr.get("manifest"), str):
            raise SystemExit(
                f"release {name}: it names no checker_run "
                f"inputs (shotlist + manifest inside the "
                f"packet) — without them the FAIL cannot "
                f"be reproduced, and an unreproduced FAIL "
                f"is not released (v2.12 item 6 "
                f"hardening, fix 13)")
        cr_cmd = [sys.executable, str(canonical_checker)]
        for key, flag in (("shotlist", "--shotlist"),
                          ("manifest", "--manifest"),
                          ("segments", "--segments"),
                          ("band_off_segments",
                           "--band-off-segments"),
                          ("spec", "--spec")):
            if cr.get(key) is None:
                continue
            if not isinstance(cr[key], str):
                raise SystemExit(
                    f"release {name}: checker_run.{key} "
                    f"is not a packet-relative path")
            cpath = (packet_root / cr[key]).resolve()
            if not cpath.is_relative_to(packet_root) \
                    or not cpath.is_file():
                raise SystemExit(
                    f"release {name}: checker_run.{key} "
                    f"({cr[key]}) is not a file inside "
                    f"the packet")
            cr_cmd += [flag, str(cpath)]
        fd, tmp_out = tempfile.mkstemp(
            prefix="adjudication-repro-", suffix=".json")
        try:
            os.close(fd)
            cr_cmd += ["--outcomes-out", tmp_out]
            rr = subprocess.run(
                cr_cmd, capture_output=True, text=True,
                timeout=1200)
            try:
                outcomes = json.loads(
                    Path(tmp_out).read_text(
                        encoding="utf-8"))
            except (OSError, ValueError):
                outcomes = None
        finally:
            try:
                Path(tmp_out).unlink()
            except OSError:
                pass
        reproduced = isinstance(outcomes, dict) and any(
            isinstance(f, dict)
            and f.get("check_id") == release["check_id"]
            for f in outcomes.get("failures") or [])
        if not reproduced:
            raise SystemExit(
                f"release {name}: re-running the "
                f"canonical checker on the release's own "
                f"inputs does not reproduce this FAIL — "
                f"the entry is not the checker's verdict "
                f"on these inputs, and a fabricated FAIL "
                f"is not released (v2.12 item 6 "
                f"hardening, fix 13)")
        # HARDENING fix 4 — evidence relevance: an evidence
        # hash naming the film itself or this run record
        # proves nothing (construction 1 used the film for
        # both evidence and regression); and the file the
        # hash actually finds must, for at least one
        # binding, be a checker-produced artifact by name.
        found_checker_artifact = False
        for binding in release["evidence"]:
            if binding["sha256"] in (film_sha,
                                     run_record_sha):
                raise SystemExit(
                    f"release {name}: the evidence binds "
                    f"the film or the run record itself — "
                    f"a check's evidence is the checker's "
                    f"own artifacts (v2.12 item 6 "
                    f"hardening, fix 4)")
            found = find_in_packet_by_hash(
                args.packet, binding["sha256"])
            if found is None:
                raise SystemExit(
                    f"release {name}: the bound file "
                    f"{binding['artifact']} (sha256 "
                    f"{binding['sha256'][:12]}…) is not "
                    f"present in the packet by hash")
            if adjudication.is_checker_artifact_name(
                    found.name, release["shot_id"]):
                found_checker_artifact = True
        if not found_checker_artifact:
            raise SystemExit(
                f"release {name}: no evidence file in the "
                f"packet is a checker-produced artifact "
                f"for this check (v2.12 item 6 hardening, "
                f"fix 4)")
        # HARDENING fix 4 — the regression case is a named
        # test in the repo's suite, verified against the
        # repo (never a packet file).
        reg_problems = adjudication.verify_regression_case(
            release, REPO_ROOT)
        if reg_problems:
            raise SystemExit(f"release {name}: "
                             + "; ".join(reg_problems))
        # HARDENING fix 10 — bind the FAIL entry's detail
        # hash into the stored release; a release carrying
        # a different detail hash than the entry's refuses.
        computed_detail = adjudication.detail_hash(
            entry.get("detail"))
        if release.get("detail_sha256") is not None \
                and release["detail_sha256"] != computed_detail:
            raise SystemExit(
                f"release {name}: its detail_sha256 does "
                f"not match the FAIL entry's detail — the "
                f"release was not made about this entry's "
                f"own words (v2.12 item 6 hardening, fix 10)")
        prepared_detail = computed_detail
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
        prepared.append((release, entry, prepared_detail))

    # ---- land: tickets, register rows, then the record ----
    landed = []
    class_register_ids = {}
    for release, entry, detail_sha in prepared:
        register_id = _smallest_free(f"{episode}-ADJ",
                                     taken_register)
        taken_register.add(register_id)
        stored = dict(release)
        stored["register_id"] = register_id
        stored["detail_sha256"] = detail_sha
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
            # HARDENING fix 5 — the row's owner is the
            # roster's owner seat, never a hard-coded or
            # release-supplied name.
            "owner": owner_name,
            "expires": release["expires"],
        }
        rows.append(row)
        append_stage_rules_row(Path(args.stage_rules), row)
        entry["original_outcome"] = "FAIL"
        entry["outcome"] = adjudication.RELEASED_OUTCOME
        entry["release"] = stored
        landed.append(register_id)
        if release.get("class_key") in class_meta:
            class_register_ids.setdefault(
                release["class_key"], []).append(register_id)
    if class_meta:
        # The record's own class table — the seal requires
        # every class-carrying release to match an entry
        # here (programme item (b)); the prose ruling is
        # rendered FROM this table (render_gate_ruling.py),
        # never the other way round.
        table = record.get("gate_outcome_classes")
        if not isinstance(table, list):
            table = []
            record["gate_outcome_classes"] = table
        for ckey, meta in class_meta.items():
            row = dict(meta)
            row["register_ids"] = class_register_ids.get(
                ckey, [])
            table.append(row)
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
