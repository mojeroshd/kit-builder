#!/usr/bin/env python3
"""FROZEN FORMAT — the shared check runner (v2.11, Class M1).

One runner-level implementation of the v2.11 status model
(BUILD-BRIEF-v3 §2) for every checker in the format: the
standalone tool mains, the still-preflight layers and the
episode-state seal core all speak this vocabulary, so a check
that cannot run can never again read as a pass in one tool
while reading as a failure in another.

The model:

  * A check returns (errors, items_checked) — or raises
    CannotRun. Zero items checked with no errors is NOT a
    pass: the check measured nothing, so its verdict is
    INCOMPLETE. An error list makes it FAIL. Errors plus a
    positive item count is still FAIL.
  * NOT_APPLICABLE is derived by the RUNNER from stage data,
    through the spec's `applies` predicate — never declared
    by a check or an author. A check whose function returns a
    result claiming NOT_APPLICABLE has that claim overridden
    to INCOMPLETE: applicability is the runner's derivation,
    not the check's opinion.
  * The seal verdict accepts PASS and data-derived
    NOT_APPLICABLE only. FAIL refuses (exit 1); INCOMPLETE
    refuses (exit 3 — distinct from FAIL so a caller can tell
    "the data is bad" from "the check did not run").

Tools with an established verdict channel of their own (the
validator's Violations.incomplete list, check_render's
per-section outcomes) conform by mapping onto these statuses
at their verdict boundary; the seal core consumes this module
directly through the INCOMPLETE marker helpers below — its
error lists are plain strings, so a cannot-run outcome rides
as a marker string the seal refuses exactly like a FAIL.

Exit codes: EXIT_OK = 0, EXIT_FAIL = 1, EXIT_INCOMPLETE = 3.
"""
from dataclasses import dataclass, field
from typing import Callable, Optional

PASS = "PASS"
FAIL = "FAIL"
INCOMPLETE = "INCOMPLETE"
NOT_APPLICABLE = "NOT_APPLICABLE"

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_INCOMPLETE = 3

INCOMPLETE_PREFIX = "INCOMPLETE: "


class CannotRun(Exception):
    """A check raises this when it cannot run at all — its
    evidence is missing or unreadable. The runner converts it
    to an INCOMPLETE result; it is never a crash and never a
    pass."""


@dataclass
class CheckResult:
    name: str
    status: str
    errors: list = field(default_factory=list)
    items_checked: int = 0
    notes: list = field(default_factory=list)


@dataclass
class CheckSpec:
    """One check. `fn(ctx)` returns (errors, items_checked),
    a CheckResult, or raises CannotRun. `applies(ctx)` — when
    given — is the ONLY source of NOT_APPLICABLE: it reads
    stage data and decides whether this check has anything to
    judge at this stage at all (a music-only stage has no
    word-sync to check; a packet with no photo assets has no
    faces to overlap)."""
    name: str
    fn: Callable
    applies: Optional[Callable] = None


def run_check(spec: CheckSpec, ctx) -> CheckResult:
    if spec.applies is not None and not spec.applies(ctx):
        return CheckResult(spec.name, NOT_APPLICABLE,
                           notes=["not applicable to this "
                                  "stage's data (runner-derived)"])
    try:
        out = spec.fn(ctx)
    except CannotRun as exc:
        return CheckResult(spec.name, INCOMPLETE,
                           notes=[f"check could not run: {exc}"])
    if isinstance(out, CheckResult):
        if out.status == NOT_APPLICABLE:
            return CheckResult(
                spec.name, INCOMPLETE,
                errors=list(out.errors),
                items_checked=out.items_checked,
                notes=list(out.notes) + [
                    "check declared its own NOT_APPLICABLE — "
                    "refused: applicability is derived by the "
                    "runner from stage data, never declared "
                    "(v2.11 status model)"])
        return out
    errors, items = out
    errors = list(errors or [])
    if errors:
        status = FAIL
    elif not items:
        status = INCOMPLETE
    else:
        status = PASS
    notes = []
    if status == INCOMPLETE:
        notes.append("check ran over zero items — nothing was "
                     "measured, so this is not a pass")
    return CheckResult(spec.name, status, errors=errors,
                       items_checked=int(items or 0), notes=notes)


def run_checks(specs, ctx):
    return [run_check(spec, ctx) for spec in specs]


@dataclass
class SealVerdict:
    accepted: bool
    exit_code: int
    refused: list = field(default_factory=list)


def seal_verdict(results) -> SealVerdict:
    """The seal rule: PASS and runner-derived NOT_APPLICABLE
    are accepted; FAIL and INCOMPLETE refuse. FAIL dominates
    the exit code (bad data outranks an unrun check)."""
    refused = [r for r in results
               if r.status in (FAIL, INCOMPLETE)]
    if any(r.status == FAIL for r in results):
        return SealVerdict(False, EXIT_FAIL, refused)
    if refused:
        return SealVerdict(False, EXIT_INCOMPLETE, refused)
    return SealVerdict(True, EXIT_OK, [])


# --- seal-core marker helpers -----------------------------------
# The episode-state seal core accumulates plain error strings.
# A cannot-run outcome rides the same list as a marker string;
# the seal refuses any list carrying one, exactly as it
# refuses a list carrying errors.

def incomplete_marker(reason: str) -> str:
    return INCOMPLETE_PREFIX + reason


def is_incomplete_marker(item) -> bool:
    return isinstance(item, str) and item.startswith(
        INCOMPLETE_PREFIX)


def contains_incomplete(errors) -> bool:
    return any(is_incomplete_marker(e) for e in errors)
