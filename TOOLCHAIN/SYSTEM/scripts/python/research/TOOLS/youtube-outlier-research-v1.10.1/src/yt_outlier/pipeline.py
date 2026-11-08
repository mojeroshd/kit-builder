from __future__ import annotations

import json
import logging
import math
import re
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .api import QuotaBudgetExceeded, YouTubeAPI, YouTubeAPIError
from .db import Database, now_iso
from .language import detect_language
from .scoring import score_target

log = logging.getLogger(__name__)
DUR_RE = re.compile(r"P(?=\d|T\d)(?:(\d+)D)?(?:T(?=\d)(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?")  # at least one component


def parse_duration(value: str | None) -> int | None:
    if not value:
        return None
    m = DUR_RE.fullmatch(value)
    if not m:
        return None
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def parse_dt(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def age_days(published: str, at: datetime | None = None) -> float:
    return max(
        0.0, ((at or datetime.now(UTC)) - parse_dt(published)).total_seconds() / 86400
    )


def chunks(xs: list[str], n=50):
    for i in range(0, len(xs), n):
        yield xs[i : i + n]


def _thumb(snippet):
    thumbs = snippet.get("thumbnails", {})
    for k in ("maxres", "standard", "high", "medium", "default"):
        if k in thumbs:
            return thumbs[k].get("url")
    return None


class Pipeline:
    def __init__(self, db: Database, api: YouTubeAPI, cfg: dict, run_id: int):
        self.db, self.api, self.cfg, self.run_id = db, api, cfg, run_id
        self.started_monotonic = time.monotonic()

    def _active(self):
        state = self.db.heartbeat_and_run_status(self.run_id)
        if state == "paused":
            raise InterruptedError("Run paused")
        if state == "cancelled":
            raise InterruptedError("Run cancelled")

    def discover(self):
        self.db.set_run(self.run_id, status="running", stage="discover", message=None)
        s = self.cfg["search"]
        f = self.cfg["filters"]
        # Window boundaries are day-aligned and anchored to the run's creation day, so the
        # (100-unit) search cache key is stable across retries/resumes of the same run.
        created = self.db.run(self.run_id)["created_at"]
        now = parse_dt(created).replace(hour=0, minute=0, second=0, microsecond=0)
        after = now - timedelta(
            days=max(int(s["published_within_days"]), int(f["max_age_days"]))
        )
        before = now - timedelta(days=int(f["min_age_days"]))
        found = set()
        for query in self.cfg["queries"]:
            for order in s["orders"]:
                for duration_pass in s["duration_passes"]:
                    token = None
                    for page in range(int(s["pages_per_query"])):
                        self._active()
                        data = self.api.search(
                            part="snippet",
                            q=query,
                            type="video",
                            regionCode=s["region_code"],
                            relevanceLanguage=s["relevance_language"],
                            videoDuration=duration_pass,
                            order=order,
                            publishedAfter=after.isoformat().replace("+00:00", "Z"),
                            publishedBefore=before.isoformat().replace("+00:00", "Z"),
                            maxResults=min(50, int(s["results_per_page"])),
                            pageToken=token,
                        )
                        t = now_iso()
                        with self.db.tx() as con:
                            for idx, item in enumerate(
                                data.get("items", []),
                                start=page * min(50, int(s["results_per_page"])) + 1,
                            ):
                                vid = item.get("id", {}).get("videoId")
                                if not vid:
                                    continue
                                found.add(vid)
                                sn = item.get("snippet", {})
                                con.execute(
                                    """INSERT INTO videos(video_id,title,description,publication_date,thumbnail_url,url,first_seen_at,last_updated_at)
                         VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(video_id) DO UPDATE SET last_updated_at=excluded.last_updated_at""",
                                    (
                                        vid,
                                        sn.get("title"),
                                        sn.get("description"),
                                        sn.get("publishedAt"),
                                        _thumb(sn),
                                        f"https://www.youtube.com/watch?v={vid}",
                                        t,
                                        t,
                                    ),
                                )
                                con.execute(
                                    """INSERT INTO search_matches(run_id,video_id,query,search_order,duration_pass,best_position,first_seen_at,last_seen_at,region_code)
                         VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(run_id,video_id,query,search_order,duration_pass) DO UPDATE SET
                         best_position=MIN(best_position,excluded.best_position),last_seen_at=excluded.last_seen_at""",
                                    (
                                        self.run_id,
                                        vid,
                                        query,
                                        order,
                                        duration_pass,
                                        idx,
                                        t,
                                        t,
                                        s["region_code"],
                                    ),
                                )
                                con.execute(
                                    "INSERT OR IGNORE INTO run_videos(run_id,video_id) VALUES(?,?)",
                                    (self.run_id, vid),
                                )
                        log.info(
                            "Discovery progress query=%s order=%s duration=%s page=%d/%d unique_videos=%d api_requests=%d cache_hits=%d",
                            query,
                            order,
                            duration_pass,
                            page + 1,
                            int(s["pages_per_query"]),
                            len(found),
                            getattr(self.api, "stats", {}).get("api_requests", 0),
                            getattr(self.api, "stats", {}).get("cache_hits", 0),
                        )
                        token = data.get("nextPageToken")
                        if not token:
                            break
        seed_file = self.cfg.get("discovery", {}).get("seed_channels_file")
        if seed_file:
            seed_path = Path(seed_file).expanduser()
            if not seed_path.exists():
                raise ValueError(f"Seed channel file not found: {seed_path}")
            channel_ids = []
            for line in seed_path.read_text(encoding="utf-8-sig").splitlines():
                value = line.strip()
                if not value or value.startswith("#"):
                    continue
                match = re.search(r"(UC[A-Za-z0-9_-]{22})", value)
                if not match:
                    raise ValueError(
                        f"Unsupported seed channel value {value!r}; use a channel ID or /channel/UC... URL"
                    )
                channel_ids.append(match.group(1))
            channel_ids = list(dict.fromkeys(channel_ids))[
                : int(self.cfg["discovery"]["max_seed_channels"])
            ]
            for batch in chunks(channel_ids):
                self._upsert_channels(self.api.channels(batch).get("items", []))
            with self.db.connect() as con:
                seeds = (
                    con.execute(
                        f"""SELECT channel_id,uploads_playlist_id FROM channels
                        WHERE channel_id IN ({','.join('?' * len(channel_ids))})
                        AND uploads_playlist_id IS NOT NULL""",
                        channel_ids,
                    ).fetchall()
                    if channel_ids
                    else []
                )
            for seed in seeds:
                ids, truncated = self._channel_upload_ids(
                    seed["uploads_playlist_id"],
                    int(self.cfg["discovery"]["max_uploads_per_channel"]),
                )
                t = now_iso()
                with self.db.tx() as con:
                    for vid in ids:
                        found.add(vid)
                        con.execute(
                            """INSERT INTO videos(video_id,url,first_seen_at,last_updated_at)
                            VALUES(?,?,?,?) ON CONFLICT(video_id) DO UPDATE SET last_updated_at=excluded.last_updated_at""",
                            (vid, f"https://www.youtube.com/watch?v={vid}", t, t),
                        )
                        con.execute(
                            "INSERT OR IGNORE INTO run_videos(run_id,video_id) VALUES(?,?)",
                            (self.run_id, vid),
                        )
                log.info(
                    "Seed channel discovery channel_id=%s videos=%d truncated=%s",
                    seed["channel_id"],
                    len(ids),
                    truncated,
                )
        self.db.set_run(self.run_id, discovered_count=len(found), stage="discovered")
        return len(found)

    def _upsert_channels(self, items: list[dict]):
        t = now_iso()
        with self.db.tx() as con:
            for it in items:
                st = it.get("statistics", {})
                hidden = bool(st.get("hiddenSubscriberCount", False))
                subs = (
                    None
                    if hidden or "subscriberCount" not in st
                    else int(st["subscriberCount"])
                )
                cid = it["id"]
                sn = it.get("snippet", {})
                uploads = (
                    it.get("contentDetails", {})
                    .get("relatedPlaylists", {})
                    .get("uploads")
                )
                con.execute(
                    """INSERT INTO channels(
                 channel_id,name,subscriber_count,hidden_subscriber_count,uploads_playlist_id,url,raw_json,first_seen_at,last_updated_at,
                 channel_published_at,channel_video_count) VALUES(?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(channel_id) DO UPDATE SET
                 name=excluded.name,subscriber_count=excluded.subscriber_count,hidden_subscriber_count=excluded.hidden_subscriber_count,
                 uploads_playlist_id=excluded.uploads_playlist_id,raw_json=excluded.raw_json,last_updated_at=excluded.last_updated_at,
                 channel_published_at=COALESCE(excluded.channel_published_at,channels.channel_published_at),
                 channel_video_count=COALESCE(excluded.channel_video_count,channels.channel_video_count)""",
                    (
                        cid,
                        sn.get("title"),
                        subs,
                        int(hidden),
                        uploads,
                        f"https://www.youtube.com/channel/{cid}",
                        json.dumps(it),
                        t,
                        t,
                        sn.get("publishedAt"),
                        int(st["videoCount"]) if str(st.get("videoCount", "")).isdigit() else None,
                    ),
                )

    def _upsert_videos(
        self, items: list[dict], detect=True, record_run_observation: bool = True
    ):
        channel_ids = sorted(
            {
                x.get("snippet", {}).get("channelId")
                for x in items
                if x.get("snippet", {}).get("channelId")
            }
        )
        returned_channels = set()
        for batch in chunks(channel_ids):
            channel_items = self.api.channels(batch).get("items", [])
            returned_channels.update(x.get("id") for x in channel_items)
            self._upsert_channels(channel_items)
        t = now_iso()
        lang_cfg = self.cfg["language"]
        missing_channels = set(channel_ids) - returned_channels
        if missing_channels:
            with self.db.tx() as con:
                for channel_id in missing_channels:
                    con.execute(
                        """INSERT OR IGNORE INTO channels(
                      channel_id,name,subscriber_count,hidden_subscriber_count,uploads_playlist_id,url,raw_json,first_seen_at,last_updated_at)
                      VALUES(?,NULL,NULL,1,NULL,?,'{}',?,?)""",
                        (
                            channel_id,
                            f"https://www.youtube.com/channel/{channel_id}",
                            t,
                            t,
                        ),
                    )
            log.warning(
                "Created %d placeholder channel rows for unavailable channel metadata",
                len(missing_channels),
            )
        with self.db.tx() as con:
            for it in items:
                vid = it["id"]
                sn = it.get("snippet", {})
                stats = it.get("statistics", {})
                details = it.get("contentDetails", {})
                v = {
                    "title": sn.get("title"),
                    "description": sn.get("description"),
                    "default_language": sn.get("defaultLanguage"),
                    "default_audio_language": sn.get("defaultAudioLanguage"),
                }
                captions = None
                # Caption lookup is intentionally done outside this transaction below only when explicitly enabled.
                if detect:
                    lang, source, conf = detect_language(
                        v, captions, int(lang_cfg["title_description_min_chars"])
                    )
                else:
                    existing = con.execute(
                        "SELECT detected_language,language_detection_source,language_confidence FROM videos WHERE video_id=?",
                        (vid,),
                    ).fetchone()
                    lang, source, conf = (
                        (
                            existing["detected_language"],
                            existing["language_detection_source"],
                            existing["language_confidence"],
                        )
                        if existing
                        else (None, "unknown", None)
                    )
                values = (
                    vid,
                    sn.get("title"),
                    sn.get("description"),
                    sn.get("channelId"),
                    sn.get("publishedAt"),
                    parse_duration(details.get("duration")),
                    int(stats["viewCount"]) if "viewCount" in stats else None,
                    int(stats["likeCount"]) if "likeCount" in stats else None,
                    int(stats["commentCount"]) if "commentCount" in stats else None,
                    _thumb(sn),
                    sn.get("defaultLanguage"),
                    sn.get("defaultAudioLanguage"),
                    sn.get("liveBroadcastContent"),
                    lang,
                    source,
                    conf,
                    f"https://www.youtube.com/watch?v={vid}",
                    json.dumps(it),
                    t,
                    t,
                )
                con.execute(
                    """INSERT INTO videos(video_id,title,description,channel_id,publication_date,duration_seconds,views,likes,comments,thumbnail_url,default_language,default_audio_language,live_broadcast_content,detected_language,language_detection_source,language_confidence,url,raw_json,first_seen_at,last_updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(video_id) DO UPDATE SET
                 title=excluded.title,description=excluded.description,channel_id=excluded.channel_id,publication_date=excluded.publication_date,
                 duration_seconds=excluded.duration_seconds,views=excluded.views,likes=excluded.likes,comments=excluded.comments,
                 thumbnail_url=excluded.thumbnail_url,default_language=excluded.default_language,default_audio_language=excluded.default_audio_language,
                 live_broadcast_content=excluded.live_broadcast_content,detected_language=excluded.detected_language,
                 language_detection_source=excluded.language_detection_source,language_confidence=excluded.language_confidence,
                 raw_json=excluded.raw_json,last_updated_at=excluded.last_updated_at""",
                    values,
                )
                channel = con.execute(
                    "SELECT name,subscriber_count FROM channels WHERE channel_id=?",
                    (sn.get("channelId"),),
                ).fetchone()
                if record_run_observation:
                    con.execute(
                        """INSERT OR REPLACE INTO run_video_observations(
                  run_id,video_id,observed_at,title,description,channel_id,channel_name,subscriber_count,
                  publication_date,duration_seconds,views,likes,comments,thumbnail_url,default_language,
                  default_audio_language,detected_language,language_detection_source,language_confidence)
                  VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (
                            self.run_id,
                            vid,
                            t,
                            sn.get("title"),
                            sn.get("description"),
                            sn.get("channelId"),
                            channel["name"] if channel else None,
                            channel["subscriber_count"] if channel else None,
                            sn.get("publishedAt"),
                            values[5],
                            values[6],
                            values[7],
                            values[8],
                            _thumb(sn),
                            sn.get("defaultLanguage"),
                            sn.get("defaultAudioLanguage"),
                            lang,
                            source,
                            conf,
                        ),
                    )
                con.execute(
                    "INSERT OR REPLACE INTO video_snapshots(video_id,observed_at,views,likes,comments) VALUES(?,?,?,?,?)",
                    (vid, t, values[6], values[7], values[8]),
                )
        if detect and lang_cfg.get("enable_caption_language"):
            for it in items:
                vid = it["id"]
                try:
                    tracks = self.api.captions(vid).get("items", [])
                    langs = [x.get("snippet", {}).get("language") for x in tracks]
                    with self.db.connect() as con:
                        row = con.execute(
                            "SELECT * FROM videos WHERE video_id=?", (vid,)
                        ).fetchone()
                    lang, source, conf = detect_language(
                        dict(row), langs, int(lang_cfg["title_description_min_chars"])
                    )
                    with self.db.tx() as con:
                        con.execute(
                            "UPDATE videos SET detected_language=?,language_detection_source=?,language_confidence=? WHERE video_id=?",
                            (lang, source, conf, vid),
                        )
                        con.execute(
                            "UPDATE run_video_observations SET detected_language=?,language_detection_source=?,language_confidence=? WHERE run_id=? AND video_id=?",
                            (lang, source, conf, self.run_id, vid),
                        )
                except Exception as exc:
                    if isinstance(exc, QuotaBudgetExceeded) or (
                        isinstance(exc, YouTubeAPIError) and exc.status_code == 403
                    ):
                        raise
                    log.warning("Caption metadata unavailable for %s: %s", vid, exc)

    def _fetch_video_items(
        self,
        ids: list[str],
        stage: str,
        channel_id: str | None = None,
        target_video_id: str | None = None,
    ) -> list[dict]:
        ids = list(dict.fromkeys(ids))
        known: set[str] = set()
        if ids:
            placeholders = ",".join("?" * len(ids))
            with self.db.connect() as con:
                known = {
                    r[0]
                    for r in con.execute(
                        f"SELECT video_id FROM video_failures WHERE run_id=? AND stage=? AND video_id IN ({placeholders}) AND (status_code=403 OR reason='notReturned')",
                        (self.run_id, stage, *ids),
                    )
                }
        request_ids = [vid for vid in ids if vid not in known]
        if known:
            log.info(
                "Skipping %d previously isolated unavailable videos in stage=%s: %s",
                len(known),
                stage,
                sorted(known),
            )
        data = (
            self.api.videos(request_ids)
            if request_ids
            else {"items": [], "_skipped": []}
        )
        skipped = data.get("_skipped", [])
        if skipped:
            t = now_iso()
            with self.db.tx() as con:
                for failure in skipped:
                    con.execute(
                        """INSERT INTO video_failures(run_id,video_id,stage,channel_id,target_video_id,endpoint,status_code,reason,message,first_seen_at,last_seen_at,attempts)
                      VALUES(?,?,?,?,?,?,?,?,?,?,?,1)
                      ON CONFLICT(run_id,video_id,stage) DO UPDATE SET
                      channel_id=excluded.channel_id,target_video_id=excluded.target_video_id,endpoint=excluded.endpoint,
                      status_code=excluded.status_code,reason=excluded.reason,message=excluded.message,
                      last_seen_at=excluded.last_seen_at,attempts=attempts+1""",
                        (
                            self.run_id,
                            failure["video_id"],
                            stage,
                            channel_id,
                            target_video_id,
                            failure.get("endpoint", "videos.list"),
                            failure.get("status_code"),
                            failure.get("reason"),
                            failure.get("message"),
                            t,
                            t,
                        ),
                    )
                    log.warning(
                        "Skipping unavailable video stage=%s video_id=%s status=%s reason=%s target=%s",
                        stage,
                        failure["video_id"],
                        failure.get("status_code"),
                        failure.get("reason"),
                        target_video_id,
                    )
        return data.get("items", [])

    def _score_checkpoint(
        self, processed: int, total: int, current_video_id: str | None = None
    ) -> None:
        elapsed = max(0.0, time.monotonic() - self.started_monotonic)
        rate = processed / elapsed if processed and elapsed else 0
        eta = (total - processed) / rate if rate else None
        message = (
            f"Scoring progress: {processed}/{total}; elapsed={elapsed:.0f}s"
            + (f"; ETA={eta:.0f}s" if eta is not None else "")
            + (f"; current={current_video_id}" if current_video_id else "")
        )
        self.db.score_checkpoint(
            self.run_id, processed, total, current_video_id, message
        )
        log.info("%s run_id=%s", message, self.run_id)

    def enrich(self):
        self.db.set_run(self.run_id, status="running", stage="enrich")
        with self.db.connect() as con:
            ids = [
                r[0]
                for r in con.execute(
                    "SELECT video_id FROM run_videos WHERE run_id=?", (self.run_id,)
                )
            ]
        n = 0
        batch_total = max(1, math.ceil(len(ids) / 50))
        batch_index = 0
        for batch in chunks(ids):
            self._active()
            items = self._fetch_video_items(batch, "enrich")
            self._upsert_videos(items)
            n += len(items)
            batch_index += 1
            elapsed = max(0.001, time.monotonic() - self.started_monotonic)
            eta = (batch_total - batch_index) * (elapsed / batch_index)
            log.info(
                "Enrichment progress batch=%d/%d enriched=%d elapsed=%.0fs ETA=%.0fs api_requests=%d cache_hits=%d",
                batch_index,
                batch_total,
                n,
                elapsed,
                eta,
                getattr(self.api, "stats", {}).get("api_requests", 0),
                getattr(self.api, "stats", {}).get("cache_hits", 0),
            )
        self.db.set_run(self.run_id, enriched_count=n, stage="enriched")
        return n

    def _filter_reason(self, row) -> str | None:
        f = self.cfg["filters"]
        if row["duration_seconds"] is None:
            return "missing_duration"
        if (
            not float(f["min_duration_minutes"]) * 60
            <= row["duration_seconds"]
            <= float(f["max_duration_minutes"]) * 60
        ):
            return "duration"
        if row["publication_date"] is None:
            return "missing_publication_date"
        a = age_days(row["publication_date"])
        if not float(f["min_age_days"]) <= a <= float(f["max_age_days"]):
            return "publication_age"
        if row["views"] is None:
            return "missing_views"
        if row["views"] < int(f["min_views"]):
            return "minimum_views"
        if row["live_broadcast_content"] not in (None, "none"):
            return "live_or_upcoming"
        if row["subscriber_count"] is None:
            return "hidden_or_missing_subscribers"
        if (
            not int(f["min_subscribers"])
            <= row["subscriber_count"]
            <= int(f["max_subscribers"])
        ):
            return "subscriber_range"
        if f.get("require_english"):
            lang = row["detected_language"]
            conf = row["language_confidence"]
            if lang is None and f.get("unknown_language") == "exclude":
                return "unknown_language"
            if (
                lang
                and lang != "en"
                and (
                    conf is None
                    or conf >= float(self.cfg["language"]["confidence_threshold"])
                )
            ):
                return "non_english"
        return None

    def _channel_upload_ids(
        self, playlist_id: str, max_items: int
    ) -> tuple[list[str], bool]:
        ids = []
        token = None
        while len(ids) < max_items:
            self._active()
            data = self.api.playlist_items(playlist_id, token)
            ids += [
                x.get("contentDetails", {}).get("videoId")
                for x in data.get("items", [])
                if x.get("contentDetails", {}).get("videoId")
            ]
            token = data.get("nextPageToken")
            if not token:
                break
        return ids[:max_items], bool(token and len(ids) >= max_items)

    def score(self):
        self.db.set_run(self.run_id, status="running", stage="score")
        with self.db.connect() as con:
            total = int(
                con.execute(
                    "SELECT COUNT(*) FROM run_videos WHERE run_id=?", (self.run_id,)
                ).fetchone()[0]
            )
            rows = con.execute(
                """SELECT v.*,c.name channel_name,c.subscriber_count,c.uploads_playlist_id
              FROM run_videos rv JOIN videos v USING(video_id) LEFT JOIN channels c USING(channel_id)
              WHERE rv.run_id=? AND rv.state NOT IN ('qualified','scored','excluded') ORDER BY v.video_id""",
                (self.run_id,),
            ).fetchall()
        processed = total - len(rows)
        self._score_checkpoint(processed, total, None)
        channel_baseline_cache: dict[str, tuple[list[str], list[dict], bool]] = {}
        for target in rows:
            self._active()
            vid = target["video_id"]
            self._score_checkpoint(processed, total, vid)
            reason = self._filter_reason(target)
            if reason:
                with self.db.tx() as con:
                    con.execute(
                        "UPDATE run_videos SET state='excluded',exclusion_reason=? WHERE run_id=? AND video_id=?",
                        (reason, self.run_id, vid),
                    )
                processed += 1
                self._score_checkpoint(processed, total, None)
                continue
            if not target["uploads_playlist_id"]:
                with self.db.tx() as con:
                    con.execute(
                        "UPDATE run_videos SET state='excluded',exclusion_reason='missing_uploads_playlist' WHERE run_id=? AND video_id=?",
                        (self.run_id, vid),
                    )
                processed += 1
                self._score_checkpoint(processed, total, None)
                continue
            channel_id = target["channel_id"]
            if channel_id in channel_baseline_cache:
                ids, samples, scan_truncated = channel_baseline_cache[channel_id]
                log.info(
                    "Reused channel baseline channel_id=%s samples=%d",
                    channel_id,
                    len(samples),
                )
            else:
                ids, scan_truncated = self._channel_upload_ids(
                    target["uploads_playlist_id"],
                    int(self.cfg["baseline"]["max_uploads_to_scan"]),
                )
                for batch in chunks(ids):
                    items = self._fetch_video_items(batch, "baseline", channel_id, vid)
                    self._upsert_videos(
                        items, detect=False, record_run_observation=False
                    )
                samples = []
                with self.db.connect() as con:
                    for part in chunks(ids, 500):  # stay below SQLite variable limits
                        placeholders = ",".join("?" * len(part))
                        samples += [
                            dict(x)
                            for x in con.execute(
                                f"SELECT * FROM videos WHERE video_id IN ({placeholders})",
                                part,
                            )
                        ]
                channel_baseline_cache[channel_id] = (ids, samples, scan_truncated)
            target_pub = parse_dt(target["publication_date"])
            prepared = []
            for sample in samples:
                if (
                    sample["video_id"] == vid
                    or not sample["publication_date"]
                    or not sample["duration_seconds"]
                    or sample["views"] is None
                ):
                    continue
                if sample["live_broadcast_content"] not in (None, "none"):
                    continue
                before = parse_dt(sample["publication_date"]) < target_pub
                if self.cfg["baseline"].get("prefer_before_target") and not before:
                    continue
                a = age_days(sample["publication_date"])
                if a <= 0:
                    continue
                prepared.append(
                    {
                        **sample,
                        "age_days": a,
                        "published_ts": parse_dt(
                            sample["publication_date"]
                        ).timestamp(),
                        "published_before_target": before,
                    }
                )
            tdict = dict(target)
            with self.db.connect() as con:
                obs = con.execute(
                    "SELECT observed_at FROM run_video_observations WHERE run_id=? AND video_id=?",
                    (self.run_id, vid),
                ).fetchone()
            # age at the time the target's views were observed, not at (possibly much later) score time
            tdict["age_days"] = age_days(
                target["publication_date"], parse_dt(obs["observed_at"]) if obs else None
            )
            result, selected = score_target(
                tdict,
                prepared,
                self.cfg["baseline"],
                int(self.cfg["filters"]["min_reliable_baseline"]),
            )
            warnings = list(result.warnings)
            if scan_truncated:
                warnings.append("baseline_upload_scan_truncated")
            if target["language_detection_source"] == "unknown":
                warnings.append("unknown_language")
            with self.db.tx() as con:
                con.execute(
                    "DELETE FROM baseline_samples WHERE run_id=? AND target_video_id=?",
                    (self.run_id, vid),
                )
                for sample in selected:
                    con.execute(
                        "INSERT INTO baseline_samples(run_id,target_video_id,sample_video_id,sample_age_days,sample_views,duration_ratio,published_before_target,selected) VALUES(?,?,?,?,?,?,?,1)",
                        (
                            self.run_id,
                            vid,
                            sample["video_id"],
                            sample["age_days"],
                            sample["views"],
                            sample["duration_seconds"] / target["duration_seconds"],
                            int(sample["published_before_target"]),
                        ),
                    )
                con.execute(
                    """INSERT OR REPLACE INTO scores(
                    run_id,video_id,outlier_score,expected_views,baseline_median_views,baseline_sample_size,
                    score_method,score_reliable,duration_match_method,model_slope,model_mad_log,
                    raw_model_slope,used_model_slope,slope_clamp_direction,model_log_mad,warning_flags,computed_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (
                        self.run_id,
                        vid,
                        result.score,
                        result.expected,
                        result.median_views,
                        result.n,
                        result.method,
                        int(result.reliable),
                        result.duration_method,
                        result.used_slope,
                        result.model_log_mad,
                        result.raw_slope,
                        result.used_slope,
                        result.slope_clamp_direction,
                        result.model_log_mad,
                        json.dumps(sorted(set(warnings))),
                        now_iso(),
                    ),
                )
                ok = result.score is not None and result.score >= float(
                    self.cfg["filters"]["min_outlier_score"]
                )
                ok = ok and (
                    result.reliable
                    or (
                        not self.cfg["filters"]["reliable_only"]
                        and self.cfg["filters"].get("include_fallback_scores")
                    )
                )
                con.execute(
                    "UPDATE run_videos SET state=?,exclusion_reason=? WHERE run_id=? AND video_id=?",
                    (
                        "qualified" if ok else "scored",
                        None
                        if ok
                        else (
                            "insufficient_baseline"
                            if result.score is None
                            else "below_min_outlier_score"
                            if result.score < float(self.cfg["filters"]["min_outlier_score"])
                            else "unreliable_baseline"
                        ),
                        self.run_id,
                        vid,
                    ),
                )
            processed += 1
            self._score_checkpoint(processed, total, None)
        with self.db.connect() as con:
            qualifying = int(
                con.execute(
                    "SELECT COUNT(*) FROM run_videos WHERE run_id=? AND state='qualified'",
                    (self.run_id,),
                ).fetchone()[0]
            )
        if "opportunity" in self.cfg:
            from .insights import compute_insights

            # Insights first: if they fail the stage stays "score" and a resume redoes only this step.
            compute_insights(self.db, self.run_id, self.cfg)
        self.db.set_run(
            self.run_id,
            scored_count=qualifying,
            stage="scored",
            score_processed_count=total,
            score_total_count=total,
            score_current_video_id=None,
            message=f"Scoring complete: {total}/{total}",
        )
        return qualifying

    def run_all(self):
        try:
            row = self.db.run(self.run_id)
            stage = row["stage"]
            if stage in ("created", "discover"):
                self.discover()
                stage = "discovered"
            if stage in ("discovered", "enrich"):
                self.enrich()
                stage = "enriched"
            if stage in ("enriched", "score"):
                self.score()
            self.db.set_run(
                self.run_id,
                status="completed",
                stage="completed",
                message="Run completed",
            )
        except QuotaBudgetExceeded as exc:
            self.db.set_run(self.run_id, status="quota_paused", message=str(exc))
            raise
        except InterruptedError as exc:
            self.db.set_run(self.run_id, message=str(exc))
            raise
        except Exception as exc:
            self.db.set_run(self.run_id, status="failed", message=str(exc))
            raise
