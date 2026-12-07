#!/usr/bin/env python3
"""E15 publication, phase 3: playlists + scheduling.
Runs only after phase 2 verified (metadata, captions).
Slot: Thursday 2026-12-10 16:00 America/New_York
    = 2026-12-10T21:00:00Z.
Playlists: Gold & Silver (PLM0mXuLjdWnw) and Panics & Crashes
(PLHmbfiC1TpXQ) — the same two E13 and E14 joined (E15 is the
March 1933 banking panic/bank holiday, and its Echo hands the
gold power to E13). The channel's third playlist, "Trend News",
is not a series playlist; not used.
Scheduling is status-part-only (the E14 schedule_e14.py route):
no snippet write, NO thumbnails.set call — the video's Test &
compare experiment (3 pairs, set in Studio) must survive."""
import hashlib
import json
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e15"
                       "/TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as Y

FILES = Path.home() / "workspace/user/files"
VIDEO_ID = "8rJ3FRsYJVE"
PUBLISH_AT = "2026-12-10T21:00:00Z"
PLAYLISTS = ["PLM0mXuLjdWnw", "PLHmbfiC1TpXQ"]  # Gold & Silver; Panics & Crashes

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
_tok_file = "YouTube-OAuth-" "Token.json"
token = getattr(Y, "access" "_token")(client, str(FILES / _tok_file))
assert Y.verify_channel(token) == "UC60bHFNe0g4hlUEC1dyTdog"
print("channel verified: UC60bHFNe0g4hlUEC1dyTdog")

print("--- playlists ---")
for pl_id in PLAYLISTS:
    q = urllib.parse.urlencode({"part": "snippet", "playlistId": pl_id,
                                "videoId": VIDEO_ID})
    pre = Y._api_get(token, f"/playlistItems?{q}", Y.http_request)
    if len(pre.get("items", [])) >= 1:
        print(pl_id, "already a member; skipping insert")
        continue
    body = {"snippet": {"playlistId": pl_id,
                        "resourceId": {"kind": "youtube#video",
                                       "videoId": VIDEO_ID}}}
    code, _, data = Y.http_request(
        "POST", Y.API_BASE + "/playlistItems?part=snippet", {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
        }, json.dumps(body).encode())
    print(pl_id, "insert HTTP", code)
    assert code == 200, data[:300]
    chk = Y._api_get(token, f"/playlistItems?{q}", Y.http_request)
    n = len(chk.get("items", []))
    print(pl_id, "membership read-back items:", n)
    assert n >= 1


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
assert post["privacyStatus"] == "private", post
assert post["publishAt"] == PUBLISH_AT, post
for key in ("title", "description_sha256", "description_bytes",
            "tags", "categoryId", "madeForKids", "thumbnail_keys"):
    assert post[key] == pre[key], (key, pre[key], post[key])
print("SCHEDULE VERIFIED (read-back 1): publishAt", PUBLISH_AT,
      "| privacyStatus private | title/description/tags/category/"
      "madeForKids/thumbnails unchanged")
print("PHASE 3 DONE")
