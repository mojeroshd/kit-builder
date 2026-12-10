#!/usr/bin/env python3
"""Standalone revival entries (owner order 2026-12-10, workstream 11).

Thin, project-free entries on the EXISTING yt_outlier quota transport
(TOOLCHAIN/.../youtube-outlier-research-v1.10.1): every Data API call goes
through YouTubeAPI.request, so quota is reserved, recorded in the state
DB's quota_usage ledger, and capped by the shipped config.example.yaml
(bucketed model). The front_* project/consent wrappers stay as they are;
these entries exist so Gate-1 / comment-mining / checkpoint work no longer
needs a front project to run at all.

State (quota DB + cache) lives outside the repo: --state-dir, else
$YT_REVIVAL_STATE_DIR, else <workspace>/studio-work/runtime/yt-revival/
where <workspace> is $TIMELEDGER_WORKSPACE or derived from this repo's
location (the repo's grandparent — on the owner's machine ~/workspace). API key: $YOUTUBE_API_KEY or $YOUTUBE_API_KEY_FILE or
<workspace>/user/files/API-YouTube.txt (read into the environment only,
never printed). No absolute home paths are baked in: every machine-local
location resolves from the environment or relative to the repo, so the
entries run from any clone. runtime.max_retries is forced to 0: no
hidden quota burn.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1"
CONFIG_EXAMPLE = (ROOT / "TOOLCHAIN/SYSTEM/config/research/TOOLS/"
                  "youtube-outlier-research-v1.10.1/config.example.yaml")


def _workspace() -> Path:
    """Owner workspace root: $TIMELEDGER_WORKSPACE, else derived from
    the repo location (repo = <workspace>/studio-work/kit-builder, so
    the workspace is ROOT's grandparent). Portable: no baked
    absolute home path, and any clone can point the env var elsewhere."""
    env = os.getenv("TIMELEDGER_WORKSPACE")
    if env:
        return Path(env).expanduser()
    return ROOT.parents[1] if len(ROOT.parents) > 1 else ROOT.parent


def _env_path(name: str, default: Path) -> Path:
    env = os.getenv(name)
    return Path(env).expanduser() if env else default


WORKSPACE = _workspace()
RUNTIME = WORKSPACE / "studio-work" / "runtime"
DEFAULT_STATE = _env_path("YT_REVIVAL_STATE_DIR", RUNTIME / "yt-revival")
KEY_FILE = _env_path("YOUTUBE_API_KEY_FILE",
                     WORKSPACE / "user" / "files" / "API-YouTube.txt")
sys.path.insert(0, str(TOOL / "src"))
_deps_env = os.getenv("YT_REVIVAL_DEPS_DIRS")
for _deps in ([Path(p).expanduser() for p in _deps_env.split(os.pathsep) if p]
              if _deps_env else [RUNTIME / "kitdeps", RUNTIME / "kitdeps313"]):
    if _deps.is_dir():  # recorded deps home (langdetect etc.), not on system python
        sys.path.append(str(_deps))

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def today() -> str:
    return datetime.now(UTC).date().isoformat()


def stamp() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def write_json(path: Path, doc: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------- transport
def make_api(state_dir: Path | None = None):
    """(api, cfg, db) on the existing quota transport; quota ledger in state DB."""
    from yt_outlier.api import YouTubeAPI
    from yt_outlier.config import load_config
    from yt_outlier.db import Database

    state = Path(state_dir) if state_dir else DEFAULT_STATE
    state.mkdir(parents=True, exist_ok=True)
    if not os.getenv("YOUTUBE_API_KEY") and KEY_FILE.exists():
        os.environ["YOUTUBE_API_KEY"] = KEY_FILE.read_text(encoding="utf-8").strip()
    cfg = load_config(CONFIG_EXAMPLE)
    cfg["database_path"] = str(state / "youtube_outliers.db")
    cfg["export"]["directory"] = str(state / "exports")
    cfg["runtime"]["max_retries"] = 0
    db = Database(cfg["database_path"])
    if not db.schema_path.exists():  # schema.sql is pinned under SYSTEM/assets, source under scripts/
        db.schema_path = (ROOT / "TOOLCHAIN/SYSTEM/assets/research/TOOLS/"
                          "youtube-outlier-research-v1.10.1/src/yt_outlier/schema.sql")
    db.init()
    return YouTubeAPI(db, cfg), cfg, db


def quota_today(db, cfg) -> dict:
    """Recorded quota spend today (Pacific usage date), by bucket and endpoint."""
    from yt_outlier.quota import quota_usage_date

    with db.connect() as con:
        rows = con.execute(
            "SELECT bucket,endpoint,COALESCE(SUM(actual_units),0),COALESCE(SUM(request_count),0)"
            " FROM quota_usage WHERE api_profile=? AND usage_date=? GROUP BY bucket,endpoint",
            (str(cfg.get("api_profile", "legacy-default")), quota_usage_date())).fetchall()
    return {"usage_date": quota_usage_date(),
            "rows": [{"bucket": r[0], "endpoint": r[1], "units": int(r[2]), "calls": int(r[3])}
                     for r in rows]}


def quota_delta(before: dict, after: dict) -> dict:
    def keyed(d):
        return {(r["bucket"], r["endpoint"]): (r["units"], r["calls"]) for r in d["rows"]}
    b, a = keyed(before), keyed(after)
    rows = []
    for k in sorted(set(a) | set(b)):
        du = a.get(k, (0, 0))[0] - b.get(k, (0, 0))[0]
        dc = a.get(k, (0, 0))[1] - b.get(k, (0, 0))[1]
        if du or dc:
            rows.append({"bucket": k[0], "endpoint": k[1], "units": du, "calls": dc})
    return {"usage_date": after["usage_date"], "spent": rows,
            "total_units": sum(r["units"] for r in rows),
            "total_calls": sum(r["calls"] for r in rows)}


# ---------------------------------------------------------------- Gate-1 topic check
def topic_check_entry(topic: str, query: str, match: str, out: Path,
                      exclude: str = "", days: int = 180, state_dir=None) -> dict:
    """One candidate, Gate-1: yt_outlier topic-check (3 searches + stats)."""
    from yt_outlier import topic_check as TC

    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    topics_file = out / "topics.csv"
    with topics_file.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["topic", "query", "match", "exclude"])
        w.writeheader()
        w.writerow({"topic": topic, "query": query, "match": match, "exclude": exclude})
    api, cfg, db = make_api(state_dir)
    before = quota_today(db, cfg)
    topics = TC.read_topics(topics_file)
    result = TC.run(api, cfg, topics, {"days": days})
    quota = quota_delta(before, quota_today(db, cfg))
    paths = TC.write_outputs(result, topics, out,
                             {"api_requests": api.stats["api_requests"],
                              "cache_hits": api.stats["cache_hits"], "quota": quota})
    cands = [r for r in result["videos"] if r.get("candidate_eligible")]
    doc = {"schema": "timeledger.gate1-topic-check.v1", "date": today(),
           "observed_at": stamp(), "topic": topic, "query": query, "match": match,
           "summary": result["summary"], "quota": quota,
           "relevance_review": result.get("review_status"),
           "candidate_eligible": len(cands),
           "top_candidates": [{"video_id": r["video_id"], "title": r["title"],
                               "views": r["views"], "subscribers": r["subscribers"]}
                              for r in sorted(cands, key=lambda r: -(r["views"] or 0))[:5]],
           "note": ("verdict stays INSUFFICIENT until every keyword candidate gets a "
                    "relevance decision (yt_outlier topic-check-review); candidate "
                    "counts above are the pre-review evidence"),
           "files": [str(p) for p in paths]}
    write_json(out / "topic_check_entry.json", doc)
    return doc


# ---------------------------------------------------------------- discovery / outlier scoring
def outlier_score(views: int, subscribers: int | None, age_days: float) -> dict:
    """Gate-1 outlier evidence: views against the channel's subscriber base."""
    subs = subscribers if subscribers else None
    return {"views": views, "subscribers": subs,
            "views_per_subscriber": round(views / subs, 2) if subs else None,
            "views_per_day": round(views / max(age_days, 1.0), 1),
            "small_channel": bool(subs is not None and subs < 100_000)}


def outlier_entry(query: str, out: Path, max_results: int = 25, state_dir=None) -> dict:
    """Discovery + outlier scoring for one query: 1 search + videos + channels."""
    from yt_outlier.pipeline import age_days, parse_duration

    api, cfg, db = make_api(state_dir)
    before = quota_today(db, cfg)
    data = api.search(part="snippet", q=query, type="video", order="viewCount",
                      regionCode=cfg["search"]["region_code"],
                      relevanceLanguage=cfg["search"]["relevance_language"],
                      maxResults=max_results)
    ids = [it["id"]["videoId"] for it in data.get("items", []) if it.get("id", {}).get("videoId")]
    videos = api.videos(ids).get("items", []) if ids else []
    chan_ids = list(dict.fromkeys(v["snippet"]["channelId"] for v in videos))
    channels = {c["id"]: c for c in api.channels(chan_ids).get("items", [])} if chan_ids else {}
    quota = quota_delta(before, quota_today(db, cfg))
    rows = []
    for v in videos:
        sn, st = v.get("snippet", {}), v.get("statistics", {})
        chan = channels.get(sn.get("channelId"), {})
        cst = chan.get("statistics", {})
        subs = None if cst.get("hiddenSubscriberCount") else (
            int(cst["subscriberCount"]) if cst.get("subscriberCount") is not None else None)
        views = int(st.get("viewCount") or 0)
        rows.append({"video_id": v["id"], "title": sn.get("title", ""),
                     "channel": sn.get("channelTitle", ""), "channel_id": sn.get("channelId"),
                     "published": sn.get("publishedAt"),
                     "duration_seconds": parse_duration(v.get("contentDetails", {}).get("duration")),
                     **outlier_score(views, subs, age_days(sn["publishedAt"]))})
    rows.sort(key=lambda r: (r["views_per_subscriber"] is not None,
                             r["views_per_subscriber"] or 0), reverse=True)
    doc = {"schema": "timeledger.gate1-outlier.v1", "date": today(), "observed_at": stamp(),
           "query": query, "quota": quota, "videos": rows,
           "small_channel_outliers": [r for r in rows if r["small_channel"]
                                      and (r["views_per_subscriber"] or 0) >= 3]}
    write_json(Path(out) / f"outlier-{today()}.json", doc)
    return doc


# ---------------------------------------------------------------- comment mining (standing route)
def comments_entry(video_id: str, out: Path, limit: int = 50, state_dir=None) -> dict:
    """Top comments for one video via commentThreads.list (1 quota unit/call).

    THE standing comment-mining route (docs/CAPABILITIES.md). Output shape
    {comments:[{text,...}]} is what the comparison seal accepts.
    """
    if not VIDEO_ID.match(video_id or ""):
        raise ValueError(f"exact 11-char video id required, got {video_id!r}")
    api, cfg, db = make_api(state_dir)
    before = quota_today(db, cfg)
    data = api.comment_threads(video_id, max_results=min(max(limit, 1), 100))
    quota = quota_delta(before, quota_today(db, cfg))
    comments = []
    for it in data.get("items", []):
        top = it.get("snippet", {}).get("topLevelComment", {}).get("snippet", {})
        comments.append({"text": top.get("textDisplay", ""),
                         "author": top.get("authorDisplayName", ""),
                         "likes": top.get("likeCount", 0),
                         "published": top.get("publishedAt", ""),
                         "replies": it.get("snippet", {}).get("totalReplyCount", 0)})
    doc = {"schema": "timeledger.comments.v1", "date": today(), "observed_at": stamp(),
           "video_id": video_id, "source": "YouTube Data API v3 commentThreads.list order=relevance",
           "quota": quota, "comments": comments}
    write_json(Path(out) / "comments.json", doc)
    return doc


# ---------------------------------------------------------------- autocomplete (no key)
def parse_autocomplete(text: str) -> list[str]:
    """client=youtube wraps JSON in window.google.ac.h([...]); firefox is bare JSON."""
    text = text.strip()
    if text.startswith("window.google.ac.h("):
        text = text[len("window.google.ac.h("):].rstrip(");")
    data = json.loads(text)
    out = []
    for item in data[1]:
        out.append(item[0] if isinstance(item, list) else item)
    return out


def autocomplete_entry(query: str, out: Path) -> dict:
    """YouTube autocomplete completions for a query stem; dated Gate-1 evidence."""
    import requests

    last = None
    for attempt in range(3):
        try:
            r = requests.get("https://suggestqueries.google.com/complete/search",
                             params={"client": "youtube", "q": query},
                             headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
            r.raise_for_status()
            suggestions = parse_autocomplete(r.text)
            break
        except Exception as exc:  # proxy is flaky; bounded retry, then report plainly
            last = exc
            time.sleep(2 * (attempt + 1))
    else:
        raise RuntimeError(f"autocomplete fetch failed after 3 attempts: {last}")
    doc = {"schema": "timeledger.gate1-autocomplete.v1", "date": today(),
           "observed_at": stamp(), "query": query,
           "source": "suggestqueries.google.com client=youtube (no API key, no quota)",
           "suggestions": suggestions}
    write_json(Path(out) / f"autocomplete-{today()}.json", doc)
    return doc


# ---------------------------------------------------------------- Google Trends (direct endpoint)
def trends_direction(values: list[int]) -> dict:
    """Direction from a weekly interest series: last 12 points vs the 12 before."""
    if len(values) < 8:
        return {"direction": "insufficient_data", "points": len(values)}
    recent = values[-12:]
    prior = values[-24:-12] or values[:-12]
    r = sum(recent) / len(recent)
    p = sum(prior) / len(prior) if prior else 0.0
    direction = "rising" if r > p * 1.15 else "falling" if r < p * 0.85 else "flat"
    if p == 0 and r == 0:
        direction = "no_measurable_interest"
    return {"direction": direction, "recent_mean": round(r, 2),
            "prior_mean": round(p, 2), "points": len(values), "peak": max(values)}


def trends_entry(query: str, out: Path, geo: str = "US", timeframe: str = "today 5-y") -> dict:
    """Google Trends interest-over-time via the direct explore/multiline endpoints.

    No key, no pytrends dependency. property=youtube (search demand on
    YouTube itself); falls back to web search and records which was used.
    """
    import requests

    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
    try:  # warmup: explore returns HTML without session cookies
        s.get("https://trends.google.com/trends/", timeout=25)
    except Exception:
        pass
    last = None
    for prop in ("youtube", ""):
      for attempt in range(3):
        try:
            req = {"comparisonItem": [{"keyword": query, "geo": geo, "time": timeframe}],
                   "category": 0, "property": prop}
            r = s.get("https://trends.google.com/trends/api/explore",
                      params={"hl": "en-US", "tz": "300", "req": json.dumps(req)}, timeout=25)
            r.raise_for_status()
            widgets = json.loads(r.text.split("\n", 1)[1])["widgets"]
            widget = next(w for w in widgets if w.get("id") == "TIMESERIES")
            r = s.get("https://trends.google.com/trends/api/widgetdata/multiline",
                      params={"hl": "en-US", "tz": "300",
                              "req": json.dumps(widget["request"]),
                              "token": widget["token"]}, timeout=25)
            r.raise_for_status()
            timeline = json.loads(r.text.split("\n", 1)[1])["default"]["timelineData"]
            values = [int(p["value"][0]) for p in timeline]
            doc = {"schema": "timeledger.gate1-trends.v1", "date": today(),
                   "observed_at": stamp(), "query": query, "geo": geo,
                   "timeframe": timeframe, "property": prop or "web",
                   "source": "trends.google.com direct explore/multiline endpoints (no key)",
                   **trends_direction(values), "values": values}
            write_json(Path(out) / f"trends-{today()}.json", doc)
            return doc
        except Exception as exc:
            last = exc
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"Google Trends fetch failed (youtube and web): {last}")


# ---------------------------------------------------------------- transcripts
def _clean_vtt(text: str) -> str:
    lines, seen = [], set()
    for raw in text.splitlines():
        line = re.sub(r"<[^>]+>", "", raw).strip()
        if (not line or line.startswith(("WEBVTT", "Kind:", "Language:", "NOTE"))
                or "-->" in line or re.fullmatch(r"\d+", line) or line in seen):
            continue
        seen.add(line)
        lines.append(line)
    return "\n".join(lines) + "\n"


def _ytdlp_exe() -> str | None:
    """yt-dlp resolution, portable: $YT_DLP wins, then PATH, then the
    recorded runtime venvs under <workspace>/studio-work/runtime/
    (derived from the repo / $TIMELEDGER_WORKSPACE — no baked home)."""
    env = os.getenv("YT_DLP")
    if env:
        return env
    exe = shutil.which("yt-dlp")
    if exe:
        return exe
    for cand in sorted(RUNTIME.glob("*/ytvenv/bin/yt-dlp")) + \
            sorted(RUNTIME.glob("*/venv/bin/yt-dlp")):
        if cand.exists():
            return str(cand)
    return None


def _via_ytdlp(video_id: str, scratch: Path) -> str | None:
    exe = _ytdlp_exe()
    cmd = [exe] if exe else [sys.executable, "-m", "yt_dlp"]
    try:
        r = subprocess.run(cmd + ["--skip-download", "--write-auto-subs", "--write-subs",
                                  "--sub-langs", "en.*", "--sub-format", "vtt",
                                  "-o", str(scratch / "%(id)s"), "--",
                                  f"https://www.youtube.com/watch?v={video_id}"],
                           capture_output=True, text=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired):
        return None
    for vtt in sorted(scratch.glob(f"{video_id}*.vtt")):
        text = _clean_vtt(vtt.read_text(encoding="utf-8", errors="replace"))
        if text.strip():
            return text
    return None


def _via_innertube(video_id: str) -> str | None:
    """Innertube player captionTracks -> timedtext (json3). No key, no quota."""
    import requests

    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0"
    page = s.get(f"https://www.youtube.com/watch?v={video_id}", timeout=25)
    m = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', page.text)
    if not m:
        return None
    r = s.post("https://www.youtube.com/youtubei/v1/player",
               params={"key": m.group(1)},
               json={"context": {"client": {"clientName": "WEB",
                                            "clientVersion": "2.20240101.00.00"}},
                     "videoId": video_id}, timeout=25)
    r.raise_for_status()
    tracks = (r.json().get("captions", {}).get("playerCaptionsTracklistRenderer", {})
              .get("captionTracks", []))
    if not tracks:  # watch page carries the same track list
        m = re.search(r'"captionTracks":(\[\{.*?\}\])', page.text)
        if m:
            try:
                tracks = json.loads(m.group(1))
            except ValueError:
                tracks = []
    if not tracks:
        return None
    track = next((t for t in tracks if t.get("languageCode", "").startswith("en")), tracks[0])
    r = s.get(track["baseUrl"], params={"fmt": "json3"}, timeout=25)
    r.raise_for_status()
    lines = []
    for event in r.json().get("events", []):
        text = "".join(seg.get("utf8", "") for seg in event.get("segs", [])).strip()
        if text and (not lines or lines[-1] != text):
            lines.append(text)
    return "\n".join(lines) + "\n" if lines else None


def transcript_entry(video_id: str, packet: Path, owner_file: Path | None = None) -> dict:
    """Fetch one competitor transcript into packet/transcripts/ + typed manifest.

    Route order: yt-dlp captions -> Innertube/timedtext -> owner-supplied
    file (last resort). Manifest shape is the one the comparison seal
    accepts (episode_state._typed_transcript_problems): items typed
    'transcript' with file/origin/method/date/sha256, bytes preserved.
    """
    if not VIDEO_ID.match(video_id or ""):
        raise ValueError(f"exact 11-char video id required, got {video_id!r}")
    tdir = Path(packet) / "transcripts"
    tdir.mkdir(parents=True, exist_ok=True)
    text, method, origin = None, None, "agent_fetched"
    scratch = tdir / ".scratch"
    scratch.mkdir(exist_ok=True)
    try:
        text = _via_ytdlp(video_id, scratch)
        if text:
            method = "yt-dlp captions"
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if not text:
        try:
            text = _via_innertube(video_id)
        except Exception:
            text = None
        if text:
            method = "innertube timedtext captions"
    if not text and owner_file:
        text = Path(owner_file).read_text(encoding="utf-8")
        method, origin = "owner-supplied file", "owner_supplied"
    if not text:
        raise RuntimeError(
            f"no captions obtained for {video_id} via yt-dlp or Innertube/timedtext; "
            "record the gap plainly or supply the transcript with --owner-file "
            "(never substitute the description)")
    name = f"{video_id}.txt"
    raw = text.encode("utf-8")
    (tdir / name).write_bytes(raw)
    manifest_path = tdir / "manifest.json"
    doc = {"items": []}
    if manifest_path.exists():
        doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    doc["items"] = [i for i in doc.get("items", []) if i.get("file") != name]
    item = {"type": "transcript", "file": name, "video_id": video_id,
            "origin": origin, "method": method, "date": today(),
            "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
    doc["items"].append(item)
    write_json(manifest_path, doc)
    return {"schema": "timeledger.transcript-fetch.v1", "date": today(),
            "video_id": video_id, "item": item, "manifest": str(manifest_path)}


# ---------------------------------------------------------------- analytics checkpoint pull
ANALYTICS_SCOPE = "https://www.googleapis.com/auth/yt-analytics.readonly"
TOKEN_FILE = _env_path("YOUTUBE_OAUTH_TOKEN_FILE",
                       WORKSPACE / "user" / "files" / "YouTube-OAuth-Token.json")
CLIENT_FILE = _env_path("YOUTUBE_OAUTH_CLIENT_FILE",
                        WORKSPACE / "user" / "files" / "YouTube-OAuth-Client.json")


def analytics_entry(video_id: str, out: Path, checkpoint_day: int,
                    token_file: Path = TOKEN_FILE, client_file: Path = CLIENT_FILE) -> dict:
    """Read-only YouTube Analytics pull for a day-7/14/30 checkpoint.

    Executed attempt, honest outcome: refreshes the existing OAuth token
    and queries the Analytics API. If the token's scope lacks
    yt-analytics.readonly the API refuses; that blocker is recorded in
    the dated output instead of a fiction step (checkpoints then read
    Studio — see docs/CAPABILITIES.md).
    """
    import requests

    token = json.loads(Path(token_file).read_text(encoding="utf-8"))
    scopes = (token.get("scope") or "").split()
    doc = {"schema": "timeledger.analytics-checkpoint.v1", "date": today(),
           "observed_at": stamp(), "video_id": video_id,
           "checkpoint_day": checkpoint_day, "token_scopes": scopes}
    client = json.loads(Path(client_file).read_text(encoding="utf-8"))
    client = client.get("installed") or client.get("web") or client
    r = requests.post("https://oauth2.googleapis.com/token", timeout=25, data={
        "client_id": client["client_id"], "client_secret": client["client_secret"],
        "refresh_token": token["refresh_token"], "grant_type": "refresh_token"})
    if r.status_code != 200:
        doc.update(status="blocked", blocker=f"token refresh HTTP {r.status_code}")
        write_json(Path(out) / f"analytics-day{checkpoint_day}-{today()}.json", doc)
        return doc
    access = r.json()["access_token"]
    end = today()
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=25,
                     headers={"Authorization": f"Bearer {access}"},
                     params={"ids": "channel==MINE", "startDate": "2020-01-01",
                             "endDate": end, "metrics": "views,estimatedMinutesWatched",
                             "filters": f"video=={video_id}"})
    if r.status_code == 200:
        doc.update(status="ok", report=r.json())
    else:
        doc.update(status="blocked", http_status=r.status_code,
                   blocker=("Analytics API refused the pull"
                            + (f"; token scope lacks {ANALYTICS_SCOPE}"
                               if ANALYTICS_SCOPE not in scopes else "")
                            + f": {r.text[:300]}"),
                   fallback="read the checkpoint numbers in YouTube Studio")
    write_json(Path(out) / f"analytics-day{checkpoint_day}-{today()}.json", doc)
    return doc
