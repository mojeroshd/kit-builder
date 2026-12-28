#!/usr/bin/env python3
"""E31 pool fetch: Wikimedia Commons API search, PD/CC0 only,
licence from original Commons source page extmetadata.
Downloads 1280px thumbs to runtime/e31/pool/cNNN.jpg and writes
commons-meta.json {title: imageinfo + local + query}."""
import json, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
POOL = ROOT / "runtime/e31/pool"; POOL.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "TimeAndLedger-E31/1.0 (episode image pool)"}
QUERIES = [
 "Plaza Hotel New York", "Manhattan skyline 1985", "James Baker Treasury Secretary",
 "Paul Volcker Federal Reserve", "Noboru Takeshita", "Yasuhiro Nakasone",
 "Gerhard Stoltenberg", "Pierre Beregovoy", "Nigel Lawson",
 "Tokyo skyline 1980s", "Tokyo Stock Exchange", "Bank of Japan building",
 "Bundesbank Frankfurt", "Japanese yen banknotes", "US dollar bills",
 "Japanese cars export ship", "Toyota factory 1980s", "Detroit factory workers",
 "Louvre Paris", "Imperial Palace Tokyo", "Ginza Tokyo 1980s",
 "New York City 1985 street", "currency exchange board", "stock exchange trading floor",
 "Frankfurt skyline 1980s", "Bonn Germany government", "Paris finance ministry",
 "London City 1980s", "Washington DC Treasury building", "Federal Reserve building",
 "Japanese land construction Tokyo", "Tokyo real estate buildings", "Osaka skyline",
 "German factory industry", "Volkswagen factory", "Congress Capitol building",
 "tariff customs port containers", "container ship port", "oil tanker 1980s",
 "Ronald Reagan 1985", "Margaret Thatcher 1985", "Helmut Kohl 1985",
 "Francois Mitterrand 1985", "bank lending office Japan", "Tokyo subway commuters",
 "Japanese salaryman", "Wall Street 1987", "New York Stock Exchange floor",
 "hotel lobby luxury", "conference table ministers", "signing document pen",
 "exchange rate yen dollar", "Japanese flag", "German flag Berlin",
]
def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=60).read())
meta_path = POOL / "commons-meta.json"
meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
used_locals = {v["local"] for v in meta.values() if v.get("local")}
n = 0
for q in QUERIES:
    d = api({"action": "query", "format": "json", "generator": "search",
             "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 8,
             "prop": "imageinfo", "iiprop": "url|size|extmetadata",
             "iiurlwidth": 1280})
    pages = (d.get("query") or {}).get("pages") or {}
    got = 0
    for page in sorted(pages.values(), key=lambda p: p.get("index", 99)):
        title = page["title"]
        if title in meta: continue
        ii = (page.get("imageinfo") or [{}])[0]
        lic = ((ii.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "")
        if not any(k in lic for k in ("Public domain", "CC0", "PD", "CC BY")): continue
        if ii.get("width", 0) < 700: continue
        while f"c{n:03d}.jpg" in used_locals: n += 1
        local = f"c{n:03d}.jpg"; n += 1
        try:
            req = urllib.request.Request(ii["thumburl"], headers=UA)
            data = urllib.request.urlopen(req, timeout=60).read()
        except Exception as e:
            print("DL FAIL", title, e); continue
        (POOL / local).write_bytes(data)
        ii = dict(ii); ii["local"] = local; ii["query"] = q
        meta[title] = ii; used_locals.add(local); got += 1
        if got >= 3: break
    print(q, "->", got, "total", len(meta), flush=True)
    meta_path.write_text(json.dumps(meta, indent=1) + "\n")
print("pool candidates", len(meta))
