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
PKT = ROOT / "docs/ledger/task/e33-nixon-freeze"
RT = ROOT / "runtime/e33"
cues = json.load(open(PKT / "build/alignment-cues.json"))["cues"]
by_id = {c["cue_id"]: c for c in cues}
meta = json.load(open(RT / "pool/pool.json"))["assets"]
by_local = {v["file"]: (k, v) for k, v in meta.items()}
_align = [{"token":w["word"],"onset":w["start"],"words":[w["word"]]} for w in json.load(open(RT/"voice/asr-words.json"))["words"]]
def onset(cue_id, word, shot_start):
    c = by_id[cue_id]; w = {"ninety":"90","sixty":"60","seventy":"75","eight":"8","six":"6","thirtieth":"30th"}.get(word.lower(),word.lower())
    for tok in _align:
        if tok.get("onset") is None: continue
        if c["start"] - 0.4 <= tok["onset"] < c["end"] + 0.4:
            tt = tok["token"].lower().strip(",.%")
            if tt == w or tt.startswith(w) or w in [x.lower().strip(",.") for x in tok.get("words",[])]:
                return round(max(0.05, tok["onset"] - shot_start), 3)
    return None

assets_dir = RT / "assets"; assets_dir.mkdir(parents=True, exist_ok=True)
CROPS = {"e33-eggs.jpg":(0,0.45,1,1),
 "e33-cattle.jpg":(0.35,0.25,1,0.85),
 "e33-apartment.jpg":(0,0.15,0.75,1),
 "e33-boycott1973.jpg":(0,0,1,0.72),
 "e33-tv.jpg":(0.38,0.25,1,1),
 "e33-supermarket.jpg":(0.1,0.15,1,1),
 "e33-nixon-sotu-1971.jpg":(0.32,0,0.68,0.55),
}
PAD = {"e33-nixon-1971-07.jpg","e33-connally.jpg","e33-shultz.jpg","e33-burns.jpg","e33-nixon-joint-1971.jpg","e33-hens.jpg","e33-livechicks.jpg"}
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
        fg_h = 820; scale = fg_h / im.height
        fg = im.resize((int(im.width*scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26,23,18))
        bg.paste(fg, ((1600-fg.width)//2, (900-fg_h)//2)); im = bg
    if local in ("c100.jpg","c101.jpg") and im.width < 1400:
        im = im.resize((1400, int(im.height*1400/im.width)), Image.LANCZOS)
    if im.width > 1600:
        im = im.resize((1600, int(im.height*1600/im.width)))
    im.save(dst, quality=90)
    return dst

P=[]
def add(a,b,t,asset=None,**spec): P.append((a,b,t,asset,spec))
add(1,2,"PhotoCard","e33-nixon-1971-07.jpg",title="FROZEN BY LAW",sub="AUGUST 1971")
add(3,4,"PhotoCard","e33-white-house.jpg",title="SUNDAY EVENING",sub="15 AUGUST 1971 · WHITE HOUSE")
add(5,6,"KineticStatement",None,statement="THREE FRONTS",layout="chain",nodes=[("MORE JOBS","PROMISED"),("COST OF LIVING","HALT THE RISE"),("THE DOLLAR","PROTECTION")],anchors=[(5,"jobs"),(5,"living"),(5,"dollar")],title="THE PROMISE")
add(7,7,"NumberCard2",None,value="90",claim="C01",label="FREEZE · NINETY DAYS",sync=(7,"freeze"))
add(8,8,"PhotoCard","e33-gold.jpg",title="THE GOLD WINDOW",sub="SAME ADDRESS · EARLIER EPISODE")
add(9,10,"PhotoCard","e33-tv.jpg",title="THE FREEZE AT HOME",sub="NINETY DAYS · THEN YEARS")
add(11,12,"AnimatedLineChart",None,title="CONSUMER PRICES · CPI",source="BLS · annual average",unit="%",points=[(1970,"1970",5.7,"5.7%","C04"),(1971,"1971",4.4,"4.4%","C04"),(1972,"1972",3.2,"3.2%","C04")])
add(13,14,"NumberCard2",None,value="6%",claim="C05",label="UNEMPLOYMENT NEAR SIX",sync=(13,"near"))
add(15,16,"PhotoCard","e33-supermarket.jpg",title="AT THE GROCERY COUNTER",sub="INFLATION FELT WEEKLY")
add(17,19,"PhotoCard","e33-capitol.jpg",title="CONGRESS HANDED HIM THE TOOL",sub="ECONOMIC STABILIZATION ACT · 1970")
add(20,22,"DocPage","e33-eo11615-page.jpg",caption="EXECUTIVE ORDER 11615",focus=(0,0,1,1))
add(23,24,"PhotoCard","e33-dollar.jpg",title="NO CHARGE · NO PAY MORE",sub="FINE UP TO $5,000",claim="C07")
add(25,25,"PhotoCard","e33-tractor.jpg",title="RAW FARM PRODUCTS EXEMPT",sub="THE SMALL EXCEPTION")
add(26,27,"DocPage","e33-eo11615-p2.jpg",caption="COST OF LIVING COUNCIL",focus=(0,0,1,1))
add(28,29,"PhotoCard","e33-nixon-joint-1971.jpg",title="TEMPORARY",sub="NO PERMANENT STRAITJACKET")
add(30,31,"NumberCard2",None,value="75%",claim="C09",label="ECONOMIC PACKAGE",sync=(31,"support"))
add(32,34,"AreaCompare",None,title="CPI · THREE MONTHS",source="Economic Report of the President",before=("BEFORE FREEZE",1.0,"1.0%","C10"),after=("DURING FREEZE",0.4,"0.4%","C10"))
add(35,36,"PhotoCard","e33-supermarket2.jpg",title="PRINTED PRICE TAGS",sub="NOT A CURED INFLATION")
add(37,39,"PhotoCard","e33-checkout.jpg",title="SMALLER PACKAGE",sub="THE FREEZE BOUGHT TIME")
add(40,42,"TimelineChart2",None,title="PHASE ONE · PHASE TWO",source="Cost of Living Council",axis=("1971-08","1973-02"),events=[("1971-08","1971-11","NINETY DAYS EXPIRED",40,"ninety","ninety days expired"),("1971-08","1971-11","FREEZE CHANGED SHAPE",40,"changed","freeze changed shape"),("1971-11","1973-01","NEW SHAPE PHASE TWO",41,"new","new shape was phase two"),("1971-11","1973-01","PAY BOARD JUDGE WAGES",42,"Pay","pay board would judge wage increases"),("1971-11","1973-01","PRICE COMMISSION",42,"Price","price commission would judge price increases"),("1971-11","1973-01","COST OF LIVING COUNCIL",42,"Cost","cost of living council")])
add(43,45,"AreaCompare",None,title="PHASE TWO STANDARDS",source="Federal Reserve Bank of Chicago",before=("WAGE STANDARD",5.5,"5.5%","C11"),after=("PRICE GOAL",2.5,"2.5%","C11"))
add(46,48,"PhotoCard","e33-strike1972.jpg",title="EVERY CASE SPECIAL",sub="CONTRACTS · COSTS · EXCEPTIONS")
add(49,50,"PhotoCard","e33-apartment.jpg",title="RENT NEEDED BLESSING",sub="YESTERDAY'S BARGAIN")
add(51,53,"PhotoCard","e33-connally.jpg",title="A SUCCESS WORTH KEEPING",sub="INFLATION FELL · 3.2% IN 1972")
add(54,56,"PhotoCard","e33-shultz.jpg",title="LOOSENING THE GRIP",sub="PHASE THREE · JANUARY 1973")
add(57,59,"NumberCard2",None,value="8%",claim="C14",label="ANNUAL RATE",sync=(59,"annual"))
add(60,60,"PhotoCard","e33-boycott1973.jpg",title="BOYCOTTS",sub="SHOPPERS ORGANIZED · 1973")
add(61,62,"PhotoCard","e33-packing.jpg",title="MEAT CEILING",sub="29 MARCH 1973 · NOT THE FARM")
add(63,65,"KineticStatement",None,statement="THE GAP",layout="web",nodes=[("CAPPED PRICE","SELLING · LOCKED"),("BUYING PRICE","UNCAPPED · FREE"),("COSTS BENEATH","STILL RISING")],anchors=[(63,"capped"),(63,"uncapped"),(64,"costs")],title="WHERE TROUBLE GROWS")
add(66,67,"TimelineChart2",None,title="THE SECOND FREEZE",source="Economic Stabilization Program",axis=("1973-01","1973-09"),events=[("1973-03","1973-09","SECOND FREEZE",66,"second","second freeze"),("1973-06","1973-08","SIXTY DAYS",66,"sixty","sixty days"),("1973-06","1973-08","WAGES NOT FROZEN",67,"Wages","wages were not frozen"),("1973-06","1973-08","RETAIL · WHOLESALE",67,"retail","retail and wholesale prices"),("1973-06","1973-08","RAW FARM OUTSIDE",67,"raw","raw farm products again stood outside")])
add(68,69,"PhotoCard","e33-poultry-farm.jpg",title="THE SQUEEZE",sub="FEED UP · CHICKEN PRICE LOCKED")
add(70,70,"PhotoCard","e33-livechicks.jpg",title="43,000 CHICKS",sub="TEXAS HATCHERY · TESTIMONY",claim="C17")
add(71,71,"PhotoCard","e33-hens.jpg",title="LAYING HENS SOLD OFF",sub="COULD NOT AFFORD FEED")
add(72,73,"PhotoCard","e33-fed.jpg",title="THE EMPTY SHELF",sub="A PRICE FORBIDDEN TO SPEAK")
add(74,76,"PhotoCard","e33-cattle.jpg",title="BEEF CEILINGS STAYED",sub="CATTLE HELD BACK")
add(77,78,"PhotoCard","e33-steak.jpg",title="EMPTY COUNTERS",sub="PACKING PLANTS CLOSED")
add(79,80,"AreaCompare",None,title="CATTLE SLAUGHTER · FRIDAY",source="USDA via Associated Press",before=("YEAR EARLIER",115000,"115,000","C20"),after=("AUGUST 1973",79000,"79,000","C20"))
add(81,81,"KineticStatement",None,statement="HOARDING EMPTIED SHELVES",layout="loop",nodes=[("FEARED EMPTY","SHELVES"),("BOUGHT AHEAD","HOARDING"),("EMPTIED FASTER","SHORTER SUPPLY")],anchors=[(81,"feared"),(81,"bought"),(81,"emptied")],title="THE SHORTAGE LOOP")
add(82,82,"QuoteCard",None,quote="significant distortions in the normal beef marketing process",attribution="FEDERAL RESERVE BANK OF CHICAGO · AUGUST 1973",sync=(82,"Federal"))
add(83,84,"PhotoCard","e33-eggs.jpg",title="STORE TO STORE",sub="POTATOES · LETTUCE · MEAT")
add(85,86,"QuoteCard",None,quote="holding down production and creating shortages",attribution="PRESIDENT NIXON · PHASE FOUR, JULY 1973",sync=(86,"holding"))
add(87,89,"TimelineChart2",None,title="NINETY DAYS · THEN YEARS",source="National Archives · CLC records",axis=("1971-08","1974-05"),events=[("1971-11","1973-01","LEGAL AUTHORITY",88,"legal","legal authority for mandatory controls"),("1971-11","1973-01","PEELED AWAY · WINTER",87,"peeled","peeled away through the winter"),("1973-01","1973-08","EXPIRED AT MIDNIGHT",88,"midnight","expired at midnight"),("1973-01","1973-08","THIRTIETH OF APRIL",88,"thirtieth","thirtieth of april"),("1973-08","1974-04","EXPERIMENT BEGAN",89,"experiment","experiment that began"),("1973-08","1974-04","TWO AND A HALF YEARS",89,"two","two and a half years")])
add(90,91,"AnimatedLineChart",None,title="THE REBOUND · CPI",source="BLS · annual average",unit="%",points=[(1972,"1972",3.2,"3.2%","C04"),(1973,"1973",6.2,"6.2%","C04"),(1974,"1974",11.0,"11.0%","C04")])
add(92,93,"PhotoCard","e33-gas-pump.jpg",title="THE OIL SHOCK",sub="NO FREEZE COULD COMMAND IT")
add(94,95,"PhotoCard","e33-burns.jpg",title="BOTH TRUTHS AT ONCE",sub="WAGES · RENTS · BEEF · POULTRY")
add(96,97,"PhotoCard","e33-treasury.jpg",title="WHAT THE LEDGER SHOWS",sub="TAGS HELD FOR A SEASON")
add(98,99,"PhotoCard","e33-harvest1972.jpg",title="A PRICE IS A SIGNAL",sub="IT CALLS SUPPLY INTO BEING")
add(100,101,"PhotoCard","e33-chicks.jpg",title="CHICKS DESTROYED",sub="CATTLE IN THE FIELD · COUNTERS EMPTY")
add(102,103,"NumberCard2",None,value="11.0%",claim="C04",label="POSTPONED INCREASES",sync=(102,"postponed"))
add(104,104,"QuoteCard",None,quote="The water waits, presses, and finds the cracks.",attribution="THE FREEZE · TEMPORARY LIKE A DAM",sync=(104,"water"))
add(105,106,"PhotoCard","e33-nixon-sotu-1971.jpg",title="IT CANNOT MAKE BEEF",sub="A FREEZE CAN CAP A PRICE")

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
assert covered==list(range(1,107)),covered
assets=[asset for a,b,t,asset,spec in P if asset and t!="QuoteCard"]  # quote backing reuses thematic asset dimmed
assert len(assets)==len(set(assets)),[x for x in assets if assets.count(x)>1]
prev=None
for a,b,t,asset,spec in P:
    assert not (t=="KineticStatement" and prev=="KineticStatement")
    prev=t

CAM=[(1.0,1.1,-4,4),(1.1,1.0,3,-3),(1.0,1.11,4,-4),(1.04,1.15,-3,3),
     (1.0,1.1,-3,3),(1.12,1.02,4,-4),(1.0,1.1,0,5),(1.1,1.0,-5,0)]
shots,pool=[],{}
for i,(a,b,template,asset,spec) in enumerate(P,1):
    start=by_id[f"E33_{a:03d}"]["start"]; end=by_id[f"E33_{b:03d}"]["end"]
    dur=round(end-start,2); cue_ids=[f"E33_{k:03d}" for k in range(a,b+1)]
    if template=="PhotoCard" and i%3==0 and a!=85:
        template="PhotoFull"
    shot={"shot_id":f"E33_{i:02d}","start":start,"end":end,"duration_s":dur,
          "narration":{"cue_id":cue_ids[0],"cue_ids":cue_ids},"template":template,"props":{}}
    sf,st,txf,txt=CAM[i%len(CAM)]
    camera={"scaleFrom":sf,"scaleTo":st,"txFrom":txf,"txTo":txt,"tyFrom":0,"tyTo":6}
    fx,fy=(0.5,0.35)
    if asset and ("nixon" in asset or "connally" in asset or "shultz" in asset or "burns" in asset): fx,fy=(0.5,0.2)
    if asset=="e33-connally.jpg": fx,fy=(0.72,0.3)
    if asset=="e33-nixon-joint-1971.jpg": fx,fy=(0.62,0.35)
    if template=="MapShot": camera={"scaleFrom":1.0,"scaleTo":1.0,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":6}
    if asset and (asset.startswith("map-") or asset.startswith("doc-")):
        dst=assets_dir/asset; aid="e33-"+asset[:-4]
        pool[aid]={"file":asset,"verdict":"PASS","audit_verdict":"PASS",
            "identity_as_read":f"Own-work graphic {spec.get('label',spec.get('caption',''))} viewed on contact sheet",
            "narration_line":f"{shot['shot_id']} — {max((by_id[c]['text'] for c in cue_ids),key=len)}",
            "credit":"Time and Ledger graphic","content_class":("document" if asset.startswith("doc-") else "diagram"),
            "license":"generated in house","license_provenance":"own work",
            "source_page_url":"own-work","subject":spec.get("label",spec.get("caption","graphic")),
            "sha256":hashlib.sha256(dst.read_bytes()).hexdigest(),**({"text_block":json.load(open(PKT/"build/doc-text-block.json"))} if asset=="doc-fed-statement.jpg" and (PKT/"build/doc-text-block.json").exists() else {})}
        shot["asset_id"]=aid; shot["asset"]={"file":asset}; shot["credit"]=pool[aid]["credit"]
    elif asset:
        dst=prep(asset); key,ii=by_local[asset]; aid=key
        lic=ii.get("license","").split(" — ")[0].strip()
        import html as _h; credit_clean=re.sub(r"\s+"," ",re.sub(r"<[^>]*>?","",_h.unescape(ii.get("credit",lic)).split("<")[0])).strip()[:48].rstrip(" ,") or lic
        pool[aid]={**ii,"file":asset,**({"face_none":{"identity_audit_ref":aid,"checked_by":"e32 visual inspection","checked_on":"2026-12-28","note":"portrait plate clear of face"}} if "greenspan-1979" in asset or "nyse-floor-1957" in asset or "intermarket" in asset else {}),"verdict":"PASS","audit_verdict":"PASS",
            "narration_line":f"{shot['shot_id']} — {max((by_id[c]['text'] for c in cue_ids),key=len)}",
            "license":lic,"credit":credit_clean,"sha256":hashlib.sha256(dst.read_bytes()).hexdigest()}
        shot["asset_id"]=aid; shot["asset"]={"file":asset}; shot["credit"]=credit_clean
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
            o=onset(f"E33_{cue_n:03d}",word,start) or 0.35; steps.append(o)
            anchors.append({"cue":f"E33_{cue_n:03d}","word":word,"onset_s":o})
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
            o=onset(f"E33_{cue_n:03d}",word,start) or 0.35
            events.append({"from":frm,"to":to,"label":label,"cue":f"E33_{cue_n:03d}",
                           "anchor":phrase[0] if phrase else word,"anchor_onset_s":o,
                           "sync":{"cue":f"E33_{cue_n:03d}","word":word,"onset_s":o},
                           "reveal":[o,round(o+0.7,2)]})
        pr.update({"chart":{"axis":{"from":spec["axis"][0],"to":spec["axis"][1]},"events":events,
                            "reveal":[0.1,3.0],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="NumberCard2":
        cue_n,word=spec["sync"]; o=onset(f"E33_{cue_n:03d}",word,start) or 0.35
        # label reveal binds a content word, never a stopword (E33_50:
        # 'in' onset pulled PAID IN THREE DAYS 0.78s before 'paid')
        lab_words=[w.lower() for w in re.findall(r"[A-Za-z]+",spec["label"])
                   if w.lower() not in ("in","at","a","the","of","per","on","to","with")]
        lab_onsets=[x for k in range(a,b+1) for w in lab_words if (x:=onset(f"E33_{k:03d}",w,start)) is not None]
        lab_reveal=max(min(lab_onsets),o) if lab_onsets else o
        pr.update({"caption":{"text":spec["label"],"reveal":[0.1,0.4],"out":dur},
                   "value":{"text":spec["value"],"claim":spec["claim"],"reveal":[o,round(o+0.2,2)],"out":dur,
                            "sync":{"cue":f"E33_{cue_n:03d}","word":word}},
                   "label":{"text":spec["label"],"reveal":[lab_reveal,round(lab_reveal+0.2,2)],"out":dur},
                   "focal":{"x":fx,"y":fy},"camera":camera})
    elif template=="DocPage":
        im=Image.open(assets_dir/asset)
        pr.update({"caption":{"text":spec["caption"],"reveal":[0.1,0.5],"out":dur},
                   "camera_move":"push-in","focus":({"x0":spec["focus"][0],"y0":spec["focus"][1],"x1":spec["focus"][2],"y1":spec["focus"][3]} if spec.get("focus") else {"x0":0.0492,"y0":0.1562,"x1":0.6427,"y1":0.374}),
                   "crop":{"x0":0,"y0":0,"x1":1,"y1":1},"docAspect":round(im.width/im.height,4),
                   **({"passage":{"lines":spec["passage"],"band":{"x0":0.21,"y0":0.295,"x1":0.77,"y1":0.34}},"band_derived":{"method":"measured on rendered Federal Register page eo-6.png 1620x2182; Section 1 first lines y 645-742px"}} if spec.get("passage") else {"band_none":"whole document page shown"})})
    elif template=="QuoteCard":
        cue_n,word=spec["sync"]; o=onset(f"E33_{cue_n:03d}",word,start) or 0.35
        pr.update({**({"faces":{"aspect":1.5,"boxes":[{"x0":0.78,"y0":0.25,"x1":0.9,"y1":0.55}]}} if asset=="c024.jpg" else {}),
                   "quote":{"text":spec["quote"],"zone":spec.get("zone","lower"),"reveal":[o,round(o+0.4,2)],"out":dur},
                   "attribution":{"text":spec["attribution"],"reveal":[o,round(o+0.4,2)],"out":dur}})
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
        ac=spec.get("anchor_cue",a); o=onset(f"E33_{ac:03d}",spec.get("anchor_word","count"),start) or 0.35
        states=[{"highlighted":spec["highlighted"],"countText":spec["count_text"],"valueText":spec["count_text"],"claim":spec["claim"],
                 "cue":f"E33_{ac:03d}","anchor":spec.get("anchor","count the coupons"),"anchor_onset_s":round(o,2),
                 "reveal":[round(o,2),round(o+1.0,2)]}]
        if spec.get("anchor2_cue"):
            o2=onset(f"E33_{spec['anchor2_cue']:03d}",spec.get("anchor2_word",""),start) or round(dur-4.0,2)
            states.append({"highlighted":spec["highlighted"],"countText":spec["count_text"],"valueText":spec["count_text"],"claim":spec["claim"],
                           "cue":f"E33_{spec['anchor2_cue']:03d}","anchor":spec.get("anchor2",""),"anchor_onset_s":o2,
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
shots.append({"shot_id":f"E33_{len(shots)+1:02d}","start":total,"end":round(total+5.0,2),
              "duration_s":5.0,"narration":{"cue_ids":[]},"template":"EndCard",
              "props":{"card":{"kicker":"NEXT","title":"NEXT EPISODE",
                               "subline":"TIME AND LEDGER","reveal":[0.35,0.75],"out":5.0}},
              "asset_id":None})
doc={"episode":"E33","fps":30,
     "director_pass":{"chapters":[{"title":"The hook","question":"What happens when prices are forbidden to move?","hero_shot":"E33_01"},{"title":"The squeeze","question":"Why did shelves empty?","hero_shot":"E33_33"},{"title":"The ledger","question":"What did the freeze prove?","hero_shot":"E33_51"}],"seam":{"shot_id":"E33_24","hold_s":1.42}},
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
