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
"""
import re

# Metrics whose checkers carry planted negative controls.
# Releasing one of these opens a checker-defect ticket:
# a check with passing controls that still false-failed
# is a proven checker defect, and the fix is owed before
# the next episode (synthesis item 6, Gemini's precision
# argument, proven by E12's oracle).
CONTROLLED_METRICS = frozenset({"highlight", "doc_zoom_centre"})

# Gates that can never be released: final_gates IS the
# hash gate (its entries bind the deliverable and spec
# hashes); a release there would release the film itself.
NEVER_RELEASE_GATES = frozenset({"final_gates"})

# A check naming a hash or signature binding is a
# hash-gate/signature failure by another name — never
# releasable, whatever gate reported it.
_NEVER_RELEASE_TOKENS = ("signature", "sha256")

RELEASED_OUTCOME = "released_by_ruling"

_HEX64 = re.compile(r"[0-9a-f]{64}")


def metric_of(check_id):
    """The metric a check_id names — its last colon
    segment ('D:E13_20:highlight' -> 'highlight')."""
    if not isinstance(check_id, str):
        return ""
    return check_id.rsplit(":", 1)[-1]


def is_controlled(check_id):
    return metric_of(check_id) in CONTROLLED_METRICS


def check_name(release):
    """The release's canonical check name, 'gate:check_id'
    — the register row's rule string and the ticket's
    check string both use it."""
    return f"{release.get('gate')}:{release.get('check_id')}"


def sign_off_complete(release):
    """Every seated voice AND the owner accepted. A
    missing voice, a missing seat list, or any verdict
    other than ACCEPT is incomplete — the release does
    not stand."""
    voices = release.get("seated_voices")
    sign_off = release.get("sign_off")
    if not isinstance(voices, list) or not voices \
            or not all(isinstance(v, str) and v for v in voices):
        return False
    if not isinstance(sign_off, dict):
        return False
    if sign_off.get("owner") != "ACCEPT":
        return False
    verdicts = sign_off.get("voices")
    if not isinstance(verdicts, dict):
        return False
    return all(verdicts.get(v) == "ACCEPT" for v in voices)


def _is_hex64(value):
    return isinstance(value, str) \
        and _HEX64.fullmatch(value) is not None


def _binding_ok(binding):
    return isinstance(binding, dict) \
        and isinstance(binding.get("artifact"), str) \
        and bool(binding.get("artifact")) \
        and _is_hex64(binding.get("sha256"))


def validate_release(release, *, film_sha256,
                     require_bindings=False):
    """Structural validation of one release object.

    ``film_sha256`` is the hash the release must name —
    the run record's final_gates file hash at apply time,
    the sealed deliverable hash at seal time; a mismatch
    is a rejection, never a warning. ``require_bindings``
    (the seal side) additionally requires the apply-time
    bindings: the register id, and the checker-defect
    ticket binding when the metric is controlled. The
    filesystem checks (evidence present by hash, checker
    version current, register row standing) belong to the
    callers, which own the paths. Returns a list of
    problems; empty means the release is well-formed.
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
    if isinstance(gate, str) and gate in NEVER_RELEASE_GATES:
        problems.append(
            f"gate {gate} can never be released — it is the "
            f"hash gate itself (v2.12 item 6)")
    if isinstance(check_id, str) and any(
            tok in check_id.lower()
            for tok in _NEVER_RELEASE_TOKENS):
        problems.append(
            f"check {check_id} names a hash/signature "
            f"binding — such failures can never be released "
            f"(v2.12 item 6)")
    checker = release.get("checker")
    if not isinstance(checker, dict) \
            or not isinstance(checker.get("tool"), str) \
            or not checker.get("tool") \
            or not _is_hex64(checker.get("sha256")):
        problems.append(
            "the release does not bind the checker version "
            "(checker: {tool, sha256})")
    if not _is_hex64(release.get("film_sha256")):
        problems.append("the release names no film SHA-256")
    elif film_sha256 is not None \
            and release.get("film_sha256") != film_sha256:
        problems.append(
            "the release's film hash does not match the "
            "film it would release")
    if not isinstance(release.get("shot_id"), str) \
            or not release.get("shot_id"):
        problems.append("the release names no shot")
    evidence = release.get("evidence")
    if not isinstance(evidence, list) or not evidence \
            or not all(_binding_ok(b) for b in evidence):
        problems.append(
            "the release binds no hashed evidence "
            "(evidence: [{artifact, sha256}, ...])")
    if not isinstance(release.get("root_cause"), str) \
            or not release.get("root_cause").strip():
        problems.append("the release states no root cause")
    if not _binding_ok(release.get("regression_case")):
        problems.append(
            "the release binds no hashed regression case "
            "(regression_case: {artifact, sha256})")
    if not sign_off_complete(release):
        problems.append(
            "the sign-off is incomplete — every seated "
            "voice and the owner must ACCEPT (v2.12 item 6)")
    recorded = release.get("recorded_on")
    expires = release.get("expires")
    if not isinstance(recorded, str) or not recorded:
        problems.append("the release carries no recorded_on")
    if not isinstance(expires, str) or not expires:
        problems.append(
            "the release carries no expires — a release "
            "without an expiry does not stand")
    if require_bindings:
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
