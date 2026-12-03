#!/usr/bin/env python3
"""E13 publication, phase 3: playlists + scheduling (P1).
Runs only after phases 1-2b verified (channel, metadata, captions).
Slot: Sat 2026-12-05 16:00 America/New_York = 2026-12-05T21:00:00Z.
Playlists: Gold & Silver (the episode is the 1933 gold order) and
Panics & Crashes (its staircase is the March 1933 banking panic/bank
holiday) — the same two E11 (gold, 1895) and E12 joined. The channel's
third playlist, "Trend News", is not a series playlist; not used."""
import json
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e13"
                       "/TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as Y

FILES = Path.home() / "workspace/user/files"
VIDEO_ID = "C-9568b9wqU"
PUBLISH_AT = "2026-12-05T21:00:00Z"
PLAYLISTS = ["PLM0mXuLjdWnw", "PLHmbfiC1TpXQ"]  # Gold & Silver; Panics & Crashes

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
token = Y.access_token(client, str(FILES / "YouTube-OAuth-Token.json"))
assert Y.verify_channel(token) == "UC60bHFNe0g4hlUEC1dyTdog"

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

print("--- slot rule ---")
existing = Y._scheduled_publish_ats(token)
print("existing scheduled publishAts:", existing)
Y.validate_publish_slot(PUBLISH_AT, existing)
print("slot OK:", PUBLISH_AT)

print("--- schedule ---")
sent = Y.update_video_status(token, VIDEO_ID, publish_at=PUBLISH_AT)
print("sent:", json.dumps(sent))
data = Y._api_get(token, f"/videos?part=status&id={VIDEO_ID}",
                  Y.http_request)
st = data["items"][0]["status"]
print("read-back:", st["privacyStatus"], st.get("publishAt"))
assert st["privacyStatus"] == "private"
assert st.get("publishAt") == PUBLISH_AT, st
print("PHASE 3 DONE — scheduled", PUBLISH_AT)
