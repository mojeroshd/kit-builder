"""EndCard gate (root fix, 2026-12-04; gate repair,
2026-12-04): the episode's closing NEXT card judged
against two records the episode did not write — the
series catalogue of what is already published and the
production queue of what comes next.

ROOT CAUSE (owner catches): E11's EndCard teased the Panic
of 1907, which was already Episode 3; the defect was
flagged in writing during E12's topic prep and STILL
recurred in E14, whose card again read "THE PANIC OF 1907"
when the next unproduced topic was the Bank Holiday of
1933. Every existing check compared the card against the
episode's own design outputs, so a wrong promise passed
every gate. A lesson written as prose did not stop the
recurrence; this gate fails closed instead.

THE CHECK. A card is any shot — ANY template — whose
props carry a `card` (gate repair E2: the scan once keyed
on template == "EndCard" only, so a NEXT card under any
other template name was never seen). A NEXT card (an
EndCard template, or a card whose kicker normalises to
"NEXT") is judged in full:
  (a) ALREADY_PUBLISHED: no card field — kicker, title or
      subline (gate repair E1: the subline was never read;
      a correct title over a poisoned subline passed) —
      may name a published episode's topic or alias.
  (b) NOT_NEXT_IN_QUEUE: the card title must EQUAL the
      card_title of the queue's head — the next unproduced
      topic — in docs/series-catalogue.json.
  (c) SELF_TEASE (gate repair E3): no NEXT-card field may
      name the in-production episode's own topic, which
      the catalogue records as `in_production` when the
      topic stage commits it — an unpopped queue head
      equal to the episode's own topic otherwise lets an
      episode tease itself and pass.
A non-NEXT card (a chapter card, a section card) makes no
next-promise, so only prong (a) applies to it, over all
its fields: naming an already-published episode on any
card is the defect shape wherever it sits. (E14_75's
PhotoCard subline names E14's OWN topic — unpublished,
in production — and passes: prong (a) is about published
topics, and the self-tease prong binds NEXT cards only.)

Comparisons use normalise() — case, punctuation and a
leading "THE" are not identity, and (gate repair E4)
diacritics are stripped and Cyrillic/Greek confusables
folded, so "Pánic" cannot split into "P NIC" and a
Cyrillic А cannot split "BANK" into "B NK". A value that
normalises to the EMPTY string (a punctuation-only title
or queue card_title) is INCOMPLETE, never a match — "!!!"
vs "???" once compared equal and passed. A value carrying
non-ASCII the folding cannot resolve is likewise
INCOMPLETE: the check refuses to guess what it cannot
read cleanly. The catalogue's entry shapes are validated
at load (gate repair E5): a malformed entry is a
CatalogueError — INCOMPLETE at the layer — never an
AttributeError crash mid-check.

The two sources are independent by construction: the card
literal comes from the episode's shotlist; the truth
comes from the series catalogue, which the episode's
topic stage maintains (see the catalogue's own
"maintenance" field and docs/STAGE_RULES.md, topic
stage). The preflight layer binds the catalogue's SHA-256
into its record, and for scene_sample entries dated on or
after 2026-12-05 the seal verifies that hash against the
canonical catalogue on main (episode_state,
ROOTFIX_BINDING_FROM) — a stale or substituted catalogue
file cannot silently stand in for the record (gate
repair E3).

FAIL CLOSED: a NEXT card with a missing or unreadable
catalogue is INCOMPLETE, never a pass. A card with no
text at all makes no promise and is recorded NO_CARD —
not a violation, so lab and fixture preflights without a
series card stay green. ONE EXCEPTION (root-fix
batch 2, item 5, 2026-12-04): in a shotlist that declares
its episode identity — a real episode packet — an EndCard
shot with an empty title FAILS in the preflight layer
(run_endcard_layer): the series format's closing card is
the promise this gate exists to judge, and an untitled
card would pass it unjudged.
"""

import json
import re
import unicodedata
from pathlib import Path


class CatalogueError(Exception):
    """The series catalogue is missing or malformed — the
    check cannot run, which is INCOMPLETE, never a pass."""


# Cyrillic / Greek letters that render identically (or
# near-identically) to Latin capitals. Folded AFTER
# upper-casing, so only the capital forms are needed.
_CONFUSABLES = {
    "А": "A", "В": "B", "Е": "E", "К": "K",
    "М": "M", "Н": "H", "О": "O", "Р": "P",
    "С": "C", "Т": "T", "Х": "X",
    "Α": "A", "Β": "B", "Ε": "E", "Η": "H",
    "Ι": "I", "Κ": "K", "Μ": "M", "Ν": "N",
    "Ο": "O", "Ρ": "P", "Τ": "T", "Χ": "X",
    "Ζ": "Z",
}


def _fold(text):
    """NFKD, combining marks stripped, confusables folded
    to Latin. Returns the folded string (not yet
    upper-cased or punctuation-normalised)."""
    s = unicodedata.normalize("NFKD", str(text))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return "".join(_CONFUSABLES.get(c, c) for c in s)


def _clean(text):
    """True iff every letter of the folded text is plain
    ASCII — the comparison can read the value exactly.
    A value with letters the folding cannot resolve
    (other scripts, ligatures) is not clean, and a check
    over it is INCOMPLETE rather than a guess."""
    return all((not c.isalpha()) or c.isascii()
               for c in _fold(text))


def normalise(text):
    """Identity for titles: diacritics stripped and
    confusables folded, upper-case, punctuation to
    spaces, whitespace collapsed, one leading THE dropped.
    'THE PANIC OF 1907', 'Panic of 1907' and 'the panic of
    1907.' are the same title; so are 'Pánic of 1907' and
    its Cyrillic-А homoglyph twin."""
    s = _fold(text).upper()
    s = re.sub(r"[^A-Z0-9]+", " ", s)
    s = " ".join(s.split())
    if s.startswith("THE "):
        s = s[4:]
    return s


def _validate_entry(entry, where, need_topic=True):
    if not isinstance(entry, dict):
        raise CatalogueError(
            f"series catalogue {where} entry is not an "
            f"object: {entry!r}")
    if need_topic and not isinstance(entry.get("topic"),
                                     str):
        raise CatalogueError(
            f"series catalogue {where} entry carries no "
            f"string 'topic': {entry!r}")
    aliases = entry.get("aliases")
    if aliases is not None and (
            not isinstance(aliases, list)
            or any(not isinstance(a, str) for a in aliases)):
        raise CatalogueError(
            f"series catalogue {where} entry 'aliases' "
            f"must be a list of strings: {entry!r}")
    card_title = entry.get("card_title")
    if card_title is not None \
            and not isinstance(card_title, str):
        raise CatalogueError(
            f"series catalogue {where} entry 'card_title' "
            f"must be a string: {entry!r}")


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
    # Gate repair E5: entry shapes are validated HERE, at
    # load, so a malformed entry (a null, a string, a
    # missing topic) is a CatalogueError — INCOMPLETE at
    # the layer — and can never crash assess_card.
    for entry in doc["published"]:
        _validate_entry(entry, "'published'")
    for entry in doc["queue"]:
        _validate_entry(entry, "'queue'")
    in_production = doc.get("in_production")
    if in_production is not None:
        _validate_entry(in_production, "'in_production'")
    return doc


def _published_names(catalogue):
    for entry in catalogue["published"]:
        yield entry, [entry.get("topic")] + \
            list(entry.get("aliases") or [])


def _mentions(field_norm, name_norm):
    """A normalised field MENTIONS a normalised topic
    name iff it equals it or carries it as a whole
    word-boundary phrase. Titles name their topic
    exactly, but a subline names one inside a sentence —
    "... The Panic of 1907 returns." — and gate repair
    E1's defect lived in exactly that embedding, so
    prong (a) matches mentions, not only equality."""
    return bool(name_norm) and (
        field_norm == name_norm
        or f" {name_norm} " in f" {field_norm} ")


def _name_forms(name):
    """The normalised forms a catalogue name is compared
    under (supplement S2): the name itself, and — when
    the year is an APPOSITIVE suffix ("Jekyll Island,
    1910") — the name with that year dropped. Published
    topics carry their year; card titles drop it
    ("JEKYLL ISLAND") — before this repair prong (a)
    matched nothing and only the queue prong ever fired.
    The stripped form also closes the day-after case:
    once the promised episode is itself published, its
    own NEXT card names a published topic under the
    stripped form. The strip is deliberately narrow: a
    year woven INTO the name ("Panic of 1907") is the
    name's identity, and stripping it would leave the
    fragment "PANIC OF", which mention-matches every
    other panic — the repair's own control (E14_75's
    subline, "THE PANIC OF 1893") caught exactly that.
    A topic whose short title reorders the year
    ("1907 Panic") carries it as a recorded alias in
    the catalogue instead, and flows through the same
    comparison."""
    forms = [normalise(name)]
    tail = str(name).rstrip()
    head, sep, year = tail.rpartition(",")
    if sep and year.strip().isdigit() \
            and len(year.strip()) == 4:
        stripped = normalise(head)
        if stripped and stripped not in forms:
            forms.append(stripped)
    return forms


def _raw_clean(text):
    """Supplement S8: the RAW text is clean — letters,
    digits and spaces only, once trimmed. Normalise
    strips punctuation, so "!!! THE BANK HOLIDAY ???"
    laundered into a queue match before this repair;
    a card (or queue head) whose printed text carries
    anything else is not readable exactly as printed
    and the check is INCOMPLETE."""
    trimmed = str(text).strip()
    return bool(trimmed) and all(
        ch.isascii() and (ch.isalnum() or ch == " ")
        for ch in trimmed)


def assess_card(card, catalogue):
    """Judge one card against the catalogue. `card` is
    {kicker, title, subline, is_next} — find_cards builds
    it; a bare {title} dict is judged as a NEXT card (the
    assessor's subject is the closing promise). Returns
    {state: PASS/FAIL/INCOMPLETE, violations,
    matched_published, matched_field, expected_title,
    reason}."""
    violations = []
    matched = None
    matched_field = None
    fields = [(name, card.get(name))
              for name in ("kicker", "title", "subline")
              if card.get(name)
              and str(card.get(name)).strip()]
    is_next = card.get("is_next", True)
    # Gate repair E4: a judged value the folding cannot
    # read cleanly makes the whole check INCOMPLETE.
    for _name, text in fields:
        if not _clean(text):
            return {"state": "INCOMPLETE",
                    "violations": violations,
                    "matched_published": matched,
                    "matched_field": matched_field,
                    "expected_title": None,
                    "reason": f"card {_name} carries letters "
                              f"the title folding cannot "
                              f"resolve — the check cannot "
                              f"read it cleanly"}
    # (a) ALREADY_PUBLISHED — every field of every card,
    # matched as a mention (a topic named inside a
    # subline's sentence counts, not only an exact title),
    # under every form of the published name (the year-
    # stripped form included, supplement S2).
    for name, text in fields:
        want = normalise(text)
        if not want:
            continue
        for entry, names in _published_names(catalogue):
            if any(n and any(_mentions(want, form)
                             for form in _name_forms(n))
                   for n in names):
                matched = entry.get("n")
                matched_field = name
                violations.append("ALREADY_PUBLISHED")
                break
        if matched is not None:
            break
    if not is_next:
        return {"state": "FAIL" if violations else "PASS",
                "violations": violations,
                "matched_published": matched,
                "matched_field": matched_field,
                "expected_title": None, "reason": None}
    # (c) SELF_TEASE — a NEXT card naming the episode's
    # own in-production topic (gate repair E3).
    in_production = catalogue.get("in_production") or {}
    own_names = [in_production.get("card_title"),
                 in_production.get("topic")]
    if any(own_names):
        for _name, text in fields:
            want = normalise(text)
            if want and any(
                    n and any(_mentions(want, form)
                              for form in _name_forms(n))
                    for n in own_names):
                violations.append("SELF_TEASE")
                break
    # A NEXT card whose title normalises to nothing (or
    # which has no title at all) makes a promise the queue
    # prong cannot read — INCOMPLETE, never a match (gate
    # repair E4). Prong (a) has already run: a false title
    # hiding in the subline FAILs above, not here.
    title = card.get("title")
    if not title or not normalise(title):
        return {"state": "FAIL" if violations
                else "INCOMPLETE",
                "violations": violations,
                "matched_published": matched,
                "matched_field": matched_field,
                "expected_title": None,
                "reason": None if violations else
                "the NEXT card carries no readable title — "
                "its promise cannot be checked against "
                "the queue"}
    # Supplement S8: the RAW title must be clean printed
    # text. Normalise strips punctuation, so a dirty
    # title laundered into a queue match; a title that
    # is not letters/digits/spaces exactly as printed
    # cannot be certified as the promise the viewer
    # reads — INCOMPLETE. (Prong (a) has already run: a
    # published name on a dirty card still FAILs above.)
    if not _raw_clean(title):
        return {"state": "FAIL" if violations
                else "INCOMPLETE",
                "violations": violations,
                "matched_published": matched,
                "matched_field": matched_field,
                "expected_title": None,
                "reason": None if violations else
                "the NEXT card's raw title carries "
                "characters beyond letters, digits and "
                "spaces — the promise must be checkable "
                "exactly as printed"}
    queue = catalogue["queue"]
    if not queue:
        return {"state": "INCOMPLETE",
                "violations": violations,
                "matched_published": matched,
                "matched_field": matched_field,
                "expected_title": None,
                "reason": "catalogue queue is empty — no next "
                          "topic exists to promise"}
    head = queue[0]
    expected = head.get("card_title") or head.get("topic")
    if not head.get("card_title"):
        return {"state": "INCOMPLETE",
                "violations": violations,
                "matched_published": matched,
                "matched_field": matched_field,
                "expected_title": expected,
                "reason": "queue head carries no card_title — "
                          "the catalogue is incomplete"}
    if not _clean(expected) or not normalise(expected) \
            or not _raw_clean(expected):
        return {"state": "INCOMPLETE",
                "violations": violations,
                "matched_published": matched,
                "matched_field": matched_field,
                "expected_title": expected,
                "reason": "queue head card_title cannot be "
                          "read cleanly (unresolvable letters, "
                          "punctuation only, or characters "
                          "beyond letters/digits/spaces as "
                          "printed) — an empty or laundered "
                          "normalisation is never a match"}
    if normalise(expected) != normalise(title):
        violations.append("NOT_NEXT_IN_QUEUE")
    return {"state": "FAIL" if violations else "PASS",
            "violations": violations,
            "matched_published": matched,
            "matched_field": matched_field,
            "expected_title": expected, "reason": None}


_NEXT_INLINE = re.compile(
    r"^\s*NEXT\s*[:/–—-]\s*(.+)$", re.IGNORECASE)


def _prop_strings(node, out):
    """Every string value under a props subtree."""
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, dict):
        for val in node.values():
            _prop_strings(val, out)
    elif isinstance(node, list):
        for val in node:
            _prop_strings(val, out)


def _loose_next_card(shot):
    """ROUND-3 P4 — a NEXT promise carried OUTSIDE a
    props.card dict: a statement/card text whose first
    segment is the standalone kicker NEXT (segments split
    on newlines and ' / '), or an inline 'NEXT: <title>'
    line. The pre-fix layer read only props.card, so a
    closing KineticStatement whose statement text carried
    the promise (the report's E14_76 swap) passed
    unjudged. The shape is deliberately narrow — the
    kicker must stand alone as a segment or carry the
    colon form — so prose ('Next morning, the chain…',
    one segment, no separator) never fires. Returns the
    card dict or None."""
    props = shot.get("props") or {}
    strings = []
    for key, val in props.items():
        if key == "card":
            continue
        _prop_strings(val, strings)
    for text in strings:
        lines = [ln for ln in str(text).split("\n")]
        for i, line in enumerate(lines):
            m = _NEXT_INLINE.match(line)
            if m:
                return {"shot_id": shot.get("shot_id"),
                        "template": shot.get("template"),
                        "kicker": "NEXT",
                        "title": m.group(1).strip(),
                        "subline": None, "is_next": True}
            segs = [s.strip() for s in line.split(" / ")
                    if s.strip()]
            if segs and normalise(segs[0]) == "NEXT" \
                    and len(segs) > 1:
                return {"shot_id": shot.get("shot_id"),
                        "template": shot.get("template"),
                        "kicker": "NEXT",
                        "title": segs[1],
                        "subline": " / ".join(segs[2:])
                        or None,
                        "is_next": True}
            if normalise(line) == "NEXT" \
                    and i + 1 < len(lines) \
                    and lines[i + 1].strip():
                rest = [ln.strip() for ln in lines[i + 1:]
                        if ln.strip()]
                return {"shot_id": shot.get("shot_id"),
                        "template": shot.get("template"),
                        "kicker": "NEXT",
                        "title": rest[0],
                        "subline": " / ".join(rest[1:])
                        or None,
                        "is_next": True}
    return None


def find_cards(shotlist):
    """Every card in the shotlist, on ANY template (gate
    repair E2): [{shot_id, template, kicker, title,
    subline, is_next}] for shots whose props carry a card
    with any readable text, plus the count of EndCard
    shots carrying no card text at all. A card is a NEXT
    card iff its template is "EndCard" or its kicker
    normalises to "NEXT"."""
    cards, untitled = [], 0
    for shot in shotlist.get("shots", []):
        props = shot.get("props") or {}
        card = props.get("card")
        if not isinstance(card, dict):
            loose = _loose_next_card(shot)
            if loose is not None:
                cards.append(loose)
                continue
            if shot.get("template") == "EndCard":
                untitled += 1
            continue
        texts = {}
        for name in ("kicker", "title", "subline"):
            value = card.get(name)
            if value and str(value).strip():
                texts[name] = str(value)
        if not texts:
            loose = _loose_next_card(shot)
            if loose is not None:
                cards.append(loose)
                continue
            if shot.get("template") == "EndCard":
                untitled += 1
            continue
        is_next = shot.get("template") == "EndCard" or \
            normalise(texts.get("kicker") or "") == "NEXT"
        cards.append({"shot_id": shot.get("shot_id"),
                      "template": shot.get("template"),
                      "kicker": texts.get("kicker"),
                      "title": texts.get("title"),
                      "subline": texts.get("subline"),
                      "is_next": is_next})
    return cards, untitled


def find_endcards(shotlist):
    """Back-compat view of find_cards: the titled NEXT
    cards ([{shot_id, title}]) plus the untitled count."""
    cards, untitled = find_cards(shotlist)
    titled = [{"shot_id": c["shot_id"], "title": c["title"]}
              for c in cards
              if c["is_next"] and c["title"]]
    return titled, untitled
