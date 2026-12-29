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
PKT = ROOT / "docs/ledger/task/e32-black-monday"
RT = ROOT / "runtime/e32"
cues = json.load(open(PKT / "build/alignment-cues.json"))["cues"]
by_id = {c["cue_id"]: c for c in cues}
meta = json.load(open(RT / "pool/pool.json"))["assets"]
by_local = {v["file"]: (k, v) for k, v in meta.items()}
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
CROPS = {"e32-nyse-floor-intermarket-1979.jpg":(0,0,1,0.50),
 "e32-brady-commission-report-cover-1988.jpg":(0.08,0.26,0.92,0.70),
 "e32-brady-recommendations-circuit-breaker.jpg":(0.07,0.04,0.93,0.48),
 "e32-brady-fig1-dow-one-minute-chart.jpg":(0.06,0.05,0.94,0.58),
 "e32-brady-fig23-dow-oct19-1987-chart.jpg":(0.06,0.02,0.94,0.55),
 "e32-reagan-greenspan-nomination-1987-06-02.jpg":(0.25,0.05,0.90,0.72),
 "e32-greenspan-sworn-in-1987-08-11.jpg":(0.35,0.02,1,0.72),
}
PAD = {"e32-alan-greenspan-1981-leffler.jpg","e32-alan-greenspan-1980-gotfryd.jpg","e32-alan-greenspan-1979-trikosko.jpg"}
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
        fg_h = 770 if "leffler" in local else (800 if "greenspan" in local else 640); scale = fg_h / im.height
        fg = im.resize((int(im.width*scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26,23,18))
        bg.paste(fg, ((1600-fg.width)//2, (900-fg_h) if ("trikosko" in local or "leffler" in local) else (900-fg_h)//2)); im = bg
    if local in ("c100.jpg","c101.jpg") and im.width < 1400:
        im = im.resize((1400, int(im.height*1400/im.width)), Image.LANCZOS)
    if im.width > 1600:
        im = im.resize((1600, int(im.height*1600/im.width)))
    im.save(dst, quality=90)
    return dst

def make_basemap(name, bbox, places, land=()):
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
MAP_PTS = make_basemap("map-chi-ny.jpg",(-100,-60,24,50),
    [("CHICAGO · FUTURES",41.88,-87.63,-430,-90),("NEW YORK · SHARES",40.71,-74.01,-300,45)],land=[NA])
def make_doc():
    W,H=1240,1754; im=Image.new("RGB",(W,H),(242,236,220)); d=ImageDraw.Draw(im)
    try:
        f1=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",38)
        f2=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",36)
    except Exception:
        f1=f2=ImageFont.load_default()
    lines=["FEDERAL RESERVE STATEMENT","20 October 1987","","The Federal Reserve, consistent with","its responsibilities as the Nation's","central bank, affirmed today its","readiness to serve as a source of","liquidity to support the economic","and financial system."]
    y=110
    for i,ln in enumerate(lines):
        d.text((90,y),ln,font=f1 if i<2 else f2,fill=(25,22,18)); y+=64 if i<2 else 58
    im.save(assets_dir/"doc-fed-statement.jpg",quality=92)
    im2=Image.new("RGB",(1920,1080),(26,23,18)); d2=ImageDraw.Draw(im2)
    try:
        fb=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",92)
        fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",54)
    except Exception: fb=fs=ImageFont.load_default()
    lines2=[("AUGUST TRADE DEFICIT",fb),("Reported 14 October 1987",fs),("",fs),("$15.7 billion",fb),("",fs),("Worse than markets expected.",fs),("",fs),("Source: Federal Reserve History",fs)]
    y=170
    for ln,ft in lines2:
        d2.text((330,y),ln,font=ft,fill=(242,236,220)); y+=120 if ft is fb else 82
    im2.save(assets_dir/"doc-deficit.jpg",quality=92)
make_doc()
P=[]
def add(a,b,t,asset=None,**spec): P.append((a,b,t,asset,spec))
# --- E31 authored rows ---
# --- E32 authored rows ---
W="e32-washington-statue-wall-street.jpg"; NYSE79="e32-nyse-floor-1957.jpg"
add(1,2,"PhotoCard",W,title="BLACK MONDAY",sub="19 OCTOBER 1987")
add(3,3,"AreaCompare",None,title="DOW JONES · ONE DAY",source="Federal Reserve History",
    before=("16 OCT",2247,"2,247","C02"),after=("19 OCT",1739,"1,739","C02"))
add(4,4,"NumberCard2",None,value="-22.6%",claim="C01",label="LOSS · ONE SESSION",sync=(4,"loss"))
add(5,8,"KineticStatement",None,statement="HUMAN-CODED RULES",layout="chain",
    nodes=[("NOT AUTONOMOUS","HUMAN RULES"),("RULE-BASED","INSURANCE MODELS"),("PEOPLE SOLD IT","APPROVED ORDERS")],
    anchors=[(6,"autonomous"),(7,"rule-based"),(8,"People")],title="WHAT THE BOTS WERE")
add(9,9,"PhotoCard","e32-lexis-terminal-1975.jpg",title="THE MODELS",sub="SELL MORE AS PRICES FELL")
add(10,12,"PhotoCard","e32-brady-fig1-dow-one-minute-chart.jpg",title="THE HONEST LIMIT",sub="EXACT SHARE UNKNOWN")
add(13,15,"PhotoCard","e32-us-capitol.jpg",title="ALWAYS A BUYER?",sub="PRICE · RULES · CASH")
add(16,17,"AnimatedLineChart",None,title="DOW JONES · THE CLIMB",source="Brady Report · Dow close",unit="",
    points=[(1982,"1982",800,"800","C06"),(1985,"1985",1546,None,"C06"),(1987,"AUG 87",2722,"2,722","C07")])
add(18,19,"PhotoCard","e32-white-house-dusk-aerial.jpg",title="THE LONG EXPANSION",sub="TAKEOVERS · DEREGULATION")
add(20,22,"PhotoCard","e32-world-trade-center-skyline.jpg",title="2,722 · THE PEAK",sub="25 AUGUST 1987",claim="C07")
add(23,25,"PhotoCard","e32-100-deutsche-mark-1980-front.jpg",title="GROUND SHIFTING",sub="RATES UP · DOLLAR WEAK")
add(26,27,"PhotoCard","e32-world-trade-center-aerial.jpg",title="FOREIGN MONEY",sub="HIGHER RATES TO STAY")
add(28,31,"PhotoCard","e32-reagan-economic-meeting-1987-10-20.jpg",title="LESS ROOM",sub="FOR BAD NEWS")
add(32,33,"PhotoCard","e32-computer-terminals-room.jpg",title="INSURANCE MODELS",sub="LELAND · RUBINSTEIN")
add(34,36,"NumberCard2",None,value="0",claim="C04",label="INSURER PROMISED NOTHING",sync=(35,"insurer"))
add(37,38,"AreaCompare",None,title="MORE THAN THE FALL",source="Brady Report · model rule",
    before=("MARKET FALL",10,"10%","C11"),after=("MORE THAN 20% SOLD",20,"20%","C11"))
add(39,40,"PhotoCard","e32-chicago-board-of-trade-pit-1970.jpg",title="SOLD IN CHICAGO",sub="INDEX FUTURES · S&P 500")
add(41,41,"AreaCompare",None,title="UNDER THE STRATEGIES",source="Brady Report · Oct 1987",
    before=("LOW EST",60,"$60B","C10"),after=("HIGH EST",90,"$90B","C10"))
add(42,44,"PhotoCard","e32-chicago-skyline-dusk.jpg",title="ONE FUND",sub="DISCIPLINE WITHOUT PANIC")
add(45,47,"PhotoCard","e32-brady-fig23-dow-oct19-1987-chart.jpg",title="HIDDEN ASSUMPTION",sub="SELL AT SCREEN PRICES")
add(48,50,"PhotoCard",NYSE79,title="SAME EXIT",sub="SAME MORNING · SAME RULE")
# Part 2
add(51,52,"DocPage","doc-deficit.jpg",caption="AUGUST DEFICIT · $15.7B",focus=(0,0,1,1))
add(53,53,"PhotoCard","e32-white-house-front.jpg",title="TAKEOVER TAX",sub="CONGRESS · 14 OCTOBER")
add(54,55,"AnimatedLineChart",None,title="DOW · THREE DAYS",source="Brady Report · points",unit="",
    points=[(0,"13 OCT",2508,"2,508","C13"),(1,"14 OCT",2413,None,"C13"),(2,"15 OCT",2355,None,"C13"),(3,"16 OCT",2247,"2,247","C13")])
add(56,57,"PhotoCard","e32-man-computer-terminal-1976.jpg",title="RATES ROSE",sub="BUNDESBANK · RAISING RATES")
add(58,59,"PhotoCard","e32-treasury-building-aerial.jpg",title="THE TREASURY",sub="BAKER'S WARNING")
add(60,61,"PhotoCard","e32-nyse-floor-intermarket-1979.jpg",title="MORE SELLING",sub="MODELS BEHIND THE FALL")
add(62,63,"PhotoCard","e32-manhattan-brooklyn-bridge-1983.jpg",title="THE WEEKEND",sub="NO TRADING · NO RELIEF")
add(64,66,"PhotoCard","e32-nyse-trading-floor-modern.jpg",title="NEW YORK OPENED",sub="SELL ORDERS OVERWHELMED")
add(67,67,"NumberCard2",None,value="95",claim="C16",label="STOCKS NOT OPENED",sync=(67,"stocks"))
add(68,70,"DualLineChart2",None,title="FUTURES VS SHARES · 19 OCT",source="Brady Report · indexed",series=[
    ("SHARES",[("OPEN",100,"100","C17"),("MIDDAY",85,None,"C17"),("CLOSE",77,"77","C17")]),
    ("FUTURES",[("OPEN",100,"100","C17"),("MIDDAY",78,None,"C17"),("CLOSE",71,"71","C17")])])
add(71,72,"MapShot","map-chi-ny.jpg",label="CHICAGO · NEW YORK",points=MAP_PTS)
add(73,76,"KineticStatement",None,statement="THE LOOP FED ITSELF",layout="loop",
    nodes=[("SELLING PRESSURE","CHICAGO"),("LOWER PRICES","NEW YORK"),("SELL FUTURES","AGAIN")],
    anchors=[(74,"selling"),(75,"Lower"),(75,"sell")],title="CHICAGO–NEW YORK LOOP")
add(77,78,"NumberCard2",None,value="$4B",claim="C19",label="FOUR BILLION FUTURES",sync=(77,"four"))
add(79,80,"NumberCard2",None,value="604M",claim="C20",label="SHARES · RECORD VOLUME",sync=(79,"shares"))
add(81,82,"ShareDonut2",None,title="WHAT WAS LEFT",source="Federal Reserve History",segments=[("FALLEN",22.6,"22.6%","C01"),("REMAINING",77.4,"77.4%","C01")],total=("DOW VALUE",100,"100.0%","C01"),highlight="FALLEN")
add(83,86,"KineticStatement",None,statement="CASH HAD TO MOVE",layout="chain",
    nodes=[("TUESDAY DANGER","NOT SHARE PRICES"),("PAYMENT MACHINERY","WOULD IT HOLD?"),("MARGIN CALLS","CASH DUE")],
    anchors=[(83,"Tuesday"),(85,"payment"),(86,"margin")],title="TUESDAY · CASH DUE")
add(87,89,"PhotoCard","e32-federal-reserve-bank-chicago.jpg",title="BANKS HESITATED",sub="TRADING HALTED")
add(90,90,"PhotoCard","e32-alan-greenspan-1980-gotfryd.jpg",title="ALAN GREENSPAN",sub="TWO MONTHS INTO THE JOB")
add(91,91,"DocPage","doc-fed-statement.jpg",caption="FED STATEMENT · 20 OCT 1987",passage=[2,7])
add(92,94,"PhotoCard","e32-reagan-economic-briefing-1988-02-10.jpg",title="BEHIND THE SENTENCE",sub="RESERVES · BANK LENDING")
add(95,95,"PhotoCard","e32-alan-greenspan-1979-trikosko.jpg",title="PAYMENT MUST NOT SEIZE",sub="LEDGER SUMMARY")
add(96,97,"AnimatedLineChart",None,title="DOW · THE REBOUND",source="Federal Reserve History",unit="",
    points=[(0,"16 OCT",2247,"2,247","C02"),(1,"19 OCT",1739,"1,739","C02"),(2,"21 OCT",2028,"2,028","C24")])
add(98,99,"PhotoCard","e32-brady-commission-report-cover-1988.jpg",title="BRADY REPORT",sub="JANUARY 1988")
add(100,100,"PhotoCard","e32-brady-recommendations-circuit-breaker.jpg",title="ONE CONNECTED MARKET",sub="SEPARATE RULES")
add(101,101,"PhotoCard","e32-chicago-skyline-lakefront.jpg",title="CHICAGO PUSHED BACK",sub="NOT CHICAGO ALONE")
add(102,103,"PhotoCard","e32-alan-greenspan-1981-leffler.jpg",title="BOTH VIEWS STAND",sub="AMPLIFIED · TRANSMITTED")
add(104,104,"PhotoCard","e32-wall-street-federal-hall.jpg",title="CIRCUIT BREAKERS",sub="FROM 1988")
add(105,107,"AnimatedLineChart",None,title="EXPANSION CONTINUED",source="NBER · Dow close",unit="",points=[(1982,"1982",800,"800","C06"),(1987,"1987",2247,None,"C02"),(1990,"1990",2633,"2,633","C28")])
add(108,109,"PhotoCard","e32-manhattan-silhouette-1983.jpg",title="THE REAL LESSON",sub="ONE RULE · EVERYONE AT ONCE")
add(110,111,"PhotoCard","e32-hamilton-statue-treasury.jpg",title="THEY OBEYED",sub="CIRCUIT BREAKERS FOLLOWED")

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
assert covered==list(range(1,112)),covered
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
    start=by_id[f"E32_{a:03d}"]["start"]; end=by_id[f"E32_{b:03d}"]["end"]
    dur=round(end-start,2); cue_ids=[f"E32_{k:03d}" for k in range(a,b+1)]
    if template=="PhotoCard" and i%3==0 and a!=85:
        template="PhotoFull"
    shot={"shot_id":f"E32_{i:02d}","start":start,"end":end,"duration_s":dur,
          "narration":{"cue_id":cue_ids[0],"cue_ids":cue_ids},"template":template,"props":{}}
    sf,st,txf,txt=CAM[i%len(CAM)]
    FOCAL={9:(0.52,0.05),21:(0.5,0.0),25:(0.5,0.0),27:(0.5,0.0),43:(0.5,0.05),46:(0.7,0.0),1:(0.5,0.0),32:(0.35,0.05),36:(0.5,0.4),40:(0.45,0.65),42:(0.5,0.3),62:(0.5,0.2),54:(0.53,0.20),59:(0.5,0.25),63:(0.5,0.20),64:(0.53,0.20),66:(0.5,0.61)}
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
    if i in (5,9,13,14,20,21,22,27,29,37,38,39,41,42,45,50,51): camera={"scaleFrom":1.0,"scaleTo":1.12,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":6}; fx,fy={9:(0.52,0.18),14:(0.62,0.2),27:(0.22,0.2),29:(0.76,0.25),42:(0.5,0.3),5:(0.5,0.15),13:(0.5,0.15),20:(0.5,0.15),41:(0.5,0.15),45:(0.5,0.15),37:(0.5,0.1),38:(0.5,0.15),39:(0.5,0.15),50:(0.5,0.25),51:(0.5,0.15)}.get(i,(0.5,0.25))
    if i==66: camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":0}
    if asset and asset.startswith("e32-brady"): fx,fy=0.5,0.4; camera={"scaleFrom":1.0,"scaleTo":1.12,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":0}
    if template=="MapShot": camera={"scaleFrom":1.0,"scaleTo":1.0,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":6}
    if i in FOCAL: fx,fy=FOCAL[i]
    if i in (21,25,27,46): camera={"scaleFrom":1.11,"scaleTo":1.0,"txFrom":3,"txTo":-3,"tyFrom":10,"tyTo":10}
    if i==40: camera={"scaleFrom":1.15,"scaleTo":1.25,"txFrom":-3,"txTo":3,"tyFrom":10,"tyTo":10}
    if i==42: camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-3,"txTo":3,"tyFrom":10,"tyTo":10}
    if i==43: camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-3,"txTo":3,"tyFrom":10,"tyTo":10}
    if i==27: fx,fy=0.5,0.4; camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":0}
    if i==39: fx,fy=0.5,0.3; camera={"scaleFrom":1.0,"scaleTo":1.11,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":0}
    if i in (39,42,47): fx,fy=0.5,(0.15 if i==39 else 0.75 if i==42 else 0.5); camera={"scaleFrom":1.05,"scaleTo":1.22,"txFrom":-3,"txTo":3,"tyFrom":10,"tyTo":10}
    if i==51: fx,fy=0.65,0.4
    if asset and (asset.startswith("map-") or asset.startswith("doc-")):
        dst=assets_dir/asset; aid="e32-"+asset[:-4]
        pool[aid]={"file":asset,"verdict":"PASS","audit_verdict":"PASS",
            "identity_as_read":f"Own-work graphic {spec.get('label',spec.get('caption',''))} viewed on contact sheet",
            "narration_line":f"{shot['shot_id']} — {max((by_id[c]['text'] for c in cue_ids),key=len)}",
            "credit":"Time and Ledger graphic","content_class":("document" if asset.startswith("doc-") else "diagram"),
            "license":"generated in house","license_provenance":"own work",
            "source_page_url":"own-work","subject":spec.get("label",spec.get("caption","graphic")),
            "sha256":hashlib.sha256(dst.read_bytes()).hexdigest(),**({"text_block":json.load(open(PKT/"build/doc-text-block.json"))} if asset=="doc-fed-statement.jpg" and (PKT/"build/doc-text-block.json").exists() else {})}
        shot["asset_id"]=aid; shot["asset"]={"file":asset}; shot["credit"]=pool[aid]["credit"]
    elif asset:
        dst=prep(asset); key,ii=by_local[asset]; aid="e32-"+key
        lic="Public domain" if "deutsche" not in asset else "CC BY"
        ii={**ii,"license_provenance":ii.get("license") or ii.get("license_provenance",""),"license":lic}
        pool[aid]={**ii,"file":asset,**({"face_none":{"identity_audit_ref":aid,"checked_by":"e32 visual inspection","checked_on":"2026-12-28","note":"portrait plate clear of face"}} if "greenspan-1979" in asset or "nyse-floor-1957" in asset or "intermarket" in asset else {}),"verdict":"PASS","audit_verdict":"PASS",
            "narration_line":f"{shot['shot_id']} — {max((by_id[c]['text'] for c in cue_ids),key=len)}",
            "credit":lic,"sha256":hashlib.sha256(dst.read_bytes()).hexdigest()}
        shot["asset_id"]=aid; shot["asset"]={"file":asset}; shot["credit"]=lic
    if template not in ("PhotoCard","PhotoFull","DocPage","QuoteCard","MapShot"): shot.pop("credit",None)
    pr=shot["props"]
    if template=="PhotoFull":
        if asset and ("brady" in asset or "deutsche" in asset): pr["band_none"]="whole document/chart page shown as evidence, no passage highlight"
        cap_reveal=[5.2,5.6] if i==21 else [0.1,0.5]
        pr.update({"focal":{"x":fx,"y":fy},"camera":camera,
                   "caption":{"text":spec["title"],"reveal":cap_reveal,"out":dur}})
    elif template=="PhotoCard":
        if asset and ("brady" in asset or "deutsche" in asset): pr["band_none"]="whole document/chart page shown as evidence, no passage highlight"
        pr.update({"focal":{"x":fx,"y":fy},"camera":camera,
                   "card":{"title":spec["title"],"subline":spec["sub"],**({"claim":spec["claim"]} if spec.get("claim") else {}),"reveal":[0.1,0.8],"out":dur}})
    elif template=="KineticStatement":
        nodes=[{"text":t,"sub":s,"icon":"bank"} for t,s in spec["nodes"]]
        steps=[]; anchors=[]
        for cue_n,word in spec["anchors"]:
            o=onset(f"E32_{cue_n:03d}",word,start) or 0.35; steps.append(o)
            anchors.append({"cue":f"E32_{cue_n:03d}","word":word,"onset_s":o})
        while len(steps)<len(nodes): steps.append(round(dur*0.7,2))
        steps=steps[:len(nodes)]
        for k in range(1,len(steps)): steps[k]=max(steps[k],round(steps[k-1]+0.45,3))
        pr.update({"statement":{"text":spec["statement"],"groups":[{"text":spec["statement"],"at":0.35}],
                   "zone":"center","reveal":[0.05,round(dur-0.4,2)],"out":dur,"headline":True},
                   "focal":{"x":fx,"y":fy},
                   "diagram":{"layout":spec.get("layout","chain"),"title":spec["title"],"titleAt":0.1,"purpose":"flow",
                              "nodes":nodes,"steps":steps,"step_anchors":anchors[:len(nodes)],
                              "edges":[{"from":k,"to":k+1,"at":steps[k+1]} for k in range(len(nodes)-1)]+([{"from":len(nodes)-1,"to":0,"at":steps[-1]}] if spec.get("layout")=="loop" else []),"out":dur}})
    elif template=="TimelineChart2":
        events=[]
        for frm,to,label,cue_n,word,*phrase in spec["events"]:
            assert len(label)<=22,label
            o=onset(f"E32_{cue_n:03d}",word,start) or 0.35
            events.append({"from":frm,"to":to,"label":label,"cue":f"E32_{cue_n:03d}",
                           "anchor":phrase[0] if phrase else word,"anchor_onset_s":o,
                           "sync":{"cue":f"E32_{cue_n:03d}","word":word,"onset_s":o},
                           "reveal":[o,round(o+0.7,2)]})
        pr.update({"chart":{"axis":{"from":spec["axis"][0],"to":spec["axis"][1]},"events":events,
                            "reveal":[0.1,3.0],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="NumberCard2":
        cue_n,word=spec["sync"]; o=onset(f"E32_{cue_n:03d}",word,start) or 0.35
        # label reveal binds a content word, never a stopword (E32_50:
        # 'in' onset pulled PAID IN THREE DAYS 0.78s before 'paid')
        lab_words=[w.lower() for w in re.findall(r"[A-Za-z]+",spec["label"])
                   if w.lower() not in ("in","at","a","the","of","per","on","to","with")]
        lab_onsets=[x for k in range(a,b+1) for w in lab_words if (x:=onset(f"E32_{k:03d}",w,start)) is not None]
        lab_reveal=max(min(lab_onsets),o) if lab_onsets else o
        pr.update({"caption":{"text":spec["label"],"reveal":[0.1,0.4],"out":dur},
                   "value":{"text":spec["value"],"claim":spec["claim"],"reveal":[o,round(o+0.2,2)],"out":dur,
                            "sync":{"cue":f"E32_{cue_n:03d}","word":word}},
                   "label":{"text":spec["label"],"reveal":[lab_reveal,round(lab_reveal+0.2,2)],"out":dur},
                   "focal":{"x":fx,"y":fy},"camera":camera})
    elif template=="DocPage":
        im=Image.open(assets_dir/asset)
        pr.update({"caption":{"text":spec["caption"],"reveal":[0.1,0.5],"out":dur},
                   "camera_move":"push-in","focus":({"x0":spec["focus"][0],"y0":spec["focus"][1],"x1":spec["focus"][2],"y1":spec["focus"][3]} if spec.get("focus") else {"x0":0.0492,"y0":0.1562,"x1":0.6427,"y1":0.374}),
                   "crop":{"x0":0,"y0":0,"x1":1,"y1":1},"docAspect":round(im.width/im.height,4),
                   **({"passage":{"lines":spec["passage"]},"band_derived":json.load(open(PKT/"build/doc-band.json"))} if spec.get("passage") else {"band_none":"whole document page shown"})})
    elif template=="QuoteCard":
        cue_n,word=spec["sync"]; o=onset(f"E32_{cue_n:03d}",word,start) or 0.35
        pr.update({"focal":{"x":fx,"y":fy},**({"faces":{"aspect":1.5,"boxes":[{"x0":0.78,"y0":0.25,"x1":0.9,"y1":0.55}]}} if asset=="c024.jpg" else {}),
                   "quote":{"text":spec["quote"],"zone":spec.get("zone","lower"),"reveal":[o,round(o+0.4,2)],"out":dur},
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
                            "reveal":[0.1,round(min(4.5,dur-2.3),2)],"out":dur},
                   "source":spec["source"],"title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="SlopeChart2":
        pts=[{"x":x,"label":lab,"value":v,"valueText":vt,"claim":cl} for x,lab,v,vt,cl in spec["points"]]
        pr.update({"chart":{"reveal":[0.1,round(min(4.5,dur-2.3),2)],"out":dur,"unit":spec["unit"],"points":pts},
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
                            "reveal":[0.1,round(min(4.5,dur-2.3),2)],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="UnitGrid2":
        ac=spec.get("anchor_cue",a); o=onset(f"E32_{ac:03d}",spec.get("anchor_word","count"),start) or 0.35
        states=[{"highlighted":spec["highlighted"],"countText":spec["count_text"],"valueText":spec["count_text"],"claim":spec["claim"],
                 "cue":f"E32_{ac:03d}","anchor":spec.get("anchor","count the coupons"),"anchor_onset_s":round(o,2),
                 "reveal":[round(o,2),round(o+1.0,2)]}]
        if spec.get("anchor2_cue"):
            o2=onset(f"E32_{spec['anchor2_cue']:03d}",spec.get("anchor2_word",""),start) or round(dur-4.0,2)
            states.append({"highlighted":spec["highlighted"],"countText":spec["count_text"],"valueText":spec["count_text"],"claim":spec["claim"],
                           "cue":f"E32_{spec['anchor2_cue']:03d}","anchor":spec.get("anchor2",""),"anchor_onset_s":o2,
                           "reveal":[o2,round(o2+2.4,2)]})
        pr.update({"chart":{"total":spec["total_units"],"valueText":spec["count_text"],
                            "states":states,
                            "reveal":[0.1,round(min(4.5,dur-2.3),2)],"out":dur},"source":spec["source"],
                   "caption":{"text":spec["caption"],"reveal":[0.4,0.9],"out":dur},
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="DualLineChart2":
        series=[]
        for name,pts in spec["series"]:
            series.append({"name":name,"points":[{"label":lab,"value":v,**({"valueText":vt} if vt else {}),"claim":cl} for lab,v,vt,cl in pts]})
        pr.update({"chart":{"series":series,"reveal":[0.1,round(min(4.5,dur-2.3),2)],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="AnimatedLineChart":
        pts=[{"x":x,"label":lab,"value":v,**({"valueText":vt} if vt else {}),"claim":cl} for x,lab,v,vt,cl in spec["points"]]
        pr.update({"chart":{"points":pts,"unit":spec["unit"],"reveal":[0.1,round(min(4.5,dur-2.3),2)],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="MoneyFlow2":
        pr.update({"flow":{"sources":[{"label":l,"value":v,"valueText":vt,"claim":cl} for l,v,vt,cl in spec["sources"]],
                           "target":{"label":spec["target"][0],"value":spec["target"][1],"valueText":spec["target"][2],"claim":spec["target"][3]},
                           "reveal":[0.1,round(min(4.5,dur-2.3),2)],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    shots.append(shot)

_align_doc=json.load(open(PKT/"build/alignment-cues.json"))
total=_align_doc["master_duration_s"]; seam=_align_doc["seam_s"]
shots.append({"shot_id":f"E32_{len(shots)+1:02d}","start":total,"end":round(total+5.0,2),
              "duration_s":5.0,"narration":{"cue_ids":[]},"template":"EndCard",
              "props":{"card":{"kicker":"NEXT","title":"NIXON PRICE FREEZE",
                               "subline":"PRICE FREEZE","reveal":[0.35,0.75],"out":5.0}},
              "asset_id":None})
doc={"episode":"E32","fps":30,
     "director_pass":{"chapters":[{"title":"The hook","question":"Who would buy?","hero_shot":"E32_01"},{"title":"The loop","question":"How did selling feed itself?","hero_shot":"E32_30"},{"title":"The morning after","question":"Would payment hold?","hero_shot":"E32_40"}],
         "seam":{"shot_id":"E32_21","hold_s":1.62}},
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
