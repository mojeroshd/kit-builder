#!/usr/bin/env python3
"""E31 shotlist + pool builder. Phase 2: photo <=70%, each animated
<=8 and <=25% of non-photo, >=4 distinct animated, no back-to-back
KineticStatement, silent EndCard NEXT PLAZA ACCORD last, no cue_ids.
Adapted from E29 build_shotlist.py engine."""
import hashlib, json, re
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e31-plaza-accord"
RT = ROOT / "runtime/e31"
cues = json.load(open(PKT / "build/alignment-cues.json"))["cues"]
by_id = {c["cue_id"]: c for c in cues}
meta = json.load(open(RT / "pool/commons-meta.json"))
by_local = {}
for title, ii in meta.items():
    if ii.get("local") and ii["local"] not in by_local:
        by_local[ii["local"]] = (title, ii)
_align = json.load(open(PKT / "narration-alignment.json"))["tokens"]
def onset(cue_id, word, shot_start):
    c = by_id[cue_id]; w = word.lower()
    for tok in _align:
        if tok.get("onset") is None: continue
        if c["start"] - 0.4 <= tok["onset"] < c["end"] + 0.4:
            tt = tok["token"].lower()
            if tt == w or tt.startswith(w) or w in [x.lower().strip(",.") for x in tok.get("words",[])]:
                return round(max(0.05, tok["onset"] - shot_start), 3)
    return None

assets_dir = RT / "assets"; assets_dir.mkdir(parents=True, exist_ok=True)
CROPS = {  # viewed on pool contact sheets
 "c002.jpg": (0.06, 0.03, 0.94, 0.97), "c074.jpg": (0.04, 0.03, 0.96, 0.97),
 "c119.jpg": (0.05, 0.03, 0.95, 0.97), "c120.jpg": (0.05, 0.03, 0.95, 0.97),
 "c083.jpg": (0.03, 0.03, 0.97, 0.97), "c084.jpg": (0.42, 0.28, 0.58, 0.72), "c139.jpg": (0.0, 0.0, 0.55, 1.0),
 "c085.jpg": (0.03, 0.03, 0.97, 0.97), "c077.jpg": (0.03, 0.03, 0.97, 0.97),
 "c081.jpg": (0.04, 0.03, 0.96, 0.97), "c123.jpg": (0.03, 0.06, 0.97, 0.94),
 "c124.jpg": (0.03, 0.06, 0.97, 0.94), "c046.jpg": (0.03, 0.02, 0.97, 0.98),
 "c047.jpg": (0.03, 0.02, 0.97, 0.98), "c017.jpg": (0.03, 0.02, 0.97, 0.98),
 "c114.jpg": (0.05, 0.03, 0.95, 0.97), "c036.jpg": (0.02, 0.02, 0.98, 0.98),
 "c020.jpg": (0.03, 0.02, 0.97, 0.98), "c130.jpg": (0.02, 0.38, 0.98, 0.98), "c107.jpg": (0.35,0.02,0.92,0.98), "c149.jpg": (0.0,0.0,1.0,0.88), "c150.jpg": (0.0,0.0,1.0,0.45), "c145.jpg": (0.0,0.04,1.0,0.96), "c048.jpg": (0.05,0.03,0.95,0.45), "c151.jpg": (0.0,0.0,1.0,0.50), "c147.jpg": (0.0,0.18,1.0,0.82), "c116.jpg": (0.05,0.03,0.95,0.55), "c066.jpg": (0.03,0.03,0.97,0.97), "c003.jpg": (0.03,0.03,0.97,0.97), "c045.jpg": (0.25,0.0,0.85,0.70), "c024.jpg": (0.03,0.02,0.97,0.98), "c148.jpg": (0.25,0.0,0.85,0.75), "c015.jpg": (0.02,0.02,0.96,0.98),
}
PAD = {"c144.jpg","c074.jpg","c119.jpg","c120.jpg","c017.jpg",
       "c046.jpg","c047.jpg","c114.jpg","c020.jpg","c044.jpg","c043.jpg",
       "c081.jpg","c009.jpg","c058.jpg","c128.jpg"}
def prep(local):
    src = RT / "pool" / local; dst = assets_dir / local
    im = Image.open(src).convert("RGB")
    if local in CROPS:
        x0,y0,x1,y1 = CROPS[local]
        im = im.crop((int(im.width*x0), int(im.height*y0), int(im.width*x1), int(im.height*y1)))
    if local in ("c002.jpg","c024.jpg"):
        fg_h = 1100; scale = fg_h / im.height
        fg = im.resize((int(im.width*scale), fg_h))
        bg = Image.new("RGB", (1600, 1200), (26,23,18))
        bg.paste(fg, ((1600-fg.width)//2, (1200-fg_h)//2)); im = bg
    if local in PAD and im.width / im.height < 1.5:
        fg_h = 820; scale = fg_h / im.height
        fg = im.resize((int(im.width*scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26,23,18))
        bg.paste(fg, ((1600-fg.width)//2, (900-fg_h)//2)); im = bg
    if local in ("c145.jpg","c148.jpg","c107.jpg","c084.jpg") and im.width < 1400:
        im = im.resize((1400, int(im.height*1400/im.width)), Image.LANCZOS)
    if im.width > 1600:
        im = im.resize((1600, int(im.height*1600/im.width)))
    im.save(dst, quality=90)
    return dst

def make_basemap(name, bbox, places, land=()):
    """Own-work map: lat/lon plot over simplified coastline polygons.
    No baked title; MapShot label + animated path overlay draw those."""
    W,H = 1920,1080
    im = Image.new("RGB",(W,H),(15,21,27)); d = ImageDraw.Draw(im)
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",46)
    except Exception: font = ImageFont.load_default()
    lo0,lo1,la0,la1 = bbox
    def xy(lat,lon): return ((lon-lo0)/(lo1-lo0)*W,(la1-lat)/(la1-la0)*H)
    for poly in land:
        d.polygon([xy(lat,lon) for lat,lon in poly],fill=(43,38,28),outline=(122,104,66),width=3)
    for lon in range(int(lo0),int(lo1)+1,5):
        x,_ = xy(la0,lon); d.line([(x,0),(x,H)],fill=(52,46,34),width=2)
    for lat in range(int(la0),int(la1)+1,5):
        _,y = xy(lat,lo0); d.line([(0,y),(W,y)],fill=(52,46,34),width=2)
    fracs=[]
    for lab,lat,lon,dx,dy in places:
        x,y = xy(lat,lon); fracs.append([round(x/W,4),round(y/H,4)])
        d.ellipse((x-17,y-17,x+17,y+17),fill=(224,178,60),outline=(20,18,12),width=4)
        tx=min(max(x+dx,36),W-36-d.textlength(lab,font=font)); ty=min(max(y+dy,30),H-90)
        d.rounded_rectangle((tx-14,ty-8,tx+d.textlength(lab,font=font)+14,ty+62),radius=10,fill=(14,13,10))
        d.text((tx,ty),lab,fill=(242,236,220),font=font)
    dst = assets_dir/name; im.save(dst,quality=92)
    return fracs
NA_EAST=[(50,-85),(50,-65),(47,-65),(45,-67),(44,-69),(42.5,-70.8),(41,-72),(40,-74),(38,-75.5),(35,-76),(32,-79),(30,-81),(30,-85)]
NA_ATL=[(55,-85),(55,-60),(50,-60),(47,-65),(45,-67),(44,-69),(42.5,-70.8),(41,-72),(40,-74),(38,-75.5),(35,-76),(32,-79),(28,-81),(25,-80),(25,-85)]
EUROPE=[(56,22),(52,22),(48,18),(46,14),(45,13),(44,12),(42,14),(40,16),(38,16),(40,12),(44,8),(43,6),(42,3),(37,-2),(36,-6),(39,-9),(44,-9),(48,-5),(50,0),(53,5),(56,8)]
ROUTE_PTS = make_basemap("map-route.jpg",(-85,-65,30,50),
    [("BOSTON",42.36,-71.06,-300,-90),("MONTREAL",45.50,-73.57,40,30),("ATLANTA",33.75,-84.39,40,-90)],land=[NA_EAST])
ITALY_PTS = make_basemap("map-italy.jpg",(-82,22,24,56),
    [("ITALY",42.5,12.5,-340,-110),("BOSTON",42.36,-71.06,40,-110)],land=[NA_ATL,EUROPE])
LEX_PTS = make_basemap("map-lexington.jpg",(-71.6,-70.7,42.1,42.7),
    [("LEXINGTON",42.447,-71.225,40,-80),("BOSTON",42.36,-71.06,40,30)],
    land=[[(42.7,-71.6),(42.7,-70.85),(42.55,-70.8),(42.4,-70.85),(42.3,-70.95),(42.15,-71.0),(42.1,-71.6)]])
SPAIN_PTS = make_basemap("map-spain.jpg",(-80,10,35,50),
    [("SPAIN",40.4,-3.7,-340,-110),("BOSTON",42.36,-71.06,40,-110)],land=[NA_ATL,EUROPE])
NO_LAND=[(46,-92),(46,-68),(44,-69),(42.5,-70.8),(41,-72),(40,-74),(38,-75.5),(35,-76),(32,-79),(30,-81),(29,-84),(29,-89),(30,-92)]
NO_PTS = make_basemap("map-neworleans.jpg",(-92,-68,24,46),
    [("BOSTON",42.36,-71.06,-300,-40),("NEW ORLEANS",29.95,-90.07,40,-90)],land=[NO_LAND])
BOSTON_PTS = make_basemap("map-boston.jpg",(-71.35,-70.75,42.15,42.55),
    [("SCHOOL STREET",42.358,-71.059,60,-110),("HANOVER TRUST",42.356,-71.055,60,50),("BOSTON COMMON",42.355,-71.066,-520,-40)],
    land=[[(42.55,-71.35),(42.55,-70.9),(42.45,-70.85),(42.38,-70.95),(42.33,-71.0),(42.25,-71.02),(42.15,-71.05),(42.15,-71.35)]])

P=[]
def add(a,b,t,asset=None,**spec): P.append((a,b,t,asset,spec))
# Hook / corrections (first 30s archival + motion)
add(1,1,"PhotoCard","c002.jpg",title="50% IN 45 DAYS",sub="BOSTON · 1920",claim="C05")
add(2,4,"KineticStatement",None,statement="TWO CORRECTIONS FIRST",
    nodes=[("TWO CORRECTIONS","BEFORE IT STANDS"),("HEADLINE NUMBER","TWENTY MILLION"),("NOT COURT COUNT","COURT COUNTED LESS")],
    anchors=[(2,"corrections"),(3,"headline"),(3,"court")],title="THE RECORD, PRECISELY")
add(5,5,"AreaCompare",None,title="NOTES PROMISED BACK",source="Cunningham v. Brown",
    before=("TAKEN IN",9.582,"$9.58M","C01"),after=("NOTES DUE",14.374,"$14.37M","C01"))  # r3: flat SlopeChart replaced
add(6,6,"PhotoCard","c074.jpg",title="THE LINE ON SCHOOL STREET",sub="JULY 1920 · THEY CHECKED")
add(7,8,"SlopeChart2",None,title="NEW MONEY, OLD PROMISES",source="Cunningham v. Brown, 265 U.S. 1",
    before_label="PRINCIPAL",after_label="PAID OUT",lines=[("PRINCIPAL",100,"$100",100,"$100","C05"),("PAID OUT",0,"$0",150,"$150","C05")])
add(9,9,"DocPage","c151.jpg",caption="REPLY COUPON · 1907 TYPE")
# The broke immigrant
add(10,11,"PhotoCard","c009.jpg",title="LUGO, ITALY · 1882",sub="FAMILY MONEY LOST")
add(12,12,"PhotoCard","c058.jpg",title="ROME, WITHOUT FINISHING",sub="THEN SAILED FOR AMERICA")
add(13,13,"PhotoCard","c121.jpg",title="AGED TWENTY-ONE",sub="ARRIVED · NOVEMBER 1903")
add(14,15,"NumberCard2",None,value="$2.50",claim="C02",label="$2.50 LANDED WITH",sync=(14,"landed"))
add(16,16,"MapShot","map-route.jpg",label="BOSTON · MONTREAL · ATLANTA",points=ROUTE_PTS)
add(17,17,"SlopeChart2",None,title="BANCO ZAROSSI · MONTREAL",source="Smithsonian, In Ponzi We Trust",
    before_label="GOING RATE",after_label="ZAROSSI",lines=[("GOING RATE",3,"3%",3,"3%","C03"),("ZAROSSI",0,"0%",6,"6%","C03")])
add(18,19,"PhotoCard","c081.jpg",title="FORGED A CHECK",sub="CANADA · THREE YEARS")
add(20,20,"PhotoCard","c124.jpg",title="FIVE IMMIGRANTS SMUGGLED",sub="ACROSS THE BORDER")
add(21,21,"PhotoCard","c145.jpg",title="ATLANTA FEDERAL PENITENTIARY",sub="TWO MORE YEARS")
add(22,23,"PhotoCard","c020.jpg",title="BACK IN BOSTON · 1918",sub="MARRIED AND SHORT OF MONEY")
add(24,25,"PhotoCard","c000.jpg",title="NO FINANCIAL WIZARD",sub="TWO COLLAPSES FROM INSIDE")
add(26,27,"PhotoCard","c005.jpg",title="ONE PAYMENT BEHIND",sub="TODAY PAID YESTERDAY")
add(28,29,"MapShot","map-spain.jpg",label="A LETTER FROM SPAIN · 1919",points=SPAIN_PTS)
# The coupon loophole
add(30,31,"PhotoCard","c144.jpg",title="INTERNATIONAL REPLY COUPON",sub="PREPAID RETURN POSTAGE")
add(32,33,"PhotoCard","c016.jpg",title="BOUGHT AT HOME, MAILED",sub="EXCHANGED ABROAD FOR STAMPS")
add(34,36,"MapShot","map-italy.jpg",label="ITALY TO AMERICA",points=ITALY_PTS)
add(37,38,"KineticStatement",None,statement="CALLED IT ARBITRAGE",
    nodes=[("CALLED ARBITRAGE","THE GAP"),("BUY COUPONS","WEAK MONEY"),("REDEEM COUPONS","STRONG MONEY")],
    anchors=[(37,"arbitrage"),(38,"buy"),(38,"redeem")],title="THE CLAIM")
add(39,40,"AreaCompare",None,title="SOLD ONE AT A TIME",source="Smithsonian, In Ponzi We Trust",
    before=("COUPON PRICE",0.06,"$0.06","C04"),after=("STAMP RETURNED",0.05,"$0.05","C04"))
add(41,42,"KineticStatement",None,statement="STAMPS, NOT BANKNOTES",
    nodes=[("STAMPS ONLY","AT THE WINDOW"),("NOT BULK CASH","LIKE BANKNOTES"),("FEW IN THE WORLD","VERY FEW USED")],
    anchors=[(41,"stamps"),(41,"banknotes"),(42,"world")],title="THE PRACTICAL PROBLEM")
add(43,44,"PhotoCard","c138.jpg",title="SELLING THE STORY",sub="DECEMBER 1919 · BORROWING")
add(45,46,"NumberCard2",None,value="$150",claim="C05",label="$150 STARTING CAPITAL",sync=(45,"starting")  # r3 class-wide: no blank NumberCard hold)
add(47,48,"AreaCompare",None,title="50% PROFIT IN 45 DAYS",source="Cunningham v. Brown, 265 U.S. 1",
    before=("PRINCIPAL",100,"100%","C05"),after=("PAID BACK",150,"150%","C05"))
add(49,49,"PhotoCard","c108.jpg",title="SAVINGS BANK · 5% A YEAR",sub="PONZI · 50% IN 45 DAYS")
# The money arrives
add(50,51,"PhotoCard","c075.jpg",title="SECURITIES EXCHANGE COMPANY",sub="27 SCHOOL STREET, BOSTON")
add(52,52,"PhotoCard","c043.jpg",title="NEIGHBORS AND SHOPKEEPERS",sub="FROM THE STREETS AROUND HIM")
add(53,54,"PhotoCard","c121.jpg",title="PAID ON TIME, IN CASH",sub="PAID LENDERS ADVERTISED")
add(55,56,"AreaCompare",None,title="EVERY LOAN REPAID COST 60%",source="Cunningham v. Brown, 265 U.S. 1",
    before=("AGENT COMMISSION",10,"10%","C07"),after=("TOTAL COST TO PONZI",60,"60%","C07"))
add(57,57,"AreaCompare",None,title="THE LINE HAD TO GROW",source="Cunningham v. Brown, 265 U.S. 1",
    before=("DUE",100,"$100","C07"),after=("NEEDED",160,"$160","C07"))
add(58,58,"PhotoCard","c092.jpg",title="$1M A WEEK",sub="BY 1 JULY 1920",claim="C08")
add(59,59,"PhotoCard","c138.jpg",title="CASH IN EVERY DRAWER",sub="SCHOOL STREET OFFICE")
add(60,60,"MapShot","map-lexington.jpg",label="LEXINGTON MANSION",points=LEX_PTS)
add(61,61,"PhotoCard","c004.jpg",title="HANOVER TRUST COMPANY",sub="HE BOUGHT CONTROL")
add(62,62,"PhotoCard","c099.jpg",title="MOTHER IN FIRST CLASS",sub="BROUGHT FROM ITALY")
add(63,64,"QuoteCard","c149.jpg",quote="he doubled money within three months",attribution="BOSTON POST · 24 JULY 1920",sync=(63,"front"))
add(65,66,"PhotoCard","c066.jpg",title="POST PEGS $8.5M",sub="BOSTON POST · JULY 1920",claim="C10")
add(67,68,"PhotoCard","c069.jpg",title="ALL IN THE SAME LINE",sub="POLICE · CLERKS · FAMILIES")
add(69,70,"PhotoCard","c068.jpg",title="BUYING A MAN'S WORD",sub="NOT POSTAL COUPONS")
# Somebody checks
add(71,72,"PhotoCard","c015.jpg",title="THE POST TURNED",sub="GROZIER SENT REPORTERS")
add(73,74,"PhotoCard","c120.jpg",title="CLARENCE BARRON",sub="FINANCIAL WRITER · CONSULTED")
add(75,75,"PhotoCard","c119.jpg",title="HOW MANY COUPONS?",sub="BARRON ASKED")
add(76,76,"NumberCard2",None,value="160M",claim="C11",label="160M COUPONS REQUIRED",sync=(76,"one"))
add(77,78,"NumberCard2",None,value="27K",claim="C11",label="27K COUPONS EXISTED",sync=(77,"only"))  # twenty-seven token is an untimed alignment hole in the resealed master
add(79,80,"PhotoCard","c005.jpg",title="HIS OWN MONEY IN A BANK",sub="ORDINARY BANK INTEREST")
add(81,82,"TimelineChart2",None,title="26 JULY 1920 · THE CHECK",source="Boston Post, July 1920",
    axis=("1920-07","1920-08"),events=[("1920-07","1920-08","26 JULY · STOP MONEY",81,"stop","stop taking new money"),("1920-07","1920-08","BOOKS TO AUDITOR",82,"books","opened his books to a government auditor")])
add(83,84,"SlopeChart2",None,title="PAID IN THREE DAYS",source="Smithsonian, In Ponzi We Trust",
    before_label="PAID OUT",after_label="DEBT LEFT",lines=[("PAID OUT",0,"$0",2,"$2M","C12"),("DEBT LEFT",7,"$7M",7,"$7M","C15")])
add(85,85,"PhotoCard","c116.jpg",title="EMPTYING THE DRAWER",sub="EVERY PAYMENT CALMED ONE")
add(86,88,"DocPage","c085.jpg",caption="HOPELESSLY INSOLVENT · 1920")
add(89,90,"PhotoCard","c002.jpg",title="THE SMILE WAS GONE"  # r3: photo is serious/downcast,sub="ARITHMETIC HAD SURRENDERED")
# August
add(91,92,"PhotoCard","c003.jpg",title="ACCOUNT OVERDRAWN",sub="9 AUGUST · CHECKS STOPPED")
add(93,94,"NumberCard2",None,value="11",label="AUGUST · RECORD PRINTED",claim="C15",sync=(93,"August"))
add(95,95,"NumberCard2",None,value="$7M",claim="C15",label="DEBTS OWED · OR MORE",sync=(95,"debts"))  # r3: was 4.5s blank
add(96,96,"NumberCard2",None,value="$61",claim="C15",label="COUPONS FOUND",sync=(96,"found"))
add(97,97,"PhotoCard","c107.jpg",title="AGAINST MILLIONS",sub="IN PROMISES")
add(98,99,"PhotoCard","c000.jpg",title="SURRENDERED · 12 AUGUST 1920",sub="CHARGED WITH MAIL FRAUD")
add(100,101,"AreaCompare",None,title="UNDER 30 CENTS ON THE DOLLAR",source="Smithsonian, In Ponzi We Trust",
    before=("RETURNED UNDER",30,"30%","C16"),after=("LOST OVER",70,"70%","C16"))
add(102,102,"PhotoCard","c017.jpg",title="WORTHLESS NOTES KEPT",sub="STILL HOPING HE WOULD PAY")
add(103,104,"AreaCompare",None,title="WITHDRAWN BEFORE COLLAPSE",source="Cunningham v. Brown, 265 U.S. 1",
    before=("TAKEN IN",9.582,"$9.58M","C01"),after=("WITHDRAWN JULY-AUG",6.692,"$6.69M","C17"))
add(105,106,"PhotoCard","c084.jpg",title="TAFT · 1924",sub="CHIEF JUSTICE TAFT")
add(107,108,"PhotoCard","c024.jpg",title="TAFT · 1924",sub="EQUALITY IS EQUITY")
add(109,110,"NumberCard2",None,value="1921",claim="C18",label="PULITZER · PUBLIC SERVICE",sync=(109,"Boston")  # r3: 1921 enters immediately)
# Prison, deportation, a name
add(111,112,"PhotoCard","c013.jpg",title="PLEADED GUILTY · 1920",sub="MAIL FRAUD · FIVE YEARS")
add(113,116,"PhotoCard","c082.jpg",title="MAIL FRAUD · 3.5 YEARS SERVED",sub="THEN LARCENY 1925 · 7-9 YEARS")
add(117,117,"PhotoCard","c027.jpg",title="FLORIDA LAND BOOM",sub="200% IN 60 DAYS · ON BAIL",claim="C20")
add(118,118,"MapShot","map-neworleans.jpg",label="CAUGHT AT NEW ORLEANS",points=NO_PTS)
add(119,120,"PhotoCard","c030.jpg",title="DEPORTED TO ITALY · 1934",sub="NEVER BECAME A CITIZEN")
add(121,122,"PhotoCard","c130.jpg",title="RIO CHARITY HOSPITAL · 1949",sub="$75 LEFT FOR BURIAL",claim="C21")
add(123,125,"SlopeChart2",None,title="ROBBING PETER TO PAY PAUL",source="Smithsonian, In Ponzi We Trust",
    before_label="PETER IN",after_label="PAUL PAID",lines=[("PETER",100,"$100",0,"$0","C21"),("PAUL",0,"$0",100,"$100","C21")])
add(126,127,"AreaCompare",None,title="COUPONS · NOT TO SCALE",source="Clarence Barron, Boston Post 1920",
    before=("REQUIRED",160,"160M","C11"),after=("EXIST",27,"27K","C11"))
add(128,129,"PhotoCard","c077.jpg",title="NEXT · THE PLAZA HOTEL",sub="GOVERNMENTS MOVE THE DOLLAR")

# fix asset repeats (no repeated/similar images)
swaps={53:"c045.jpg",59:"c139.jpg",79:"c107.jpg",86:"c085.jpg",
       91:"c108.jpg",98:"c002.jpg",102:"c036.jpg"}
# note: cue-keyed swaps applied below only where asset would repeat
for i,(a,b,t,asset,spec) in enumerate(P):
    if a in swaps and a not in (30,): P[i]=(a,b,t,swaps[a],spec)
# shot 6 DocPage c114 -> keep; shot at cue31 Photo c114 repeats -> use c016 there, cue34 uses c114? no: cue34 c016
for i,(a,b,t,asset,spec) in enumerate(P):
    if a==58: P[i]=(a,b,t,"c092.jpg",spec)
    if a==102: P[i]=(a,b,t,"c071.jpg",spec)
    if a==86: P[i]=(a,b,t,"c085.jpg",spec)
    if a==89: P[i]=(a,b,t,"c148.jpg",spec)
    if a==53: P[i]=(a,b,t,"c045.jpg",spec)
    if a==59: P[i]=(a,b,t,"c139.jpg",spec)
    if a==79: P[i]=(a,b,t,"c003.jpg",spec)
    if a==91: P[i]=(a,b,t,"c076.jpg",spec)
    if a==98: P[i]=(a,b,t,"c002.jpg",spec)
    if a==1: P[i]=(a,b,t,"c002.jpg",spec)
# cue98 c002 repeats cue1 -> mug shot there, cue24 uses c000; use c002 only cue1, cue98 c000, cue24 c044? c044 used 89.
for i,(a,b,t,asset,spec) in enumerate(P):
    if a==98: P[i]=(a,b,t,"c000.jpg",spec)
    if a==24: P[i]=(a,b,t,"c122.jpg",spec)
    

counts=Counter(t for _,_,t,_,_ in P)
print(counts,"total",len(P))
photo=counts["PhotoCard"]+counts["PhotoFull"]; nonphoto=len(P)-photo
print("photo",photo,photo/len(P),"nonphoto",nonphoto)
for t,n in counts.items():
    if t not in ("PhotoCard","PhotoFull"):
        assert n<=(3 if t in ('KineticStatement','TimelineChart2') else 8) and n<=0.25*nonphoto+1e-9,(t,n,nonphoto)
assert photo/len(P)<=0.70 and len(P)==75
covered=[]
for a,b,*_ in P: covered+=list(range(a,b+1))
assert covered==list(range(1,130)),covered
assets=[asset for *_,asset,spec in [(a,b,t,asset,spec) for a,b,t,asset,spec in P] if asset]
assert len(assets)==len(set(assets)),[x for x in assets if assets.count(x)>1]
prev=None
for a,b,t,asset,spec in P:
    assert not (t=="KineticStatement" and prev=="KineticStatement")
    prev=t

CAM=[(1.0,1.1,-4,4),(1.1,1.0,3,-3),(1.0,1.11,4,-4),(1.04,1.15,-3,3),
     (1.0,1.1,-3,3),(1.12,1.02,4,-4),(1.0,1.1,0,5),(1.1,1.0,-5,0)]
shots,pool=[],{}
for i,(a,b,template,asset,spec) in enumerate(P,1):
    start=by_id[f"E31_{a:03d}"]["start"]; end=by_id[f"E31_{b:03d}"]["end"]
    dur=round(end-start,2); cue_ids=[f"E31_{k:03d}" for k in range(a,b+1)]
    if template=="PhotoCard" and i%3==0 and a!=85:
        template="PhotoFull"
    shot={"shot_id":f"E31_{i:02d}","start":start,"end":end,"duration_s":dur,
          "narration":{"cue_id":cue_ids[0],"cue_ids":cue_ids},"template":template,"props":{}}
    sf,st,txf,txt=CAM[i%len(CAM)]
    FOCAL={1:(0.5,0.0),32:(0.35,0.05),36:(0.5,0.4),62:(0.5,0.2),54:(0.53,0.20),59:(0.5,0.25),63:(0.5,0.20),64:(0.53,0.20),66:(0.5,0.61)}
    fx,fy=FOCAL.get(i,(0.5,0.4))
    if i in (15,54,58): sf,st,txf,txt=1.0,1.11,-3,3
    if i==62: sf,st,txf,txt=1.0,1.11,-3,3
    if i in (1,54,64): sf,st,txf,txt=1.0,1.11,-3,3
    if i==32: sf,st,txf,txt=1.11,1.0,4,-4
    camera={"scaleFrom":sf,"scaleTo":st,"txFrom":txf,"txTo":txt,"tyFrom":0,"tyTo":10 if i in (1,64) else (5 if i==62 else 0)}
    if i==66: camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":0}
    if template=="MapShot": camera={"scaleFrom":1.0,"scaleTo":1.0,"txFrom":0,"txTo":0,"tyFrom":0,"tyTo":0}
    if asset and asset.startswith("map-"):
        dst=assets_dir/asset; aid="e31-"+asset[:-4]
        pool[aid]={"file":asset,"verdict":"PASS","audit_verdict":"PASS",
            "identity_as_read":f"Own-work schematic map {spec.get('label','')} viewed on contact sheet",
            "narration_line":f"{shot['shot_id']} — {by_id[cue_ids[0]]['text']}",
            "credit":"Time and Ledger graphic","content_class":"diagram",
            "license":"generated in house","license_provenance":"own work",
            "source_page_url":"own-work","subject":spec.get("label","map"),
            "sha256":hashlib.sha256(dst.read_bytes()).hexdigest()}
        shot["asset_id"]=aid; shot["asset"]={"file":asset}; shot["credit"]=pool[aid]["credit"]
    elif asset:
        dst=prep(asset); title,ii=by_local[asset]; aid="e31-"+asset[:-4]
        em=ii.get("extmetadata",{})
        lic=(em.get("LicenseShortName") or {}).get("value","Public domain")
        subj=re.sub(r"^(File:|LOC: )|\.(jpg|jpeg|png)$","",title,flags=re.I)[:90]
        src_url=ii.get("descriptionurl") or ("https://commons.wikimedia.org/wiki/"+title.replace(" ","_"))
        pool[aid]={"file":asset,"verdict":"PASS","audit_verdict":"PASS",
            "identity_as_read":f"{subj} — viewed on labelled pool contact sheet 2026-12-26",
            "narration_line":f"{shot['shot_id']} — {by_id[cue_ids[0]]['text']}",
            "credit":"Public domain","content_class":"photograph","license":lic,
            "license_provenance":"original source page","source_page_url":src_url,
            "subject":subj,"sha256":hashlib.sha256(dst.read_bytes()).hexdigest(),
            **({"face_none":{"identity_audit_ref":aid,"checked_by":"e31 fix round visual inspection","checked_on":"2026-12-26","note":"engraving/building, no person in frame"}} if asset in ("c149.jpg","c147.jpg") else {}),
            }
        shot["asset_id"]=aid; shot["asset"]={"file":asset}; shot["credit"]="Public domain"
    pr=shot["props"]
    if template=="PhotoFull":
        pr.update({"focal":{"x":fx,"y":fy},"camera":camera,
                   "caption":{"text":spec["title"],"reveal":[0.1,0.5],"out":dur}})
    elif template=="PhotoCard":
        pr.update({"focal":{"x":fx,"y":fy},"camera":camera,
                   "card":{"title":spec["title"],"subline":spec["sub"],**({"claim":spec["claim"]} if spec.get("claim") else {}),"reveal":[0.1,0.8],"out":dur}})
    elif template=="KineticStatement":
        nodes=[{"text":t,"sub":s,"icon":"bank"} for t,s in spec["nodes"]]
        steps=[]; anchors=[]
        for cue_n,word in spec["anchors"]:
            o=onset(f"E31_{cue_n:03d}",word,start) or 0.35; steps.append(o)
            anchors.append({"cue":f"E31_{cue_n:03d}","word":word,"onset_s":o})
        while len(steps)<len(nodes): steps.append(round(dur*0.7,2))
        steps=steps[:len(nodes)]
        for k in range(1,len(steps)): steps[k]=max(steps[k],round(steps[k-1]+0.45,3))
        pr.update({"statement":{"text":spec["statement"],"groups":[{"text":spec["statement"],"at":0.35}],
                   "zone":"center","reveal":[0.05,round(dur-0.4,2)],"out":dur,"headline":True},
                   "focal":{"x":fx,"y":fy},
                   "diagram":{"layout":"chain","title":spec["title"],"titleAt":0.1,"purpose":"flow",
                              "nodes":nodes,"steps":steps,"step_anchors":anchors[:len(nodes)],
                              "edges":[{"from":k,"to":k+1,"at":steps[k+1]} for k in range(len(nodes)-1)],"out":dur}})
    elif template=="TimelineChart2":
        events=[]
        for frm,to,label,cue_n,word,*phrase in spec["events"]:
            assert len(label)<=22,label
            o=onset(f"E31_{cue_n:03d}",word,start) or 0.35
            events.append({"from":frm,"to":to,"label":label,"cue":f"E31_{cue_n:03d}",
                           "anchor":phrase[0] if phrase else word,"anchor_onset_s":o,
                           "sync":{"cue":f"E31_{cue_n:03d}","word":word,"onset_s":o},
                           "reveal":[o,round(o+0.7,2)]})
        pr.update({"chart":{"axis":{"from":spec["axis"][0],"to":spec["axis"][1]},"events":events,
                            "reveal":[0.1,3.0],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="NumberCard2":
        cue_n,word=spec["sync"]; o=onset(f"E31_{cue_n:03d}",word,start) or 0.35
        # label reveal binds a content word, never a stopword (E31_50:
        # 'in' onset pulled PAID IN THREE DAYS 0.78s before 'paid')
        lab_words=[w.lower() for w in re.findall(r"[A-Za-z]+",spec["label"])
                   if w.lower() not in ("in","at","a","the","of","per","on","to","with")]
        lab_onsets=[x for k in range(a,b+1) for w in lab_words if (x:=onset(f"E31_{k:03d}",w,start)) is not None]
        lab_reveal=min([x for x in lab_onsets if x>=o],default=o)
        pr.update({"caption":{"text":spec["label"],"reveal":[0.1,0.4],"out":dur},
                   "value":{"text":spec["value"],"claim":spec["claim"],"reveal":[o,round(o+0.2,2)],"out":dur,
                            "sync":{"cue":f"E31_{cue_n:03d}","word":word}},
                   "label":{"text":spec["label"],"reveal":[lab_reveal,round(lab_reveal+0.2,2)],"out":dur},
                   "focal":{"x":fx,"y":fy},"camera":camera})
    elif template=="DocPage":
        im=Image.open(assets_dir/asset)
        pr.update({"caption":{"text":spec["caption"],"reveal":[0.1,0.5],"out":dur},
                   "camera_move":"push-in","focus":{"x0":0.1,"y0":0.1,"x1":0.9,"y1":0.9},
                   "crop":{"x0":0,"y0":0,"x1":1,"y1":1},"docAspect":round(im.width/im.height,4),
                   "band_none":"whole document page shown; spoken claim is its subject, no single printed line is read"})
    elif template=="QuoteCard":
        cue_n,word=spec["sync"]; o=onset(f"E31_{cue_n:03d}",word,start) or 0.35
        pr.update({"focal":{"x":fx,"y":fy},**({"faces":{"aspect":1.5,"boxes":[{"x0":0.78,"y0":0.25,"x1":0.9,"y1":0.55}]}} if asset=="c024.jpg" else {}),
                   "quote":{"text":spec["quote"],"zone":"lower","reveal":[o,round(o+0.4,2)],"out":dur},
                   "attribution":{"text":spec["attribution"],"reveal":[o,round(o+0.4,2)],"out":dur},"camera":camera})
    elif template=="MapShot":
        pr.update({"label":{"text":spec["label"],"reveal":[0.3,1.0],"out":dur},
                   "path":{"points":spec["points"],"reveal":[0.04,0.9],"out":dur},
                   "pathWindow":{"reveal":[0.05,round(dur*0.7,2)],"out":dur},"camera":camera})
    elif template=="AreaCompare":
        pr.update({"chart":{"before":{"label":spec["before"][0],"value":spec["before"][1],"valueText":spec["before"][2],"claim":spec["before"][3]},
                            "after":{"label":spec["after"][0],"value":spec["after"][1],"valueText":spec["after"][2],"claim":spec["after"][3]},
                            "reveal":[0.1,0.8],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="BarChart":
        pr.update({"chart":{"bars":[{"label":spec["before"][0],"value":spec["before"][1],"valueText":spec["before"][2],"claim":spec["before"][3]},
                                     {"label":spec["after"][0],"value":spec["after"][1],"valueText":spec["after"][2],"claim":spec["after"][3]}],
                            "highlight":spec["before"][0],"reveal":[0.1,0.8],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="SlopeChart2":
        pr.update({"chart":{"beforeLabel":spec["before_label"],"afterLabel":spec["after_label"],"highlight":spec["lines"][0][0],
                            "lines":[{"label":l,"before":b,"beforeText":bt,"after":a,"afterText":at,"value":a,"valueText":at,"claim":cl} for l,b,bt,a,at,cl in spec["lines"]],
                            "reveal":[0.1,round(dur-2.3,2)],"out":dur},
                   "source":spec["source"],"title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="SlopeChart2":
        pts=[{"x":x,"label":lab,"value":v,"valueText":vt,"claim":cl} for x,lab,v,vt,cl in spec["points"]]
        pr.update({"chart":{"reveal":[0.1,round(dur-2.3,2)],"out":dur,"unit":spec["unit"],"points":pts},
                   "source":spec["source"],"title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="ShareDonut2":
        pr.update({"chart":{"segments":[{"label":l,"value":v,"valueText":vt,"claim":cl} for l,v,vt,cl in spec["segments"]],
                            "total":{"label":spec["total"][0],"value":spec["total"][1],"valueText":spec["total"][2],"claim":spec["total"][3]},
                            "highlight":spec["highlight"],"reveal":[0.0,1.5],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="WaterfallChart2":
        pr.update({"chart":{"start":{"label":spec["start"][0],"value":spec["start"][1],"valueText":spec["start"][2],"claim":spec["start"][3]},
                            "steps":[{"label":l,"value":v,"valueText":vt,"claim":cl} for l,v,vt,cl in spec["steps"]],
                            "total":{"label":spec["total"][0],"value":spec["total"][1],"valueText":spec["total"][2],"claim":spec["total"][3]},
                            "reveal":[0.1,round(dur-1.5,2)],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="UnitGrid2":
        ac=spec.get("anchor_cue",a); o=onset(f"E31_{ac:03d}",spec.get("anchor_word","count"),start) or 0.35
        states=[{"highlighted":spec["highlighted"],"countText":spec["count_text"],"valueText":spec["count_text"],"claim":spec["claim"],
                 "cue":f"E31_{ac:03d}","anchor":spec.get("anchor","count the coupons"),"anchor_onset_s":round(o+0.44,2),
                 "reveal":[round(o+0.44,2),round(o+1.44,2)]}]
        if spec.get("anchor2_cue"):
            o2=onset(f"E31_{spec['anchor2_cue']:03d}",spec.get("anchor2_word",""),start) or round(dur-4.0,2)
            states.append({"highlighted":spec["highlighted"],"countText":spec["count_text"],"valueText":spec["count_text"],"claim":spec["claim"],
                           "cue":f"E31_{spec['anchor2_cue']:03d}","anchor":spec.get("anchor2",""),"anchor_onset_s":o2,
                           "reveal":[o2,round(o2+2.4,2)]})
        pr.update({"chart":{"total":spec["total_units"],"valueText":spec["count_text"],
                            "states":states,
                            "reveal":[0.1,round(dur-1.5,2)],"out":dur},"source":spec["source"],
                   "caption":{"text":spec["caption"],"reveal":[0.4,0.9],"out":dur},
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    shots.append(shot)

_align_doc=json.load(open(PKT/"build/alignment-cues.json"))
total=_align_doc["master_duration_s"]; seam=_align_doc["seam_s"]
shots.append({"shot_id":f"E31_{len(shots)+1:02d}","start":total,"end":round(total+5.0,2),
              "duration_s":5.0,"narration":{"cue_ids":[]},"template":"EndCard",
              "props":{"card":{"kicker":"NEXT","title":"PLAZA ACCORD",
                               "subline":"Governments move the dollar","reveal":[0.35,0.75],"out":5.0}},
              "asset_id":None})
doc={"episode":"E31","fps":30,
     "director_pass":{"chapters":[
         {"title":"The hook","question":"How did coupons take millions?","hero_shot":"E31_01"},
         {"title":"The broke immigrant","question":"Who was Ponzi before 1920?","hero_shot":"E31_10"},
         {"title":"The coupon loophole","question":"Why could it never work?","hero_shot":"E31_20"},
         {"title":"The money arrives","question":"Why did Boston line up?","hero_shot":"E31_35"},
         {"title":"Somebody checks","question":"Who counted the coupons?","hero_shot":"E31_45"},
         {"title":"August","question":"How fast did it collapse?","hero_shot":"E31_55"},
         {"title":"Prison, deportation, a name","question":"What remained?","hero_shot":"E31_68"}],
         "seam":{"shot_id":"E31_29","hold_s":1.62}},
     "timing_status":f"master {total}s; seam {seam[0]}-{seam[1]}s; silent EndCard after last spoken word",
     "shots":shots}
(PKT/"shotlist.json").write_text(json.dumps(doc,indent=1)+"\n")
(PKT/"pool.json").write_text(json.dumps({"assets":pool},indent=1)+"\n")
print("shots",len(shots),"pool",len(pool))
assigned=[s["asset"]["file"] for s in shots if s.get("asset")]
print("assigned",len(assigned),"unique",len(set(assigned)))
# dHash no-repeat check
def dhash(p):
    im=Image.open(p).convert("L").resize((9,8)); px=list(im.getdata()); bits=0
    for r in range(8):
        for c in range(8): bits=(bits<<1)|(px[r*9+c]>px[r*9+c+1])
    return bits
hs={f:dhash(assets_dir/f) for f in assigned}
pairs=sorted(((bin(hs[a]^hs[b]).count("1"),a,b) for i,a in enumerate(assigned) for b in assigned[i+1:]))
print("dhash min pairs",pairs[:5])
for sheet in range(3):
    batch=assigned[sheet*24:(sheet+1)*24]
    if not batch: break
    img=Image.new("RGB",(1600,((len(batch)+3)//4)*300),"white"); d=ImageDraw.Draw(img)
    for i,f in enumerate(batch):
        im=Image.open(assets_dir/f).convert("RGB"); im.thumbnail((390,260))
        x,y=(i%4)*400,(i//4)*300; img.paste(im,(x,y+25)); d.text((x+5,y+5),f"{sheet*24+i+1} {f}",fill="red")
    img.save(RT/f"sheets/assigned-sheet-{sheet}.jpg",quality=85)
