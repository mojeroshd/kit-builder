"""Series-catalogue verification (root-fix batch 2, item 4,
2026-12-04): the catalogue's `published` list judged against
the channel's actual uploads, and the publication append
that keeps it true.

ROOT CAUSE (the T5 hole): the EndCard gate (endcard_check)
reads docs/series-catalogue.json as its independent truth,
but the catalogue itself was maintained by attestation
(STAGE_RULES T5) — the same topic stage that picks the card
also edits the truth it is judged against, and nothing
compared the catalogue to the channel. A forgotten update
makes the gate certify a wrong card against stale truth.

THE FIX, in two parts:
  1. compare_catalogue(catalogue, uploaded_ids) — a pure
     function over the two lists. The bridge key is the
     VIDEO ID: channel titles are marketing text (A/B
     tested, rewritten at repackage) and cannot key a
     comparison; the publication step records the id.
       - a published entry whose video_id is NOT among the
         uploads -> MISSING_FROM_CHANNEL (the catalogue
         claims a publication the channel does not hold);
       - an upload claimed by NO published entry ->
         UNCLAIMED_UPLOAD (a video the catalogue does not
         know — the stale-catalogue shape);
       - a published entry with NO video_id ->
         ENTRIES_WITHOUT_ID: unverifiable — and, since
         round 3, a verdict failure whenever a read-back
         was performed (the round-3 backfill gave every
         E1-E13 entry its verified id, so an id-less entry
         is now a defect, not a legacy shape);
       - NO read-back (uploaded_ids=None) -> ok False
         with read_back False: the comparison did not
         happen and the verdict says so;
       - a video_id claimed by TWO published entries ->
         DUPLICATE_VIDEO_IDS, a failure in its own right.
  2. append_published(catalogue, topic, video_id) — the
     publication step's catalogue update, done as part of
     the recorded publication step rather than by a later
     manual edit: the new entry {n, topic, aliases,
     video_id} is appended to `published` and the topic
     leaves the queue if it is still there.
  3. start_production(catalogue, topic) — the
     production-start marking (round 4, E-F): the topic
     leaves the queue into `in_production`, written by
     the episode-state recorder at the topic stage;
     append_published clears the marking again when
     that episode publishes, so the lifecycle is
     queue -> in_production -> published with exactly
     one writer per transition.
  4. TOPIC LABELS (verification round 2, 2026-12-05):
     compare_catalogue also judges each published
     entry's TOPIC LABEL against the channel's actual
     title for that entry's video_id (when the read-back
     supplies titles) — an id match alone certified a
     fabricated label; the label is now compared under
     the EndCard gate's own normalisation.

The live read-back (the channel's uploads list) is fetched
by the publication step's existing YouTube route and handed
to compare_catalogue; this module does no network I/O, so
its verdicts are unit-testable and CI-safe.
"""

import copy
import json
from pathlib import Path


def _endcard_module():
    """Load the frozen endcard_check module (the title
    normalisation the topic-label comparison rides on —
    the SAME normalise/_name_forms/_mentions the EndCard
    gate judges card text with, so a topic means the
    same thing in both comparisons)."""
    try:
        import endcard_check as ec
        return ec
    except ImportError:
        import importlib.util
        import sys
        tools_dir = Path(__file__).resolve().parent
        if str(tools_dir) not in sys.path:
            sys.path.insert(0, str(tools_dir))
        spec = importlib.util.spec_from_file_location(
            "endcard_check", tools_dir / "endcard_check.py")
        ec = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ec)
        return ec


_TITLE_STOPWORDS = {"THE", "OF", "AND", "A", "AN",
                    "IN", "ON", "TO"}


def _topic_matches_title(entry, channel_title):
    """A published entry's topic label matches the
    channel's actual title for its video, judged on
    tokens normalised by the EndCard gate's own
    normalise() (case, punctuation and homoglyphs
    folded). Channel titles are marketing text — 'Why
    Did Jackson Kill America's Central Bank?' is the
    published title of the 'Jackson's Bank War' episode
    — so phrase-mention matching would refuse the REAL
    catalogue (measured on the 2026-12-05 read-back:
    7 of the 13 verified entries carry no topic phrase
    in their title). The mechanical rule that separates
    the real catalogue from a fabricated label is:
      - NUMBERS: when the topic (or an alias) carries
        number tokens, the title must share at least
        one ('Executive Order 6102, 1933' vs its title's
        '6102'; 'The Bank Holiday, 1933' planted on the
        Jekyll Island video shares none of {1910});
      - CONTENT: the title must share at least one
        non-stopword token with the topic/aliases
        ('SILVER' for 'Silver Thursday', whose title
        names no Thursday).
    A label from a DIFFERENT topic fails both halves;
    a paraphrase of the same topic passes. This is a
    tripwire against label fabrication, not a proof of
    title quality — recorded as such in DECISIONS."""
    ec = _endcard_module()
    title_tokens = set(ec.normalise(channel_title)
                       .split())
    topic_tokens = set()
    names = [entry.get("topic")] + list(
        entry.get("aliases") or [])
    for name in names:
        if isinstance(name, str) and name.strip():
            topic_tokens |= set(ec.normalise(name)
                                .split())
    topic_numbers = {t for t in topic_tokens
                     if t.isdigit()}
    if topic_numbers and not (
            topic_numbers & {t for t in title_tokens
                             if t.isdigit()}):
        return False
    content = topic_tokens - _TITLE_STOPWORDS \
        - topic_numbers
    if content and not (content & title_tokens):
        return False
    return bool(content or topic_numbers)


def load_catalogue_doc(path):
    """Load a catalogue file and shape-check it for the
    publication step (round-3 P14): the document must be a
    JSON object whose 'published' and 'queue' are lists of
    entry objects. Raises ValueError on an unreadable or
    misshapen file — the caller fails closed BEFORE any
    visibility mutation, so a malformed catalogue can
    never surface as an exception thrown after the video
    is already public."""
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"catalogue unreadable: {exc}") \
            from exc
    if not isinstance(doc, dict):
        raise ValueError(
            "catalogue is not a JSON object — its shape "
            "cannot be verified")
    for key in ("published", "queue"):
        val = doc.get(key)
        if not isinstance(val, list) or not all(
                isinstance(e, dict) for e in val):
            raise ValueError(
                f"catalogue {key!r} is not a list of entry "
                f"objects — its shape cannot be verified")
    return doc


def compare_catalogue(catalogue, uploaded_ids,
                      uploaded_titles=None):
    """Judge the catalogue's published list against the
    channel's uploaded video ids. Returns a dict:
    {ok, read_back, missing_from_channel, unclaimed_uploads,
     entries_without_id, duplicate_video_ids,
     title_mismatches, titles_checked}.

    ROUND-3 fix 2 — the honest verdict. The batch-2 form
    returned ok=True for a catalogue whose entries carried
    no ids at all (nothing to check read as nothing wrong)
    and for two entries claiming the SAME upload. Now:
      - uploaded_ids=None means NO channel read-back was
        performed: read_back is False and ok is False —
        'not verified' is a verdict, never a silent pass
        (an empty/failed read-back lands here too, since
        the caller cannot distinguish it from none);
      - with a read-back supplied, an entry without a
        video_id is UNVERIFIABLE and makes ok False;
      - a video_id claimed by two published entries is a
        comparison failure in its own right
        (duplicate_video_ids).

    VERIFICATION ROUND 2 (2026-12-05) — TOPIC LABELS:
    the id comparison alone passes a FABRICATED topic
    label whenever the entry's video_id is real — the
    catalogue could claim episode 12 is about anything
    and the comparison would certify it. When the
    read-back supplies the channel's actual titles
    (uploaded_titles: {video_id: title}), each published
    entry's topic label is ALSO judged against the real
    title of its own video, under the EndCard
    normalisation (_topic_matches_title): a label that
    disagrees lands in title_mismatches and makes ok
    False. titles_checked records whether that half ran
    (the publication route always supplies titles; a
    caller that cannot is judged on ids alone and the
    verdict says so)."""
    published = catalogue.get("published") or []
    read_back = uploaded_ids is not None
    uploads = list(uploaded_ids or [])
    upload_set = set(uploads)
    claimed = set()
    missing = []
    without_id = []
    seen_ids = {}
    duplicates = []
    title_mismatches = []
    titles_checked = uploaded_titles is not None
    for entry in published:
        vid = entry.get("video_id")
        if not vid:
            without_id.append(entry.get("n"))
            continue
        if vid in seen_ids:
            duplicates.append({"n": entry.get("n"),
                               "topic": entry.get("topic"),
                               "video_id": vid,
                               "first_claimed_by":
                                   seen_ids[vid]})
        else:
            seen_ids[vid] = entry.get("n")
        claimed.add(vid)
        if vid not in upload_set:
            missing.append({"n": entry.get("n"),
                            "topic": entry.get("topic"),
                            "video_id": vid})
        elif titles_checked:
            title = uploaded_titles.get(vid)
            if not isinstance(title, str) \
                    or not _topic_matches_title(entry,
                                                title):
                title_mismatches.append(
                    {"n": entry.get("n"),
                     "topic": entry.get("topic"),
                     "video_id": vid,
                     "channel_title": title})
    unclaimed = [u for u in uploads if u not in claimed]
    ok = read_back and not missing and not unclaimed \
        and not without_id and not duplicates \
        and not title_mismatches
    return {"ok": ok,
            "read_back": read_back,
            "missing_from_channel": missing,
            "unclaimed_uploads": unclaimed,
            "entries_without_id": without_id,
            "duplicate_video_ids": duplicates,
            "title_mismatches": title_mismatches,
            "titles_checked": titles_checked}


def start_production(catalogue, topic):
    """The production-start marking (round 4, fourth
    re-attack E-F): return a NEW catalogue dict with
    `topic` moved OUT of the queue into `in_production`.
    Until this function existed, NOTHING wrote
    `in_production` — the EndCard gate's SELF_TEASE prong
    judged a field no tool ever set, so an episode could
    promise ITSELF (its topic still heading the queue)
    and pass. The episode-state recorder calls this when
    a topic stage is recorded (episode_state.
    record_stage, era-gated), so the marking is a
    consequence of the stage seal, not a hand edit.
    Idempotent for the same topic (a re-recorded topic
    stage re-marks what is already marked); refuses a
    second concurrent production, an already-published
    topic, and a topic the queue does not hold — each is
    a data defect, not an update."""
    doc = copy.deepcopy(catalogue)
    current = doc.get("in_production")
    if current is not None:
        if isinstance(current, dict) \
                and current.get("topic") == topic:
            return doc
        raise ValueError(
            f"another episode is already in production: "
            f"{current!r}")
    for entry in doc.get("published") or []:
        if entry.get("topic") == topic:
            raise ValueError(
                f"topic {topic!r} is already in the "
                f"catalogue's published list")
    queue = doc.get("queue") or []
    for i, entry in enumerate(queue):
        if entry.get("topic") == topic:
            doc["queue"] = queue[:i] + queue[i + 1:]
            doc["in_production"] = {
                "topic": entry["topic"],
                "card_title": entry.get("card_title"),
                "aliases": list(entry.get("aliases") or [])}
            return doc
    raise ValueError(
        f"topic {topic!r} is not in the catalogue's "
        f"queue — production cannot start on a topic "
        f"the queue does not hold")


def append_published(catalogue, topic, video_id, aliases=()):
    """The publication append: return a NEW catalogue dict
    with `topic` appended to published (carrying its
    video_id) and removed from the queue if present. The
    input is not mutated. Raises ValueError when the topic
    is already published or the video_id is already
    claimed — a double publication is a data defect, not
    an update."""
    doc = copy.deepcopy(catalogue)
    published = doc.setdefault("published", [])
    for entry in published:
        if entry.get("topic") == topic:
            raise ValueError(
                f"topic {topic!r} is already in the "
                f"catalogue's published list")
        if video_id and entry.get("video_id") == video_id:
            raise ValueError(
                f"video_id {video_id!r} is already claimed "
                f"by published entry {entry.get('n')}")
    n = max([e.get("n") or 0 for e in published], default=0) + 1
    published.append({"n": n, "topic": topic,
                      "aliases": list(aliases),
                      "video_id": video_id})
    doc["queue"] = [q for q in doc.get("queue") or []
                    if q.get("topic") != topic]
    # Round 4, E-F lifecycle: publishing the in-production
    # episode clears its marking — the next episode's
    # start_production must find the slot empty.
    current = doc.get("in_production")
    if isinstance(current, dict) \
            and current.get("topic") == topic:
        doc["in_production"] = None
    return doc
