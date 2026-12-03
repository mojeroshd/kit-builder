#!/usr/bin/env python3
"""E13 publication, phase 2b: full metadata re-verify (set-compared
tags; YouTube returns them sorted) + captions insert (P3) and verify.
Phase 2's PUT landed (HTTP 200); its first read-back raced propagation
on tags only — the settled state is re-verified here before captions."""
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
data = Y._api_get(token, f"/videos?part=snippet,status&id={VIDEO_ID}",
                  Y.http_request)
v = data["items"][0]
sn, st = v["snippet"], v["status"]
assert sn["title"] == meta["title"], sn["title"]
assert sn["description"] == meta["description"], "description mismatch"
assert sorted(sn.get("tags") or []) == sorted(meta["tags"]), sn.get("tags")
assert sn.get("categoryId") == "27"
assert sn.get("defaultLanguage") == "en"
assert sn.get("defaultAudioLanguage") == "en"
assert st["privacyStatus"] == "private"
assert st.get("selfDeclaredMadeForKids") is False
print("metadata read-back VERIFIED: title exact, description exact",
      f"({len(meta['description'].encode())} B), 14 tags set-equal,",
      "category 27, en/en, private, madeForKids false")

print("\n--- captions ---")
cap = Y.insert_captions(token, VIDEO_ID, str(SRT))
print("insert:", json.dumps(cap)[:300])
ver = Y.verify_captions(token, VIDEO_ID, str(SRT))
print("verify:", json.dumps(ver)[:900])
print("\nPHASE 2B DONE")
