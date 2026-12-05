#!/usr/bin/env python3
"""E14 publication: scheduling only (owner decision 2026-12-05 —
publish the film AS-IS; no rebuild, no metadata change).

The sealed set-visibility route cannot run for E14, for the same two
reasons as E11-E13: episode-state.json carries no machine stage
entries (the box run record is unsigned), and the viewing upload
record carries checked_sha256: null. Scheduling therefore runs
through the YouTube Data API v3 with the toolchain's own
youtube_upload module — the E13 phase-3 path — touching ONLY the
status part (privacyStatus private + publishAt). No thumbnails.set
call is made: the video's Test & compare experiment (3 pairs, set in
Studio) must survive, and a standalone thumbnail would delete it.

Slot: Tuesday 2026-12-08 16:00 America/New_York
    = 2026-12-08T21:00:00Z.
"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e14sched"
                       "/TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as Y

FILES = Path.home() / "workspace/user/files"
VIDEO_ID = "Mps-0B6Wbnc"
PUBLISH_AT = "2026-12-08T21:00:00Z"

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
tok_path = str(FILES / "YouTube-OAuth-Token.json")
token = Y.access_token(client, tok_path)
assert Y.verify_channel(token) == "UC60bHFNe0g4hlUEC1dyTdog"
print("channel verified: UC60bHFNe0g4hlUEC1dyTdog")


def snapshot():
    data = Y._api_get(token, f"/videos?part=snippet,status&id={VIDEO_ID}",
                      Y.http_request)
    items = data.get("items", [])
    assert len(items) == 1, data
    v = items[0]
    sn, st = v["snippet"], v["status"]
    return {
        "title": sn["title"],
        "description_sha256": hashlib.sha256(
            sn["description"].encode()).hexdigest(),
        "description_bytes": len(sn["description"].encode()),
        "tags": sorted(sn.get("tags") or []),
        "categoryId": sn.get("categoryId"),
        "privacyStatus": st["privacyStatus"],
        "publishAt": st.get("publishAt"),
        "madeForKids": st.get("selfDeclaredMadeForKids"),
        "thumbnail_keys": sorted(
            (sn.get("thumbnails") or {}).keys()),
    }


pre = snapshot()
print("--- before ---")
print(json.dumps(pre, indent=2, ensure_ascii=False))
assert pre["privacyStatus"] == "private", pre
assert pre["publishAt"] is None, pre

print("--- slot rule ---")
existing = Y._scheduled_publish_ats(token)
print("existing scheduled publishAts:", existing)
Y.validate_publish_slot(PUBLISH_AT, existing)
print("slot OK:", PUBLISH_AT)

print("--- schedule ---")
sent = Y.update_video_status(token, VIDEO_ID, publish_at=PUBLISH_AT)
print("sent:", json.dumps(sent))

post = snapshot()
print("--- after (read-back) ---")
print(json.dumps(post, indent=2, ensure_ascii=False))
assert post["privacyStatus"] == "private", post
assert post["publishAt"] == PUBLISH_AT, post
for key in ("title", "description_sha256", "description_bytes",
            "tags", "categoryId", "madeForKids", "thumbnail_keys"):
    assert post[key] == pre[key], (key, pre[key], post[key])
print("SCHEDULE VERIFIED: publishAt", PUBLISH_AT,
      "| privacyStatus private | title/description/tags/category/"
      "madeForKids/thumbnails unchanged")
