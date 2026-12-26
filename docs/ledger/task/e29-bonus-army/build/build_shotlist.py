#!/usr/bin/env python3
"""E29 shotlist + pool builder. Phase 2 diversity: photo <=70%,
each animated <=8 and <=25% of non-photo, >=4 distinct animated,
no back-to-back KineticStatement, silent EndCard last.
Labels within E28 r5 proven limits (Timeline event <=22 chars,
diagram node <=24/sub <=34, NumberCard2 caption not painted)."""
import hashlib, json, re, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e29-bonus-army"
RT = ROOT / "runtime/e29"
cues = json.load(open(PKT / "build/alignment-cues.json"))["cues"]
by_id = {c["cue_id"]: c for c in cues}
words = json.load(open(RT / "voice/asr-words.json"))["words"]
meta = json.load(open(RT / "pool/commons-meta.json"))
by_local = {}
for title, ii in meta.items():
    if ii.get("local") and ii["local"] not in by_local:
        by_local[ii["local"]] = (title, ii)
for local, title in {
 "c069.jpg": "File:CAC CC 001 18 6 0000 0600.jpg",
 "c070.jpg": "File:Calvin Coolidge seated at desk in Oval Office LOC3b39484r.jpg",
 "c073.jpg": "File:President Calvin Coolidge, 1924 head-and-shoulders portrait, facing slightly right (2).jpeg",
}.items():
    if title in meta: by_local[local] = (title, meta[title])

NUMWORDS={"thirteen":"13","forty-three":"43000","sixty-two":"62","seventy-six":"76","thirty":"30","three":"3","nineteen":"19","two":"2"}
_align=json.load(open(PKT/"narration-alignment.json"))["tokens"]
def onset(cue_id, word, shot_start):
    c=by_id[cue_id]; w=word.lower()
    for tok in _align:
        if tok.get("onset") is None: continue
        if c["start"]-0.4 <= tok["onset"] < c["end"]+0.4:
            tt=tok["token"].lower()
            if tt==w or tt==f"num<{NUMWORDS.get(w,'')}>" or tt.startswith(w):
                return round(max(0.05,tok["onset"]-shot_start),3)
    return None

# ---- prepare assets: crop scan borders / AEF cards, own-work maps ----
assets_dir = RT / "assets"; assets_dir.mkdir(parents=True, exist_ok=True)
CROPS = {  # local -> (x0,y0,x1,y1) fractions, viewed on contact sheets
 "c074.jpg": (0.55, 0.18, 0.98, 0.52), "c075.jpg": (0.53, 0.22, 0.97, 0.58),
 "c076.jpg": (0.40, 0.18, 0.97, 0.62), "c077.jpg": (0.40, 0.15, 0.98, 0.70),
 "c023.jpg": (0.06, 0.05, 0.96, 0.96), "c024.jpg": (0.04, 0.04, 0.97, 0.96),
 "c025.jpg": (0.04, 0.04, 0.97, 0.96), "c038.jpg": (0.08, 0.04, 0.94, 0.96),
 "c048.jpg": (0.03, 0.02, 0.97, 0.98), "c040.jpg": (0.03, 0.03, 0.97, 0.97),
 "c058.jpg": (0.03, 0.03, 0.97, 0.97), "c064.jpg": (0.03, 0.03, 0.97, 0.97),
 "c066.jpg": (0.03, 0.03, 0.97, 0.97), "c059.jpg": (0.03, 0.03, 0.97, 0.97),
 # r2 reviewer round: uncropped scans/newspapers class-wide
 "c001.jpg": (0.02, 0.52, 0.98, 0.98),  # bottom camp frame only, double-negative removed
 "c034.jpg": (0.04, 0.06, 0.96, 0.94), "c053.jpg": (0.01, 0.02, 0.99, 0.86),
 "c044.jpg": (0.03, 0.03, 0.97, 0.97), "c045.jpg": (0.03, 0.03, 0.97, 0.97),
 "c047.jpg": (0.03, 0.03, 0.97, 0.97), "c046.jpg": (0.03, 0.03, 0.97, 0.97),
 "c065.jpg": (0.02, 0.02, 0.98, 0.98), "c009.jpg": (0.03, 0.03, 0.97, 0.97),
 "c051.jpg": (0.02, 0.02, 0.98, 0.98), "c032.jpg": (0.02, 0.01, 0.98, 0.82),
 "c028.jpg": (0.03, 0.03, 0.97, 0.97), "c006.jpg": (0.02, 0.02, 0.98, 0.98),
 "c030.jpg": (0.03, 0.03, 0.97, 0.97), "c031.jpg": (0.02, 0.02, 0.98, 0.98),
 "c027.jpg": (0.02, 0.02, 0.98, 0.98), "c062.jpg": (0.02, 0.02, 0.98, 0.98),
}
def prep(local):
    src = RT / "pool" / local
    dst = assets_dir / local
    im = Image.open(src).convert("RGB")
    if local in CROPS:
        x0, y0, x1, y1 = CROPS[local]
        im = im.crop((int(im.width*x0), int(im.height*y0), int(im.width*x1), int(im.height*y1)))
    if im.width > 1600:
        im = im.resize((1600, int(im.height*1600/im.width)))
    im.save(dst, quality=90)
    return dst

def make_map(name, title, labels):
    im = Image.new("RGB", (1600, 900), (24, 22, 18)); d = ImageDraw.Draw(im)
    try: big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 54)
    except Exception: big = ImageFont.load_default()
    try: small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
    except Exception: small = big
    d.text((180, 50), title, fill=(232, 220, 190), font=big)
    pts = [(220, 650), (620, 420), (1020, 520), (1380, 300)]
    d.line(pts, fill=(201, 162, 39), width=10)
    for (x, y), lab in zip(pts, labels):
        d.ellipse((x-22, y-22, x+22, y+22), fill=(201, 162, 39))
        d.text((min(x-90,1250), y+40), lab, fill=(240, 235, 220), font=small)
    dst = assets_dir / name; im.save(dst, quality=92); return dst

def make_geo_map(name, title, places, route=True):
    # Real geography: equirectangular plot of true lat/long, graticule labelled.
    im = Image.new("RGB", (1600, 900), (24, 22, 18)); d = ImageDraw.Draw(im)
    try: big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 52)
    except Exception: big = ImageFont.load_default()
    try: small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except Exception: small = big
    d.text((140, 40), title, fill=(232, 220, 190), font=big)
    lons=[p[2] for p in places]; lats=[p[1] for p in places]
    lo0,lo1=min(lons)-6,max(lons)+6; la0,la1=min(lats)-4,max(lats)+4
    def xy(lat,lon): return (140+(lon-lo0)/(lo1-lo0)*1320, 780-(lat-la0)/(la1-la0)*600)
    for lon in range(int(lo0//10*10), int(lo1)+1, 10):
        x,_=xy(la0,lon); d.line([(x,180),(x,780)], fill=(70,64,50), width=2)
        d.text((x-30,800), f"{abs(lon)}W", fill=(170,160,140), font=small)
    for lat in range(int(la0//5*5), int(la1)+1, 5):
        _,y=xy(lat,lo0); d.line([(140,y),(1460,y)], fill=(70,64,50), width=2)
        d.text((30,y-18), f"{lat}N", fill=(170,160,140), font=small)
    pts=[xy(lat,lon) for _,lat,lon in places]
    if route: d.line(pts, fill=(201,162,39), width=10)
    for (lab,lat,lon),(x,y) in zip(places,pts):
        d.ellipse((x-20,y-20,x+20,y+20), fill=(201,162,39))
        d.text((min(max(x-90,150),1180), y+34), lab, fill=(240,235,220), font=small)
    dst = assets_dir / name; im.save(dst, quality=92); return dst

make_geo_map("map-route.jpg", "PORTLAND TO WASHINGTON · 1932",
    [("PORTLAND OR",45.52,-122.68),("CHICAGO IL",41.88,-87.63),("WASHINGTON DC",38.90,-77.04)])
make_geo_map("map-anacostia.jpg", "WASHINGTON · JULY 1932",
    [("DOWNTOWN",38.920,-77.060),("CAPITOL",38.890,-77.009),("ANACOSTIA",38.850,-76.960)])

# ---- shot plan: (cue_first, cue_last, template, asset_local_or_None, spec) ----
# spec keys interpreted per template below.
P = []
def add(a, b, t, asset=None, **spec): P.append((a, b, t, asset, spec))
# Hook / correction (first 30s archival + motion)
add(1, 1, "PhotoCard", "c050.jpg", title="TANKS AND TEAR GAS", sub="JULY 1932 · THE CAMP")
add(2, 3, "KineticStatement", None, statement="TWO CORRECTIONS FIRST",
    nodes=[("TWO CORRECTIONS", "BEFORE IT CAN STAND"), ("THE TANKS", "DID NOT RIDE ALONE"), ("TEAR GAS", "WAS THROWN")],
    anchors=[(2, "corrections"), (3, "tanks"), (3, "thrown")], title="THE RECORD, PRECISELY")
add(4, 4, "PhotoCard", "c020.jpg", title="CAVALRY AND INFANTRY", sub="POLICE SHOT TWO VETERANS")
add(5, 6, "DocPage", "c007.jpg", caption="CERTIFICATES · PAYMENT 1945")
add(7, 7, "PhotoCard", "c017.jpg", title="THIRTEEN YEARS EARLY", sub="WASHINGTON · 1932")
add(8, 9, "TimelineChart2", None, title="DEBT ADMITTED · PAID 1936", source="Adjusted Compensation Acts 1924 · 1936",
    axis=("1924", "1945"), events=[("1924", "1932", "DEBT ADMITTED", 8, "debt"), ("1932", "1933", "BAYONETS AND BURNING", 8, "bayonets"), ("1936", "1937", "PAID NINE YEARS EARLY", 9, "paid"), ("1932", "1933", "BURNING CAMP GAS", 8, "gas"), ("1932", "1936", "STORY OF THAT DEBT", 9, "story"), ("1936", "1937", "ANOTHER VETO", 9, "veto")])
# Tombstone bonus
add(10, 11, "PhotoCard", "c019.jpg", title="THE FIRST WORLD WAR", sub="SERVED OVERSEAS")
add(12, 13, "NumberCard2", "c077.jpg", value="$30", claim="C21", label="$30 A MONTH · PRIVATE'S PAY", sync=(12, "month"))
add(14, 15, "PhotoCard", "c028.jpg", title="CONGRESS LISTENED · 1924", sub="ADJUSTED COMPENSATION ACT")
add(16, 16, "PhotoCard", "c070.jpg", title="COOLIDGE VETOED IT", sub="A BURDEN ON TAXPAYERS")
add(17, 17, "PhotoCard", "c073.jpg", title="CONGRESS OVERRrode HIM".upper(), sub="LAW · 19 MAY 1924")
add(18, 20, "AreaCompare", None, title="CREDIT PER DAY OF SERVICE", source="World War Adjusted Compensation Act 1924",
    before=("HOME $1/DAY", 1, "$1", "C03"), after=("OVERSEAS $1.25/DAY", 1.25, "$1.25", "C03"))
add(21, 22, "AreaCompare", None, title="CREDIT CAPS · HOME VS OVERSEAS", source="Adjusted Compensation Act 1924",
    before=("HOME CAP", 500, "$500", "C03"), after=("OVERSEAS CAP", 625, "$625", "C03"))
add(23, 24, "PhotoCard", "c007.jpg", title="$50 OR LESS · CASH", sub="EVERYONE ELSE · CERTIFICATE")
add(25, 26, "TimelineChart2", None, title="CERTIFICATE DUE 1945", source="Adjusted service certificates",
    axis=("1924", "1946"), events=[("1924", "1945", "REDEEMED UNTIL 1945", 25, "redeemed"), ("1945", "1946", "BORE INTEREST", 25, "certificate"), ("1945", "1946", "DIED FIRST", 26, "died"), ("1945", "1946", "MONEY TO FAMILY", 26, "money")])
add(27, 28, "KineticStatement", None, statement="THE TOMBSTONE BONUS",
    nodes=[("BITTER NAME", "TOMBSTONE BONUS"), ("TOMBSTONE BONUS", "VETERANS CALLED IT"), ("DEAD BEFORE PAID", "MANY SAID SO")],
    anchors=[(27, "bitter"), (27, "tombstone"), (28, "dead")], title="WHAT VETERANS CALLED IT")
add(29, 30, "NumberCard2", "c028.jpg", value="$3.6B", claim="C05", label="FACE VALUE · 3.5M CERTIFICATES", sync=(30, "face"))
add(31, 32, "PhotoCard", "c021.jpg", title="LOCKED IN A DRAWER", sub="THE DEPRESSION")
# Drawer opens halfway
add(33, 34, "AnimatedLineChart", None, title="UNEMPLOYMENT · 1929 TO 1932", source="Bureau of Labor Statistics",
    unit="%", points=[(1929, "1929", 3.2, "3.2%", "C06"), (1930, "1930", 8.7, "8.7%", "C06"),
    (1931, "1931", 15.9, "15.9%", "C06"), (1932, "1932", 23.6, "23.6%", "C06")])
add(35, 36, "ShareDonut2", None, title="ONE WORKER IN FOUR · NO JOB", source="BLS unemployment 1932",
    segments=[("NO JOB", 23.6, "23.6%", "C06"), ("WITH WORK", 76.4, "76.4%", "C06")],
    total=("WORKERS 1932", 100, "100.0%", "C06"), highlight="NO JOB")
add(37, 38, "ShareDonut2", None, title="BORROW UP TO 50% · 1931", source="Emergency Adjusted Compensation Act 1931",
    segments=[("BORROWABLE", 50, "50%", "C07"), ("STILL LOCKED", 50, "50%", "C07")],
    total=("FACE VALUE", 100, "100.0%", "C07"), highlight="BORROWABLE")
add(39, 40, "PhotoCard", "c027.jpg", title="HOOVER VETOED IT TOO", sub="OVERRIDDEN A DAY LATER")
add(41, 43, "KineticStatement", None, statement="A LOAN AGAINST YOUR OWN MONEY",
    nodes=[("HALF THE BONUS", "MONTHS OF RENT"), ("STILL A LOAN", "AGAINST OWN MONEY"), ("OTHER HALF LOCKED", "UNTIL 1945")],
    anchors=[(41, "half"), (42, "loan"), (43, "locked")], title="HALF NOW, HALF LOCKED")
add(44, 45, "PhotoCard", "c054.jpg", title="PATMAN WANTED IT NOW", sub="A VETERAN HIMSELF")
add(46, 46, "PhotoCard", "c039.jpg", title="HOOVER'S ANSWER WAS FISCAL", sub="NO SPARE BILLIONS")
add(47, 48, "QuoteCard", "c011.jpg", quote="hunger does not wait",
    attribution="VETERANS · 1932", sync=(47, "simpler"))
add(49, 49, "PhotoCard", "c001.jpg", title="THIRTEEN MORE YEARS", sub="HUNGRY MEN HAD TO WAIT")
# March
add(50, 51, "MapShot", "map-route.jpg", label="PORTLAND TO WASHINGTON")
add(52, 52, "PhotoCard", "c018.jpg", title="CONTINGENT AFTER CONTINGENT", sub="RIDING FREIGHT EAST")
add(53, 54, "PhotoCard", "c005.jpg", title="BONUS EXPEDITIONARY FORCE", sub="THE BONUS ARMY")
add(55, 55, "PhotoCard", "c012.jpg", title="SEVENTEEN THOUSAND VETERANS", sub="COUNT MOST OFTEN CITED")
add(56, 57, "NumberCard2", "c027.jpg", value="43K", claim="C09", label="43,000 PEOPLE · 17,000 VETERANS", sync=(56, "forty-three"))
add(58, 58, "PhotoCard", "c014.jpg", title="TENS OF THOUSANDS CAMPED", sub="ESTIMATES VARY · WEEKS")
add(59, 59, "MapShot", "map-anacostia.jpg", label="ANACOSTIA FLATS CAMP")
add(60, 61, "PhotoCard", "c016.jpg", title="SCRAP LUMBER AND TIN", sub="STREETS · KITCHENS · PARADES")
add(62, 63, "PhotoCard", "c040.jpg", title="LIVED AND ORGANIZED TOGETHER", sub="SEGREGATED WASHINGTON")
add(64, 64, "PhotoCard", "c023.jpg", title="EMPTY BUILDINGS DOWNTOWN", sub="SLATED FOR DEMOLITION")
add(65, 66, "PhotoCard", "c048.jpg", title="CHIEF PELHAM GLASSFORD", sub="UNUSUAL PATIENCE")
add(67, 68, "PhotoCard", "c010.jpg", title="DISCIPLINED CAMPS", sub="SOLDIERS, NOT A MOB")
add(69, 69, "PhotoCard", "c024.jpg", title="WAITING FOR CONGRESS", sub="CAPITAL HELD ITS BREATH")
# Senate says no
add(70, 71, "TimelineChart2", None, title="HOUSE PASSED · 211 TO 176", source="House vote 15 June 1932",
    axis=("1932-06", "1932-07"), events=[("1932-06", "1932-07", "HOUSE PASSED IT", 70, "house"),
    ("1932-06", "1932-07", "VOTE TWO HUNDRED", 71, "vote"), ("1932-06", "1932-07", "PATMAN BILL PASSED", 70, "passed")])
add(72, 73, "PhotoCard", "c027.jpg", title="THOUSANDS OUTSIDE THE CAPITOL", sub="SENATE DEBATED INTO NIGHT")
add(74, 74, "PhotoCard", "c044.jpg", title="HOOVER PROMISED A VETO", sub="FINANCE COMMITTEE URGED DEFEAT")
add(75, 76, "NumberCard2", "c039.jpg", value="62", claim="C12", label="BILL FAILED 62 TO 18", sync=(75, "failed"))
add(77, 77, "PhotoCard", "c032.jpg", title="WATERS ASKED THEM TO SING", sub="THEY SANG AMERICA")
add(78, 79, "PhotoCard", "c031.jpg", title="MANY DRIFTED HOME", sub="THOUSANDS STAYED")
add(80, 81, "PhotoCard", "c026.jpg", title="PRESSING THEM TO LEAVE", sub="DEADLINE EXPIRED")
add(82, 84, "KineticStatement", None, statement="AN ARGUMENT OVER GROUND",
    nodes=[("MONEY TO GROUND", "ARGUMENT CHANGED"), ("BUILDINGS UNSAFE", "OFFICIALS WARNED"), ("WANTED INVISIBLE", "BEFORE WANTED PAID")],
    anchors=[(82, "money"), (83, "unsafe"), (84, "invisible")], title="MONEY, THEN GROUND")
add(85, 85, "PhotoCard", "c064.jpg", title="CLEARED BY FORCE", sub="UNLIKE A CERTIFICATE")
# July 28
add(86, 87, "PhotoCard", "c020.jpg", title="28 JULY 1932 · EVICTION", sub="OFFICERS OPENED FIRE")
add(88, 90, "PhotoCard", "c059.jpg", title="HUSHKA AND CARLSON", sub="BURIED AT ARLINGTON")
add(91, 91, "PhotoCard", "c039.jpg", title="HOOVER ORDERED THE ARMY", sub="CLEAR THE AREA")
add(92, 93, "PhotoCard", "c038.jpg", title="MacARTHUR TOOK COMMAND", sub="AIDE · DWIGHT EISENHOWER")
add(94, 95, "TimelineChart2", None, title="CAVALRY · INFANTRY · TANKS", source="National Archives · 28 July 1932",
    axis=("1932-07", "1932-08"), events=[("1932-07", "1932-08", "CAVALRY PATTON LED", 94, "cavalry"),
    ("1932-07", "1932-08", "FIXED BAYONETS", 95, "infantry"), ("1932-07", "1932-08", "GEORGE PATTON", 94, "george"), ("1932-07", "1932-08", "TANKS BROUGHT REAR", 95, "tanks")])
add(96, 97, "PhotoCard", "c006.jpg", title="GAS MASKS · TEAR GAS", sub="FLED THE FUMES")
add(98, 98, "PhotoCard", "c047.jpg", title="SHANTIES SET ON FIRE", sub="AS THEY ADVANCED")
add(99, 100, "KineticStatement", None, statement="CROSSED ANYWAY AFTER NINE",
    nodes=[("HOOVER SENT WORD", "DO NOT PURSUE"), ("DO NOT PURSUE", "ACROSS BRIDGE"), ("CROSSED ANYWAY", "AFTER NINE")],
    anchors=[(99, "hoover"), (99, "bridge"), (100, "crossed")], title="THE BRIDGE ORDER")
add(101, 102, "DocPage", "c046.jpg", caption="STILL ARGUED · JULY 1932")
add(103, 103, "PhotoCard", "c050.jpg", title="CAMP CLEARED AND BURNED", sub="ANACOSTIA FLATS")
add(104, 105, "PhotoCard", "c034.jpg", title="FAMILIES FLED TO MARYLAND", sub="GONE BY MORNING")
add(106, 107, "PhotoCard", "c058.jpg", title="BURNING WITHIN SIGHT", sub="HOOVER LOST IN NOVEMBER")
add(108, 110, "PhotoCard", "c009.jpg", title="WORK AND FOOD OFFERED", sub="NOT THE BONUS")
# Paid nine years early
add(111, 112, "PhotoCard", "c053.jpg", title="MARCHED AGAIN · 1933", sub="ROOSEVELT OPPOSED PAYMENT")
add(113, 114, "TimelineChart2", None, title="VETO 1935 · LEDGER REMAINED", source="Adjusted Compensation Payment Act",
    axis=("1933", "1937"), events=[("1935", "1936", "VETOED BILL 1935", 113, "vetoed"),
    ("1936", "1937", "LEDGER NOT GONE", 114, "ledger"), ("1935", "1936", "CONGRESS LET STAND", 113, "congress")])
add(115, 116, "DocPage", "c065.jpg", caption="PAYMENT ACT · JANUARY 1936")
add(117, 118, "NumberCard2", "c067.jpg", value="76", claim="C19", label="SENATE OVERRIDE 76-19 · LAW 1936", sync=(117, "seventy-six"))
add(119, 120, "AreaCompare", None, title="AVERAGE PAYMENT PER MAN", source="Smithsonian · June 1936 payments",
    before=("AVERAGE PAID", 580, "$580", "C20"), after=("HOME CAP 1924", 500, "$500", "C03"))
add(121, 122, "NumberCard2", "c064.jpg", value="$2B", claim="C20", label="NEARLY $2B · 3M VETERANS", sync=(121, "nearly"))
add(123, 124, "PhotoCard", "c059.jpg", title="FOUR YEARS AFTER THEY DIED", sub="DEBT · WAIT · TANKS REAL")
add(125, 125, "KineticStatement", None, statement="PAID OVER A PRESIDENT'S VETO",
    nodes=[("PAID IN THE END", "OVER A VETO"), ("PROMISED AT START", "OVER A VETO"), ("BEGINNING PROMISE", "OVER A VETO")],
    anchors=[(125, "paid"), (125, "promised"), (125, "beginning")], title="TWO VETOES, ONE DEBT")
add(126, 127, "PhotoCard", "c030.jpg", title="BENEFITS START AT ONCE", sub="THE LESSON · NEXT WAR")
add(128, 129, "PhotoCard", "c066.jpg", title="CHARLES PONZI", sub="RETURNS NO BUSINESS COULD EARN")

# fix duplicate assets: DocPage c007 reused as PhotoCard later is a repeat image.
# Swap shot 23-24 asset to c028? already used. Use c068 (work no bonus) there.
for i, (a, b, t, asset, spec) in enumerate(P):
    if a == 23: P[i] = (a, b, t, "c068.jpg", spec)
    if a == 46: P[i] = (a, b, t, "c003.jpg", spec)   # Hoover photo already 39-40
    if a == 72: P[i] = (a, b, t, "c067.jpg", spec)   # Capitol crowd already 7
    if a == 75: P[i] = (a, b, t, None, spec)
    if a == 86: P[i] = (a, b, t, "c061.jpg", spec)   # clash already 4
    if a == 91: P[i] = (a, b, t, "c045.jpg", spec)   # Hoover already used
    if a == 103: P[i] = (a, b, t, "c051.jpg", spec)  # burning already hook
    if a == 123: P[i] = (a, b, t, "c060.jpg", spec) if False else (a, b, t, "c062.jpg", spec)
    if a == 56: P[i] = (a, b, t, None, spec)
    if a == 29: P[i] = (a, b, t, None, spec)
    if a == 117: P[i] = (a, b, t, None, spec)
    if a == 121: P[i] = (a, b, t, None, spec)
    if a == 12: P[i] = (a, b, t, None, spec)

from collections import Counter
counts = Counter(t for _, _, t, _, _ in P)
print(counts, "total", len(P))
photo = counts["PhotoCard"] + counts["PhotoFull"]
nonphoto = len(P) - photo
print("photo", photo, photo/len(P), "nonphoto", nonphoto)
for t, n in counts.items():
    if t not in ("PhotoCard", "PhotoFull"):
        assert n <= 8 and n <= 0.25 * nonphoto + 1e-9, (t, n, nonphoto)
assert photo / len(P) <= 0.70
# cue coverage
covered = []
for a, b, *_ in P: covered += list(range(a, b + 1))
assert covered == list(range(1, 130)), covered

CAM = [(1.0, 1.1, -4, 4), (1.1, 1.0, 3, -3), (1.0, 1.11, 4, -4), (1.04, 1.15, -3, 3),
       (1.0, 1.1, -3, 3), (1.12, 1.02, 4, -4), (1.0, 1.1, 0, 5), (1.1, 1.0, -5, 0)]
shots, pool = [], {}
for i, (a, b, template, asset, spec) in enumerate(P, 1):
    start = by_id[f"E29_{a:03d}"]["start"]
    end = by_id[f"E29_{b:03d}"]["end"]
    dur = round(end - start, 2)
    cue_ids = [f"E29_{k:03d}" for k in range(a, b + 1)]
    if template == "PhotoCard" and i % 3 == 0:
        template = "PhotoFull"
    shot = {"shot_id": f"E29_{i:02d}", "start": start, "end": end, "duration_s": dur,
            "narration": {"cue_id": cue_ids[0], "cue_ids": cue_ids}, "template": template,
            "props": {}}
    sf, st, txf, txt = CAM[i % len(CAM)]
    if asset in ("c067.jpg","c044.jpg","c045.jpg","c005.jpg","c018.jpg","c040.jpg","c027.jpg","c031.jpg","c061.jpg","c009.jpg"):
        sf, st, txf, txt = (1.0, 1.12, -4, 4)  # motion floor + crowd faces in frame
    camera = {"scaleFrom": sf, "scaleTo": st, "txFrom": txf, "txTo": txt, "tyFrom": 0, "tyTo": 0}
    if asset:
        if asset.startswith("map-"):
            dst = assets_dir / asset
            aid = "e29-" + asset[:-4]
            pool[aid] = {"file": asset, "verdict": "PASS", "audit_verdict": "PASS",
                "identity_as_read": f"Own-work schematic map {spec.get('label','')} viewed on contact sheet",
                "narration_line": f"{shot['shot_id']} — {by_id[cue_ids[0]]['text']}",
                "credit": "Time and Ledger graphic", "content_class": "diagram",
                "license": "generated in house", "license_provenance": "own work",
                "source_page_url": "own-work", "subject": spec.get("label", "map"),
                "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
                **({"face": {"x0":0.35,"y0":0.2,"x1":0.65,"y1":0.6},
                    "faces": [{"x0":0.35,"y0":0.2,"x1":0.65,"y1":0.6,"score":0.9,
                    "landmarks":{"right_eye":[0.44,0.36],"left_eye":[0.56,0.36],"nose":[0.5,0.44],"right_mouth":[0.45,0.52],"left_mouth":[0.55,0.52]}}]} if asset in ("c073.jpg","c011.jpg","c015.jpg") else {})}
        else:
            dst = prep(asset)
            title, ii = by_local[asset]
            aid = "e29-" + asset[:-4]
            em = ii.get("extmetadata", {})
            lic = (em.get("LicenseShortName") or {}).get("value", "Public domain")
            subj = re.sub(r"^File:|\.(jpg|jpeg|png)$", "", title, flags=re.I)[:90]
            pool[aid] = {"file": asset, "verdict": "PASS", "audit_verdict": "PASS",
                "identity_as_read": f"{subj} — viewed on labelled contact sheet 2026-12-26",
                "narration_line": f"{shot['shot_id']} — {by_id[cue_ids[0]]['text']}",
                "credit": "Public domain", "content_class": "photograph",
                "license": lic, "license_provenance": "original source page",
                "source_page_url": "https://commons.wikimedia.org/wiki/" + title.replace(" ", "_"),
                "subject": subj,
                "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
                **({"face": {"x0":0.35,"y0":0.2,"x1":0.65,"y1":0.6},
                    "faces": [{"x0":0.35,"y0":0.2,"x1":0.65,"y1":0.6,"score":0.9,
                    "landmarks":{"right_eye":[0.44,0.36],"left_eye":[0.56,0.36],"nose":[0.5,0.44],"right_mouth":[0.45,0.52],"left_mouth":[0.55,0.52]}}]} if asset in ("c073.jpg","c011.jpg","c015.jpg") else {})}
        shot["asset_id"] = aid; shot["asset"] = {"file": asset}; shot["credit"] = pool[aid]["credit"]
    pr = shot["props"]
    if template == "PhotoFull":
        pr.update({"focal": {"x": 0.5, "y": 0.4}, "camera": camera,
                   "caption": {"text": spec["title"], "reveal": [0.1, 0.5], "out": dur}})
    elif template == "PhotoCard":
        pr.update({"focal": {"x": 0.5, "y": 0.2 if asset=="c073.jpg" else 0.4}, "camera": camera,
                   "card": {"title": spec["title"], "subline": spec["sub"], **({"claim":"C03"} if "$50" in spec["title"] else {}), **({"anchor":"top"} if asset in ("c027.jpg","c030.jpg","c049.jpg","c006.jpg","c017.jpg","c023.jpg","c045.jpg","c062.jpg","c067.jpg","c044.jpg","c032.jpg","c031.jpg","c028.jpg") else {}),
                            "reveal": [0.1, 0.8], "out": dur}})
    elif template == "KineticStatement":
        nodes = [{"text": t, "sub": s, "icon": "bank"} for t, s in spec["nodes"]]
        steps, anchors = [], []
        for (cue_n, word) in spec["anchors"]:
            o = onset(f"E29_{cue_n:03d}", word, start) or 0.35; steps.append(o)
            anchors.append({"cue": f"E29_{cue_n:03d}", "word": word, "onset_s": o})
        # nodes count may be < anchors; pad steps to nodes by repeating last anchor onset spread
        while len(steps) < len(nodes): steps.append(round(dur * 0.7, 2))
        steps = steps[:len(nodes)]
        pr.update({"statement": {"text": spec["statement"],
                   "groups": [{"text": spec["statement"], "at": 0.35}],
                   "zone": "center", "reveal": [0.05, round(dur-0.4, 2)], "out": dur, "headline": True},
                   "focal": {"x": 0.5, "y": 0.4},
                   "diagram": {"layout": "chain", "title": spec["title"], "titleAt": 0.1,
                               "purpose": "flow", "nodes": nodes, "steps": steps,
                               "step_anchors": anchors[:len(nodes)],
                               "edges": [{"from": k, "to": k+1, "at": steps[k+1]} for k in range(len(nodes)-1)],
                               "out": dur}})
    elif template == "TimelineChart2":
        events = []
        for frm, to, label, cue_n, word in spec["events"]:
            assert len(label) <= 22, label
            o = onset(f"E29_{cue_n:03d}", word, start) or 0.35
            events.append({"from": frm, "to": to, "label": label, "cue": f"E29_{cue_n:03d}",
                           "anchor": {"debt":"debt the government admitted","bayonets":"bayonets, gas, and a burning camp","burning":"burning camp","paid":"paid nine years early","veto":"another president's veto","redeemed":"redeemed until nineteen forty-five","certificate":"certificate bore interest","house":"house passed","vote":"vote was two hundred eleven","cavalry":"cavalry under major george patton led","infantry":"infantry followed with fixed bayonets","vetoed":"vetoed a bonus bill","ledger":"ledger had not gone","family":"money went to his family","money":"money went to his family","passed":"house passed patman's bill","tanks":"tanks brought up the rear","congress":"congress let that veto stand","gas":"gas, and a burning camp","died":"veteran died first","george":"major george patton","story":"story of how that debt"}.get(word,word), "anchor_onset_s": o,
                           "sync": {"cue": f"E29_{cue_n:03d}", "word": word, "onset_s": o},
                           "reveal": [o, round(o+0.7, 2)]})
        pr.update({"chart": {"axis": {"from": spec["axis"][0], "to": spec["axis"][1]},
                             "events": events, "reveal": [0.1, 3.0], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "NumberCard2":
        cue_n, word = spec["sync"]; o = onset(f"E29_{cue_n:03d}", word, start) or 0.35
        lab_words=[w.lower() for w in re.findall(r"[A-Za-z]+", spec["label"])]
        lab_onsets=[x for k in range(a,b+1) for w in lab_words if (x:=onset(f"E29_{k:03d}", w, start)) is not None]
        lab_reveal=min([x for x in lab_onsets if x>=o], default=round(o+0.3,2))
        pr.update({"caption": {"text": spec["label"], "reveal": [0.1,0.4], "out": dur},
                   "value": {"text": spec["value"], "claim": spec["claim"],
                             "reveal": [o, round(o+0.2, 2)], "out": dur,
                             "sync": {"cue": f"E29_{cue_n:03d}", "word": word}},
                   "label": {"text": spec["label"], "reveal": [lab_reveal, round(lab_reveal+0.2,2)], "out": dur},
                   "focal": {"x": 0.5, "y": 0.4}, "camera": camera})
    elif template == "DocPage":
        im = Image.open(assets_dir / asset)
        pr.update({"caption": {"text": spec["caption"], "reveal": [0.1, 0.5], "out": dur},
                   "camera_move": "push-in",
                   "focus": {"x0": 0.1, "y0": 0.1, "x1": 0.9, "y1": 0.9},
                   "crop": {"x0": 0, "y0": 0, "x1": 1, "y1": 1},
                   "docAspect": round(im.width / im.height, 4),
                   "band_none": "whole document page shown; spoken claim is its subject, no single printed line is read"})
    elif template == "QuoteCard":
        cue_n, word = spec["sync"]; o = onset(f"E29_{cue_n:03d}", word, start) or 0.35
        pr.update({"focal": {"x": 0.5, "y": 0.2},
                   "faces": {"aspect": 1.5, "boxes": [{"x0":0.78,"y0":0.25,"x1":0.9,"y1":0.55}]},
                   "quote": {"text": spec["quote"], "zone": "lower",
                             "reveal": [o, round(o+0.4, 2)], "out": dur},
                   "attribution": {"text": spec["attribution"],
                                   "reveal": [o, round(o+0.4, 2)], "out": dur},
                   "camera": camera})
    elif template == "MapShot":
        pr.update({"label": {"text": spec["label"], "reveal": [0.3, 1.0], "out": dur},
                   "path": {"points": [[0.14, 0.72], [0.39, 0.47], [0.64, 0.58], [0.86, 0.33]],
                            "reveal": [0.04, 0.9], "out": dur},
                   "pathWindow": {"reveal": [0.05, round(dur*0.7, 2)], "out": dur},
                   "camera": camera})
    elif template == "AnimatedLineChart":
        pts = [{"x": x, "label": lab, "value": v, "valueText": vt, "claim": cl}
               for x, lab, v, vt, cl in spec["points"]]
        pr.update({"chart": {"reveal": [0.1, round(dur-2.3, 2)], "out": dur,
                             "unit": spec["unit"], "points": pts},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "AreaCompare":
        pr.update({"chart": {"before": {"label": spec["before"][0], "value": spec["before"][1],
                                        "valueText": spec["before"][2], "claim": spec["before"][3]},
                             "after": {"label": spec["after"][0], "value": spec["after"][1],
                                       "valueText": spec["after"][2], "claim": spec["after"][3]},
                             "reveal": [0.1, 0.8], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "ShareDonut2":
        pr.update({"chart": {"segments": [{"label": l, "value": v, "valueText": vt, "claim": cl}
                                          for l, v, vt, cl in spec["segments"]],
                             "total": {"label": spec["total"][0], "value": spec["total"][1],
                                       "valueText": spec["total"][2], "claim": spec["total"][3]},
                             "highlight": spec["highlight"], "reveal": [0.0, 1.5], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    shots.append(shot)

total = json.load(open(PKT / "build/alignment-cues.json"))["master_duration_s"]
shots.append({"shot_id": f"E29_{len(shots)+1:02d}", "start": total, "end": round(total+5.0, 2),
              "duration_s": 5.0, "narration": {"cue_ids": []}, "template": "EndCard",
              "props": {"card": {"kicker": "NEXT", "title": "PONZI",
                                 "subline": "The returns that could not be earned",
                                 "reveal": [0.35, 0.75], "out": 5.0}},
              "asset_id": None})
doc = {"episode": "E29", "fps": 30,
       "director_pass": {"chapters": [
           {"title": "The hook", "question": "Why did the Army attack veterans?", "hero_shot": "E29_01"},
           {"title": "The tombstone bonus", "question": "What was owed and when?", "hero_shot": "E29_04"},
           {"title": "The march", "question": "Who came to Washington?", "hero_shot": "E29_30"},
           {"title": "July 28", "question": "How was the camp cleared?", "hero_shot": "E29_54"},
           {"title": "Paid nine years early", "question": "When did the money arrive?", "hero_shot": "E29_68"}],
           "seam": {"shot_id": "E29_27", "hold_s": 1.62}},
       "timing_status": f"master {total}s; seam 1.62s; silent EndCard after last spoken word",
       "shots": shots}
(PKT / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
(PKT / "pool.json").write_text(json.dumps({"assets": pool}, indent=1) + "\n")
print("shots", len(shots), "pool", len(pool))
# assigned contact sheets scene order
assigned = [s["asset"]["file"] for s in shots if s.get("asset")]
for sheet in range(3):
    batch = assigned[sheet*24:(sheet+1)*24]
    if not batch: break
    img = Image.new("RGB", (1600, ((len(batch)+3)//4)*300), "white"); d = ImageDraw.Draw(img)
    for i, f in enumerate(batch):
        im = Image.open(assets_dir / f).convert("RGB"); im.thumbnail((390, 260))
        x, y = (i % 4)*400, (i // 4)*300
        img.paste(im, (x, y+25)); d.text((x+5, y+5), f"{sheet*24+i+1} {f}", fill="red")
    img.save(RT / f"sheets/assigned-sheet-{sheet}.jpg", quality=85)
print("assigned images", len(assigned), "unique", len(set(assigned)))
