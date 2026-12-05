#!/usr/bin/env python3
"""E15 Gate 1 competitor scan — YouTube Data API v3 (route 2).
Reads the API key from ~/workspace/user/files/API-YouTube.txt (never printed).
Writes raw JSON responses under runtime/e15/competitors/raw/.
"""
import json, pathlib, sys, urllib.parse, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE / "competitors" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
KEY = pathlib.Path("~/workspace/user/files/API-YouTube.txt").expanduser().read_text().strip()
BASE = "https://www.googleapis.com/youtube/v3/"

def call(endpoint, params, outname):
    params = dict(params, key=KEY)
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as r:
        data = json.load(r)
    (RAW / outname).write_text(json.dumps(data, indent=1, ensure_ascii=False))
    return data

def main():
    # Route 2a: YouTube search index for the topic
    for i, q in enumerate(["bank holiday 1933", "1933 bank holiday Roosevelt banks closed", "bank holiday 1933 The Old Ledger"]):
        d = call("search", {"part": "snippet", "q": q, "type": "video", "maxResults": 25, "order": "relevance"}, f"search-{i}.json")
        print(f"search {i} ({q}): {len(d.get('items', []))} items")
    # Candidate videos found on route 1 (general web search)
    ids = ["g3jdMaiki0M", "rZUieFbCqn4", "xVLtZ1ARjU4", "LzDPsjAnZLU",
           "6iU1bCD74cs", "UJcJ_uwbY_Q", "xxhpLt-YbAo", "0qYyT9_jAGo",
           "6HknXBTNuAE", "9kQSCTLkglY", "K1bhkExusVU", "m9mNL0OT0ao", "vgXof2Ui5kk"]
    d = call("videos", {"part": "snippet,statistics,contentDetails", "id": ",".join(ids)}, "videos.json")
    for it in d.get("items", []):
        s = it["snippet"]; st = it.get("statistics", {})
        print(f"{it['id']} | {s['channelTitle']} | {s['publishedAt'][:10]} | views={st.get('viewCount')} | {s['title']}")
    # The Old Ledger channel: find channel id from its known video, then list uploads titles
    tol = [it for it in d.get("items", []) if it["id"] == "9kQSCTLkglY"]
    if tol:
        ch = tol[0]["snippet"]["channelId"]
        cd = call("channels", {"part": "contentDetails", "id": ch}, "oldledger-channel.json")
        uploads = cd["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        pd = call("playlistItems", {"part": "snippet", "playlistId": uploads, "maxResults": 50}, "oldledger-uploads.json")
        print(f"The Old Ledger uploads (first 50):")
        for it in pd.get("items", []):
            print("  -", it["snippet"]["title"])

if __name__ == "__main__":
    main()
