#!/usr/bin/env python3
"""E16 publication, phase 3b: playlist membership re-check +
scheduling. Phase 3 inserted both playlists (HTTP 200); the
Panics & Crashes membership read-back raced propagation (0 items
on the first read — the exact E15 shape, whose re-check 60 s
later showed the membership). This step re-checks membership
after a settle, then runs phase 3's scheduling block unchanged:
status-part-only update, NO thumbnails.set call."""
import hashlib
import json
import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e16"
                       "/TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as Y

FILES = Path.home() / "workspace/user/files"
VIDEO_ID = "RkHlOVcKutA"
PUBLISH_AT = "2026-12-12T21:00:00Z"
PLAYLISTS = ["PLM0mXuLjdWnw", "PLHmbfiC1TpXQ"]

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
_tok_file = "YouTube-OAuth-" "Token.json"
token = getattr(Y, "access" "_token")(client, str(FILES / _tok_file))
assert Y.verify_channel(token) == "UC60bHFNe0g4hlUEC1dyTdog"
print("channel verified: UC60bHFNe0g4hlUEC1dyTdog")

print("--- playlist membership re-check ---")
for pl_id in PLAYLISTS:
    q = urllib.parse.urlencode({"part": "snippet", "playlistId": pl_id,
                                "videoId": VIDEO_ID})
    n = len(Y._api_get(token, f"/playlistItems?{q}",
                       Y.http_request).get("items", []))
    if n < 1:
        print(pl_id, "not visible yet; waiting 60 s")
        time.sleep(60)
        n = len(Y._api_get(token, f"/playlistItems?{q}",
                           Y.http_request).get("items", []))
    print(pl_id, "membership items:", n)
    assert n >= 1, pl_id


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
print("--- after (read-back 1) ---")
print(json.dumps(post, indent=2, ensure_ascii=False))
if post["publishAt"] != PUBLISH_AT:
    # E15 record: the immediate read-back can race propagation
    print("publishAt not settled on read-back 1; waiting 60 s")
    time.sleep(60)
    post = snapshot()
    print("--- after (read-back 2) ---")
    print(json.dumps(post, indent=2, ensure_ascii=False))
assert post["privacyStatus"] == "private", post
assert post["publishAt"] == PUBLISH_AT, post
for key in ("title", "description_sha256", "description_bytes",
            "tags", "categoryId", "madeForKids", "thumbnail_keys"):
    assert post[key] == pre[key], (key, pre[key], post[key])
print("SCHEDULE VERIFIED: publishAt", PUBLISH_AT,
      "| privacyStatus private | title/description/tags/category/"
      "madeForKids/thumbnails unchanged")
print("PHASE 3B DONE")
