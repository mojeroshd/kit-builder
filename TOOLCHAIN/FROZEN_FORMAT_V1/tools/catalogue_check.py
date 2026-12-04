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
         ENTRIES_WITHOUT_ID: unverifiable, reported, never
         silently passed (entries published before this
         batch carry no id; the append below adds one from
         now on).
  2. append_published(catalogue, topic, video_id) — the
     publication step's catalogue update, done as part of
     the recorded publication step rather than by a later
     manual edit: the new entry {n, topic, aliases,
     video_id} is appended to `published` and the topic
     leaves the queue if it is still there.

The live read-back (the channel's uploads list) is fetched
by the publication step's existing YouTube route and handed
to compare_catalogue; this module does no network I/O, so
its verdicts are unit-testable and CI-safe.
"""

import copy


def compare_catalogue(catalogue, uploaded_ids):
    """Judge the catalogue's published list against the
    channel's uploaded video ids. Returns a dict:
    {ok, missing_from_channel, unclaimed_uploads,
     entries_without_id}. `ok` is True only when every
    id-carrying published entry is on the channel and every
    upload is claimed."""
    published = catalogue.get("published") or []
    uploads = list(uploaded_ids or [])
    upload_set = set(uploads)
    claimed = set()
    missing = []
    without_id = []
    for entry in published:
        vid = entry.get("video_id")
        if not vid:
            without_id.append(entry.get("n"))
            continue
        claimed.add(vid)
        if vid not in upload_set:
            missing.append({"n": entry.get("n"),
                            "topic": entry.get("topic"),
                            "video_id": vid})
    unclaimed = [u for u in uploads if u not in claimed]
    return {"ok": not missing and not unclaimed,
            "missing_from_channel": missing,
            "unclaimed_uploads": unclaimed,
            "entries_without_id": without_id}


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
    return doc
