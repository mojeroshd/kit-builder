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
     ROUND 5 (2026-12-05): the comparison judges the
     topic ITSELF and EVERY recorded alias, each on its
     own — the union form let an entry's true aliases
     launder a fabricated topic (E1's topic replaced by
     'The Gold Order' passed on its aliases' tokens).
     ROUND 7 (2026-12-05): a name must carry a content
     token of its own — a bare-number label ('1929')
     passed on the shared year alone, because the
     number-link written for E7's paraphrased topic
     never required the name to be a name.
     ROUND 8 (2026-12-05): the number-link itself is
     removed from the name rule — a name carrying its
     own content tokens still linked on the year alone
     or on marketing words ('Silver Thursday, 1929',
     'Why Did Silver Thursday Happen'). A name passes
     on a shared CONTENT token, or — at the entry
     level — by BEING the episode's recorded topic
     with its year in the title (E7's shape); identity
     comes from the record, not from resemblance.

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
                    "IN", "ON", "TO",
                    # Round 8 (re-attack 4): question and
                    # marketing function words are not
                    # content — 'Why Did Silver Thursday
                    # Happen' linked to a real title on
                    # WHY/DID alone.
                    "WHY", "DID", "DOES", "HOW", "WHAT",
                    "WHEN", "WHO", "WHICH", "WAS", "WERE"}


def _name_matches_title(name, title_tokens):
    """ONE recorded name — the topic itself, or ONE
    alias — judged against the channel title's tokens
    ON ITS OWN (round 5). The union form judged the
    entry's names as one token pool, so the entry's
    TRUE aliases laundered a fabricated topic: E1's
    topic replaced by 'The Gold Order' passed because
    its aliases '1929 Crash' / 'The Great Crash'
    supplied the shared tokens. An alias is another
    name for the SAME video, so every name must pass
    alone; a fabricated alias is the same hole as a
    fabricated topic. The rule per name, on tokens
    normalised by the EndCard gate's own normalise()
    (case, punctuation and homoglyphs folded):
      - NUMBERS: a name carrying number tokens must
        share at least one with the title — a name
        claiming a year the title does not carry names
        a different episode ('The Bank Holiday, 1933'
        planted on the Jekyll Island video shares none
        of {1910});
      - LINK: the name must share at least one CONTENT
        token with the title ('SILVER' for 'Silver
        Thursday', whose title names no Thursday);
      - a name carrying no linkable token (stopwords
        only) matches nothing;
      - ROUND 7 (2026-12-05): a name must carry at
        least one CONTENT (non-number) token of its
        own to be a name at all. The number-link above
        exists for a name whose own words the
        marketing title paraphrases away ('Panic of
        1857' — 'panic' is the name's own content);
        a label that is ONLY a number ('1929' planted
        on the Crash of 1929 entry) carries no content
        at all — the shared year was the whole of its
        claim, so the rule read as 'the numbers match'
        instead of 'the name identifies the episode'.
        A bare number is not a name and fails.
      - ROUND 8 (2026-12-05, re-attack 4): the
        number-link is GONE from this function. A name
        carrying content tokens of its own linked on
        the year alone ('Silver Thursday, 1929' and
        'Wildcat Banking 1929' both linked to E1's
        title on 1929; 'Black Friday, 1933' likewise
        on any 1933 title), and a name linked on
        marketing words alone ('Why Did Silver
        Thursday Happen' on WHY/DID). A name now
        passes HERE only on a shared content token.
        The one legitimate year-only case — E7's
        topic 'Panic of 1857', whose words its
        marketing title paraphrases away entirely —
        is restored at the ENTRY level
        (_topic_label_failures): identity from the
        record, not from title resemblance — the name
        must BE the episode's recorded topic (the
        first catalogue entry claiming the video),
        and it must still share its year with the
        title. An appended or planted name is not the
        recorded topic and gets no such pass.
    Channel titles are marketing text — 'Why Did
    Jackson Kill America's Central Bank?' is the
    published title of the 'Jackson's Bank War'
    episode — so phrase-mention matching would refuse
    the REAL catalogue (measured on the 2026-12-05
    read-back: 7 of the 13 verified entries carry no
    topic phrase in their title). A label from a
    DIFFERENT topic fails; a paraphrase of the same
    topic passes. This is a tripwire against label
    fabrication, not a proof of title quality —
    recorded as such in DECISIONS."""
    ec = _endcard_module()
    if not isinstance(name, str) or not name.strip():
        return False
    tokens = set(ec.normalise(name).split())
    numbers = {t for t in tokens if t.isdigit()}
    title_numbers = {t for t in title_tokens
                     if t.isdigit()}
    if numbers and not (numbers & title_numbers):
        return False
    content = tokens - _TITLE_STOPWORDS - numbers
    if not content:
        # Round 7: no content token of its own — a
        # bare number (or stopwords alone) is not a
        # name, however well its digits match.
        return False
    return bool(content & title_tokens)


def _topic_label_failures(entry, channel_title,
                          canonical_topic=None):
    """The recorded names of a published entry that do
    NOT match the channel's actual title for its
    video — the topic itself and every alias, each
    judged on its own (round 5). An empty list is a
    pass.

    Round 8 identity restoration: a name that fails
    the content link is still a pass when it IS the
    episode's recorded topic — `canonical_topic` is
    the topic of the FIRST catalogue entry claiming
    this video (compare_catalogue threads it; a lone
    entry judges against its own topic) — it carries
    a content token of its own (round 7: a bare number
    is not a name, recorded or not), and it shares a
    number token with the title. That is E7's shape
    exactly: 'Panic of 1857' is the recorded topic
    and 1857 is in its title, while its content word
    is paraphrased away. A name planted on a
    duplicate/appended entry is not the recorded
    topic and is judged on content alone."""
    ec = _endcard_module()
    title_tokens = set(ec.normalise(channel_title)
                       .split())
    title_numbers = {t for t in title_tokens
                     if t.isdigit()}
    if canonical_topic is None:
        canonical_topic = entry.get("topic")
    canon = ec.normalise(canonical_topic) \
        if isinstance(canonical_topic, str) else None
    names = [entry.get("topic")] + list(
        entry.get("aliases") or [])
    failures = []
    for n in names:
        if _name_matches_title(n, title_tokens):
            continue
        if n == entry.get("topic") and canon is not None \
                and isinstance(n, str) \
                and ec.normalise(n) == canon:
            ntoks = set(ec.normalise(n).split())
            numbers = {t for t in ntoks if t.isdigit()}
            content = ntoks - _TITLE_STOPWORDS - numbers
            if content and (numbers & title_numbers):
                continue
        failures.append(n)
    return failures


def _topic_matches_title(entry, channel_title):
    """A published entry's topic label matches the
    channel's actual title for its video iff the topic
    itself AND every recorded alias match it, each on
    its own (round 5 — see _name_matches_title)."""
    return not _topic_label_failures(entry,
                                     channel_title)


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
    verdict says so).

    ROUND 5 (2026-12-05): the label half judges the
    topic itself and EVERY alias, each on its own
    (_topic_label_failures) — the union form let the
    entry's true aliases launder a fabricated topic.
    A mismatch record names the failing names in
    failed_names."""
    published = catalogue.get("published") or []
    read_back = uploaded_ids is not None
    uploads = list(uploaded_ids or [])
    upload_set = set(uploads)
    claimed = set()
    missing = []
    without_id = []
    seen_ids = {}
    first_topic_by_id = {}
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
            first_topic_by_id[vid] = entry.get("topic")
        claimed.add(vid)
        if vid not in upload_set:
            missing.append({"n": entry.get("n"),
                            "topic": entry.get("topic"),
                            "video_id": vid})
        elif titles_checked:
            title = uploaded_titles.get(vid)
            failures = None
            if isinstance(title, str):
                failures = _topic_label_failures(
                    entry, title,
                    canonical_topic=first_topic_by_id.get(
                        vid))
            if failures is None or failures:
                title_mismatches.append(
                    {"n": entry.get("n"),
                     "topic": entry.get("topic"),
                     "video_id": vid,
                     "channel_title": title,
                     "failed_names": failures})
    # Scheduled episodes and recorded Shorts are claimed
    # uploads too: they are on the channel by design and
    # must not read as unclaimed (E19 scheduling blocked
    # on its own Shorts + E16-E18 scheduled films).
    for entry in catalogue.get("scheduled") or []:
        if isinstance(entry, dict) and entry.get("video_id"):
            claimed.add(entry["video_id"])
    for vid in catalogue.get("shorts") or []:
        if isinstance(vid, str):
            claimed.add(vid)
    # Shorts registry beside the catalogue (separate file:
    # adding Shorts must not change the catalogue hash a
    # sealed preflight bound).
    try:
        reg = json.loads((Path(__file__).resolve()
            .parents[3] / "docs" / "shorts-registry.json")
            .read_text())
        for vid in reg.get("shorts") or []:
            if isinstance(vid, str):
                claimed.add(vid)
    except Exception:
        pass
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
    # A scheduled episode that publishes leaves
    # `scheduled` in the same append (verifier verdict
    # 2026-12-10: E15 stayed scheduled after publishing
    # because no writer removed it).
    if isinstance(doc.get("scheduled"), list):
        doc["scheduled"] = [
            s for s in doc["scheduled"]
            if not (isinstance(s, dict)
                    and s.get("topic") == topic)]
    # Round 4, E-F lifecycle: publishing the in-production
    # episode clears its marking — the next episode's
    # start_production must find the slot empty.
    current = doc.get("in_production")
    if isinstance(current, dict) \
            and current.get("topic") == topic:
        doc["in_production"] = None
    return doc
