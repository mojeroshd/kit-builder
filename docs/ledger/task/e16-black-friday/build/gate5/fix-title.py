#!/usr/bin/env python3
"""E16 check-fix: repair the uploaded video's title. The first upload's
title lost its two "$1" sequences to shell expansion in the launch
command; the correct title is read from title1.txt (no shell in the
path) and set with videos.update (snippet part only — privacy and
everything else untouched). Verified by length + sha256 + equality
inside this process before printing anything."""
import hashlib
import json
import sys
from pathlib import Path

KIT = Path.home() / "workspace/studio-work/kit-wt-e16"
sys.path.insert(0, str(KIT / "TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as yt  # noqa: E402

SECRETS = Path.home() / "workspace/user/files"
VIDEO_ID = "RkHlOVcKutA"

title = (Path.home() / "workspace/studio-work/runtime/e16/fix-check/title1.txt").read_text().strip()
client = yt.load_client(SECRETS / "YouTube-OAuth-Client.json")
token = yt.access_token(client, SECRETS / "YouTube-OAuth-Token.json")

data = yt._api_get(token, f"/videos?part=snippet,status&id={VIDEO_ID}", yt.http_request)
item = data["items"][0]
snippet = item["snippet"]
print("privacy before:", item["status"]["privacyStatus"])
snippet["title"] = title
body = {"id": VIDEO_ID, "snippet": snippet}
status, _, resp = yt.http_request(
    "PUT", f"{yt.API_BASE}/videos?part=snippet",
    {"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    json.dumps(body).encode())
print("update status:", status)
if status != 200:
    raise SystemExit(resp[:400])

data = yt._api_get(token, f"/videos?part=snippet,status&id={VIDEO_ID}", yt.http_request)
item = data["items"][0]
t = item["snippet"]["title"]
print("len:", len(t), "expected:", len(title))
print("sha match:", hashlib.sha256(t.encode()).hexdigest() == hashlib.sha256(title.encode()).hexdigest())
print("equal:", t == title)
print("privacy after:", item["status"]["privacyStatus"])
if t != title:
    raise SystemExit("title still wrong after update")
print("TITLE-FIXED")
