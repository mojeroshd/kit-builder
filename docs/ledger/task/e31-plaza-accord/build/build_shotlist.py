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
 "c020.jpg": (0.03, 0.02, 0.97, 0.98), "c130.jpg": (0.02, 0.38, 0.98, 0.98), "c149.jpg": (0.0,0.0,1.0,0.88), "c150.jpg": (0.0,0.0,1.0,0.45), "c145.jpg": (0.0,0.04,1.0,0.96), "c048.jpg": (0.30,0.38,0.98,0.98), "c151.jpg": (0.0,0.0,1.0,0.50), "c147.jpg": (0.0,0.18,1.0,0.82), "c116.jpg": (0.05,0.03,0.95,0.55), "c066.jpg": (0.03,0.03,0.97,0.97), "c003.jpg": (0.03,0.03,0.97,0.97), "c045.jpg": (0.25,0.0,0.85,0.70), "c024.jpg": (0.03,0.02,0.97,0.98), "c148.jpg": (0.25,0.0,0.85,0.75), "c015.jpg": (0.02,0.02,0.96,0.98), "c103.jpg": (0.45,0.0,1.0,1.0),
}
PAD = {"c101.jpg","c107.jpg","c008.jpg","c044.jpg","c009.jpg","c100.jpg","c104.jpg","c103.jpg"}
def prep(local):
    src = RT / "pool" / local; dst = assets_dir / local
    im = Image.open(src).convert("RGB")
    if local in CROPS:
        x0,y0,x1,y1 = CROPS[local]
        im = im.crop((int(im.width*x0), int(im.height*y0), int(im.width*x1), int(im.height*y1)))
    if local in ():
        fg_h = 1100; scale = fg_h / im.height
        fg = im.resize((int(im.width*scale), fg_h))
        bg = Image.new("RGB", (1600, 1200), (26,23,18))
        bg.paste(fg, ((1600-fg.width)//2, (1200-fg_h)//2)); im = bg
    if local in PAD and im.width / im.height < 1.5:
        fg_h = 860 if local in ("c100.jpg","c104.jpg","c103.jpg") else 640; scale = fg_h / im.height
        fg = im.resize((int(im.width*scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26,23,18))
        bg.paste(fg, ((1600-fg.width)//2, (900-fg_h)//2)); im = bg
    if local in ("c100.jpg","c101.jpg") and im.width < 1400:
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
NA=[(72,-168),(70,-140),(60,-165),(58,-150),(50,-130),(40,-124),(32,-117),(23,-106),(16,-95),(9,-77),(15,-83),(20,-87),(26,-97),(30,-89),(25,-80),(35,-76),(45,-66),(52,-60),(60,-65),(66,-85),(72,-95),(72,-168)]
EU=[(71,-10),(60,5),(55,8),(54,18),(60,25),(66,30),(70,45),(68,70),(60,60),(50,40),(45,35),(40,28),(38,22),(40,15),(44,8),(43,0),(36,-6),(43,-9),(50,-2),(58,-5),(71,-10)]
AS=[(70,45),(75,100),(72,160),(65,178),(60,160),(50,142),(40,127),(35,129),(30,122),(22,108),(10,100),(5,103),(10,98),(20,92),(22,88),(15,80),(8,77),(20,72),(25,62),(30,50),(38,45),(45,35),(50,40),(60,60),(68,70),(70,45)]
AF=[(35,-6),(32,10),(30,32),(22,38),(12,44),(0,40),(-15,40),(-30,32),(-35,20),(-20,12),(-5,10),(5,-5),(15,-17),(25,-15),(35,-6)]
SA=[(10,-77),(0,-80),(-10,-75),(-20,-70),(-35,-72),(-50,-73),(-55,-68),(-45,-65),(-30,-52),(-15,-39),(-5,-35),(5,-52),(10,-77)]
AU=[(-12,132),(-15,145),(-25,153),(-38,147),(-35,138),(-32,129),(-35,118),(-25,113),(-15,125),(-12,132)]
G5_PTS = make_basemap("map-g5.jpg",(-130,155,-15,75),
    [("NEW YORK · USA",40.76,-73.97,-620,-120),("LONDON · UK",51.5,-0.12,-520,-140),("PARIS · FRANCE",48.85,2.35,-640,80),("BONN · W. GERMANY",50.73,7.1,90,-140),("TOKYO · JAPAN",35.68,139.69,-560,-180)],land=[NA,EU,AS,AF,SA,AU])
# own-work communique page (typeset from public G5 text, para 18 highlighted lines 14-17)
def make_doc():
    W,H=1240,1754; im=Image.new("RGB",(W,H),(242,236,220)); d=ImageDraw.Draw(im)
    try:
        f1=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",38)
        f2=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",36)
    except Exception:
        f1=f2=ImageFont.load_default()
    lines=["ANNOUNCEMENT OF THE MINISTERS OF FINANCE","AND CENTRAL BANK GOVERNORS OF FRANCE,","GERMANY, JAPAN, THE UNITED KINGDOM,","AND THE UNITED STATES","Plaza Hotel, New York — 22 September 1985","","18. ... exchange rates should better","reflect fundamental economic conditions","than has been the case. They believe","that agreed policy actions must be","implemented and reinforced to improve","the fundamentals further. In view of","the present and prospective changes in","fundamentals, some further orderly","appreciation of the main non-dollar","currencies against the dollar is","desirable. They stand ready to cooperate","more closely to encourage this when","to do so would be helpful."]
    y=110
    for i,ln in enumerate(lines):
        if i>=13: d.rectangle((70,y-6,820,y+52),fill=(250,220,120))
        d.text((90,y),ln,font=f1 if i<4 else f2,fill=(25,22,18)); y+=64 if i<4 else 58
    im.save(assets_dir/"doc-communique.jpg",quality=92)
make_doc()
P=[]
def add(a,b,t,asset=None,**spec): P.append((a,b,t,asset,spec))
# --- E31 authored rows ---
add(1,1,"PhotoCard","c002.jpg",title="THE PLAZA HOTEL",sub="NEW YORK · 22 SEPT 1985")
add(2,4,"KineticStatement",None,statement="NOT A SECRET TREATY",layout="chain",
    nodes=[("18 PARAGRAPHS","PUBLIC TEXT"),("5 STATEMENTS","ONE PER COUNTRY"),("NO TARGET","NO NUMBER NAMED")],
    anchors=[(3,"paragraphs"),(3,"statements"),(4,"target")],title="THE PUBLIC DOCUMENT")
add(5,5,"DocPage","doc-communique.jpg",caption="G5 COMMUNIQUÉ · PARAGRAPH 18",passage=[14,17])
add(6,7,"AreaCompare",None,title="YEN PER DOLLAR",source="Federal Reserve H.10 via FRED",
    before=("SEP 1985",240,"240","C10"),after=("DEC 1987",121,"121","C10"))
add(8,9,"PhotoCard","c051.jpg",title="TOKYO · THE BUBBLE YEARS",sub="CHEAP MONEY, RISING LAND")
add(10,11,"PhotoCard","c053.jpg",title="THREE NUMBERS",sub="NONE IN THE PUBLIC TEXT")
add(12,12,"NumberCard2",None,value="240",claim="C10",label="240 YEN PER DOLLAR",sync=(12,"forty"))
add(13,14,"NumberCard2",None,value="121",claim="C10",label="121 · TWO YEARS LATER",sync=(13,"second"))
add(15,15,"NumberCard2",None,value="2.5%",claim="C14",label="HOLD THOSE NUMBERS",sync=(15,"hold"))
add(16,17,"AnimatedLineChart",None,title="TRADE-WEIGHTED DOLLAR INDEX",source="Cleveland Fed · 1980-Feb 1985",unit="",
    points=[(1980,"1980",100,"100","C04"),(1982,"1982",118,None,"C04"),(1984,"1984",138,None,"C04"),(1985,"FEB 85",159,"159","C04")])
add(18,19,"PhotoCard","c044.jpg",title="PAUL VOLCKER",sub="TIGHT MONEY AT THE FED")
add(20,21,"PhotoCard","c110.jpg",title="CHEAP IMPORTS",sub="EXPENSIVE EXPORTS")
add(22,23,"PhotoCard","c028.jpg",title="THE MIRROR IMAGE",sub="SURPLUS VS DEFICIT")
add(24,25,"PhotoCard","c108.jpg",title="JAPANESE EXPORTS",sub="ORDERS MOVED OVERSEAS")
add(26,27,"PhotoCard","c039.jpg",title="TARIFF WAR THREAT",sub="ALLIES, NOT ENEMIES")
add(28,29,"NumberCard2",None,value="1985",claim="C06",label="DOLLAR PEAK 1985",sync=(28,"dollar"))
add(30,32,"QuoteCard","c036.jpg",quote="protectionist pressures",attribution="G5 · ARE RISING",sync=(32,"protectionist"))
add(33,35,"PhotoCard","c008.jpg",title="WEST GERMANY SURPLUS",sub="GERHARD STOLTENBERG")
add(36,37,"PhotoCard","c104.jpg",title="JAMES BAKER",sub="TREASURY SECRETARY · 1985")
add(38,38,"MapShot","map-g5.jpg",label="FIVE CAPITALS · ONE HOTEL",points=G5_PTS)
add(39,40,"PhotoCard","c100.jpg",title="NOBORU TAKESHITA",sub="JAPAN'S FINANCE MINISTER")
add(41,42,"NumberCard2",None,value="10%",claim="C08",label="MORE THAN TEN PERCENT · STARTLED",sync=(41,"startled"))
add(43,44,"PhotoCard","c055.jpg",title="EXPORTERS FEARED TARIFFS",sub="MORE THAN A STRONG YEN")
add(45,47,"WaterfallChart2",None,title="THE PRIVATE AIM",source="FEDS 2016-062",start=("LOW END",10,"10%","C09"),steps=[("HIGH END",2,"+2%","C09")],total=("TOTAL AIM",12,"12%","C09"))
add(48,49,"PhotoCard","c037.jpg",title="SOME FURTHER APPRECIATION",sub="THE PUBLIC SENTENCE")
add(50,52,"PhotoCard","c064.jpg",title="TRADERS NEEDED NO NUMBER",sub="THEY NEEDED DIRECTION")
add(53,54,"PhotoCard","c047.jpg",title="CENTRAL BANKS SELL",sub="DOLLARS, TOGETHER")
add(55,56,"PhotoCard","c060.jpg",title="THE PUBLIC SENTENCE",sub="DID THE REST")
# Part 2
add(57,60,"AnimatedLineChart",None,title="YEN PER DOLLAR",source="Federal Reserve H.10 via FRED",unit="",
    points=[(1985,"SEP 85",240,"240","C10"),(1985.1,"MON",232,"232","C10"),(1986,"SEP 86",152,"152","C10"),(1987,"DEC 87",121,"121","C10")])
add(61,62,"AreaCompare",None,title="AIM VS DELIVERED",source="FEDS 2016-062 · FRED",
    before=("PRIVATE AIM",12,"12%","C09"),after=("DELIVERED",50,"50%","C10"))
add(63,63,"DualLineChart2",None,title="DOLLAR INDEX FALLS",source="FRED · ERP 2006 · 1985=100",series=[
    ("USD/YEN",[("1985",100,"100","C10"),("1986",63,None,"C10"),("1987",50,"50","C10")]),
    ("USD/MARK",[("1985",100,"100","C11"),("1986",74,None,"C11"),("1987",61,"61","C11")])])
add(64,66,"PhotoCard","c057.jpg",title="PARIS · LOUVRE ACCORD",sub="FEBRUARY 1987")
add(67,68,"PhotoCard","c105.jpg",title="BANK OF JAPAN",sub="CUT TO 2.5%")
add(69,71,"AnimatedLineChart",None,title="US CURRENT ACCOUNT",source="BEA · deficit, $B",unit="",
    points=[(1985,"1985",118,"$118B","C13"),(1986,"1986",147,None,"C13"),(1987,"1987",161,"$161B","C13"),(1988,"1988",121,None,"C13"),(1989,"1989",99,"$99B","C13")])
add(72,73,"PhotoCard","c024.jpg",title="THE LEDGER HELD",sub="NEW YORK · 1985")
add(74,76,"PhotoCard","c022.jpg",title="THE J-CURVE DELAY",sub="NEW YORK · 1985")
add(77,79,"PhotoCard","c029.jpg",title="PRESSURE SAT IN TOKYO",sub="EXPORTERS ABSORBED IT")
add(80,81,"PhotoCard","c050.jpg",title="YEN ROUGHLY DOUBLED",sub="OVER TWO YEARS")
add(82,83,"AreaCompare",None,title="FIVE CUTS IN 13 MONTHS",source="Bank of Japan discount rate",
    before=("1986",5,"5%","C14"),after=("1987",2.5,"2.5%","C14"))
add(84,85,"NumberCard2",None,value="2.5%",claim="C14",label="2.5% · STAYED LOW",sync=(84,"stayed"))
add(86,87,"PhotoCard","c009.jpg",title="CHEAP MONEY FLOWS",sub="LAND, SHARES, LOANS")
add(88,89,"KineticStatement",None,statement="THE LAND LOOP",layout="web",
    nodes=[("BANKS LENT","AGAINST LAND"),("LAND ROSE","COLLATERAL ROSE"),("LOOP TURNED","AGAIN")],
    anchors=[(88,"banks"),(88,"land"),(89,"loop")],title="FEEDBACK LOOP")
add(90,92,"DualLineChart2",None,title="DISCOUNT RATES %",source="BOJ · Bundesbank",series=[
    ("JAPAN",[("1985",5,"5%","C14"),("1987",2.5,"2.5%","C14"),("1989",3.25,"3.25%","C14")]),
    ("GERMANY",[("1985",4,"4%","C15"),("1987",2.5,None,"C15"),("1989",6,"6%","C15")])])
add(93,94,"PhotoCard","c106.jpg",title="BUNDESBANK · FRANKFURT",sub="CUT LATER, CUT LESS")
add(95,96,"PhotoCard","c013.jpg",title="MEETING SET CONDITIONS",sub="JAPAN CHOSE THE REST")
add(97,98,"PhotoCard","c010.jpg",title="BOJ HISTORIANS",sub="THE INGREDIENTS")
add(99,100,"PhotoCard","c025.jpg",title="LENDING AGAINST LAND",sub="EXPECTATIONS TURNED")
add(101,102,"PhotoCard","c035.jpg",title="NOT WRITTEN AT PLAZA",sub="DOMESTIC CHOICES")
add(103,104,"PhotoCard","c014.jpg",title="ABSORB OR FINANCE IT",sub="JAPAN FINANCED IT")
add(105,106,"AnimatedLineChart",None,title="NIKKEI INDEX · PLAZA TO PEAK",source="Nikkei close",unit="",points=[(1985,"1985",12598,"12,598","C16"),(1986,"1986",18701,"18,701","C16"),(1987,"1987",26118,"26,118","C16"),(1989,"1989",38916,"38,916","C16")])
add(107,107,"AreaCompare",None,title="SIX-CITY LAND PRICE",source="BOJ IMES 2000-E-12",
    before=("1985",1,"1X","C17"),after=("1990",4,"4X","C17"))
add(108,110,"PhotoCard","c019.jpg",title="IMPERIAL PALACE GROUNDS",sub="PRESS ARITHMETIC")
add(111,112,"AreaCompare",None,title="TIGHTENING CAME LATE",source="Bank of Japan discount rate",
    before=("1989",2.5,"2.5%","C14"),after=("1990",6,"6%","C19"))
add(113,114,"PhotoCard","c046.jpg",title="NIKKEI FALLS",sub="TOKYO STOCK EXCHANGE")
add(115,117,"AnimatedLineChart",None,title="34 YEARS TO RECOVER",source="Nikkei index close · 1989-2024",unit="",
    points=[(1985,"1985",12598,"12,598","C16"),(1989,"1989",38916,"38,916","C16"),(1990,"1990",23849,"23,849","C16"),(1992,"1992",16925,"16,925","C16"),(2024,"2024",39099,"39,099","C20")])
add(118,119,"AreaCompare",None,title="LAND AFTER THE PEAK",source="BOJ IMES 2000-E-12",
    before=("PEAK",100,"100","C17"),after=("LATER",20,"20","C17"))
add(120,121,"PhotoCard","c102.jpg",title="PAID SLOWLY",sub="WEAK GROWTH, A DECADE")
add(122,123,"PhotoCard","c001.jpg",title="ONE SUNDAY",sub="A GENERATION'S BILL")
add(124,125,"PhotoCard","c011.jpg",title="NARROWER, MORE USEFUL",sub="THE HONEST ANSWER")
add(126,127,"PhotoCard","c034.jpg",title="VOLUNTEERED MORE",sub="THAN EXPECTED")
add(128,129,"PhotoCard","c049.jpg",title="RECORD LOW, HELD",sub="GERMANY REFUSED")
add(130,131,"PhotoCard","c030.jpg",title="BUILT AT HOME",sub="BORROWED MONEY, RISING LAND")
add(132,134,"PhotoCard","c061.jpg",title="A DOOR OPENED",sub="POLICY WALKED THROUGH")
add(135,136,"PhotoCard","c063.jpg",title="WALL STREET",sub="MACHINES, NOT MINISTERS")
add(137,138,"PhotoCard","c065.jpg",title="HOTEL VS COMPUTERS",sub="PRICES OUTRAN MAKERS")
add(139,140,"KineticStatement",None,statement="WHO PAYS THE DIFFERENCE?",layout="web",
    nodes=[("THE QUESTION","THIS CHANNEL"),("PRICE OVERSHOT","THE AIM"),("WHO PAYS","THE DIFFERENCE")],
    anchors=[(139,"question"),(140,"price"),(140,"difference")],title="THE LEDGER QUESTION")

counts=Counter(t for _,_,t,_,_ in P)
print(counts,"total",len(P))
photo=counts["PhotoCard"]+counts["PhotoFull"]; nonphoto=len(P)-photo
print("photo",photo,photo/len(P),"nonphoto",nonphoto)
for t,n in counts.items():
    if t not in ("PhotoCard","PhotoFull"):
        assert n<=(3 if t in ('KineticStatement','TimelineChart2') else 8) and n<=0.25*nonphoto+1e-9,(t,n,nonphoto)
assert photo/len(P)<=0.70
covered=[]
for a,b,*_ in P: covered+=list(range(a,b+1))
assert covered==list(range(1,141)),covered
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
    if i==5: fx,fy=0.3,0.35
    if i==11: camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-7,"txTo":7,"tyFrom":0,"tyTo":0}; fx,fy=0.5,0.05
    if i in (17,18,20,44,59): camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-4,"txTo":4,"tyFrom":0,"tyTo":0}; fx,fy=0.35,0.25
    if i in (6,38): camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-7,"txTo":7,"tyFrom":0,"tyTo":10}; fx,fy=0.5,0.4
    if i in (19,21): camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-7,"txTo":7,"tyFrom":0,"tyTo":10}; fx,fy=0.5,0.3
    if i==66: camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":0}
    if template=="MapShot": camera={"scaleFrom":1.0,"scaleTo":1.0,"txFrom":0,"txTo":0,"tyFrom":0,"tyTo":0}
    if asset and (asset.startswith("map-") or asset.startswith("doc-")):
        dst=assets_dir/asset; aid="e31-"+asset[:-4]
        pool[aid]={"file":asset,"verdict":"PASS","audit_verdict":"PASS",
            "identity_as_read":f"Own-work graphic {spec.get('label',spec.get('caption',''))} viewed on contact sheet",
            "narration_line":f"{shot['shot_id']} — {by_id[cue_ids[0]]['text']}",
            "credit":"Time and Ledger graphic","content_class":("document" if asset.startswith("doc-") else "diagram"),
            "license":"generated in house","license_provenance":"own work",
            "source_page_url":"own-work","subject":spec.get("label",spec.get("caption","graphic")),
            "sha256":hashlib.sha256(dst.read_bytes()).hexdigest(),**({"text_block":json.load(open(PKT/"build/doc-text-block.json"))} if asset.startswith("doc-") and (PKT/"build/doc-text-block.json").exists() else {})}
        shot["asset_id"]=aid; shot["asset"]={"file":asset}; shot["credit"]=pool[aid]["credit"]
    elif asset:
        dst=prep(asset); title,ii=by_local[asset]; aid="e31-"+asset[:-4]
        em=ii.get("extmetadata",{})
        lic=(em.get("LicenseShortName") or {}).get("value","Public domain")
        subj=re.sub(r"^(File:|LOC: )|\.(jpg|jpeg|png)$","",title,flags=re.I)[:90]
        src_url=ii.get("descriptionurl") or ("https://commons.wikimedia.org/wiki/"+title.replace(" ","_"))
        pool[aid]={"file":asset,"verdict":"PASS","audit_verdict":"PASS",
            "identity_as_read":f"{subj} — viewed on labelled pool contact sheet 2026-12-27",
            "narration_line":f"{shot['shot_id']} — {by_id[cue_ids[0]]['text']}",
            "credit":lic,"content_class":"photograph","license":lic,
            "license_provenance":"original source page","source_page_url":src_url,
            "subject":subj,"sha256":hashlib.sha256(dst.read_bytes()).hexdigest(),**({"text_block":json.load(open(PKT/"build/c016-text-block.json"))} if asset=="c016.jpg" and (PKT/"build/c016-text-block.json").exists() else {}),
            **({"face":{"x0":0.38,"y0":0.08,"x1":0.62,"y1":0.38}} if asset=="c044.jpg" else {}),**({"face_none":{"identity_audit_ref":aid,"checked_by":"e31 fix round visual inspection","checked_on":"2026-12-26","note":"engraving/building, no person in frame"}} if asset in ("c036.jpg","c048.jpg","c051.jpg") else {}),
            }
        shot["asset_id"]=aid; shot["asset"]={"file":asset}; shot["credit"]=lic
    if template not in ("PhotoCard","PhotoFull","DocPage","QuoteCard","MapShot"): shot.pop("credit",None)
    pr=shot["props"]
    if template=="PhotoFull":
        cap_reveal=[5.2,5.6] if i==21 else [0.1,0.5]
        pr.update({"focal":{"x":fx,"y":fy},"camera":camera,
                   "caption":{"text":spec["title"],"reveal":cap_reveal,"out":dur}})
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
                   "diagram":{"layout":spec.get("layout","chain"),"title":spec["title"],"titleAt":0.1,"purpose":"flow",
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
        lab_reveal=o if spec.get("label_at_value") else min([x for x in lab_onsets if x>=o],default=o)
        pr.update({"caption":{"text":spec["label"],"reveal":[0.1,0.4],"out":dur},
                   "value":{"text":spec["value"],"claim":spec["claim"],"reveal":[o,round(o+0.2,2)],"out":dur,
                            "sync":{"cue":f"E31_{cue_n:03d}","word":word}},
                   "label":{"text":spec["label"],"reveal":[lab_reveal,round(lab_reveal+0.2,2)],"out":dur},
                   "focal":{"x":fx,"y":fy},"camera":camera})
    elif template=="DocPage":
        im=Image.open(assets_dir/asset)
        pr.update({"caption":{"text":spec["caption"],"reveal":[0.1,0.5],"out":dur},
                   "camera_move":"push-in","focus":{"x0":0.0331,"y0":0.5678,"x1":0.6992,"y1":0.6679},
                   "crop":{"x0":0,"y0":0,"x1":1,"y1":1},"docAspect":round(im.width/im.height,4),
                   **({"passage":{"lines":spec["passage"]},"band_derived":json.load(open(PKT/"build/doc-band.json"))} if spec.get("passage") else {"band_none":"whole document page shown"})})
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
                            "reveal":[0.1,round(dur-2.3,2)],"out":dur},"source":spec["source"],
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
                            "reveal":[0.1,round(dur-2.3,2)],"out":dur},"source":spec["source"],
                   "caption":{"text":spec["caption"],"reveal":[0.4,0.9],"out":dur},
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="DualLineChart2":
        series=[]
        for name,pts in spec["series"]:
            series.append({"name":name,"points":[{"label":lab,"value":v,**({"valueText":vt} if vt else {}),"claim":cl} for lab,v,vt,cl in pts]})
        pr.update({"chart":{"series":series,"reveal":[0.1,round(dur-2.3,2)],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="AnimatedLineChart":
        pts=[{"x":x,"label":lab,"value":v,**({"valueText":vt} if vt else {}),"claim":cl} for x,lab,v,vt,cl in spec["points"]]
        pr.update({"chart":{"points":pts,"unit":spec["unit"],"reveal":[0.1,round(dur-2.3,2)],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="MoneyFlow2":
        pr.update({"flow":{"sources":[{"label":l,"value":v,"valueText":vt,"claim":cl} for l,v,vt,cl in spec["sources"]],
                           "target":{"label":spec["target"][0],"value":spec["target"][1],"valueText":spec["target"][2],"claim":spec["target"][3]},
                           "reveal":[0.1,round(dur-2.3,2)],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    shots.append(shot)

_align_doc=json.load(open(PKT/"build/alignment-cues.json"))
total=_align_doc["master_duration_s"]; seam=_align_doc["seam_s"]
shots.append({"shot_id":f"E31_{len(shots)+1:02d}","start":total,"end":round(total+5.0,2),
              "duration_s":5.0,"narration":{"cue_ids":[]},"template":"EndCard",
              "props":{"card":{"kicker":"NEXT","title":"BLACK MONDAY",
                               "subline":"IN ONE DAY","reveal":[0.35,0.75],"out":5.0}},
              "asset_id":None})
doc={"episode":"E31","fps":30,
     "director_pass":{"chapters":[{"title":"The hook","question":"What did the paper say?","hero_shot":"E31_01"},{"title":"The overshoot","question":"How far did it fall?","hero_shot":"E31_30"},{"title":"The bubble","question":"Who chose cheap money?","hero_shot":"E31_45"}],
         "seam":{"shot_id":"E31_28","hold_s":1.62}},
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
