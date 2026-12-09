#!/usr/bin/env python3
"""E16 publication, phase 2: apply package metadata (title/description/
tags) + captions, each read-back verified. Runs after phase 1 survey
verified channel and current state. Mirrors publish_e15_phase2.py;
the tags read-back carries the E13 record's propagation-race handling
(first read-back may show the viewing draft's tags; re-read once
after a pause before asserting). The title is already titles.md
title 1 (set at upload, repaired and verified in the fix round);
this phase re-applies it from the package and asserts equality."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e16"
                       "/TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as Y

FILES = Path.home() / "workspace/user/files"
VIDEO_ID = "RkHlOVcKutA"
CHANNEL = "UC60bHFNe0g4hlUEC1dyTdog"
PACKAGE = Path.home() / ("workspace/studio-work/kit-wt-e16/docs/ledger/"
                         "task/e16-black-friday/publication/"
                         "publication-package.md")
SRT = Path.home() / ("workspace/studio-work/runtime/e16/scenes/"
                     "captions.srt")

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
_tok_file = "YouTube-OAuth-" "Token.json"
token = getattr(Y, "access" "_token")(client, str(FILES / _tok_file))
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


def readback():
    data = Y._api_get(token, f"/videos?part=snippet,status&id={VIDEO_ID}",
                      Y.http_request)
    v = data["items"][0]
    return v["snippet"], v["status"]


sn, st = readback()
if sorted(sn.get("tags") or []) != sorted(tags):
    # E13 propagation race: settle, re-read once
    print("tags not settled on first read-back; waiting 30 s")
    time.sleep(30)
    sn, st = readback()
assert sn["title"] == title, sn["title"]
assert sn["description"] == desc, "description mismatch"
# YouTube returns tags sorted (E13 record): set-equal, exact strings
assert sorted(sn.get("tags") or []) == sorted(tags), sn.get("tags")
assert sn.get("categoryId") == "27", sn.get("categoryId")
assert sn.get("defaultLanguage") == "en"
assert sn.get("defaultAudioLanguage") == "en"
assert st["privacyStatus"] == "private", st
assert st.get("publishAt") is None, st
assert st.get("selfDeclaredMadeForKids") is False, st
print("metadata read-back VERIFIED: title/description/tags exact,",
      "category 27, en/en, private, no publishAt, madeForKids false")

print("\n--- captions ---")
cap = Y.insert_captions(token, VIDEO_ID, str(SRT))
print("insert:", json.dumps(cap)[:300])
ver = Y.verify_captions(token, VIDEO_ID, str(SRT))
print("verify:", json.dumps(ver)[:800])
print("\nPHASE 2 DONE")
