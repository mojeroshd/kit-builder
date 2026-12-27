#!/usr/bin/env python3
"""E30 pool fetch: Wikimedia Commons API search, PD/CC0 only,
licence from original Commons source page extmetadata.
Downloads 1280px thumbs to runtime/e30/pool/cNNN.jpg and writes
commons-meta.json {title: imageinfo + local + query}."""
import json, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
POOL = ROOT / "runtime/e30/pool"; POOL.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "TimeAndLedger-E30/1.0 (episode image pool)"}
QUERIES = [
 "Charles Ponzi", "Ponzi Boston 1920", "international reply coupon",
 "Boston School Street 1920", "Boston street 1920 crowd",
 "Italian immigrants Ellis Island 1905", "immigrant ship Boston 1903",
 "Montreal bank 1910", "Atlanta federal penitentiary 1910",
 "Rome university 1900", "Lugo Italy old", "post office interior 1920 stamps",
 "Boston Post newspaper building", "bank run crowd 1920",
 "Lexington Massachusetts mansion", "limousine chauffeur 1920 automobile",
 "William Howard Taft chief justice", "Supreme Court building 1920",
 "Florida real estate 1925 land boom", "deportation ship 1934 Ellis Island",
 "Rio de Janeiro 1940", "Plaza Hotel New York 1920",
 "savings bank interior 1920", "promissory note 1920",
 "Boston harbor 1920", "Italian immigrant family Boston",
 "postage stamps album 1920", "mail letters sorting post office 1920",
 "courtroom trial 1920 judge", "prison cell bars 1920",
 "newspaper printing press 1920", "crowd queue bank Boston",
 "dollar bills cash 1920", "ledger bookkeeping office 1920",
 "steamship passengers 1903", "waiter restaurant 1910",
 "dishwasher kitchen 1910", "forged check document",
 "border crossing immigrants Canada 1910", "wedding couple 1918 portrait",
 "trade journal magazine 1919", "letter envelope Spain stamp",
 "currency exchange banknotes Europe 1920", "post office window clerk 1920",
 "Boston downtown 1919 streetcars", "mansion Lexington avenue",
 "mother first class steamship 1920", "police crowd street Boston 1920",
 "bank failure closed sign 1930", "Pulitzer Prize newspaper",
 "ship crew sailor disguise", "charity hospital ward 1940",
 "finance ministers meeting 1985 Plaza", "dollar exchange rate chart",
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
        if not any(k in lic for k in ("Public domain", "CC0", "PD")): continue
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
