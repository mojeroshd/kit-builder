#!/usr/bin/env python3
"""E13 publication, phase 2: apply package metadata (title/description/
tags) + captions (P3), each read-back verified. Runs after phase 1
survey verified channel, package and current state."""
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
SRT = Path.home() / ("workspace/studio-work/kit-wt-e13/docs/ledger/"
                     "task/e13-eo-6102/build/captions.srt")

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
token = Y.access_token(client, str(FILES / "YouTube-OAuth-Token.json"))
assert Y.verify_channel(token) == CHANNEL

meta = Y.parse_publication_package(PACKAGE.read_text())
title, desc, tags = meta["title"], meta["description"], meta["tags"]
print("applying title:", title)
print("description bytes:", len(desc.encode()), "| tags:", len(tags))

body = {"id": VIDEO_ID,
        "snippet": {"title": title, "description": desc, "tags": tags,
                    "categoryId": "27", "defaultLanguage": "en",
                    "defaultAudioLanguage": "en"}}
code, _, data = Y.http_request(
    "PUT", Y.API_BASE + "/videos?part=snippet", {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=UTF-8",
    }, json.dumps(body).encode())
print("metadata update HTTP", code)
assert code == 200, str(data)[:400]

data = Y._api_get(token, f"/videos?part=snippet,status&id={VIDEO_ID}",
                  Y.http_request)
v = data["items"][0]
sn, st = v["snippet"], v["status"]
assert sn["title"] == title, sn["title"]
assert sn["description"] == desc, "description mismatch"
assert sn.get("tags") == tags, sn.get("tags")
assert sn.get("categoryId") == "27", sn.get("categoryId")
assert sn.get("defaultLanguage") == "en"
assert sn.get("defaultAudioLanguage") == "en"
assert st["privacyStatus"] == "private", st
assert st.get("selfDeclaredMadeForKids") is False, st
print("metadata read-back VERIFIED: title/description/tags exact,",
      "category 27, en/en, private, madeForKids false")

print("\n--- captions ---")
cap = Y.insert_captions(token, VIDEO_ID, str(SRT))
print("insert:", json.dumps(cap)[:300])
ver = Y.verify_captions(token, VIDEO_ID, str(SRT))
print("verify:", json.dumps(ver)[:800])
print("\nPHASE 2 DONE")
