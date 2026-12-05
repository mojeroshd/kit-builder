#!/usr/bin/env python3
"""The named-FAIL adjudication path — shared vocabulary and
validation (v2.12 item 6 remainder; شورا synthesis item 6).

WHY THIS EXISTS. A checker can be wrong: E12's Gate-5 run
record carries fourteen highlight FAILs and five
doc_zoom_centre FAILs that were PROVEN false positives (the
oracle borrowed the next shot's first frame; the centre
test judged honest pans by the push-in rule). Before this
path, releasing such a FAIL meant hand-editing around the
seal — the E11/E12 pattern — with the ruling living in a
loose markdown file. The path makes the release a coded,
hash-bound object instead:

* ONLY a proven checker false positive may be released —
  never a genuine defect, never a hash-gate or signature
  failure (the final_gates gate and any check naming a
  hash/signature binding are unreleasable by construction).
* Each release binds: the named check (gate + check_id),
  the checker version (the checker file's SHA-256), the
  film hash, the shot, hashed evidence files, the root
  cause, and a hashed regression case.
* The release lives INSIDE the signed run record: the
  entry's outcome becomes ``released_by_ruling`` and the
  original FAIL stays visible (``original_outcome`` plus
  the untouched detail line).
* Applying a release auto-enters the exceptions register
  (adjudicate_run_record.py writes the row; the seal
  refuses a release whose row does not stand).
* Sign-off is complete only when EVERY seated شورا voice
  and the owner accepted.
* A release on a CONTROLLED metric — one carrying
  planted negative controls (CONTROLLED_METRICS) —
  additionally opens a checker-defect ticket at the same
  time; the ticket must be fixed before the NEXT episode
  seals its full render (the seal scans for open tickets
  from other episodes).
* A release expires at the fix or the episode's final
  package, whichever comes first; the recorded ``expires``
  date is the outer bound and the register row carries
  the same date.

This module is the ONE home of the release's shape rules:
the apply tool (adjudicate_run_record.py) and the seal
(episode_state.py, loaded through its frozen-tools path)
both validate through here, so the two sides cannot drift.

HARDENING (2026-12-03, red-team round on this path —
runtime/redteam-2026-12-03/proofs.md, constructions 1–5
all PROVEN against the first build). The first build
checked FORM, not truth: a fabricated release for a
genuine FAIL applied and sealed (self-declared sign-off
roster, shot never compared with the check, the film
itself accepted as evidence, 2099 expiry, a denylist that
let join_proof packet-identity FAILs through). The rules
below are the closures, each with a standing negative
test in adjudication_hardening_negative_tests.py:

1. ALLOWLIST: only (check_render, content metric) pairs
   in RELEASABLE_METRICS can be released — final_gates,
   join_proof, assembly, determinism, clean_compare and
   anything unlisted are unreleasable by construction.
2. The release's shot_id must EQUAL the shot embedded in
   its check_id.
3. gate→checker is a fixed map; the checker tool must be
   exactly the canonical file, and the seal re-reads that
   file and compares hashes.
4. Evidence may not be the film or the run record (by
   hash, checked by the callers); at least one evidence
   artifact must be a checker-produced artifact for the
   check; the regression case must name a test that
   exists in the repo's test suite (verified by
   verify_regression_case) and differ from the evidence.
5. Sign-off seats come from the authoritative roster
   (council_roster.json beside this module), never from
   the release itself; the register row's owner is the
   roster's owner seat.
6. Expiry is at most recorded_on + 90 days.
7. (Apply/seal side) tickets live only in the canonical
   checker-defects directory, and a non-open ticket must
   carry a hash-linked fix binding.
8. (Seal side) a legacy ADJUDICATED entry stands only
   with a release that passes this same validation.
9. (Seal side) full_render completeness requires a
   check_render entry binding the canonical checker's
   hash and the film hash.
10. The release binds a hash of the original FAIL
    entry's detail; the seal recomputes it.
"""
import hashlib
import json
import re
from datetime import date
from pathlib import Path

# Metrics whose checkers carry planted negative controls.
# Releasing one of these opens a checker-defect ticket:
# a check with passing controls that still false-failed
# is a proven checker defect, and the fix is owed before
# the next episode (synthesis item 6, Gemini's precision
# argument, proven by E12's oracle).
CONTROLLED_METRICS = frozenset({"highlight", "doc_zoom_centre"})

# HARDENING fix 1 — the ALLOWLIST. A release may name ONLY
# a check_render content metric from this set (the metrics
# check_render.derive_check_id can mint for content
# checks). Every other (gate, metric) pair — final_gates,
# join_proof (packet-identity, seams, chunk-contract,
# parameter-sets), assembly, determinism_check,
# clean_compare, any future gate — is unreleasable by
# construction: there is no denylist left to slip past.
RELEASABLE_METRICS = frozenset({
    "black_screen", "centre_content", "credit_endstate",
    "doc_zoom_centre", "docpage_content_floor", "highlight",
    "map_registration", "map_visibility", "photo_motion",
    "pixel_probe", "plate_content", "plate_foreign_text",
    "plate_hug", "plate_lead", "shot_set",
    "text_completeness",
})

# HARDENING fix 3 — the fixed gate→checker map. A release
# for a gate must name exactly this checker file (a bare
# filename, resolved inside the tools directory by the
# callers); absolute paths, "..", and other tools refuse.
GATE_CHECKER = {"check_render": "check_render.py"}

# HARDENING fix 6 — a release lives at most this long.
MAX_EXPIRY_DAYS = 90

RELEASED_OUTCOME = "released_by_ruling"

_HEX64 = re.compile(r"[0-9a-f]{64}")

_ROSTER_PATH = Path(__file__).resolve().parent \
    / "council_roster.json"
_ROSTER = None


def load_roster():
    """The authoritative شورا roster (council_roster.json
    beside this module): the standing seats and the owner
    seat's name. Returns None when the roster cannot be
    read — callers fail closed on None, because a release
    judged against a self-declared roster is the exact
    hole construction 1 proved."""
    global _ROSTER
    if _ROSTER is None:
        try:
            doc = json.loads(_ROSTER_PATH.read_text(
                encoding="utf-8"))
            seats = doc.get("seats")
            owner = doc.get("owner")
            if isinstance(seats, list) and seats \
                    and all(isinstance(s, str) and s
                            for s in seats) \
                    and isinstance(owner, str) and owner:
                _ROSTER = {"seats": list(seats),
                           "owner": owner}
        except (OSError, ValueError):
            _ROSTER = None
    return _ROSTER


def roster_owner():
    roster = load_roster()
    return roster["owner"] if roster else None


def metric_of(check_id):
    """The metric a check_id names — its last colon
    segment ('D:E13_20:highlight' -> 'highlight')."""
    if not isinstance(check_id, str):
        return ""
    return check_id.rsplit(":", 1)[-1]


def shot_of(check_id):
    """The shot a check_id names — its middle segment
    ('D:E13_20:highlight' -> 'E13_20'); None when the id
    does not carry the <section>:<shot>:<metric> shape."""
    if not isinstance(check_id, str):
        return None
    parts = check_id.split(":")
    if len(parts) != 3 or not parts[1]:
        return None
    return parts[1]


def is_controlled(check_id):
    return metric_of(check_id) in CONTROLLED_METRICS


def check_name(release):
    """The release's canonical check name, 'gate:check_id'
    — the register row's rule string and the ticket's
    check string both use it."""
    return f"{release.get('gate')}:{release.get('check_id')}"


def detail_hash(detail):
    """HARDENING fix 10 — the hash a release binds for the
    original FAIL entry's detail line. The detail is the
    recorder's own text; binding its hash means a post-hoc
    edit of the detail (before re-signing) breaks the
    seal's recomputation."""
    return hashlib.sha256(
        (detail or "").encode("utf-8")).hexdigest()


def is_checker_artifact_name(name, shot_id):
    """HARDENING fix 4 — whether a file NAME marks it as a
    checker-produced artifact for this check: the checker's
    own outcomes file, the band-off reference segments the
    checker consumed, or a frame capture named for the
    shot. A bare packet file (the film, a regression blob)
    is not checker evidence."""
    if not isinstance(name, str) or not name:
        return False
    base = name.rsplit("/", 1)[-1]
    if base in ("check_render-outcomes.json",
                "band-off-segments.json"):
        return True
    if shot_id and shot_id in base and any(
            tok in base for tok in
            ("frame", "band-off", "band_off", "bandoff")):
        return True
    return False


# ---------------------------------------------------------------
# Programme item (b) — gate_outcomes CLASSES. A class entry
# discharges every instance of one failure class in a run
# record (E12's fourteen highlight FAILs were ONE oracle
# defect, not fourteen rulings): the adjudication record
# carries one ``gate_outcomes`` class entry — {class_key,
# gate, metric, covers, root_cause, checker, checker_run,
# film_sha256, evidence, regression_case, seated_voices,
# sign_off, recorded_on, expires} — and the apply tool
# expands it into ordinary per-instance releases, each of
# which then travels the ENTIRE existing pipeline above
# (validation, reproduction, register row, ticket). The
# class is a authoring convenience with a hash binding,
# never a second, weaker path: every hardening rule that
# binds an instance release binds the class's instances
# identically, and the seal additionally requires each
# class-carrying release to match the class entry the
# apply tool recorded in the run record itself
# (``gate_outcome_classes``), hash included.

_CLASS_SLUG = re.compile(r"[a-z0-9][a-z0-9-]*")

# The fields that DEFINE a class — the class hash binds
# exactly these (authored fields only; the apply-generated
# register ids live in the record's class entry, outside
# the hash, and are bound to the release by id instead).
CLASS_DEFINING_FIELDS = (
    "class_key", "gate", "metric", "covers", "root_cause",
    "checker", "checker_run", "film_sha256", "evidence",
    "regression_case", "seated_voices", "sign_off",
    "recorded_on", "expires",
)


def class_key(gate, metric, slug):
    return f"{gate}:{metric}:{slug}"


def class_definition(source):
    """The defining fields of a class, taken from a class
    entry OR from one of its instance releases (a release
    carries the class's fields plus class_covers — the
    resolved cover list — so the seal can recompute the
    hash from the release alone). ``covers`` is sorted:
    cover order is presentation, not identity."""
    out = {}
    for field in CLASS_DEFINING_FIELDS:
        if field == "covers":
            covers = source.get("covers")
            if covers is None:
                covers = source.get("class_covers")
            out["covers"] = sorted(covers) \
                if isinstance(covers, list) else covers
        elif field == "metric":
            metric = source.get("metric")
            if metric is None:
                metric = metric_of(source.get("check_id"))
            out["metric"] = metric
        else:
            out[field] = source.get(field)
    return out


def class_sha256(source):
    """The hash binding a class entry to its instance
    releases: canonical JSON of the defining fields."""
    blob = json.dumps(class_definition(source),
                      sort_keys=True,
                      separators=(",", ":"),
                      ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def validate_class_entry(entry, *, film_sha256,
                         roster=None):
    """Structural validation of one gate_outcomes class
    entry. The class-level mirror of validate_release:
    the shared fields are judged ONCE here, and every
    per-instance binding (the check's own shot, the
    checker-artifact-per-shot rule, reproduction) is
    judged again by the apply tool when the class is
    expanded into instance releases through the existing
    pipeline. Returns a list of problems; empty means the
    class is well-formed."""
    problems = []
    if not isinstance(entry, dict):
        return ["the class entry is not an object"]
    gate = entry.get("gate")
    metric = entry.get("metric")
    key = entry.get("class_key")
    if not isinstance(gate, str) or not gate:
        problems.append("the class names no gate")
    if not isinstance(metric, str) or not metric:
        problems.append("the class names no metric")
    if isinstance(gate, str) and isinstance(metric, str):
        if gate not in GATE_CHECKER \
                or metric not in RELEASABLE_METRICS:
            problems.append(
                f"class {gate}:{metric} is not on the "
                f"releasable allowlist — only check_render "
                f"content metrics can be released, per "
                f"class as per instance (v2.12 item 6 "
                f"hardening, fix 1)")
        prefix = f"{gate}:{metric}:"
        slug = key[len(prefix):] \
            if isinstance(key, str) \
            and key.startswith(prefix) else None
        if slug is None or not _CLASS_SLUG.fullmatch(slug):
            problems.append(
                "the class_key is not "
                "'<gate>:<metric>:<slug>' for its own gate "
                "and metric, with a lowercase slug")
    covers = entry.get("covers")
    if covers is not None:
        if not isinstance(covers, list) or not covers \
                or not all(isinstance(c, str) for c in covers) \
                or len(set(covers)) != len(covers):
            problems.append(
                "the class's covers is not a non-empty "
                "list of unique check_ids (omit covers to "
                "cover every FAIL of the class in the "
                "record)")
        else:
            for cid in covers:
                if metric_of(cid) != metric \
                        or shot_of(cid) is None:
                    problems.append(
                        f"the class covers {cid}, which is "
                        f"not a <section>:<shot>:{metric} "
                        f"check of this class")
                    break
    checker = entry.get("checker")
    if not isinstance(checker, dict) \
            or not isinstance(checker.get("tool"), str) \
            or not checker.get("tool") \
            or not _is_hex64(checker.get("sha256")):
        problems.append(
            "the class does not bind the checker version "
            "(checker: {tool, sha256})")
    elif isinstance(gate, str) and gate in GATE_CHECKER \
            and checker.get("tool") != GATE_CHECKER[gate]:
        problems.append(
            f"the class names checker "
            f"{checker.get('tool')!r} — gate {gate} is "
            f"checked only by {GATE_CHECKER[gate]} "
            f"(v2.12 item 6 hardening, fix 3)")
    if not _is_hex64(entry.get("film_sha256")):
        problems.append("the class names no film SHA-256")
    elif film_sha256 is not None \
            and entry.get("film_sha256") != film_sha256:
        problems.append(
            "the class's film hash does not match the "
            "film it would release")
    if not isinstance(entry.get("checker_run"), dict) \
            or not isinstance(
                entry["checker_run"].get("shotlist"), str) \
            or not isinstance(
                entry["checker_run"].get("manifest"), str):
        problems.append(
            "the class names no checker_run inputs "
            "(shotlist + manifest inside the packet) — "
            "without them the covered FAILs cannot be "
            "reproduced (v2.12 item 6 hardening, fix 13)")
    evidence = entry.get("evidence")
    if not isinstance(evidence, list) or not evidence \
            or not all(_binding_ok(b) for b in evidence):
        problems.append(
            "the class binds no hashed evidence "
            "(evidence: [{artifact, sha256}, ...])")
    else:
        for b in evidence:
            base = b["artifact"].rsplit("/", 1)[-1]
            if base in ("final.mp4", "run-record.json"):
                problems.append(
                    "the class's evidence names the film "
                    "or the run record itself (v2.12 item "
                    "6 hardening, fix 4)")
                break
        covered_shots = [shot_of(c) for c in covers] \
            if isinstance(covers, list) else []
        if not any(is_checker_artifact_name(
                b["artifact"], shot)
                for b in evidence
                for shot in (covered_shots or [None])):
            problems.append(
                "no class evidence artifact is a "
                "checker-produced artifact (the checker's "
                "outcomes file or the band-off reference "
                "map serves every covered shot; a frame "
                "capture must name a covered shot) "
                "(v2.12 item 6 hardening, fix 4)")
    root_cause = entry.get("root_cause")
    if not isinstance(root_cause, str) \
            or not root_cause.strip():
        problems.append("the class states no root cause")
    elif "|" in root_cause or "\n" in root_cause:
        problems.append(
            "the class's root cause carries a '|' or a "
            "newline — it cannot be rendered in the "
            "register table")
    regression = entry.get("regression_case")
    if not _binding_ok(regression):
        problems.append(
            "the class binds no hashed regression case "
            "(regression_case: {artifact, sha256})")
    else:
        if "::" not in regression["artifact"]:
            problems.append(
                "the class's regression case names no "
                "test — its artifact must be '<test "
                "file>::<test name>' (v2.12 item 6 "
                "hardening, fix 4)")
        if isinstance(evidence, list) and any(
                isinstance(b, dict)
                and (b.get("sha256") == regression["sha256"]
                     or b.get("artifact")
                     == regression["artifact"])
                for b in evidence):
            problems.append(
                "the class's regression case is one of "
                "its evidence artifacts (v2.12 item 6 "
                "hardening, fix 4)")
    probe = {"seated_voices": entry.get("seated_voices"),
             "sign_off": entry.get("sign_off")}
    if not sign_off_complete(probe, roster=roster):
        problems.append(
            "the class's sign-off is incomplete — the "
            "seated voices must be exactly the council "
            "roster (council_roster.json), every seat and "
            "the owner ACCEPTing (v2.12 item 6 hardening, "
            "fixes 5/15)")
    rec_day = _parse_day(entry.get("recorded_on")) \
        if isinstance(entry.get("recorded_on"), str) \
        else None
    exp_day = _parse_day(entry.get("expires")) \
        if isinstance(entry.get("expires"), str) else None
    if rec_day is None:
        problems.append(
            "the class carries no parseable recorded_on")
    if exp_day is None:
        problems.append(
            "the class carries no parseable expires — a "
            "class without an expiry does not stand")
    if rec_day is not None and exp_day is not None:
        if exp_day <= rec_day:
            problems.append(
                "the class expires on or before its "
                "recorded_on — it never stood")
        elif (exp_day - rec_day).days > MAX_EXPIRY_DAYS:
            problems.append(
                f"the class expires "
                f"{(exp_day - rec_day).days} days after "
                f"recorded_on — a release lives at most "
                f"{MAX_EXPIRY_DAYS} days (v2.12 item 6 "
                f"hardening, fix 6)")
    return problems


def sign_off_complete(release, roster=None):
    """HARDENING fix 5 — sign-off is complete only when
    the seated voices are EXACTLY the authoritative
    roster's seats (none invented, none missing), every
    rostered seat ACCEPTed, and the owner ACCEPTed. The
    release's own seat list is never the authority.
    HARDENING fix 15: the roster may be supplied by the
    caller — the seal passes the roster as of the
    record's git commit, never the current disk state;
    the validity floor is the owner PLUS at least two
    rostered voices ACCEPT (implied here by the stricter
    full-roster rule kept from fix 5)."""
    if roster is None:
        roster = load_roster()
    if roster is None:
        return False
    voices = release.get("seated_voices")
    sign_off = release.get("sign_off")
    if not isinstance(voices, list) \
            or not all(isinstance(v, str) for v in voices) \
            or sorted(voices) != sorted(roster["seats"]):
        return False
    if not isinstance(sign_off, dict):
        return False
    if sign_off.get("owner") != "ACCEPT":
        return False
    verdicts = sign_off.get("voices")
    if not isinstance(verdicts, dict):
        return False
    return all(verdicts.get(v) == "ACCEPT"
               for v in roster["seats"])


def _is_hex64(value):
    return isinstance(value, str) \
        and _HEX64.fullmatch(value) is not None


def _binding_ok(binding):
    return isinstance(binding, dict) \
        and isinstance(binding.get("artifact"), str) \
        and bool(binding.get("artifact")) \
        and _is_hex64(binding.get("sha256"))


def _parse_day(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except (ValueError, TypeError):
        return None


def verify_named_test(binding, repo_root, what):
    """A '<repo-relative test file>::<test name>' binding,
    hash-bound: the file must exist under ``repo_root``,
    hash to the bound sha256, and contain the test name.
    ``what`` names the binding in messages ('regression
    case', 'ticket fix'). Returns problems (empty =
    stands). One authority for fix 4 (a release's
    regression case) and fix 16 (a ticket's closure)."""
    if not _binding_ok(binding):
        return [f"the {what} binds no hashed test "
                f"({{artifact, sha256}})"]
    artifact = binding["artifact"]
    if "::" not in artifact:
        return [f"the {what} names no test — its artifact "
                f"must be '<test file>::<test name>'"]
    rel, _sep, test_name = artifact.partition("::")
    if not rel or not test_name.strip():
        return [f"the {what}'s artifact does not name a "
                f"test file and a test name"]
    parts = Path(rel).parts
    if Path(rel).is_absolute() or ".." in parts \
            or not rel.endswith(".py"):
        return [f"the {what}'s test file is not a "
                f"repo-relative Python path"]
    try:
        root = Path(repo_root).resolve()
        target = (root / rel).resolve()
        if not target.is_relative_to(root) \
                or not target.is_file():
            return [f"the {what}'s test file does not "
                    f"exist in the repo"]
        raw = target.read_bytes()
    except OSError:
        return [f"the {what}'s test file cannot be read"]
    if hashlib.sha256(raw).hexdigest() != binding["sha256"]:
        return [f"the {what}'s test file does not hash "
                f"to the bound sha256"]
    if test_name.strip() not in raw.decode(
            "utf-8", errors="replace"):
        return [f"the named test does not appear in the "
                f"{what}'s test file"]
    return []


def verify_regression_case(release, repo_root):
    """HARDENING fix 4 — the regression case must be a
    NAMED TEST in the repo's test suite, not any packet
    file. Returns a list of problems (empty = stands).
    Shared by the apply tool and the seal so the two
    sides cannot drift."""
    binding = release.get("regression_case") \
        if isinstance(release, dict) else None
    return verify_named_test(binding, repo_root,
                             "regression case")


def verify_ticket_fix(ticket, repo_root):
    """HARDENING fix 16 — a non-open ticket closes only
    by a fix binding naming a regression test that
    exists in the suite (the same named-test binding as
    a release's regression case); a binding pointing at
    an unrelated commit or file alone does not close
    it. CI running the suite green is the execution
    proof. Returns problems (empty = closed)."""
    fix = ticket.get("fix") if isinstance(ticket, dict) \
        else None
    return verify_named_test(fix, repo_root, "ticket fix")


def validate_release(release, *, film_sha256,
                     require_bindings=False, roster=None):
    """Structural validation of one release object.

    ``film_sha256`` is the hash the release must name —
    the run record's final_gates file hash at apply time,
    the sealed deliverable hash at seal time; a mismatch
    is a rejection, never a warning. ``require_bindings``
    (the seal side) additionally requires the apply-time
    bindings: the register id, the detail hash (fix 10),
    and the checker-defect ticket binding when the metric
    is controlled. The filesystem checks (evidence present
    by hash and not the film/record itself, checker
    version current, regression test present, register
    row standing) belong to the callers, which own the
    paths. Returns a list of problems; empty means the
    release is well-formed.
    """
    problems = []
    if not isinstance(release, dict):
        return ["the release is not an object"]
    gate = release.get("gate")
    check_id = release.get("check_id")
    if not isinstance(gate, str) or not gate:
        problems.append("the release names no gate")
    if not isinstance(check_id, str) or not check_id:
        problems.append("the release names no check_id")
    # HARDENING fix 1 — the allowlist replaces the
    # denylist: only a listed check_render content metric
    # can be released at all.
    if isinstance(gate, str) and isinstance(check_id, str):
        if gate not in GATE_CHECKER \
                or metric_of(check_id) not in RELEASABLE_METRICS:
            problems.append(
                f"check {gate}:{check_id} is not on the "
                f"releasable allowlist — only check_render "
                f"content metrics can be released; hash, "
                f"join, assembly and signature checks never "
                f"can (v2.12 item 6 hardening, fix 1)")
    checker = release.get("checker")
    if not isinstance(checker, dict) \
            or not isinstance(checker.get("tool"), str) \
            or not checker.get("tool") \
            or not _is_hex64(checker.get("sha256")):
        problems.append(
            "the release does not bind the checker version "
            "(checker: {tool, sha256})")
    elif isinstance(gate, str) and gate in GATE_CHECKER \
            and checker.get("tool") != GATE_CHECKER[gate]:
        # HARDENING fix 3 — the checker is the fixed map's
        # file, named exactly; any other string (another
        # tool, an absolute path, a traversal) refuses.
        problems.append(
            f"the release names checker "
            f"{checker.get('tool')!r} — gate {gate} is "
            f"checked only by {GATE_CHECKER[gate]} "
            f"(v2.12 item 6 hardening, fix 3)")
    if not _is_hex64(release.get("film_sha256")):
        problems.append("the release names no film SHA-256")
    elif film_sha256 is not None \
            and release.get("film_sha256") != film_sha256:
        problems.append(
            "the release's film hash does not match the "
            "film it would release")
    # HARDENING fix 2 — the shot is the check's own shot.
    shot_id = release.get("shot_id")
    if not isinstance(shot_id, str) or not shot_id:
        problems.append("the release names no shot")
    elif isinstance(check_id, str):
        want_shot = shot_of(check_id)
        if want_shot is None:
            problems.append(
                "the check_id does not carry the "
                "<section>:<shot>:<metric> shape, so its "
                "shot cannot be bound")
        elif shot_id != want_shot:
            problems.append(
                f"the release's shot {shot_id} is not the "
                f"shot its check names ({want_shot}) — a "
                f"release binds its own check's shot "
                f"(v2.12 item 6 hardening, fix 2)")
    evidence = release.get("evidence")
    if not isinstance(evidence, list) or not evidence \
            or not all(_binding_ok(b) for b in evidence):
        problems.append(
            "the release binds no hashed evidence "
            "(evidence: [{artifact, sha256}, ...])")
    else:
        # HARDENING fix 4 — evidence relevance, structural
        # half: the film / run record by NAME refuse here;
        # by HASH the callers refuse. At least one artifact
        # must be a checker-produced artifact for the shot.
        for b in evidence:
            base = b["artifact"].rsplit("/", 1)[-1]
            if base in ("final.mp4", "run-record.json"):
                problems.append(
                    "the evidence names the film or the run "
                    "record itself — a check's evidence is "
                    "the checker's own artifacts, never the "
                    "deliverable it judged (v2.12 item 6 "
                    "hardening, fix 4)")
                break
        if not any(is_checker_artifact_name(
                b["artifact"], shot_id if isinstance(
                    shot_id, str) else None)
                for b in evidence):
            problems.append(
                "no evidence artifact is a checker-produced "
                "artifact for this check (a frame capture, "
                "the band-off reference, or the checker's "
                "outcomes file) (v2.12 item 6 hardening, "
                "fix 4)")
    if not isinstance(release.get("root_cause"), str) \
            or not release.get("root_cause").strip():
        problems.append("the release states no root cause")
    regression = release.get("regression_case")
    if not _binding_ok(regression):
        problems.append(
            "the release binds no hashed regression case "
            "(regression_case: {artifact, sha256})")
    else:
        if "::" not in regression["artifact"]:
            problems.append(
                "the regression case names no test — its "
                "artifact must be '<test file>::<test name>' "
                "(v2.12 item 6 hardening, fix 4)")
        if isinstance(evidence, list) and any(
                isinstance(b, dict)
                and (b.get("sha256") == regression["sha256"]
                     or b.get("artifact")
                     == regression["artifact"])
                for b in evidence):
            problems.append(
                "the regression case is one of the evidence "
                "artifacts — the case that proves the fix "
                "cannot be the evidence it is judged from "
                "(v2.12 item 6 hardening, fix 4)")
    if not sign_off_complete(release, roster=roster):
        problems.append(
            "the sign-off is incomplete — the seated "
            "voices must be exactly the council roster "
            "(council_roster.json), every seat and the "
            "owner ACCEPTing (v2.12 item 6 hardening, "
            "fixes 5/15)")
    recorded = release.get("recorded_on")
    expires = release.get("expires")
    rec_day = _parse_day(recorded) \
        if isinstance(recorded, str) else None
    exp_day = _parse_day(expires) \
        if isinstance(expires, str) else None
    if rec_day is None:
        problems.append(
            "the release carries no parseable recorded_on")
    if exp_day is None:
        problems.append(
            "the release carries no parseable expires — a "
            "release without an expiry does not stand")
    if rec_day is not None and exp_day is not None:
        # HARDENING fix 6 — the 90-day outer bound.
        if exp_day <= rec_day:
            problems.append(
                "the release expires on or before its "
                "recorded_on — it never stood")
        elif (exp_day - rec_day).days > MAX_EXPIRY_DAYS:
            problems.append(
                f"the release expires {(exp_day - rec_day).days} "
                f"days after recorded_on — a release lives "
                f"at most {MAX_EXPIRY_DAYS} days (v2.12 "
                f"item 6 hardening, fix 6)")
    if require_bindings:
        if not _is_hex64(release.get("detail_sha256")):
            problems.append(
                "the release binds no hash of the original "
                "FAIL entry's detail (detail_sha256) — the "
                "detail it released cannot be proven "
                "untouched (v2.12 item 6 hardening, fix 10)")
        if not isinstance(release.get("register_id"), str) \
                or not release.get("register_id"):
            problems.append(
                "the release carries no register_id — it "
                "was never entered in the exceptions "
                "register")
        if is_controlled(check_id) and not _binding_ok(
                release.get("checker_defect_ticket")):
            problems.append(
                "the release is on a controlled metric "
                "but binds no checker-defect ticket — "
                "adjudicating a check with passing "
                "negative controls opens the ticket at "
                "the same time (v2.12 item 6)")
    return problems
