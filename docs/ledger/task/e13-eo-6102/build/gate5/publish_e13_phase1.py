#!/usr/bin/env python3
"""E13 publication, phase 1 (read-only survey): channel verify, package
parse, current video state, playlist survey, caption tracks.
Publication proceeds under the Gate 5 coordinator ruling extended to
the fix-round film (packet build/gate5/coordinator-ruling-fix1.md) +
owner approval 2026-12-03 17:46 EST, mirroring E12's route."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e13"
                       "/TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as Y

FILES = Path.home() / "workspace/user/files"
VIDEO_ID = "C-9568b9wqU"
CHANNEL = "UC60bHFNe0g4hlUEC1dyTdog"
PACKAGE = Path.home() / ("workspace/studio-work/kit-wt-e13/docs/ledger/"
                         "task/e13-eo-6102/publication/"
                         "publication-package.md")

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
token = Y.access_token(client, str(FILES / "YouTube-OAuth-Token.json"))

ch = Y.verify_channel(token)
print("channel:", ch)
assert ch == CHANNEL, ch

meta = Y.parse_publication_package(PACKAGE.read_text())
print("package keys:", sorted(meta.keys()))
print("pkg title:", meta.get("title"))
print("pkg titles:", meta.get("titles"))
print("pkg tags:", meta.get("tags"))
print("pkg description bytes:", len((meta.get("description") or "")
                                     .encode()))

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
print("description bytes:", len(sn["description"].encode()))
print("description:\n", sn["description"])

print("\n--- caption tracks ---")
cap = Y._api_get(token, f"/captions?part=snippet&videoId={VIDEO_ID}",
                 Y.http_request)
for it in cap.get("items", []):
    s = it["snippet"]
    print(it["id"], "|", s.get("language"), "|", s.get("name"), "|",
          s.get("trackKind"), "| draft:", s.get("isDraft"))
print("caption items:", len(cap.get("items", [])))

print("\n--- playlists (channel) ---")
pl = Y._api_get(token, "/playlists?part=snippet&mine=true&maxResults=50",
                Y.http_request)
for it in pl.get("items", []):
    print(it["id"], "|", it["snippet"]["title"])
print("\nPHASE 1 DONE")
