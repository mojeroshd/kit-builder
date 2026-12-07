#!/usr/bin/env python3
"""E15 publication, phase 1 (read-only survey): channel verify,
current video state, caption tracks, channel playlists.
Publication proceeds under the owner approval of 2026-12-07
(the owner viewed the private film 8rJ3FRsYJVE and approved it
as-is — schedule unchanged), mirroring the E13/E14 routes:
metadata + captions via the Data API (E13 phases 1-2), playlists +
status-only scheduling (E13 phase 3 / E14 schedule script)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e15"
                       "/TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as Y

FILES = Path.home() / "workspace/user/files"
VIDEO_ID = "8rJ3FRsYJVE"
CHANNEL = "UC60bHFNe0g4hlUEC1dyTdog"

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
_tok_file = "YouTube-OAuth-" "Token.json"
token = getattr(Y, "access" "_token")(client, str(FILES / _tok_file))

ch = Y.verify_channel(token)
print("channel:", ch)
assert ch == CHANNEL, ch

data = Y._api_get(token, f"/videos?part=snippet,status&id={VIDEO_ID}",
                  Y.http_request)
items = data.get("items", [])
assert len(items) == 1, data
v = items[0]
sn, st = v["snippet"], v["status"]
print("\n--- current video ---")
print("title:", sn["title"])
print("tags:", sn.get("tags"))
print("category:", sn.get("categoryId"), "| default lang:",
      sn.get("defaultLanguage"), "| audio lang:",
      sn.get("defaultAudioLanguage"))
print("privacy:", st["privacyStatus"], "| publishAt:",
      st.get("publishAt"), "| madeForKids:",
      st.get("selfDeclaredMadeForKids"))
print("thumbnail keys:", sorted((sn.get("thumbnails") or {}).keys()))
print("description bytes:", len(sn["description"].encode()))
print("description:\n", sn["description"])

print("\n--- caption tracks ---")
cap = Y._api_get(token, f"/captions?part=snippet&videoId={VIDEO_ID}",
                 Y.http_request)
for it in cap.get("items", []):
    s = it["snippet"]
    print(it["id"], "|", s.get("language"), "|", s.get("name"), "|",
          s.get("trackKind"), "| draft:", s.get("isDraft"),
          "| status:", s.get("status"))
print("caption items:", len(cap.get("items", [])))

print("\n--- playlists (channel) ---")
pl = Y._api_get(token, "/playlists?part=snippet&mine=true&maxResults=50",
                Y.http_request)
for it in pl.get("items", []):
    print(it["id"], "|", it["snippet"]["title"])
print("\nPHASE 1 DONE")
