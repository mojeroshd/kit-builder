"""EndCard gate (root fix, 2026-12-04): the episode's
closing NEXT card judged against two records the episode
did not write — the series catalogue of what is already
published and the production queue of what comes next.

ROOT CAUSE (owner catches): E11's EndCard teased the Panic
of 1907, which was already Episode 3; the defect was
flagged in writing during E12's topic prep and STILL
recurred in E14, whose card again read "THE PANIC OF 1907"
when the next unproduced topic was the Bank Holiday of
1933. Every existing check compared the card against the
episode's own design outputs, so a wrong promise passed
every gate. A lesson written as prose did not stop the
recurrence; this gate fails closed instead.

THE CHECK, per titled EndCard in the shotlist (template
"EndCard", props.card carrying a non-empty title):
  (a) ALREADY_PUBLISHED: the card title must NOT match any
      published episode's topic or recorded alias in
      docs/series-catalogue.json.
  (b) NOT_NEXT_IN_QUEUE: the card title must EQUAL the
      card_title of the queue's head — the next unproduced
      topic — in the same catalogue.
Both comparisons use normalise() (case, punctuation and a
leading "THE" are not identity). The two sources are
independent by construction: the card literal comes from
the episode's shotlist; the truth comes from the series
catalogue, which the episode's topic stage maintains (see
the catalogue's own "maintenance" field and
docs/STAGE_RULES.md, topic stage).

FAIL CLOSED: a titled card with a missing or unreadable
catalogue is INCOMPLETE, never a pass. An EndCard with no
card (or no title) makes no promise and is recorded
NO_CARD — not a violation, so lab and fixture preflights
without a series card stay green. ONE EXCEPTION (root-fix
batch 2, item 5, 2026-12-04): in a shotlist that declares
its episode identity — a real episode packet — an EndCard
shot with an empty title FAILS in the preflight layer
(run_endcard_layer): the series format's closing card is
the promise this gate exists to judge, and an untitled
card would pass it unjudged.
"""

import json
import re
from pathlib import Path


class CatalogueError(Exception):
    """The series catalogue is missing or malformed — the
    check cannot run, which is INCOMPLETE, never a pass."""


def normalise(text):
    """Identity for titles: upper-case, punctuation to
    spaces, whitespace collapsed, one leading THE dropped.
    'THE PANIC OF 1907', 'Panic of 1907' and 'the panic of
    1907.' are the same title."""
    s = re.sub(r"[^A-Z0-9]+", " ", str(text).upper())
    s = " ".join(s.split())
    if s.startswith("THE "):
        s = s[4:]
    return s


def load_catalogue(path):
    p = Path(path)
    if not p.is_file():
        raise CatalogueError(
            f"series catalogue not found at {p} — a titled "
            f"EndCard cannot be certified without it")
    try:
        doc = json.loads(p.read_text())
    except (OSError, ValueError) as exc:
        raise CatalogueError(
            f"series catalogue at {p} is unreadable: {exc}")
    if not isinstance(doc, dict) \
            or not isinstance(doc.get("published"), list) \
            or not isinstance(doc.get("queue"), list):
        raise CatalogueError(
            f"series catalogue at {p} must carry 'published' "
            f"and 'queue' lists")
    return doc


def assess_card(title, catalogue):
    """Judge one card title against the catalogue. Returns
    {state: PASS/FAIL/INCOMPLETE, violations,
    matched_published, expected_title}."""
    violations = []
    matched = None
    want = normalise(title)
    for entry in catalogue["published"]:
        names = [entry.get("topic")] + \
            list(entry.get("aliases") or [])
        if any(n and normalise(n) == want for n in names):
            matched = entry.get("n")
            violations.append("ALREADY_PUBLISHED")
            break
    queue = catalogue["queue"]
    if not queue:
        return {"state": "INCOMPLETE", "violations": violations,
                "matched_published": matched,
                "expected_title": None,
                "reason": "catalogue queue is empty — no next "
                          "topic exists to promise"}
    head = queue[0]
    expected = head.get("card_title") or head.get("topic")
    if not head.get("card_title"):
        return {"state": "INCOMPLETE", "violations": violations,
                "matched_published": matched,
                "expected_title": expected,
                "reason": "queue head carries no card_title — "
                          "the catalogue is incomplete"}
    if normalise(expected) != want:
        violations.append("NOT_NEXT_IN_QUEUE")
    return {"state": "FAIL" if violations else "PASS",
            "violations": violations,
            "matched_published": matched,
            "expected_title": expected, "reason": None}


def find_endcards(shotlist):
    """The shotlist's EndCard shots: [{shot_id, title}] for
    cards carrying a title, plus a count of untitled ones."""
    titled, untitled = [], 0
    for shot in shotlist.get("shots", []):
        if shot.get("template") != "EndCard":
            continue
        card = (shot.get("props") or {}).get("card") or {}
        title = card.get("title")
        if title and str(title).strip():
            titled.append({"shot_id": shot.get("shot_id"),
                           "title": str(title)})
        else:
            untitled += 1
    return titled, untitled
