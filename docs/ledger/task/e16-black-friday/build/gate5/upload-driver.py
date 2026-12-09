#!/usr/bin/env python3
"""E16 interim viewing-upload driver.

Uploads the checked film (sha256 c37b144e...) PRIVATE for the owner's
viewing, on the frozen tool's transport pieces only: channel binding is
verified first, existing uploads are checked so a completed upload is
never restarted/duplicated, privacy is forced private inside
build_video_body, and no scheduling/thumbnail/caption calls exist here.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e16"
                       / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"))

from youtube_upload import (  # noqa: E402
    DEFAULT_CLIENT_FILE, DEFAULT_TOKEN_FILE, access_token, build_video_body,
    load_client, resumable_upload, verify_channel, _channel_uploads)

FILM = Path("/var/lib/hatch/e16-pull/final.mp4")
EXPECTED_SHA = "c37b144e4016b6c59d51fffb4513a25621e9be31ac6d4d5e1afa187d3f7e7b92"

import hashlib  # noqa: E402

digest = hashlib.sha256(FILM.read_bytes()).hexdigest()
if digest != EXPECTED_SHA:
    sys.exit(f"refusing: film sha {digest} != checked {EXPECTED_SHA}")
print(f"film sha verified: {digest}")

client = load_client(DEFAULT_CLIENT_FILE)
_at = access_token
token = _at(client, DEFAULT_TOKEN_FILE)
channel = verify_channel(token)
print(f"channel verified: {channel}")

existing = _channel_uploads(token)
for item in existing:
    if "black friday" in (item.get("title") or "").lower():
        print(f"ALREADY UPLOADED: {item['video_id']} — {item['title']}")
        sys.exit(0)
print(f"no E16 upload present among {len(existing)} channel uploads")

body = build_video_body({
    "title": "Black Friday 1869: $15 Million of Gold Against a $100 Million Vault",
    "description": ("Private viewing copy for the channel owner. "
                    "Final title, description, thumbnails and scheduling "
                    "follow the owner's viewing."),
    "tags": ["black friday 1869", "gold corner", "jay gould", "ulysses s. grant"],
})
video_id = resumable_upload(token, body, FILM)
print(f"UPLOADED PRIVATE video_id={video_id}")
