#!/usr/bin/env python3
"""Upload an owner-approved episode from a private GitHub release to the
owner's YouTube channel as a PRIVATE draft (owner decision, 2026-11-19).

Hard rules baked into this module:
- privacyStatus is always "private". There is no CLI option, environment
  variable or metadata field that can change it; build_video_body() refuses
  to emit anything else and upload() re-checks before the first request.
  An optional publishAt (owner scheduling rule, 2026-11-19) may schedule
  when YouTube flips the video to public, but the uploaded body still says
  "private" — the tool never uploads a video directly as public.
- No YouTube request is made without OAuth credentials that the owner created
  in his own Google Cloud project and approved in a one-time consent flow.
- Secrets (GitHub token, OAuth client JSON, OAuth token JSON) live only in
  the protected location outside every repo (default ~/workspace/user/files/,
  mode 0600). They are read into memory, never printed and never logged.

Standard library only. The resumable-upload protocol is implemented directly
against http.client so 308 (Resume Incomplete) responses are handled without
redirect-handler surprises.
"""
import argparse
import base64
import hashlib
import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

PRIVACY_STATUS = "private"  # the only status this tool will ever send
YOUTUBE_UPLOAD_SCOPE = "https://www.googleapis.com/auth/youtube.upload"
YOUTUBE_CAPTIONS_SCOPE = "https://www.googleapis.com/auth/youtube.force-ssl"
SCOPES = [YOUTUBE_UPLOAD_SCOPE, YOUTUBE_CAPTIONS_SCOPE]
TOKEN_URL = "https://oauth2.googleapis.com/token"
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
UPLOAD_BASE = "https://www.googleapis.com/upload/youtube/v3"
DEFAULT_REDIRECT_URI = "http://127.0.0.1:8765/"
DEFAULT_REPO = "mojeroshd/Studio"
DEFAULT_CATEGORY_ID = "27"  # Education
CHUNK_SIZE = 8 * 1024 * 1024  # multiple of 256 KiB, as the protocol requires
PROTECTED_DIR = Path.home() / "workspace" / "user" / "files"
DEFAULT_GITHUB_TOKEN_FILE = PROTECTED_DIR / "Token-Github.txt"
DEFAULT_CLIENT_FILE = PROTECTED_DIR / "YouTube-OAuth-Client.json"
DEFAULT_TOKEN_FILE = PROTECTED_DIR / "YouTube-OAuth-Token.json"


class UploadError(ValueError):
    pass


# --------------------------------------------------------------------------
# Publication-package parsing
# --------------------------------------------------------------------------

_TITLE_LINE = re.compile(r"^(\d+)\.\s+(?:\*\*)?(★\s*Recommended\s*—\s*)?\"(.+?)\"(?:\*\*)?\s*$")


def parse_publication_package(text, title_number=None):
    """Extract upload metadata from a Gate 5 publication-package markdown.

    Returns {'title', 'description', 'tags', 'titles'} where 'titles' is the
    full ordered list of (number, title, recommended) for the report.
    """
    lines = text.splitlines()
    titles = []
    in_titles = False
    for line in lines:
        if line.startswith("## 1."):
            in_titles = True
            continue
        if in_titles and line.startswith("## 2."):
            break
        if in_titles:
            match = _TITLE_LINE.match(line.strip())
            if match:
                titles.append((int(match.group(1)), match.group(3), bool(match.group(2))))
    if not titles:
        raise UploadError("no title options found in the publication package")
    if title_number is None:
        chosen = next((t for t in titles if t[2]), titles[0])
    else:
        chosen = next((t for t in titles if t[0] == title_number), None)
        if chosen is None:
            raise UploadError(f"title number {title_number} not in the package")
    title = chosen[1]

    try:
        start = next(i for i, line in enumerate(lines) if line.startswith("## 3."))
    except StopIteration:
        raise UploadError("no description section (## 3.) in the publication package") from None
    desc_lines = []
    for line in lines[start + 1:]:
        if line.startswith("**Suggested tags:**"):
            break
        if line.startswith("---"):
            break
        desc_lines.append(line)
    description = "\n".join(desc_lines).strip()
    description = description.replace("**Chapters**", "Chapters")
    if not description:
        raise UploadError("description section is empty")

    tags = []
    for line in lines:
        if line.startswith("**Suggested tags:**"):
            raw = line[len("**Suggested tags:**"):]
            tags = [t.strip() for t in raw.split("·") if t.strip()]
            break
    if not tags:
        raise UploadError("no suggested tags found in the publication package")

    if len(title) > 100 or any(c in title for c in "<>"):
        raise UploadError("title violates YouTube limits (max 100 chars, no < or >)")
    if len(description.encode("utf-8")) > 5000:
        raise UploadError("description exceeds YouTube's 5000-byte limit")
    tag_cost = sum(len(t) + (2 if " " in t else 0) for t in tags) + len(tags) - 1
    if tag_cost > 500:
        raise UploadError("tags exceed YouTube's 500-character limit")
    return {"title": title, "description": description, "tags": tags, "titles": titles}


_PUBLISH_AT_SHAPE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def validate_publish_at(value):
    """Validate an ISO 8601 UTC publishAt ('YYYY-MM-DDTHH:MM:SSZ').

    Returns the value unchanged. Anything else is refused before any request:
    YouTube only honors publishAt on a private upload, and a malformed value
    would silently unschedule (or mis-schedule) the episode."""
    if not _PUBLISH_AT_SHAPE.match(value or ""):
        raise UploadError(f"publishAt must be ISO 8601 UTC (YYYY-MM-DDTHH:MM:SSZ), got {value!r}")
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise UploadError(f"publishAt is not a real date/time: {value!r}") from None
    return value


def build_video_body(metadata, category_id=DEFAULT_CATEGORY_ID, publish_at=None):
    """The exact JSON body for videos.insert. Privacy is not a parameter.
    publish_at optionally schedules publication (status.publishAt); the
    body's privacyStatus stays "private" either way."""
    status = {"privacyStatus": PRIVACY_STATUS, "selfDeclaredMadeForKids": False}
    if publish_at is not None:
        status["publishAt"] = validate_publish_at(publish_at)
    body = {
        "snippet": {
            "title": metadata["title"],
            "description": metadata["description"],
            "tags": metadata["tags"],
            "categoryId": str(category_id),
            # Owner's standing upload-metadata rule (2026-11-19): the video
            # language and the title/description language are English. E3 set
            # these by hand in the insert snippet; they are defaults here now.
            # (Location cannot be set via the API at all — proven on E3,
            # silently dropped on read-back; the owner sets it in Studio.)
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status,
    }
    assert_private(body)
    return body


def assert_private(body):
    status = body.get("status", {}).get("privacyStatus")
    if status != PRIVACY_STATUS:
        raise UploadError(f"refusing to upload: privacyStatus is {status!r}, only 'private' is allowed")


# --------------------------------------------------------------------------
# GitHub release download (token stays in memory; never printed)
# --------------------------------------------------------------------------

def read_secret_file(path):
    path = Path(path)
    if not path.is_file():
        raise UploadError(f"secret file not found: {path}")
    return path.read_text(encoding="utf-8").strip()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _github_get(url, token, accept="application/vnd.github+json"):
    request = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": accept,
        "User-Agent": "kit-youtube-upload",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(request) as response:
            return response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as exc:
        body = exc.read()
        if exc.code in (301, 302, 303, 307, 308):
            return exc.code, dict(exc.headers), body
        raise UploadError(f"GitHub request failed: HTTP {exc.code} for {url.split('?')[0]}") from exc


def github_release(token, repo, tag):
    url = f"https://api.github.com/repos/{repo}/releases/tags/{urllib.parse.quote(tag, safe='')}"
    status, _, body = _github_get(url, token)
    if status != 200:
        raise UploadError(f"GitHub release lookup failed: HTTP {status} for tag {tag}")
    return json.loads(body)


def download_asset(token, asset, dest):
    """Download one release asset via the API endpoint, following the signed
    redirect manually so the token is never sent to the storage host."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    status, headers, _ = _github_get(asset["url"], token, accept="application/octet-stream")
    if status in (301, 302, 303, 307, 308):
        location = headers.get("Location") or headers.get("location")
        if not location:
            raise UploadError("GitHub asset redirect without a Location header")
        request = urllib.request.Request(location, headers={"User-Agent": "kit-youtube-upload"})
        response = urllib.request.urlopen(request)
    elif status == 200:  # pragma: no cover - API normally redirects
        raise UploadError("unexpected direct 200 from the asset endpoint; refusing to stream blindly")
    else:
        raise UploadError(f"GitHub asset download failed: HTTP {status}")
    digest = hashlib.sha256()
    size = 0
    with response, dest.open("wb") as handle:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            handle.write(chunk)
            digest.update(chunk)
            size += len(chunk)
    return {"path": str(dest), "bytes": size, "sha256": digest.hexdigest()}


def verify_against_sums(downloads, sums_path):
    """Check downloaded files against a SHA256SUMS asset. Returns notes."""
    expected = {}
    for line in Path(sums_path).read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  \*?(.+)", line.strip())
        if match:
            expected[match.group(2)] = match.group(1)
    notes = []
    for item in downloads:
        name = Path(item["path"]).name
        if name in expected:
            if expected[name] != item["sha256"]:
                raise UploadError(f"SHA-256 mismatch for {name} against SHA256SUMS")
            notes.append(f"{name}: SHA-256 matches SHA256SUMS")
    return notes


# --------------------------------------------------------------------------
# OAuth (owner's own Google Cloud project; one-time consent)
# --------------------------------------------------------------------------

def load_client(path):
    data = json.loads(read_secret_file(path))
    client = data.get("installed") or data.get("web")
    if not client or "client_id" not in client or "client_secret" not in client:
        raise UploadError("OAuth client JSON must contain client_id and client_secret (Desktop app type)")
    return client


def build_auth_url(client, redirect_uri=DEFAULT_REDIRECT_URI):
    params = {
        "client_id": client["client_id"],
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent select_account",
    }
    return AUTH_URL + "?" + urllib.parse.urlencode(params)


def extract_code(value):
    value = value.strip()
    if value.startswith("http"):
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(value).query)
        codes = query.get("code")
        if not codes:
            raise UploadError("no code parameter in the pasted URL")
        return codes[0]
    return value


def _token_post(params):
    request = urllib.request.Request(
        TOKEN_URL,
        data=urllib.parse.urlencode(params).encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": "kit-youtube-upload"},
    )
    try:
        with urllib.request.urlopen(request) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as exc:
        raise UploadError(f"Google token endpoint failed: HTTP {exc.code}") from exc


def save_token(path, token_data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(token_data, handle, indent=2)
    os.chmod(path, 0o600)
    return path


def exchange_code(client, code, token_out, redirect_uri=DEFAULT_REDIRECT_URI):
    token_data = _token_post({
        "code": code,
        "client_id": client["client_id"],
        "client_secret": client["client_secret"],
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    })
    if "refresh_token" not in token_data:
        raise UploadError("Google returned no refresh_token; re-run consent with prompt=consent select_account")
    return save_token(token_out, token_data)


def access_token(client, token_path):
    token_data = json.loads(read_secret_file(token_path))
    if "refresh_token" not in token_data:
        raise UploadError("saved OAuth token has no refresh_token; repeat the one-time consent")
    fresh = _token_post({
        "refresh_token": token_data["refresh_token"],
        "client_id": client["client_id"],
        "client_secret": client["client_secret"],
        "grant_type": "refresh_token",
    })
    return fresh["access_token"]


# --------------------------------------------------------------------------
# YouTube upload (resumable), captions and thumbnail
# --------------------------------------------------------------------------

def _proxy_for(parts):
    """Resolve the environment proxy for an https target URL.

    Returns (proxy_host, proxy_port, proxy_authorization) or None for a direct
    connection. Reads the standard *_proxy variables through urllib — the same
    source urllib.request honors automatically, which is why the GitHub and
    token paths worked in proxied sandboxes while raw http.client did not.
    urllib.request.proxy_bypass() applies no_proxy. The returned authorization
    is a ready Basic header value built from the proxy URL's userinfo; it is
    sent only on the CONNECT to the proxy and is never printed or logged.
    """
    if urllib.request.proxy_bypass(parts.hostname):
        return None
    proxies = urllib.request.getproxies()
    proxy_url = proxies.get("https") or proxies.get("all") or proxies.get("http")
    if not proxy_url:
        return None
    if "://" not in proxy_url:
        proxy_url = "http://" + proxy_url
    parsed = urllib.parse.urlsplit(proxy_url)
    if parsed.scheme != "http":
        raise UploadError(
            f"unsupported proxy scheme {parsed.scheme!r}: only http CONNECT proxies are supported")
    if not parsed.hostname:
        raise UploadError("proxy URL from the environment has no host")
    authorization = None
    if parsed.username:
        credentials = urllib.parse.unquote(parsed.username)
        if parsed.password:
            credentials += ":" + urllib.parse.unquote(parsed.password)
        authorization = "Basic " + base64.b64encode(credentials.encode()).decode()
    return parsed.hostname, parsed.port or 80, authorization


def http_request(method, url, headers=None, body=None):
    """One raw HTTP(S) request via http.client. Returns (status, headers, body).
    Injectable in tests. Never follows redirects. Honors the standard proxy
    environment (see _proxy_for) via CONNECT tunneling, so the resumable
    initiation, chunk PUTs, captions.insert and thumbnails.set all work in
    sandboxes whose egress goes through a proxy."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https":
        raise UploadError("only https URLs are allowed")
    proxy = _proxy_for(parts)
    if proxy is None:
        connection = http.client.HTTPSConnection(parts.hostname, parts.port or 443, timeout=120)
    else:
        proxy_host, proxy_port, authorization = proxy
        connection = http.client.HTTPSConnection(proxy_host, proxy_port, timeout=120)
        tunnel_headers = {}
        if authorization:
            tunnel_headers["Proxy-Authorization"] = authorization
        connection.set_tunnel(parts.hostname, parts.port or 443, headers=tunnel_headers)
    target = parts.path + ("?" + parts.query if parts.query else "")
    connection.request(method, target, body=body, headers=headers or {})
    response = connection.getresponse()
    data = response.read()
    result = (response.status, {k.lower(): v for k, v in response.getheaders()}, data)
    connection.close()
    return result


def parse_range_offset(range_header):
    """'bytes=0-12345' -> 12346 (next byte to send). Missing header -> 0."""
    if not range_header:
        return 0
    match = re.fullmatch(r"bytes=0-(\d+)", range_header.strip())
    if not match:
        raise UploadError(f"unexpected Range header from YouTube: {range_header!r}")
    return int(match.group(1)) + 1


MAX_CHUNK_TRANSPORT_FAILURES = 3
# Bound at module level: inside resumable_upload the name `http` is the
# injectable request function, not the stdlib package.
_TRANSPORT_ERRORS = (OSError, http.client.HTTPException)


def resumable_upload(token, video_body, video_path, http=http_request):
    assert_private(video_body)
    video_path = Path(video_path)
    size = video_path.stat().st_size
    metadata = json.dumps(video_body).encode()
    status, headers, _ = http("POST", UPLOAD_BASE + "/videos?uploadType=resumable&part=snippet,status", {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Length": str(size),
        "X-Upload-Content-Type": "video/mp4",
    }, metadata)
    if status != 200 or "location" not in headers:
        raise UploadError(f"resumable session start failed: HTTP {status}")
    session_url = headers["location"]

    # No preliminary status query. That zero-length PUT is the only request
    # this tool would ever send without a body, and zero-length requests to
    # www.googleapis.com do not survive this sandbox's egress proxy — the
    # upload frontend answers 411 Length Required before UploadServer sees
    # them (task ledger post-mortem, 2026-11-19). Chunk PUTs carry the
    # synchronization instead: every 308 answers with the Range the server
    # actually holds, so the loop re-syncs after any interruption simply by
    # (re)sending chunks.
    offset = 0
    transport_failures = 0
    with video_path.open("rb") as handle:
        while offset < size:
            end = min(offset + CHUNK_SIZE, size) - 1
            handle.seek(offset)
            chunk = handle.read(end - offset + 1)
            try:
                status, headers, data = http("PUT", session_url, {
                    "Authorization": f"Bearer {token}",
                    "Content-Length": str(len(chunk)),
                    "Content-Range": f"bytes {offset}-{end}/{size}",
                }, chunk)
            except _TRANSPORT_ERRORS as exc:
                # The connection died mid-chunk; the server may hold part or
                # all of it. Re-send the same range: the 308 Range answer (or
                # a 200, if the upload actually completed) re-syncs the loop.
                transport_failures += 1
                if transport_failures > MAX_CHUNK_TRANSPORT_FAILURES:
                    raise UploadError(
                        f"chunk upload at byte {offset} failed "
                        f"{transport_failures} times in a row: {exc}") from exc
                continue
            transport_failures = 0
            if status in (200, 201):
                return json.loads(data)["id"]
            if status != 308:
                raise UploadError(f"chunk upload failed at byte {offset}: HTTP {status}")
            offset = parse_range_offset(headers.get("range"))
    # Every byte was sent but no completion response was ever seen (e.g. the
    # final 200 was lost). One status query as a last resort: a completed
    # upload answers 200 with the resource.
    status, headers, data = http("PUT", session_url, {
        "Authorization": f"Bearer {token}",
        "Content-Length": "0",
        "Content-Range": f"bytes */{size}",
    }, b"")
    if status in (200, 201):
        return json.loads(data)["id"]
    raise UploadError("upload ended without a video id from YouTube; check "
                      "videos.list/Studio before retrying (duplicate-draft guard)")


def set_thumbnail(token, video_id, image_path, http=http_request):
    image_path = Path(image_path)
    mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
    status, _, data = http("POST", f"{UPLOAD_BASE}/thumbnails/set?videoId={video_id}", {
        "Authorization": f"Bearer {token}",
        "Content-Type": mime,
    }, image_path.read_bytes())
    if status != 200:
        raise UploadError(f"thumbnail set failed: HTTP {status}: {data[:200]!r}")


def build_caption_multipart(video_id, srt_bytes, language="en", name="English", is_draft=False):
    boundary = "kit-youtube-upload-boundary"
    meta = json.dumps({"snippet": {"videoId": video_id, "language": language,
                                   "name": name, "isDraft": bool(is_draft)}}).encode()
    body = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n".encode()
            + meta + b"\r\n"
            + f"--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n".encode()
            + srt_bytes + b"\r\n" + f"--{boundary}--\r\n".encode())
    return boundary, body


def insert_captions(token, video_id, srt_path, http=http_request, **kwargs):
    boundary, body = build_caption_multipart(video_id, Path(srt_path).read_bytes(), **kwargs)
    status, _, data = http("POST", UPLOAD_BASE + "/captions?part=snippet&uploadType=multipart", {
        "Authorization": f"Bearer {token}",
        "Content-Type": f"multipart/related; boundary={boundary}",
    }, body)
    if status != 200:
        raise UploadError(f"caption insert failed: HTTP {status}: {data[:200]!r}")


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def _load_package(path):
    return parse_publication_package(Path(path).read_text(encoding="utf-8"))


def cmd_parse(args):
    metadata = _load_package(args.package)
    if args.title is not None:
        metadata = parse_publication_package(Path(args.package).read_text(encoding="utf-8"), args.title)
    print(json.dumps({"title": metadata["title"], "tags": metadata["tags"],
                      "description_bytes": len(metadata["description"].encode()),
                      "titles": [{"n": n, "title": t, "recommended": r} for n, t, r in metadata["titles"]]},
                     indent=2, ensure_ascii=False))
    return 0


def cmd_dry_run(args):
    metadata = parse_publication_package(Path(args.package).read_text(encoding="utf-8"), args.title)
    body = build_video_body(metadata, args.category_id)
    token = read_secret_file(args.token_file)
    release = github_release(token, args.repo, args.tag)
    assets = [{"name": a["name"], "bytes": a["size"]} for a in release["assets"]]
    print(json.dumps({"release": release["tag_name"], "assets": assets,
                      "video_body_status": body["status"],
                      "title": body["snippet"]["title"], "tags": body["snippet"]["tags"]},
                     indent=2, ensure_ascii=False))
    print("DRY RUN: no download, no YouTube request.")
    return 0


def cmd_download(args):
    token = read_secret_file(args.token_file)
    release = github_release(token, args.repo, args.tag)
    wanted = args.asset or [a["name"] for a in release["assets"]
                            if a["name"].endswith((".mp4", ".srt")) or a["name"] == "SHA256SUMS"]
    results = []
    for name in wanted:
        asset = next((a for a in release["assets"] if a["name"] == name), None)
        if asset is None:
            raise UploadError(f"asset not in release {args.tag}: {name}")
        results.append(download_asset(token, asset, Path(args.out) / name))
        print(f"downloaded {name}: {results[-1]['bytes']} bytes, sha256 {results[-1]['sha256']}")
    sums = Path(args.out) / "SHA256SUMS"
    if sums.is_file():
        for note in verify_against_sums(results, sums):
            print(note)
    return 0


def cmd_auth_url(args):
    client = load_client(args.client)
    print(build_auth_url(client, args.redirect_uri))
    print("Open this link, and in Google's account chooser pick \"What's going on?\"")
    print("FIRST, then the brand account \"Your Money Your Life\" (Time And Ledger);")
    print("approve, then copy the full address-bar URL of the page that fails to load")
    print("(it contains code=...) and hand it back for auth-exchange.")
    return 0


def cmd_auth_exchange(args):
    client = load_client(args.client)
    code = extract_code(args.code)
    path = exchange_code(client, code, args.token_out, args.redirect_uri)
    print(f"OAuth token saved to {path} (mode 0600). The value was not printed.")
    return 0


def cmd_upload(args):
    if not args.approved:
        raise UploadError("refusing: --approved is required (the owner's Gate 5 acceptance for this episode)")
    metadata = parse_publication_package(Path(args.package).read_text(encoding="utf-8"), args.title)
    body = build_video_body(metadata, args.category_id, publish_at=args.publish_at)
    client = load_client(args.client)
    token = access_token(client, args.token)
    video_id = resumable_upload(token, body, args.video)
    print(f"video id: {video_id}")
    print(f"Studio: https://studio.youtube.com/video/{video_id}/edit")
    if args.publish_at:
        print(f"privacy: private until the scheduled publication at {args.publish_at} (UTC); "
              "YouTube flips it to public then. The owner can unschedule or publish earlier in Studio.")
    else:
        print("privacy: private (draft). The owner publishes from Studio.")
    if args.captions:
        insert_captions(token, video_id, args.captions)
        print("captions attached (en).")
    if args.thumbnail:
        set_thumbnail(token, video_id, args.thumbnail)
        print("thumbnail attached.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Upload an approved episode to YouTube as a PRIVATE draft.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("parse", help="parse a publication package and print metadata (offline)")
    p.add_argument("--package", required=True)
    p.add_argument("--title", type=int)
    p.set_defaults(fn=cmd_parse)

    p = sub.add_parser("dry-run", help="parse + look up the GitHub release (no download, no YouTube call)")
    p.add_argument("--package", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--repo", default=DEFAULT_REPO)
    p.add_argument("--title", type=int)
    p.add_argument("--category-id", default=DEFAULT_CATEGORY_ID)
    p.add_argument("--token-file", default=str(DEFAULT_GITHUB_TOKEN_FILE))
    p.set_defaults(fn=cmd_dry_run)

    p = sub.add_parser("download", help="download release assets with the protected GitHub token")
    p.add_argument("--tag", required=True)
    p.add_argument("--repo", default=DEFAULT_REPO)
    p.add_argument("--asset", action="append", help="asset name (repeatable); default: mp4 + srt + SHA256SUMS")
    p.add_argument("--out", required=True)
    p.add_argument("--token-file", default=str(DEFAULT_GITHUB_TOKEN_FILE))
    p.set_defaults(fn=cmd_download)

    p = sub.add_parser("auth-url", help="print the one-time OAuth consent link for the owner")
    p.add_argument("--client", default=str(DEFAULT_CLIENT_FILE))
    p.add_argument("--redirect-uri", default=DEFAULT_REDIRECT_URI)
    p.set_defaults(fn=cmd_auth_url)

    p = sub.add_parser("auth-exchange", help="exchange the owner's returned code/URL for a stored refresh token")
    p.add_argument("--client", default=str(DEFAULT_CLIENT_FILE))
    p.add_argument("--token-out", default=str(DEFAULT_TOKEN_FILE))
    p.add_argument("--code", required=True, help="the bare code or the full redirect URL containing code=")
    p.add_argument("--redirect-uri", default=DEFAULT_REDIRECT_URI)
    p.set_defaults(fn=cmd_auth_exchange)

    p = sub.add_parser("upload", help="upload the video as a PRIVATE draft (requires --approved)")
    p.add_argument("--package", required=True)
    p.add_argument("--video", required=True)
    p.add_argument("--captions")
    p.add_argument("--thumbnail")
    p.add_argument("--title", type=int)
    p.add_argument("--category-id", default=DEFAULT_CATEGORY_ID)
    p.add_argument("--publish-at", help="schedule publication: ISO 8601 UTC, e.g. 2026-11-19T21:00:00Z "
                                        "(the body stays private; YouTube flips it at that time)")
    p.add_argument("--client", default=str(DEFAULT_CLIENT_FILE))
    p.add_argument("--token", default=str(DEFAULT_TOKEN_FILE))
    p.add_argument("--approved", action="store_true", help="assert the owner's acceptance for this episode")
    p.set_defaults(fn=cmd_upload)

    args = parser.parse_args(argv)
    try:
        return args.fn(args)
    except UploadError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
