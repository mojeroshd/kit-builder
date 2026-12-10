#!/usr/bin/env python3
"""E17 Gate 5 viewing-upload driver.

Uploads the checked film (sha256 ac13bfe8...) PRIVATE for the owner's
viewing, on the frozen tool's transport pieces only: channel binding
is verified first, existing uploads are checked so a completed upload
is never restarted/duplicated, privacy is forced private inside
build_video_body, and no scheduling/thumbnail/caption calls exist
here. After the upload, privacy is read back and asserted private.
"""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e17"
                       / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"))

from youtube_upload import (  # noqa: E402
    DEFAULT_CLIENT_FILE, DEFAULT_TOKEN_FILE, access_token, build_video_body,
    load_client, resumable_upload, verify_channel, _channel_uploads)

FILM = Path.home() / "workspace/studio-work/runtime/e17/full-render/pull/final.mp4"
EXPECTED_SHA = "ac13bfe875ad16d8573b56c4e1b7a1b2217ee641cafd39e82e16b23464176189"
TITLE = ("The Panic of 1837: $37,468,859.97 \u2014 The Certified Surplus "
         "the Banks Could Not Carry")

digest = hashlib.sha256(FILM.read_bytes()).hexdigest()
if digest != EXPECTED_SHA:
    sys.exit(f"refusing: film sha {digest} != checked {EXPECTED_SHA}")
print(f"film sha verified: {digest}")

client = load_client(DEFAULT_CLIENT_FILE)
token = access_token(client, DEFAULT_TOKEN_FILE)
channel = verify_channel(token)
print(f"channel verified: {channel}")

existing = _channel_uploads(token)
for item in existing:
    if "panic of 1837" in (item.get("title") or "").lower():
        print(f"ALREADY UPLOADED: {item['video_id']} \u2014 {item['title']}")
        sys.exit(0)
print(f"no E17 upload present among {len(existing)} channel uploads")

body = build_video_body({
    "title": TITLE,
    "description": ("Private viewing copy for the channel owner. "
                    "Final title, description, thumbnails and scheduling "
                    "follow the owner's viewing."),
    "tags": ["panic of 1837", "martin van buren", "specie circular",
             "deposit act 1836", "surplus revenue"],
})
video_id = resumable_upload(token, body, FILM)
print(f"UPLOADED video_id={video_id}")

req = urllib.request.Request(
    "https://www.googleapis.com/youtube/v3/videos"
    f"?part=status,snippet&id={video_id}",
    headers={"Authorization": f"Bearer {token}"})
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read())
item = data["items"][0]
privacy = item["status"]["privacyStatus"]
title_back = item["snippet"]["title"]
print(f"read-back: privacyStatus={privacy} title={title_back!r}")
assert privacy == "private", f"privacy is {privacy}, not private"
assert title_back == TITLE, "title read-back mismatch"
print("READ-BACK OK: private, title exact")
