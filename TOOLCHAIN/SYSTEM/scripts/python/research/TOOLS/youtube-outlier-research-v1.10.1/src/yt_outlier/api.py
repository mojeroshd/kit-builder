from __future__ import annotations

import hashlib
import json
import logging
import os
import sqlite3
import random
import re
import time
from datetime import UTC, datetime, timedelta
from typing import Any

import requests

from .db import Database, now_iso
from .quota import (
    bucket_budget,
    endpoint_bucket,
    pool_budget,
    search_in_pool,
    search_call_cap,
    endpoint_cost,
    expected_reset_time,
    quota_usage_date,
    validate_quota_config,
)

log = logging.getLogger(__name__)
_SECRET_RE = re.compile(r"(?i)\b(key|access_token|api_key|token)=[^&\s'\"<>)]+")
RETRYABLE_403_REASONS = {"ratelimitexceeded", "userratelimitexceeded"}
VIDEOS_CHUNK = 50


def redact_secrets(text: object) -> str:
    """Strip API keys / tokens from anything that may be logged or shown to the user."""
    return _SECRET_RE.sub(lambda m: f"{m.group(1)}=REDACTED", str(text))


BASE = "https://www.googleapis.com/youtube/v3"


class QuotaBudgetExceeded(RuntimeError):
    def __init__(
        self,
        message: str,
        bucket: str | None = None,
        reset_time: str | None = None,
        server_reported: bool = False,
    ):
        self.bucket = bucket
        self.reset_time = reset_time or expected_reset_time()
        self.server_reported = server_reported
        label = f" ({bucket} bucket)" if bucket else ""
        super().__init__(f"{message}{label}. Expected quota reset: {self.reset_time}")


class YouTubeAPIError(RuntimeError):
    def __init__(
        self,
        message: str,
        *,
        endpoint: str | None = None,
        status_code: int | None = None,
        reasons: list[str] | None = None,
        params: dict | None = None,
    ):
        super().__init__(message)
        self.endpoint = endpoint
        self.status_code = status_code
        self.reasons = reasons or []
        self.params = params or {}


class YouTubeAPI:
    def __init__(
        self, db: Database, cfg: dict, session: requests.Session | None = None
    ):
        self.db, self.cfg = db, cfg
        self.session = session or requests.Session()
        self.api_profile = str(cfg.get("api_profile", "legacy-default"))
        self.api_key_env = str(cfg.get("api_key_env", "YOUTUBE_API_KEY"))
        self.key = os.getenv(self.api_key_env)
        self.stats = {"api_requests": 0, "cache_hits": 0}
        self.oauth = os.getenv("YOUTUBE_OAUTH_TOKEN")
        validate_quota_config(cfg)
        if not self.key:
            raise YouTubeAPIError(
                f"{self.api_key_env} is missing; set it in .env or the environment"
            )

    def _cache_key(self, endpoint: str, params: dict) -> str:
        safe = {k: v for k, v in params.items() if k != "key"}
        return hashlib.sha256(
            (
                endpoint + json.dumps(safe, sort_keys=True, separators=(",", ":"))
            ).encode()
        ).hexdigest()

    def _ttl(self, endpoint: str) -> float:
        c = self.cfg["cache"]
        return {
            "search": c["search_ttl_hours"],
            "videos": c["metadata_ttl_hours"],
            "channels": c["channel_ttl_hours"],
            "playlistItems": c["playlist_ttl_hours"],
            "captions": c["captions_ttl_hours"],
            "commentThreads": c["metadata_ttl_hours"],
        }[endpoint]

    def _spent(self, bucket: str) -> int:
        day = quota_usage_date()
        with self.db.connect() as con:
            return int(
                con.execute(
                    "SELECT COALESCE(SUM(actual_units),0) FROM quota_usage WHERE api_profile=? AND usage_date=? AND bucket=?",
                    (self.api_profile, day, bucket),
                ).fetchone()[0]
            )

    def _reserve(self, method: str, bucket: str, cost: int) -> None:
        """Atomically check bucket + shared-pool budgets and record the spend.

        Runs in one BEGIN IMMEDIATE transaction so two processes sharing a database
        cannot both pass the check and overspend."""
        day = quota_usage_date()
        con = self.db.connect()
        try:
            con.execute("BEGIN IMMEDIATE")
            rows = con.execute(
                "SELECT bucket,COALESCE(SUM(actual_units),0) u,COALESCE(SUM(request_count),0) n FROM quota_usage "
                "WHERE api_profile=? AND usage_date=? GROUP BY bucket",
                (self.api_profile, day),
            ).fetchall()
            spent = {r["bucket"]: int(r["u"]) for r in rows}
            calls = {r["bucket"]: int(r["n"]) for r in rows}
            # Search is capped by CALLS (request_count), never by units, so rows written under either quota model
            # count the same (audit-2 N4: mixed 1-unit and 100-unit rows must not reopen the cap).
            if bucket == "search":
                if calls.get("search", 0) + 1 > search_call_cap(self.cfg):
                    con.rollback()
                    raise QuotaBudgetExceeded(
                        f"Stopping before {method}: daily search-call cap would be exceeded", bucket)
            elif spent.get(bucket, 0) + cost > bucket_budget(self.cfg, bucket):
                con.rollback()
                raise QuotaBudgetExceeded(
                    f"Stopping before {method}: daily bucket budget would be exceeded",
                    bucket,
                )
            in_pool = search_in_pool(self.cfg)
            # In the shared-pool model every recorded search call is priced at the current (>=100) search cost.
            search_cost = endpoint_cost(self.cfg, "search.list")
            pool_spent = sum(v for b, v in spent.items() if b != "search") + (
                calls.get("search", 0) * search_cost if in_pool else 0)
            pool_cost = cost if (bucket != "search" or in_pool) else 0
            if pool_cost and pool_spent + pool_cost > pool_budget(self.cfg):
                con.rollback()
                raise QuotaBudgetExceeded(
                    f"Stopping before {method}: shared daily quota pool would be exceeded",
                    "shared pool",
                )
            self._record(method, bucket, cost, con=con)
            con.commit()
        finally:
            con.close()

    def _record(
        self,
        method: str,
        bucket: str,
        cost: int,
        estimated: int | None = None,
        con: sqlite3.Connection | None = None,
    ) -> None:
        day = quota_usage_date()
        if con is None:
            with self.db.tx() as own:
                self._record(method, bucket, cost, estimated, con=own)
            return
        con.execute(
            """INSERT INTO quota_usage(api_profile,usage_date,bucket,endpoint,estimated_units,actual_units,request_count)
          VALUES(?,?,?,?,?,?,1) ON CONFLICT(api_profile,usage_date,bucket,endpoint) DO UPDATE SET
          estimated_units=estimated_units+excluded.estimated_units,
          actual_units=actual_units+excluded.actual_units,request_count=request_count+1""",
            (
                self.api_profile,
                day,
                bucket,
                method,
                estimated if estimated is not None else cost,
                cost,
            ),
        )

    @staticmethod
    def _server_quota_exhausted(
        status_code: int, reasons: list[str], message: str
    ) -> bool:
        if status_code not in {403, 429}:
            return False
        normalized = {str(x).lower() for x in reasons}
        text = (message or "").lower()
        return bool(
            normalized & {"quotaexceeded", "dailylimitexceeded"}
            or (
                "quota exceeded" in text
                and ("quota metric" in text or "per day" in text)
            )
            or ("search queries" in text and ("limit" in text or "quota" in text))
        )

    @staticmethod
    def _reported_bucket(default_bucket: str, message: str) -> str:
        return (
            "search" if "search queries" in (message or "").lower() else default_bucket
        )

    def request(
        self, endpoint: str, params: dict[str, Any], *, authorized=False, use_cache=True
    ) -> dict:
        method = f"{endpoint}.list"
        cost = endpoint_cost(self.cfg, method)
        bucket = endpoint_bucket(method)
        params = {k: v for k, v in params.items() if v is not None}
        if endpoint == "videos":
            if "myRating" in params:
                raise YouTubeAPIError(
                    "myRating is forbidden for public video lookup",
                    endpoint=method,
                    params=params,
                )
            unexpected = sorted(set(params) - {"part", "id"})
            if unexpected:
                raise YouTubeAPIError(
                    f"Unexpected videos.list parameter(s): {', '.join(unexpected)}",
                    endpoint=method,
                    params=params,
                )
        key = self._cache_key(endpoint, params)
        if use_cache:
            with self.db.connect() as con:
                row = con.execute(
                    "SELECT response_json FROM api_cache WHERE cache_key=? AND expires_at>?",
                    (key, now_iso()),
                ).fetchone()
            if row:
                try:
                    cached = json.loads(row[0])
                    if not isinstance(cached, dict):
                        raise TypeError("cached response is not an object")
                    self.stats["cache_hits"] += 1
                    log.info(
                        "cache_hit endpoint=%s profile=%s", method, self.api_profile
                    )
                    return cached
                except (json.JSONDecodeError, TypeError, ValueError):
                    log.warning(
                        "Discarding corrupt cache entry endpoint=%s cache_key=%s",
                        method,
                        key[:12],
                    )
                    with self.db.tx() as con:
                        con.execute("DELETE FROM api_cache WHERE cache_key=?", (key,))
        request_params = dict(params)
        headers = {"User-Agent": "kit-builder-youtube-outlier-research/1.10.1"}
        if authorized:
            if not self.oauth:
                raise YouTubeAPIError(
                    "Caption lookup enabled but YOUTUBE_OAUTH_TOKEN is missing"
                )
            headers["Authorization"] = f"Bearer {self.oauth}"
        else:
            request_params["key"] = self.key
        retries = int(self.cfg["runtime"]["max_retries"])
        base = float(self.cfg["runtime"]["backoff_base_seconds"])
        for attempt in range(retries + 1):
            exhausted = self.db.server_bucket_exhaustion(self.api_profile, bucket)
            if exhausted:
                raise QuotaBudgetExceeded(
                    f"YouTube previously reported this quota bucket exhausted for profile {self.api_profile}",
                    bucket,
                    exhausted["reset_at"],
                    True,
                )
            r = None
            # Count every attempted network request conservatively; even invalid API calls may consume quota.
            self._reserve(method, bucket, cost)
            try:
                self.stats["api_requests"] += 1
                log.info(
                    "api_request endpoint=%s profile=%s attempt=%d",
                    method,
                    self.api_profile,
                    attempt + 1,
                )
                r = self.session.get(
                    f"{BASE}/{endpoint}",
                    params=request_params,
                    headers=headers,
                    timeout=self.cfg["runtime"]["request_timeout_seconds"],
                    allow_redirects=False,
                )
                # Persist the actual response status before interpreting any body.
                with self.db.tx() as con:
                    con.execute(
                        "INSERT INTO provider_http_status(api_profile,endpoint,http_status,observed_at) VALUES(?,?,?,?)",
                        (self.api_profile, method, r.status_code, now_iso()),
                    )
                log.info("api_response endpoint=%s profile=%s status=%s", method, self.api_profile, r.status_code)
                malformed_json = False
                try:
                    data = r.json() if r.content else {}
                except (ValueError, json.JSONDecodeError):
                    data = {}
                    malformed_json = True
                if 200 <= r.status_code < 300:
                    if malformed_json or not isinstance(data, dict):
                        if attempt == retries:
                            raise YouTubeAPIError(
                                f"{method} returned malformed JSON after retries",
                                endpoint=method,
                                status_code=r.status_code,
                                params=params,
                            )
                        delay = min(30.0, base * (2**attempt) + random.random() * 0.25)
                        time.sleep(delay)
                        continue
                    exp = (
                        datetime.now(UTC) + timedelta(hours=self._ttl(endpoint))
                    ).isoformat()
                    with self.db.tx() as con:
                        con.execute(
                            "INSERT OR REPLACE INTO api_cache(cache_key,endpoint,params_json,response_json,fetched_at,expires_at) VALUES(?,?,?,?,?,?)",
                            (
                                key,
                                endpoint,
                                json.dumps(params, sort_keys=True),
                                json.dumps(data),
                                now_iso(),
                                exp,
                            ),
                        )
                    return data
                err = data.get("error")
                err = err if isinstance(err, dict) else {}
                reasons = [
                    e.get("reason")
                    for e in (err.get("errors") or [])
                    if isinstance(e, dict) and e.get("reason")
                ]
                message = redact_secrets(err.get("message") or r.text[:300])
                for secret in (self.key, self.oauth):
                    if secret:
                        message = message.replace(secret, "[REDACTED]")
                safe_params = {
                    k: v
                    for k, v in params.items()
                    if k.lower() not in {"key", "access_token", "authorization"}
                }
                log.error(
                    "youtube_api_failure endpoint=%s status=%s reasons=%s params=%s myRating_present=%s",
                    method,
                    r.status_code,
                    reasons,
                    safe_params,
                    "myRating" in params,
                )
                if self._server_quota_exhausted(r.status_code, reasons, message):
                    reported_bucket = self._reported_bucket(bucket, message)
                    reset = expected_reset_time()
                    self.db.record_server_quota_exhaustion(
                        self.api_profile,
                        reported_bucket,
                        method,
                        r.status_code,
                        reasons,
                        message,
                        reset,
                    )
                    raise QuotaBudgetExceeded(
                        f"YouTube server reported quota exhausted for profile {self.api_profile}: {message}",
                        reported_bucket,
                        reset,
                        True,
                    )
                transient = r.status_code in {429, 500, 502, 503, 504} or (
                    r.status_code == 403
                    and {str(x).lower() for x in reasons} & RETRYABLE_403_REASONS
                )
                if not transient or attempt == retries:
                    raise YouTubeAPIError(
                        f"{method} failed ({r.status_code}): {message}",
                        endpoint=method,
                        status_code=r.status_code,
                        reasons=reasons,
                        params=safe_params,
                    )
            except (requests.Timeout, requests.ConnectionError) as exc:
                if attempt == retries:
                    raise YouTubeAPIError(
                        "Temporary API network failure after retries: "
                        + redact_secrets(type(exc).__name__ + ": " + str(exc))[:300]
                    ) from None
            retry_after = (
                getattr(r, "headers", {}).get("Retry-After")
                if "r" in locals()
                else None
            )
            try:
                delay = (
                    float(retry_after)
                    if retry_after is not None
                    else base * (2**attempt) + random.random() * 0.25
                )
            except (TypeError, ValueError):
                delay = base * (2**attempt) + random.random() * 0.25
            time.sleep(min(60.0, max(0.0, delay)))
        raise AssertionError("unreachable")

    def search(self, **params):
        return self.request("search", params)

    @staticmethod
    def _isolatable_video_403(exc: YouTubeAPIError) -> bool:
        """Return true only for item-level/public-metadata 403s worth bisecting.

        Project-wide credential, API-enable, and access errors affect every ID and
        must be surfaced immediately instead of spending quota recursively.
        """
        reasons = {str(reason).lower() for reason in exc.reasons}
        message = str(exc).lower()
        globally_permanent = {
            "accessnotconfigured",
            "apikeyinvalid",
            "forbiddenfornonlinkowner",
            "iprefererblocked",
            "keyexpired",
            "keyinvalid",
        }
        if reasons & globally_permanent:
            return False
        return bool(
            reasons & {"forbidden", "videonotfound"}
            or "user rating" in message
            or "myrating" in message
            or "deleted" in message
            or "private" in message
            or "unavailable" in message
        )

    def videos(self, ids: list[str], use_cache: bool = True):
        """Fetch public scoring metadata, isolating permanent 403s to one video ID."""
        ids = list(dict.fromkeys(x for x in ids if x))
        if not ids:
            return {"items": [], "_skipped": []}
        if len(ids) > VIDEOS_CHUNK:
            items: list = []
            skipped: list = []
            for i in range(0, len(ids), VIDEOS_CHUNK):
                part = self.videos(ids[i : i + VIDEOS_CHUNK], use_cache=use_cache)
                items += part.get("items", [])
                skipped += part.get("_skipped", [])
            return {"items": items, "_skipped": skipped}
        params = {"part": "snippet,contentDetails,statistics", "id": ",".join(ids)}
        try:
            data = self.request("videos", params, use_cache=use_cache)
        except YouTubeAPIError as exc:
            if exc.status_code != 403 or not self._isolatable_video_403(exc):
                raise
            log.error(
                "videos_batch_isolation endpoint=videos.list status=403 reasons=%s batch_size=%d video_ids=%s params=%s myRating_present=false",
                exc.reasons,
                len(ids),
                ids,
                params,
            )
            if len(ids) > 1:
                middle = len(ids) // 2
                left = self.videos(ids[:middle], use_cache=use_cache)
                right = self.videos(ids[middle:], use_cache=use_cache)
                return {
                    "items": left.get("items", []) + right.get("items", []),
                    "_skipped": left.get("_skipped", []) + right.get("_skipped", []),
                }
            return {
                "items": [],
                "_skipped": [
                    {
                        "video_id": ids[0],
                        "endpoint": "videos.list",
                        "status_code": 403,
                        "reason": ",".join(exc.reasons) or "forbidden",
                        "message": str(exc),
                    }
                ],
            }
        returned = {item.get("id") for item in data.get("items", [])}
        missing = [
            {
                "video_id": vid,
                "endpoint": "videos.list",
                "status_code": 200,
                "reason": "notReturned",
                "message": "Video was not returned; it may be deleted, private, or unavailable",
            }
            for vid in ids
            if vid not in returned
        ]
        data["_skipped"] = missing
        return data

    def channels(self, ids: list[str]):
        if not ids:
            return {"items": []}
        return self.request(
            "channels",
            {"part": "snippet,statistics,contentDetails", "id": ",".join(ids)},
        )

    def playlist_items(self, playlist_id: str, page_token: str | None = None):
        return self.request(
            "playlistItems",
            {
                "part": "contentDetails,snippet",
                "playlistId": playlist_id,
                "maxResults": 50,
                "pageToken": page_token,
            },
        )

    def captions(self, video_id: str):
        return self.request(
            "captions", {"part": "snippet", "videoId": video_id}, authorized=True
        )
