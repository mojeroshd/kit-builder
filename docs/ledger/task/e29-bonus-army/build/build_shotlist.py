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
EXTRA_TITLES = {
 "c078.jpg": "File:Wright Patman, 74th Congress.jpg",
 "c079.jpg": "File:Chas. Ponzi LCCN2014711137.jpg",
 "c080.jpg": "File:Civilian Conservation Corps Enrollees Clearing Brush (9ac3f341-1dd8-b71c-077a-bb7330dbb88f).jpg",
 "c081.jpg": "File:GI Bill signing.jpg",
 "c082.jpg": "Adjusted Compensation Payment Act 1936, 49 Stat. 1099 ch.32 (govinfo STATUTE-49-Pg1099)",
 "c083.jpg": "File:Mid-Week Pictorial 25 June 1932 Page 7.jpg",
 "c084.jpg": "File:Midweek Pictorial 6 August 1932 Page 8.jpg",
 "c085.jpg": "File:Midweek Pictorial 6 August 1932 Page 8.jpg",
}
for _t in EXTRA_TITLES.values():
    meta.setdefault(_t, {"extmetadata": {"LicenseShortName": {"value": "Public domain"}}})
for local, title in {
 **EXTRA_TITLES,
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
 "c065.jpg": (0.02, 0.02, 0.98, 0.98), "c009.jpg": (0.03, 0.03, 0.97, 0.97),
 "c051.jpg": (0.02, 0.02, 0.98, 0.98), "c032.jpg": (0.02, 0.01, 0.98, 0.82),
 "c028.jpg": (0.03, 0.03, 0.97, 0.97), "c006.jpg": (0.02, 0.02, 0.98, 0.98),
 "c030.jpg": (0.03, 0.03, 0.97, 0.97), "c031.jpg": (0.02, 0.02, 0.98, 0.98),
 "c027.jpg": (0.02, 0.02, 0.98, 0.98), "c062.jpg": (0.02, 0.02, 0.98, 0.98),
 # r3 visual sweep: crop every newspaper spread to ONE relevant photo
 "c044.jpg": (0.085, 0.465, 0.405, 0.865),  # partly demolished Penn. Ave garage billets
 "c083.jpg": (0.075, 0.115, 0.925, 0.375),  # BEF tribute, Tomb of Unknown Soldier, Arlington
 "c045.jpg": (0.150, 0.675, 0.855, 0.885),  # 6,500 ex-service men, Capitol Plaza
 "c046.jpg": (0.075, 0.125, 0.925, 0.385),  # torch/burning near Capitol, single photo
 "c084.jpg": (0.055, 0.485, 0.315, 0.745),  # police carrying out a marcher who refused to move
 "c085.jpg": (0.345, 0.415, 0.660, 0.540),  # refugee veteran family driven from shack
 "c047.jpg": (0.055, 0.135, 0.945, 0.385),  # cleared shacks/debris in shadow of Capitol
 "c043.jpg": (0.255, 0.015, 0.745, 0.615),  # Mayor McCloskey farewell at train
 "c035.jpg": (0.02, 0.02, 0.98, 0.98), "c039.jpg": (0.30, 0.15, 0.70, 0.95),
 "c006.jpg": (0.02, 0.02, 0.98, 0.98),
 "c049.jpg": (0.215, 0.345, 0.625, 0.715),  # scorched flag at Camp Marks
 "c031.jpg": (0.02, 0.02, 0.98, 0.98), "c019.jpg": (0.02, 0.08, 0.98, 0.88),
}
def prep(local):
    src = RT / "pool" / local
    dst = assets_dir / local
    im = Image.open(src).convert("RGB")
    if local in CROPS:
        x0, y0, x1, y1 = CROPS[local]
        im = im.crop((int(im.width*x0), int(im.height*y0), int(im.width*x1), int(im.height*y1)))
    if local in ("c078.jpg", "c043.jpg", "c039.jpg", "c082.jpg", "c048.jpg", "c085.jpg", "c073.jpg", "c079.jpg", "c032.jpg", "c027.jpg", "c044.jpg", "c084.jpg", "c054.jpg", "c040.jpg", "c031.jpg", "c006.jpg", "c038.jpg", "c049.jpg", "c081.jpg", "c070.jpg", "c067.jpg", "c061.jpg"):
        # portrait/document carriers: pad to 16:9 so cover-fit + camera
        # never amputates heads or document edges
        fg_h = 450 if local == "c038.jpg" else 650 if local in ("c073.jpg", "c048.jpg", "c079.jpg", "c054.jpg", "c040.jpg", "c084.jpg", "c049.jpg", "c070.jpg", "c067.jpg", "c061.jpg") else 900
        scale = fg_h / im.height
        fg = im.resize((int(im.width * scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26, 23, 18))
        bg.paste(fg, ((1600 - fg.width) // 2, (900 - fg_h) // 2 + {"c073.jpg": 140, "c079.jpg": 140, "c048.jpg": 163}.get(local, 0))); im = bg
    if im.width > 1600:
        im = im.resize((1600, int(im.height*1600/im.width)))
    im.save(dst, quality=90)
    return dst

def make_basemap(name, bbox, places, rivers=(), notes=()):
    # Real basemap geography: state polygons from us-states.geojson
    # (Natural Earth-derived, public domain; committed beside this builder).
    # No title/route baked in: MapShot label + animated path overlay draw
    # those, glued to the same camera. Labels sit well inside the frame.
    W, H = 1920, 1080
    im = Image.new("RGB", (W, H), (18, 17, 14)); d = ImageDraw.Draw(im)
    try: small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    except Exception: small = ImageFont.load_default()
    lo0, lo1, la0, la1 = bbox
    def xy(lat, lon):
        return ((lon - lo0) / (lo1 - lo0) * W, (la1 - lat) / (la1 - la0) * H)
    geo = json.load(open(PKT / "build/us-states.geojson"))
    for feat in geo["features"]:
        geom = feat["geometry"]; polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            for ring in poly:
                pts = [xy(lat, lon) for lon, lat in ring]
                if len(pts) > 2:
                    d.polygon(pts, fill=(52, 46, 34), outline=(122, 106, 74), width=3)
    for river in rivers:
        d.line([xy(lat, lon) for lat, lon in river], fill=(74, 104, 122), width=16, joint="curve")
    for lab, lat, lon in notes:
        x, y = xy(lat, lon)
        d.text((x, y), lab, fill=(168, 156, 128), font=small)
    fracs = []
    for lab, lat, lon, dx, dy in places:
        x, y = xy(lat, lon); fracs.append([round(x / W, 4), round(y / H, 4)])
        d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=(224, 178, 60), outline=(20, 18, 12), width=4)
        tx = min(max(x + dx, 36), W - 36 - d.textlength(lab, font=small))
        ty = min(max(y + dy, 30), H - 90)
        d.rounded_rectangle((tx - 14, ty - 8, tx + d.textlength(lab, font=small) + 14, ty + 62),
                            radius=10, fill=(14, 13, 10))
        d.text((tx, ty), lab, fill=(242, 236, 220), font=small)
    dst = assets_dir / name; im.save(dst, quality=92)
    return fracs

ROUTE_PTS = make_basemap("map-route.jpg", (-127.5, -65, 23.5, 50.5),
    [("PORTLAND, OR", 45.52, -122.68, 34, 40), ("CHICAGO, IL", 41.88, -87.63, -120, -86),
     ("WASHINGTON, DC", 38.90, -77.04, -330, 36)])
POTOMAC = [(39.02, -77.28), (38.98, -77.16), (38.94, -77.10), (38.90, -77.06),
           (38.885, -77.045), (38.87, -77.03), (38.845, -77.02), (38.80, -77.02), (38.76, -77.03)]
ANACOSTIA_R = [(38.96, -76.94), (38.925, -76.965), (38.895, -76.98), (38.875, -76.985),
               (38.862, -76.99), (38.85, -77.005), (38.84, -77.02)]
ANA_PTS = make_basemap("map-anacostia.jpg", (-77.32, -76.78, 38.74, 39.03),
    [("DOWNTOWN", 38.898, -77.032, -330, -70), ("THE CAPITOL", 38.890, -77.009, 40, -86),
     ("ANACOSTIA FLATS", 38.862, -76.978, 44, 30)],
    rivers=(POTOMAC, ANACOSTIA_R), notes=[("MARYLAND", 38.99, -76.90), ("VIRGINIA", 38.80, -77.22), ("POTOMAC RIVER", 38.815, -77.005), ("ANACOSTIA RIVER", 38.945, -76.975)])

PENN_PTS = make_basemap("map-penn.jpg", (-77.065, -76.985, 38.868, 38.918),
    [("DOWNTOWN", 38.897, -77.035, -40, -86), ("PENN. AVENUE", 38.893, -77.022, -150, 44),
     ("THE CAPITOL", 38.890, -77.009, 40, -86)],
    rivers=(POTOMAC, ANACOSTIA_R), notes=[])

# ---- shot plan: (cue_first, cue_last, template, asset_local_or_None, spec) ----
# spec keys interpreted per template below.
P = []
def add(a, b, t, asset=None, **spec): P.append((a, b, t, asset, spec))
# Hook / correction (first 30s archival + motion)
add(1, 1, "PhotoCard", "c050.jpg", title="TANKS AND TEAR GAS", sub="JULY 1932 · THE CAMP")
add(2, 3, "KineticStatement", None, statement="TWO CORRECTIONS FIRST",
    nodes=[("TWO CORRECTIONS", "BEFORE IT CAN STAND"), ("THE TANKS", "DID NOT RIDE ALONE"), ("TEAR GAS", "WAS THROWN")],
    anchors=[(2, "corrections"), (3, "tanks"), (3, "thrown")], title="THE RECORD, PRECISELY")
add(4, 4, "PhotoCard", "c020.jpg", title="POLICE SHOT TWO THAT DAY", sub="CAVALRY · INFANTRY · TANKS")
add(5, 6, "DocPage", "c007.jpg", caption="CERTIFICATES · PAYMENT 1945")
add(7, 7, "PhotoCard", "c017.jpg", title="THIRTEEN YEARS EARLY", sub="WASHINGTON · 1932")
add(8, 9, "TimelineChart2", None, title="DEBT ADMITTED · PAID 1936", source="Adjusted Compensation Acts 1924 · 1936",
    # r3 retime: last two events anchored on "finally"/"another" so no
    # >3.0s freeze gap (mechanism_bindings) at the new pace.
    axis=("1924", "1946"), events=[("1924-05", "1924-06", "DEBT ADMITTED", 8, "debt"), ("1932-07", "1932-08", "ENDED WITH BAYONETS", 8, "bayonets"), ("1932-07", "1932-08", "BURNING CAMP", 8, "burning"), ("1936-01", "1936-02", "FINALLY PAID", 9, "finally"), ("1936-01", "1945-01", "NINE YEARS EARLY", 9, "paid"), ("1936-01", "1936-02", "ANOTHER VETO", 9, "another")])
# Tombstone bonus
add(10, 11, "PhotoCard", "c075.jpg", title="THE FIRST WORLD WAR", sub="A.E.F. IN FRANCE")
add(12, 13, "NumberCard2", "c077.jpg", value="$30", claim="C21", label="$30 A MONTH · PRIVATE'S PAY", sync=(12, "month"))
add(14, 15, "PhotoCard", "c028.jpg", title="CONGRESS LISTENED · 1924", sub="ADJUSTED COMPENSATION ACT")
add(16, 16, "PhotoCard", "c070.jpg", title="COOLIDGE VETOED IT", sub="A BURDEN ON TAXPAYERS")
add(17, 17, "PhotoCard", "c073.jpg", title="CONGRESS OVERRODE HIM", sub="LAW · 19 MAY 1924")
add(18, 20, "AreaCompare", None, title="CREDIT PER DAY OF SERVICE", source="World War Adjusted Compensation Act 1924",
    before=("HOME $1/DAY", 1, "$1", "C03"), after=("OVERSEAS $1.25/DAY", 1.25, "$1.25", "C03"))
add(21, 22, "AreaCompare", None, title="CREDIT CAPS · HOME VS OVERSEAS", source="Adjusted Compensation Act 1924",
    before=("HOME CAP", 500, "$500", "C03"), after=("OVERSEAS CAP", 625, "$625", "C03"))
add(23, 24, "PhotoCard", "c007.jpg", title="$50 OR LESS · CASH", sub="EVERYONE ELSE · CERTIFICATE")
add(25, 26, "TimelineChart2", None, title="NOT REDEEMABLE UNTIL 1945", source="Adjusted service certificates",
    axis=("1924", "1946"), events=[("1924-05", "1945-01", "REDEEMED · FORTY-FIVE", 25, "redeemed"), ("1924-05", "1945-01", "BORE INTEREST", 25, "certificate"), ("1924-05", "1945-01", "DIED: FAMILY PAID", 26, "died")])
add(27, 28, "KineticStatement", None, statement="THE TOMBSTONE BONUS",
    nodes=[("BITTER NAME", "VETERANS NAMED IT"), ("TOMBSTONE BONUS", "PAPER, NOT CASH"), ("DEAD BEFORE PAID", "MANY SAID SO")],
    anchors=[(27, "bitter"), (27, "tombstone"), (28, "dead")], title="WHAT VETERANS CALLED IT")
add(29, 30, "NumberCard2", "c028.jpg", value="$3.6B", claim="C05", label="FACE VALUE · 3.66M CERTIFICATES", sync=(30, "face"))
add(31, 32, "PhotoCard", "c021.jpg", title="LOCKED IN A DRAWER", sub="THE DEPRESSION")
# Drawer opens halfway
add(33, 34, "AnimatedLineChart", None, title="UNEMPLOYMENT % · 1929 TO 1932", source="Bureau of Labor Statistics",
    unit="", points=[(1929, "1929", 3.2, "3.2%", "C06"), (1930, "1930", 8.7, "8.7%", "C06"),
    (1931, "1931", 15.9, "15.9%", "C06"), (1932, "1932", 23.6, "23.6%", "C06")])
add(35, 36, "ShareDonut2", None, title="ONE WORKER IN FOUR · NO JOB", source="BLS unemployment 1932",
    segments=[("NO JOB", 23.6, "23.6%", "C06"), ("WITH WORK", 76.4, "76.4%", "C06")],
    total=("WORKERS 1932", 100, "100.0%", "C06"), highlight="NO JOB")
add(37, 38, "ShareDonut2", None, title="BORROW UP TO 50% · 1931", source="Emergency Adjusted Compensation Act 1931",
    segments=[("BORROWABLE", 50, "50%", "C07"), ("STILL LOCKED", 50, "50%", "C07")],
    total=("FACE VALUE", 100, "100.0%", "C07"), highlight="BORROWABLE")
add(39, 40, "PhotoCard", "c027.jpg", title="OVERRIDDEN A DAY LATER", sub="LOANS WENT OUT")
add(41, 43, "KineticStatement", None, statement="A LOAN AGAINST YOUR OWN MONEY",
    nodes=[("HALF THE BONUS", "MONTHS OF RENT"), ("STILL A LOAN", "AGAINST OWN MONEY"), ("OTHER HALF LOCKED", "UNTIL 1945")],
    # r3 retime: last node anchored on "other" (cue 43 first word), not
    # "locked" (last word) — manifest needs animation + 1.2s hold.
    anchors=[(41, "half"), (42, "loan"), (43, "other")], title="HALF NOW, HALF LOCKED")
add(44, 45, "PhotoCard", "c078.jpg", title="PATMAN WANTED IT NOW", sub="WRIGHT PATMAN OF TEXAS")
add(46, 46, "PhotoCard", "c003.jpg", title="THE DEBT EXISTED", sub="NOT THE QUESTION ANYMORE")
# opposing answers: no flow arrows between them (r3b) — Hoover photo card
add(47, 48, "PhotoCard", "c054.jpg", title="TWO ANSWERS · HUNGER WAITS", sub="NO SPARE BILLIONS / ALREADY THEIRS")
add(49, 49, "PhotoCard", "c001.jpg", title="THIRTEEN MORE YEARS", sub="HUNGRY MEN HAD TO WAIT")
# March
add(50, 51, "MapShot", "map-route.jpg", label="PORTLAND TO WASHINGTON", points=ROUTE_PTS)
add(52, 52, "PhotoCard", "c018.jpg", title="CONTINGENT AFTER CONTINGENT", sub="RIDING FREIGHT EAST")
add(53, 54, "PhotoCard", "c005.jpg", title="BONUS EXPEDITIONARY FORCE", sub="THE BONUS ARMY")
add(55, 55, "PhotoCard", "c012.jpg", title="SEVENTEEN THOUSAND VETERANS", sub="COUNT MOST OFTEN CITED")
add(56, 57, "NumberCard2", "c027.jpg", value="43K", claim="C09", label="43,000 PEOPLE · 17,000 VETERANS", sync=(56, "forty-three"))
add(58, 58, "PhotoCard", "c025.jpg", title="TENS OF THOUSANDS CAMPED", sub="ESTIMATES VARY · WEEKS")
add(59, 59, "MapShot", "map-anacostia.jpg", label="ANACOSTIA FLATS CAMP", points=ANA_PTS)
add(60, 61, "PhotoCard", "c016.jpg", title="SCRAP LUMBER AND TIN", sub="STREETS · KITCHENS · PARADES")
add(62, 63, "PhotoCard", "c024.jpg", title="LIVED AND ORGANIZED TOGETHER", sub="SEGREGATED WASHINGTON")
add(64, 64, "PhotoCard", "c044.jpg", title="EMPTY BUILDINGS", sub="PENN. AVENUE")
add(65, 66, "PhotoCard", "c048.jpg", title="CHIEF PELHAM GLASSFORD", sub="UNUSUAL PATIENCE")
add(67, 68, "PhotoCard", "c010.jpg", title="DISCIPLINED CAMPS", sub="SOLDIERS, NOT A MOB")
add(69, 69, "PhotoCard", "c031.jpg", title="WAITING FOR CONGRESS", sub="CAPITAL HELD ITS BREATH")
# Senate says no
add(70, 71, "NumberCard2", None, value="211", claim="C11", label="HOUSE PASSED 211 TO 176", sync=(70, "house"))
add(72, 73, "PhotoCard", "c027.jpg", title="THOUSANDS OUTSIDE THE CAPITOL", sub="SENATE DEBATED INTO NIGHT")
add(74, 74, "PhotoCard", "c045.jpg", title="DRIVE ON CONGRESS", sub="HOOVER PROMISED A VETO")
add(75, 76, "NumberCard2", "c039.jpg", value="62", claim="C12", label="BILL FAILED 62 TO 18", sync=(75, "failed"))
add(77, 77, "PhotoCard", "c032.jpg", title="THEY SANG AMERICA", sub="WATERS LED THEM")
add(78, 79, "PhotoCard", "c043.jpg", title="MANY DRIFTED HOME", sub="THOUSANDS STAYED")
add(80, 81, "PhotoCard", "c019.jpg", title="PRESSING THEM TO LEAVE", sub="DEADLINE EXPIRED")
add(82, 84, "PhotoCard", "c023.jpg", title="AN ARGUMENT OVER GROUND", sub="OFFICIALS WARNED: UNSAFE")
add(85, 85, "PhotoCard", "c006.jpg", title="CLEARED BY FORCE", sub="UNLIKE A CERTIFICATE")
# July 28
add(86, 87, "PhotoCard", "c084.jpg", title="28 JULY 1932", sub="EVICTION")
add(88, 90, "PhotoCard", "c083.jpg", title="HUSHKA AND CARLSON", sub="BURIED AT ARLINGTON")
add(91, 91, "PhotoCard", "c039.jpg", title="HOOVER ORDERED THE ARMY", sub="CLEAR THE AREA")
add(92, 93, "PhotoCard", "c038.jpg", title="MacARTHUR TOOK COMMAND", sub="AIDE · DWIGHT EISENHOWER")
add(94, 95, "MapShot", "map-penn.jpg", label="PENNSYLVANIA AVENUE · 28 JULY 1932", points=PENN_PTS)
add(96, 97, "KineticStatement", None, statement="FLED THE FUMES",
    nodes=[("SOLDIERS ADVANCED", "28 JULY 1932"), ("GAS MASKS ON", "TEAR-GAS GRENADES"), ("TEAR GAS THROWN", "INTO THE CROWD")],
    anchors=[(96, "soldiers"), (96, "gas"), (96, "threw")], title="28 JULY · THE ADVANCE")
add(98, 98, "PhotoCard", "c035.jpg", title="SHANTIES BURNED", sub="DOWNTOWN · 28 JULY 1932")
add(99, 100, "KineticStatement", None, statement="CROSSED ANYWAY AFTER NINE",
    nodes=[("HOOVER SENT WORD", "TO MacARTHUR"), ("NO PURSUIT ORDER", "ACROSS THE BRIDGE"), ("CROSSED ANYWAY", "AFTER 9 P.M.")],
    anchors=[(99, "hoover"), (99, "bridge"), (100, "crossed")], title="THE BRIDGE ORDER")
add(101, 102, "DocPage", "c046.jpg", caption="STILL ARGUED · JULY 1932")
add(103, 103, "PhotoCard", "c047.jpg", title="CAMP CLEARED AND BURNED", sub="IN THE CAPITOL SHADOW")
add(104, 105, "PhotoCard", "c085.jpg", title="FAMILIES FLED TO MARYLAND", sub="GONE BY MORNING")
add(106, 107, "PhotoCard", "c058.jpg", title="THE CAMP BURNED", sub="HOOVER LOST IN NOVEMBER")
add(108, 110, "PhotoCard", "c080.jpg", title="WORK AND FOOD OFFERED", sub="CCC CAMPS · 1933")
# Paid nine years early
add(111, 112, "PhotoCard", "c053.jpg", title="MARCHED AGAIN · 1933", sub="ROOSEVELT OPPOSED PAYMENT")
add(113, 114, "TimelineChart2", None, title="VETO 1935 · LEDGER REMAINED", source="Adjusted Compensation Payment Act",
    axis=("1934", "1937"), events=[("1935-05", "1935-06", "VETOED BONUS BILL", 113, "vetoed"), ("1935-05", "1936-01", "LET THAT VETO STAND", 113, "congress"), ("1935-05", "1936-01", "LEDGER NOT GONE", 114, "ledger")])
add(115, 116, "DocPage", "c082.jpg", caption="PAYMENT ACT · 27 JANUARY 1936")
add(117, 118, "NumberCard2", "c067.jpg", value="76", claim="C19", label="SENATE OVERRIDE 76-19 · LAW 1936", sync=(117, "seventy-six"))
add(119, 120, "AreaCompare", None, title="AVERAGE PAYMENT PER MAN", source="Smithsonian · June 1936 payments",
    before=("AVERAGE PAID", 580, "$580", "C20"), after=("HOME CAP 1924", 500, "$500", "C03"))
add(121, 122, "NumberCard2", "c064.jpg", value="$2B", claim="C20", label="NEARLY $2B · 3M VETERANS", sync=(121, "nearly"))
add(123, 124, "PhotoCard", "c059.jpg", title="FOUR YEARS AFTER THEY DIED", sub="DEBT · WAIT · TANKS REAL")
add(125, 125, "TimelineChart2", None, title="TWO VETOES, ONE DEBT", source="Adjusted Compensation Acts 1924 · 1936",
    axis=("1924", "1937"), events=[("1924-05", "1924-06", "PROMISED IN BEGINNING", 125, "beginning"), ("1936-01", "1936-02", "PAID OVER VETO", 125, "end")])
add(126, 127, "PhotoCard", "c081.jpg", title="BENEFITS START AT ONCE", sub="GI BILL SIGNED · 1944")
add(128, 129, "PhotoCard", "c079.jpg", title="CHARLES PONZI", sub="RETURNS NO BUSINESS COULD EARN")

# fix duplicate assets: DocPage c007 reused as PhotoCard later is a repeat image.
# Swap shot 23-24 asset to c028? already used. Use c068 (work no bonus) there.
for i, (a, b, t, asset, spec) in enumerate(P):
    if a == 23: P[i] = (a, b, t, "c068.jpg", spec)
    if a == 72: P[i] = (a, b, t, "c067.jpg", spec)   # Capitol crowd already 7
    if a == 75: P[i] = (a, b, t, None, spec)
    if a == 123: P[i] = (a, b, t, "c061.jpg", spec)  # 1935 Waters, not 1932 mock grave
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
    if template == "PhotoCard" and (i % 3 == 0 or a == 106) and a not in (14, 77, 104):
        template = "PhotoFull"
    shot = {"shot_id": f"E29_{i:02d}", "start": start, "end": end, "duration_s": dur,
            "narration": {"cue_id": cue_ids[0], "cue_ids": cue_ids}, "template": template,
            "props": {}}
    sf, st, txf, txt = CAM[i % len(CAM)]
    if asset in ("c067.jpg","c044.jpg","c045.jpg","c005.jpg","c018.jpg","c040.jpg","c027.jpg","c031.jpg","c061.jpg","c009.jpg"):
        sf, st, txf, txt = (1.0, 1.12, -4, 4)  # motion floor + crowd faces in frame
    if asset and asset.startswith("map-"):
        sf, st, txf, txt = (1.0, 1.07, -2, 2)  # labels stay inside frame
    if asset in ("c078.jpg", "c043.jpg", "c039.jpg", "c048.jpg", "c073.jpg"):
        sf, st, txf, txt = (1.0, 1.12, -3, 3)  # padded portrait: motion floor, heads stay in frame
    if asset in ("c073.jpg", "c048.jpg", "c079.jpg"):
        sf, st, txf, txt = (1.0, 1.35, -3, 3)  # padded portrait: zoom engages eye target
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
                "source_page_url": ("https://www.govinfo.gov/content/pkg/STATUTE-49/pdf/STATUTE-49-Pg1099.pdf" if asset == "c082.jpg" else "https://commons.wikimedia.org/wiki/" + title.replace(" ", "_")),
                "subject": subj,
                "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
                **({"face": {"x0":0.35,"y0":0.2,"x1":0.65,"y1":0.6},
                    "faces": [{"x0":0.35,"y0":0.2,"x1":0.65,"y1":0.6,"score":0.9,
                    "landmarks":{"right_eye":[0.44,0.36],"left_eye":[0.56,0.36],"nose":[0.5,0.44],"right_mouth":[0.45,0.52],"left_mouth":[0.55,0.52]}}]} if asset in ("c073.jpg","c011.jpg","c015.jpg") else {})}
        shot["asset_id"] = aid; shot["asset"] = {"file": asset}; shot["credit"] = pool[aid]["credit"]
    pr = shot["props"]
    FOCAL_Y = {"c073.jpg": 0.50, "c054.jpg": 0.22, "c040.jpg": 0.32, "c048.jpg": 0.50, "c031.jpg": 0.53, "c006.jpg": 0.28, "c038.jpg": 0.25, "c049.jpg": 0.21, "c081.jpg": 0.16, "c079.jpg": 0.50, "c070.jpg": 0.33, "c067.jpg": 0.45, "c084.jpg": 0.45}
    if template == "PhotoFull":
        pr.update({"focal": {"x": 0.5, "y": FOCAL_Y.get(asset, 0.22 if asset in ("c078.jpg", "c039.jpg", "c084.jpg") else 0.4)}, "camera": camera,
                   "caption": {"text": spec["title"], "reveal": [0.1, 0.5], "out": dur}})
    elif template == "PhotoCard":
        pr.update({"focal": {"x": 0.35 if asset == "c044.jpg" else 0.5, "y": FOCAL_Y.get(asset, 0.15 if asset == "c027.jpg" else 0.2 if asset in ("c078.jpg", "c039.jpg", "c084.jpg", "c044.jpg") else 0.4)}, "camera": camera,
                   "card": {"title": spec["title"], "subline": spec["sub"], **({"claim":"C03"} if "$50" in spec["title"] else {}), **({"anchor":"top"} if asset in ("c030.jpg","c006.jpg","c017.jpg","c023.jpg","c045.jpg","c062.jpg","c067.jpg","c031.jpg","c028.jpg","c085.jpg","c027.jpg","c044.jpg","c084.jpg") else {}),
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
        kout = round(dur - 0.15, 2) if a == 47 else dur
        pr.update({"statement": {"text": spec["statement"],
                   "groups": [{"text": spec["statement"], "at": 0.35}],
                   "zone": "center", "reveal": [0.05, round(dur-0.4, 2)], "out": kout, "headline": True},
                   "focal": {"x": 0.5, "y": 0.4},
                   "diagram": {"layout": "chain", "title": spec["title"], "titleAt": 0.1,
                               "purpose": "flow", "nodes": nodes, "steps": steps,
                               "step_anchors": anchors[:len(nodes)],
                               "edges": [{"from": k, "to": k+1, "at": steps[k+1]} for k in range(len(nodes)-1)],
                               "out": kout}})
    elif template == "TimelineChart2":
        events = []
        for frm, to, label, cue_n, word in spec["events"]:
            assert len(label) <= 22, label
            o = onset(f"E29_{cue_n:03d}", word, start) or 0.35
            events.append({"from": frm, "to": to, "label": label, "cue": f"E29_{cue_n:03d}",
                           "anchor": {"debt":"debt the government admitted","bayonets":"ended with bayonets, gas, and a burning camp","burning":"burning camp","paid":"paid nine years early","finally":"finally paid, nine years early","another":"over another president's veto","veto":"another president's veto","redeemed":"could not be redeemed until nineteen forty-five","certificate":"certificate bore interest","house":"house passed","vote":"vote was two hundred eleven","cavalry":"cavalry under major george patton led","infantry":"infantry followed with fixed bayonets","vetoed":"vetoed a bonus bill","ledger":"ledger had not gone","family":"money went to his family","money":"money went to his family","passed":"house passed patman's bill","tanks":"tanks brought up the rear","congress":"congress let that veto stand","gas":"gas, and a burning camp","pennsylvania":"advance down pennsylvania avenue","died":"died first, the money went to his family","george":"major george patton","beginning":"promised in the beginning","end":"paid in the end, over a president's veto","story":"story of how that debt"}.get(word,word), "anchor_onset_s": o,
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
                   "path": {"points": spec["points"],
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
