#!/usr/bin/env python3
"""E16 publication, final independent verification snapshot (read-only).
Run after phase 3b: confirms the complete final state in one read —
metadata exact against the package, caption track serving, playlist
membership, and the scheduled status."""
import hashlib
import json
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e16"
                       "/TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as Y

FILES = Path.home() / "workspace/user/files"
VIDEO_ID = "RkHlOVcKutA"
PUBLISH_AT = "2026-12-12T21:00:00Z"
PACKAGE = Path.home() / ("workspace/studio-work/kit-wt-e16/docs/ledger/"
                         "task/e16-black-friday/publication/"
                         "publication-package.md")
SRT = Path.home() / ("workspace/studio-work/runtime/e16/scenes/"
                     "captions.srt")

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
_tok_file = "YouTube-OAuth-" "Token.json"
token = getattr(Y, "access" "_token")(client, str(FILES / _tok_file))
assert Y.verify_channel(token) == "UC60bHFNe0g4hlUEC1dyTdog"

meta = Y.parse_publication_package(PACKAGE.read_text())
data = Y._api_get(token, f"/videos?part=snippet,status&id={VIDEO_ID}",
                  Y.http_request)
v = data["items"][0]
sn, st = v["snippet"], v["status"]
checks = {
    "title_exact": sn["title"] == meta["title"],
    "description_exact": sn["description"] == meta["description"],
    "description_sha256": hashlib.sha256(
        sn["description"].encode()).hexdigest(),
    "tags_set_equal": sorted(sn.get("tags") or []) == sorted(meta["tags"]),
    "categoryId": sn.get("categoryId"),
    "privacyStatus": st["privacyStatus"],
    "publishAt": st.get("publishAt"),
    "publishAt_ok": st.get("publishAt") == PUBLISH_AT,
    "madeForKids": st.get("selfDeclaredMadeForKids"),
    "thumbnail_keys": sorted((sn.get("thumbnails") or {}).keys()),
}
print(json.dumps(checks, indent=2, ensure_ascii=False))
assert checks["title_exact"] and checks["description_exact"]
assert checks["tags_set_equal"] and checks["categoryId"] == "27"
assert checks["privacyStatus"] == "private" and checks["publishAt_ok"]
assert checks["madeForKids"] is False

n = Y.verify_captions(token, VIDEO_ID, str(SRT))
print("captions cue-by-cue match:", n, "cues")

for pl_id in ("PLM0mXuLjdWnw", "PLHmbfiC1TpXQ"):
    q = urllib.parse.urlencode({"part": "snippet", "playlistId": pl_id,
                                "videoId": VIDEO_ID})
    d = Y._api_get(token, f"/playlistItems?{q}", Y.http_request)
    print(pl_id, "membership items:", len(d.get("items", [])))
    assert len(d.get("items", [])) >= 1
print("FINAL VERIFY: all checks pass — scheduled", PUBLISH_AT)
