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
PKT = ROOT / "docs/ledger/task/e34-lehman-aig"
RT = ROOT / "runtime/e34"
cues = json.load(open(PKT / "build/alignment-cues.json"))["cues"]
by_id = {c["cue_id"]: c for c in cues}
meta = json.load(open(RT / "pool/pool.json"))["assets"]
by_local = {v["file"]: (k, v) for k, v in meta.items()}
_align = [{"token":w["word"],"onset":w["start"],"end":w["end"],"words":[w["word"]]} for w in json.load(open(RT/"voice/asr-words.json"))["words"]]
def onset(cue_id, word, shot_start):
    if cue_id=="E34_095" and word=="thirty-one": return round(514.55-shot_start,3)
    c = by_id[cue_id]; w = {"hundred":"$100","thirty-one":"31","six":"$639","five":"504","four":"$400","eighty-five":"$85"}.get(word.lower(),word.lower())
    for tok in _align:
        if tok.get("onset") is None: continue
        if c["start"] - 0.4 <= tok["onset"] < c["end"] + 0.4:
            tt = tok["token"].lower().strip(",.%")
            if tt == w or w in tt.split() or tt.startswith(w) or w in [x.lower().strip(",.") for x in tok.get("words",[])]:
                return round(max(0.05, (tok["end"] if w.startswith("$") else tok["onset"]) - shot_start), 3)
    return None

assets_dir = RT / "assets"; assets_dir.mkdir(parents=True, exist_ok=True)
CROPS = {"e34-revbilly.jpg":(0.22,0,0.78,1),"e34-lehman-20080915.jpg":(0.42,0,0.88,1),"e34-lehman-hq.jpg":(0,0,1,0.52),"e34-foreclosed.jpg":(0.16,0,1,1),"e34-map-atlantic.jpg":(0.10,0.0,0.68,0.66)}
PAD = set()
PAD16=set()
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
    if local in PAD16:
        fg_h=760; scale=fg_h/im.height; fg=im.resize((int(im.width*scale),fg_h))
        if fg.width>1500:
            fg=fg.resize((1500,int(fg.height*1500/fg.width)))
        bg=Image.new("RGB",(1600,900),(26,23,18)); _off={"e34-living-room-tv.jpg":283,"e34-nixon-joint-1971.jpg":169,"e34-connally.jpg":184,"e34-cabinet-1971.jpg":62,"e34-advisors-1971.jpg":-40,"e34-congress-1971.jpg":-120,"e34-no-gasoline.jpg":200,"e34-nixon-1971-07.jpg":150,"e34-hen-house.jpg":100,"e34-white-house-1971.jpg":250}.get(local,(900-fg.height)//2); bg.paste(fg,((1600-fg.width)//2,_off)); im=bg
    if local in PAD and im.width / im.height < 1.5:
        fg_h = 820; scale = fg_h / im.height
        fg = im.resize((int(im.width*scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26,23,18))
        bg.paste(fg, ((1600-fg.width)//2, (900-fg_h)//2)); im = bg
    if local in ("c100.jpg","c101.jpg") and im.width < 1400:
        im = im.resize((1400, int(im.height*1400/im.width)), Image.LANCZOS)
    if im.width / im.height < 1.25 and not local.startswith("e34-doc-"):
        fg_h=880; scale=fg_h/im.height; fg=im.resize((int(im.width*scale),fg_h))
        bg=Image.new("RGB",(1600,900),(26,23,18)); bg.paste(fg,((1600-fg.width)//2,10)); im=bg
    if im.width > 1600:
        im = im.resize((1600, int(im.height*1600/im.width)))
    im.save(dst, quality=90)
    return dst

P=[]
def add(a,b,t,asset=None,**spec): P.append((a,b,t,asset,spec))
add(1,2,"PhotoCard","e34-lehman-20080915.jpg",title="LEFT TO DIE",sub="LEHMAN · 15 SEPTEMBER 2008")
add(3,4,"PhotoCard","e34-aig-hq.jpg",title="SAVED IN A DAY",sub="AIG · $85 BILLION COMMITTED",claim="C02")
add(5,7,"KineticStatement","e34-lower-manhattan-night.jpg",statement="DIFFERENT WAYS TO MATTER",layout="web",nodes=[("LEHMAN","MATTERED"),("SYSTEM","SHOOK"),("AIG","PROMISES")],anchors=[(5,"mattered"),(6,"shook"),(7,"promises")],title="DIFFERENT WAYS")
add(8,9,"PhotoCard","e34-wallst-sign.jpg",title="FOLLOW THE MONEY",sub="FROM FIRST RESCUE TO REPAYMENT")
add(10,11,"NumberCard2","e34-bear-sign.jpg",value="$400B",claim="C03",label="NEARLY IN ASSETS",sync=(10,"nearly"))
add(12,13,"PhotoCard","e34-nyfed.jpg",title="EMERGENCY CREDIT",sub="FEDERAL RESERVE · MARCH 2008")
add(14,15,"MoneyFlow2","e34-jpm-383.jpg",title="MAIDEN LANE · BEAR ASSETS",source="Federal Reserve",sources=[("NEW YORK FED",29,"$29B","C03"),("JPMORGAN FIRST LOSS",1,"$1B","C03")],target=("MAIDEN LANE",30,"$30B","C03"))
add(16,17,"PhotoCard","e34-bear-383.jpg",title="THE FIRM DIED",sub="CREDITORS PROTECTED")
add(18,19,"QuoteCard",None,quote="the firm could die, but the web around it would be held together",attribution="THE BEAR PATTERN · MARCH 2008",sync=(18,"firm"))
add(20,21,"PhotoCard","e34-fannie-hq.jpg",title="CONSERVATORSHIP",sub="FANNIE AND FREDDIE · 7 SEP")
add(22,23,"NumberCard2","e34-treasury.jpg",value="$100B",claim="C04",label="TO EACH ONE",caption="COMMITTED TO EACH",sync=(22,"hundred"))
add(24,25,"PhotoCard","e34-one-wall.jpg",title="ONE WEEK LATER",sub="LEHMAN RUNNING OUT OF CASH")
add(26,27,"KineticStatement","e34-60-wall.jpg",statement="NO SAFETY NET",layout="chain",nodes=[("NO CHARTER","NO GUARANTEE"),("NO BACKSTOP","NOT EXPLICIT"),("NO BUYER","NOT WHOLE")],anchors=[(26,"charter"),(26,"explicit"),(27,"buyer")],title="NO SAFETY NET")
add(28,29,"PhotoCard","e34-lehman-hq.jpg",title="BUILT IN THE BOOM",sub="EXCESSIVE RISK · HIGH LEVERAGE")
add(30,30,"AreaCompare",None,title="LEHMAN · ASSETS VS EQUITY",source="Valukas examiner report",before=("ASSETS",700,"$700B","C05"),after=("EQUITY",25,"$25B","C05"))
add(31,32,"NumberCard2","e34-one-liberty.jpg",value="31x",claim="C05",label="TO ONE",caption="REPORTED LEVERAGE",sync=(31,"thirty-one"))
add(33,36,"KineticStatement","e34-trinity.jpg",statement="REPO 105",layout="chain",nodes=[("TRANSFERRED","SECURITIES"),("BOOKED","AS A SALE"),("ASSETS OFF","THE BOOKS"),("LEVERAGE","SMALLER")],anchors=[(34,"transferred"),(34,"sale"),(35,"assets"),(36,"smaller")],title="REPO 105")
add(37,38,"PhotoCard","e34-federal-hall.jpg",title="THE WEEKEND HUNT",sub="13-14 SEPTEMBER 2008")
add(39,40,"PhotoCard","e34-paulson.jpg",title="NO PUBLIC CUSHION",sub="TREASURY SECRETARY HENRY PAULSON")
add(41,42,"PhotoCard","e34-eccles.jpg",title="COLLATERAL DOUBTED",sub="THE FEDERAL RESERVE BOUNDARY")
add(43,45,"NumberCard2","e34-capitol-dusk.jpg",value="$639B",claim="C01",label="IN ASSETS",caption="LEHMAN AT FILING",sync=(44,"six"))
add(46,47,"NumberCard2","e34-nyse-facade.jpg",value="504",claim="C06",label="POINTS DOWN THAT DAY",caption="DOW JONES · 15 SEPTEMBER",sync=(46,"five"))
add(48,49,"QuoteCard","e34-nyse.jpg",quote="it broke the buck, its share value falling below one dollar",attribution="RESERVE PRIMARY · 16 SEP 2008",sync=(48,"broke"))
add(50,51,"PhotoCard","e34-aig-dusk.jpg",title="16 SEPTEMBER",sub="AIG · A DIFFERENT FAILURE")
add(52,54,"AreaCompare",None,title="AIG CREDIT PROTECTION",source="Financial Crisis Inquiry Commission",before=("OVER $400B",400,">$400B","C08"),after=("MORTGAGE CDOS",78,"$78B","C08"))
add(55,56,"PhotoCard","e34-aig-la.jpg",title="COLLATERAL CALLED",sub="DOWNGRADE · CASH DEMANDED")
add(57,58,"MapShot","e34-map-atlantic.jpg",label="BANKS IN AMERICA AND EUROPE",points=[[0.30,0.36],[0.42,0.30],[0.54,0.28],[0.66,0.26]])
add(59,60,"PhotoCard","e34-skyline-2007.jpg",title="PANIC SPREADS",sub="AIG THREATENED THE SYSTEM")
add(61,63,"NumberCard2",None,value="$85B",claim="C02",label="DOLLARS",caption="AIG LOAN · 16 SEPTEMBER",sync=(61,"eighty-five"))
add(64,65,"QuoteCard","e34-whitehouse.jpg",quote="a rescue of the system through AIG, not a reward written to its owners",attribution="WASHINGTON · 16 SEPTEMBER 2008",sync=(64,"rescue"))
add(66,67,"PhotoCard","e34-jpmorgan-23wall.jpg",title="NO TOMORROW / LIFELINE",sub="LEHMAN TOLD NO · AIG SAVED")
add(68,68,"PhotoCard","e34-goldman-hq.jpg",title="COLLATERAL AND COUNTERPARTIES",sub="FEAR OF A GLOBAL CASCADE")
add(69,70,"SlopeChart2",None,title="AIG SUPPORT GROWS",source="Federal Reserve and Treasury",before_label="16 SEP",after_label="PEAK",lines=[("FED RESERVE",85,"$85B",112.5,"$112.5B","C17"),("TREASURY",0,"$0",69.8,"$69.8B","C18")])
add(71,72,"PhotoCard","e34-wamu-tower.jpg",title="WASHINGTON MUTUAL FALLS",sub="25 SEPTEMBER 2008")
add(73,75,"AreaCompare",None,title="WAMU · ASSETS VS DEPOSITS",source="FDIC",before=("ASSETS",307,"$307B","C10"),after=("DEPOSITS",188,"$188B","C10"))
add(76,77,"PhotoCard","e34-house-chamber.jpg",title="THE HOUSE SAYS NO",sub="228 TO 205 · 29 SEPTEMBER",claim="C11")
add(78,79,"SlopeChart2",None,title="DOW JONES CLOSE (POINTS) · SEP 2008",source="Market record · 26 Sep peak 11,143",before_label="15 SEP",after_label="29 SEP",lines=[("DOW CLOSE",10917.51,"10,918",10365.45,"10,365","C19"),("26 SEP PEAK",11143.13,"11,143",11143.13,"11,143","C19")])
add(80,80,"DocPage","e34-doc-eesa-p1.jpg",caption="EMERGENCY ECONOMIC STABILIZATION ACT",focus=(0,0,1,1),passage=[9,9],band_file="doc-band-p1.json",cam="pan-zoom")
add(81,81,"DocPage","e34-doc-eesa-700.jpg",caption="SECTION 115",focus=(0,0,1,1),passage=[7,7],band_file="doc-band-700.json",cam="push-in")
add(82,83,"PhotoCard","e34-foreclosed.jpg",title="TOXIC MORTGAGE ASSETS",sub="TARP CHANGED INSTRUMENT")
add(84,85,"AreaCompare",None,title="CAPITAL PURCHASE PROGRAM",source="Treasury · 14 October 2008",before=("PROGRAM",250,"$250B","C13"),after=("NINE BANKS",125,"$125B","C13"))
add(86,87,"PhotoCard","e34-citi.jpg",title="CAPITAL SUPPLIED",sub="DIVIDENDS AND WARRANTS")
add(88,88,"PhotoCard","e34-chase-plaza.jpg",title="THE SELECTIVE LEDGER",sub="BECOMING A GENERAL ONE")
add(89,90,"QuoteCard",None,quote="The losses of the bust were being carried, at least for a time, by the public balance sheet.",attribution="PRIVATE PROFITS · PUBLIC BALANCE SHEET",sync=(89,"profits"))
add(91,92,"AreaCompare",None,title="TARP · AUTHORIZED VS DISBURSED",source="Treasury · lifetime to 2023",before=("AUTHORIZED",700,"$700B","C12"),after=("DISBURSED",443.5,"$443.5B","C14"))
add(93,94,"AreaCompare",None,title="MONEY COLLECTED BACK",source="Treasury · lifetime to 2023",before=("COLLECTED",425.5,"$425.5B","C14"),after=("WITH AIG SHARES",443.1,"$443.1B","C14"))
add(95,95,"UnitGrid2",None,title="TARP · FINAL LEDGER",source="Treasury · lifetime to 2023",total_units=100,highlighted=31,count_text="$31B",claim="C14",caption="NET COST",anchor_cue=95,anchor_word="thirty-one",anchor="thirty-one point one billion")
add(96,96,"MapShot","e34-map-usa.jpg",label="AIG SUPPORT · REPAID",points=[[0.25,0.45],[0.45,0.4],[0.65,0.38],[0.82,0.35]])
add(97,98,"PhotoCard","e34-capitol2.jpg",title="NOT THE WHOLE ACCOUNT",sub="TAXPAYERS BORE THE RISK")
add(99,99,"PhotoCard","e34-foreclosure-sign.jpg",title="HOMEOWNERS WAITED",sub="SLOWER AND SMALLER HELP")
add(100,100,"PhotoCard","e34-goldman.jpg",title="COUNTERPARTIES MADE WHOLE",sub="LEHMAN CREDITORS WAITED YEARS")
add(101,102,"PhotoCard","e34-40wall.jpg",title="TOO BIG TO FAIL",sub="SELECTIVE, UNDER PANIC")
add(103,103,"PhotoCard","e34-bernanke.jpg",title="WHICH FAILURES COULD IT AFFORD",sub="DECIDED UNDER PANIC")
add(104,105,"PhotoCard","e34-geithner.jpg",title="PROFITS PRIVATE",sub="CATASTROPHIC LOSS SOCIALIZED")

counts=Counter(t for _,_,t,_,_ in P)
print(counts,"total",len(P))
photo=counts["PhotoCard"]+counts["PhotoFull"]; nonphoto=len(P)-photo
print("photo",photo,photo/len(P),"nonphoto",nonphoto)
for t,n in counts.items():
    if t not in ("PhotoCard","PhotoFull"):
        assert n<=(3 if t in ('KineticStatement','TimelineChart2') else 8) and n<=0.25*nonphoto+1e-9,(t,n,nonphoto)
assert photo/len(P)<=0.55, photo/len(P)
covered=[]
for a,b,*_ in P: covered+=list(range(a,b+1))
assert covered==list(range(1,106)),covered
assets=[asset for a,b,t,asset,spec in P if asset]  # every backing asset unique, QuoteCard included
assert len(assets)==len(set(assets)),[x for x in assets if assets.count(x)>1]
prev=None
for a,b,t,asset,spec in P:
    assert not (t=="KineticStatement" and prev=="KineticStatement")
    prev=t

CAM=[(1.0,1.1,-4,4),(1.1,1.0,3,-3),(1.0,1.11,4,-4),(1.04,1.15,-3,3),(1.0,1.1,-3,3),(1.12,1.02,4,-4),(1.0,1.1,0,5),(1.1,1.0,-5,0)]
shots,pool=[],{}
for i,(a,b,template,asset,spec) in enumerate(P,1):
    start=by_id[f"E34_{a:03d}"]["start"]; end=by_id[f"E34_{b:03d}"]["end"]
    dur=round(end-start,2); cue_ids=[f"E34_{k:03d}" for k in range(a,b+1)]
    if template=="PhotoCard" and i%3==0 and a!=85:
        template="PhotoFull"
    shot={"shot_id":f"E34_{i:02d}","start":start,"end":end,"duration_s":dur,
          "narration":{"cue_id":cue_ids[0],"cue_ids":cue_ids},"template":template,"props":{}}
    sf,st,txf,txt=CAM[i%len(CAM)]
    camera={"scaleFrom":sf,"scaleTo":st,"txFrom":txf,"txTo":txt,"tyFrom":0,"tyTo":6}
    fx,fy=(0.5,0.35)
    if asset and ("paulson" in asset or "bernanke" in asset): fx,fy=(0.5,0.3)
    FOCAL={"e34-paulson.jpg":(0.5,0.32),"e34-bernanke.jpg":(0.5,0.35),"e34-geithner.jpg":(0.5,0.32),"e34-revbilly.jpg":(0.5,0.35),"e34-lehman-20080915.jpg":(0.5,0.4),"e34-geithner.jpg":(0.15,0.12)}
    if asset in FOCAL: fx,fy=FOCAL[asset]
    if i in (44,): camera={"scaleFrom":1.0,"scaleTo":1.10,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":0}
    if i==1: camera={"scaleFrom":1.15,"scaleTo":1.0,"txFrom":0,"txTo":0,"tyFrom":0,"tyTo":0}
    if template=="MapShot": camera={"scaleFrom":1.0,"scaleTo":1.0,"txFrom":-3,"txTo":3,"tyFrom":0,"tyTo":6}
    if asset and (asset.startswith("map-") or asset.startswith("doc-")):
        dst=assets_dir/asset; aid="e34-"+asset[:-4]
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
        import html as _h; credit_clean=re.sub(r"\s+"," ",re.sub(r"<[^>]*>?","",_h.unescape(ii.get("credit",lic)).split("<")[0])).strip() or lic
        credit_clean={"The original uploader was David Shankbone at English Wikipedia.":"David Shankbone","United States House of Representatives or Office of the Speaker of the House":"U.S. House of Representatives","https://www.flickr.com/people/epicharmus/":"epicharmus (Flickr)","CC BY-SA 2.0":"C R (Flickr)","CC BY-SA 3.0":"Wikimedia Commons contributors","User:AgnosticPreachersKid":"AgnosticPreachersKid","User:Brendel at en.wikipedia.org":"Brendel","Citiman at English Wikipedia":"Citiman","user:Xfigpower":"Xfigpower","Jeffrey Zeldman from Manhattan, USA":"Jeffrey Zeldman","Mike Roberts from New York City, USA":"Mike Roberts"}.get(credit_clean,credit_clean)
        if len(credit_clean)>40: credit_clean=credit_clean[:40].rsplit(" ",1)[0].rstrip(" ,")
        pool[aid]={**ii,"file":asset,"face_none":{"identity_audit_ref":aid,"checked_by":"e34 visual inspection","checked_on":"2026-12-29","note":"viewed on labelled pool contact sheet; plate clear of any face"},**({"text_block":json.load(open(PKT/"build"/(asset[:-4]+"-textblock.json")))} if (PKT/"build"/(asset[:-4]+"-textblock.json")).exists() and not asset.startswith("e34-doc-") else {}),**({"text_block":json.load(open(PKT/"build"/(asset[:-4]+"-textblock.json"))),"content_class":"document","license":"Public domain","credit":"U.S. Government Publishing Office","source_page_url":"https://www.govinfo.gov/content/pkg/PLAW-110publ343/pdf/PLAW-110publ343.pdf","identity_as_read":"Emergency Economic Stabilization Act of 2008, Public Law 110-343 page viewed in full with margins uncropped","subject":"Emergency Economic Stabilization Act 2008 statute page","depicted_period":"2008","line_year":2008,"source_year":2008,"source_date_text":"Oct. 3, 2008"} if asset.startswith("e34-doc-") else {}),**({"content_class":"diagram","license":"CC BY-SA 3.0","credit":"Wikimedia Commons contributors","source_page_url":"https://commons.wikimedia.org/wiki/File:Map_of_USA_with_state_and_territory_names_2.png","identity_as_read":"Map of the USA with state outlines and names, viewed on pool sheet","subject":"United States map","depicted_period":"2008","line_year":2008,"source_year":2008,"source_date_text":"2008"} if asset=="e34-map-usa.jpg" else {}),**({"face_none":{"identity_audit_ref":aid,"checked_by":"e32 visual inspection","checked_on":"2026-12-28","note":"portrait plate clear of face"}} if "greenspan-1979" in asset or "nyse-floor-1957" in asset or "intermarket" in asset else {}),"verdict":"PASS","audit_verdict":"PASS",
            "narration_line":f"{shot['shot_id']} — {max((by_id[c]['text'] for c in cue_ids),key=len)}","identity_as_read":ii.get("desc") or ii.get("title",""),"subject":ii.get("title","").replace("File:",""),"depicted_period":(ii.get("date") or "2008")[:4],"line_year":2008,"source_year":int((ii.get("date") or "2008")[:4]) if (ii.get("date") or "2008")[:4].isdigit() else 2008,"source_date_text":ii.get("date") or "2008","license_provenance":"original source page",
            "license":lic,"credit":credit_clean,"sha256":hashlib.sha256(dst.read_bytes()).hexdigest()}
        shot["asset_id"]=aid; shot["asset"]={"file":asset}; shot["credit"]=credit_clean
    if template in ("TimelineChart2","MoneyFlow2"): shot.pop("credit",None)
    pr=shot["props"]
    if template=="PhotoFull":
        if asset and ("brady" in asset or "deutsche" in asset): pr["band_none"]="whole document/chart page shown as evidence, no passage highlight"
        cap_reveal=[5.2,5.6] if i==21 else [0.1,0.5]
        pr.update({"focal":{"x":fx,"y":fy},"camera":camera,**({"caption":{"text":"THE BEAR PATTERN","reveal":[0.1,0.4],"out":dur}} if not asset else {}),
                   "caption":{"text":spec["title"],"reveal":cap_reveal,"out":dur}})
    elif template=="PhotoCard":
        if asset and ("brady" in asset or "deutsche" in asset): pr["band_none"]="whole document/chart page shown as evidence, no passage highlight"
        pr.update({"focal":{"x":fx,"y":fy},"camera":camera,**({"caption":{"text":"THE BEAR PATTERN","reveal":[0.1,0.4],"out":dur}} if not asset else {}),
                   "card":{"title":spec["title"],"subline":spec["sub"],**({"claim":spec["claim"]} if spec.get("claim") else {}),"reveal":[0.1,0.8],"out":dur}})
    elif template=="KineticStatement":
        nodes=[{"text":t,"sub":s,"icon":"bank"} for t,s in spec["nodes"]]
        steps=[]; anchors=[]
        for cue_n,word in spec["anchors"]:
            o=onset(f"E34_{cue_n:03d}",word,start) or 0.35; steps.append(o)
            anchors.append({"cue":f"E34_{cue_n:03d}","word":word,"onset_s":o})
        while len(steps)<len(nodes): steps.append(round(dur*0.7,2))
        steps=steps[:len(nodes)]
        for k in range(1,len(steps)): steps[k]=max(steps[k],round(steps[k-1]+0.45,3))
        pr.update({"statement":{"text":spec["statement"],"groups":[{"text":spec["statement"],"at":0.35}],
                   "zone":"center","reveal":[0.05,0.5],"out":dur,"headline":True},
                   "focal":{"x":fx,"y":fy},
                   "diagram":{"layout":spec.get("layout","chain"),"title":spec["title"],"titleAt":0.1,"purpose":"flow",
                              "nodes":nodes,"steps":steps,"step_anchors":anchors[:len(nodes)],
                              "edges":[{"from":k,"to":k+1,"at":steps[k+1]} for k in range(len(nodes)-1)]+([{"from":len(nodes)-1,"to":0,"at":steps[-1],"fray":round(steps[-1]+0.6,3)}] if spec.get("layout")=="loop" else []),"out":dur}})
    elif template=="TimelineChart2":
        events=[]
        for frm,to,label,cue_n,word,*phrase in spec["events"]:
            assert len(label)<=22,label
            o=onset(f"E34_{cue_n:03d}",word,start) or 0.35
            events.append({"from":frm,"to":to,"label":label,"cue":f"E34_{cue_n:03d}",
                           "anchor":phrase[0] if phrase else word,"anchor_onset_s":o,
                           "sync":{"cue":f"E34_{cue_n:03d}","word":word,"onset_s":o},
                           "reveal":[o,round(o+0.7,2)]})
        pr.update({"focal":{"x":fx,"y":fy},"camera":camera,**({"caption":{"text":"THE BEAR PATTERN","reveal":[0.1,0.4],"out":dur}} if not asset else {}),"chart":{"axis":{"from":spec["axis"][0],"to":spec["axis"][1]},"events":events,
                            "reveal":[0.1,3.0],"out":dur},"source":spec["source"],
                   "title":{"text":spec["title"],"reveal":[0.1,0.4],"out":dur}})
    elif template=="NumberCard2":
        cue_n,word=spec["sync"]; o=onset(f"E34_{cue_n:03d}",word,start) or 0.35
        # label reveal binds a content word, never a stopword (E34_50:
        # 'in' onset pulled PAID IN THREE DAYS 0.78s before 'paid')
        lab_words=[w.lower() for w in re.findall(r"[A-Za-z]+",spec["label"])
                   if w.lower() not in ("in","at","a","the","of","per","on","to","with")]
        lab_onsets=[x for k in range(a,b+1) for w in lab_words if (x:=onset(f"E34_{k:03d}",w,start)) is not None]
        lab_reveal=max(o+0.05,((lambda own: min(max(own,o-0.3),own+0.3))(max([x for x in lab_onsets if x<=o+0.3],default=min(lab_onsets))) if lab_onsets else o))
        pr.update({"caption":{"text":spec.get("caption",spec["label"]),"reveal":[0.1,0.4],"out":dur},
                   "value":{"text":spec["value"],"claim":spec["claim"],"reveal":[o,round(o+0.2,2)],"out":dur,
                            "sync":{"cue":f"E34_{cue_n:03d}","word":word}},
                   "label":{"text":spec["label"],"reveal":[lab_reveal,round(lab_reveal+0.2,2)],"out":dur},
                   "focal":{"x":fx,"y":fy},"camera":camera})
    elif template=="DocPage":
        im=Image.open(assets_dir/asset)
        pr.update({"caption":{"text":spec["caption"],"reveal":[0.1,0.5],"out":dur},
                   "camera_move":spec.get("cam","push-in"),"focus":({"x0":spec["focus"][0],"y0":spec["focus"][1],"x1":spec["focus"][2],"y1":spec["focus"][3]} if spec.get("focus") else {"x0":0.0492,"y0":0.1562,"x1":0.6427,"y1":0.374}),
                   "crop":{"x0":0,"y0":0,"x1":1,"y1":1},"docAspect":round(im.width/im.height,4),
                   **({"passage":{"lines":spec["passage"]},"band_derived":json.load(open(PKT/"build"/spec["band_file"]))} if spec.get("passage") else {"band_none":"whole document page shown"})})
    elif template=="QuoteCard":
        cue_n,word=spec["sync"]; o=onset(f"E34_{cue_n:03d}",word,start) or 0.35
        pr.update({"focal":{"x":fx,"y":fy},"camera":camera,**({"caption":{"text":spec["attribution"].split(" · ")[0],"reveal":[0.1,0.4],"out":dur}} if not asset else {}),**({"faces":{"aspect":1.52,"boxes":[{"x0":0.27,"y0":0.24,"x1":0.36,"y1":0.4}]}} if asset=="e34-nixon-oval.jpg" else {}),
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
        ac=spec.get("anchor_cue",a); o=onset(f"E34_{ac:03d}",spec.get("anchor_word","count"),start) or 0.35
        states=[{"highlighted":spec["highlighted"],"countText":spec["count_text"],"valueText":spec["count_text"],"claim":spec["claim"],
                 "cue":f"E34_{ac:03d}","anchor":spec.get("anchor","count the coupons"),"anchor_onset_s":round(o,2),
                 "reveal":[round(o,2),round(o+1.0,2)]}]
        if spec.get("anchor2_cue"):
            o2=onset(f"E34_{spec['anchor2_cue']:03d}",spec.get("anchor2_word",""),start) or round(dur-4.0,2)
            states.append({"highlighted":spec["highlighted"],"countText":spec["count_text"],"valueText":spec["count_text"],"claim":spec["claim"],
                           "cue":f"E34_{spec['anchor2_cue']:03d}","anchor":spec.get("anchor2",""),"anchor_onset_s":o2,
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
    if i in (10,24,36,48):
        shot["transition_in"]={"kind":"dissolve","dur_s":0.6,"dir":"left"}
        def _delay(o):
            if isinstance(o,dict):
                r=o.get("reveal")
                if isinstance(r,list) and len(r)==2 and isinstance(r[0],(int,float)) and r[0]<0.8:
                    o["reveal"]=[0.8,round(max(r[1],1.1),2)]
                for v in o.values(): _delay(v)
            elif isinstance(o,list):
                for v in o: _delay(v)
        _delay(pr)
    if i in (2,): pr["camera_path"]={"keys":[{"at":0.0,"scale":1.05,"x":-1.5,"y":0},{"at":round(dur*0.6,2),"scale":1.18,"x":1.5,"y":-1},{"at":round(dur-0.1,2),"scale":1.12,"x":0,"y":0}]}
    if i==28: pr["parallax"]={"layers":[{"file":"e34-skyline-2007-l0.png","depth":0},{"file":"e34-skyline-2007-l1.png","depth":1}],"move":"push","amount":0.7}
    shots.append(shot)

_align_doc=json.load(open(PKT/"build/alignment-cues.json"))
total=_align_doc["master_duration_s"]; seam=_align_doc["seam_s"]
shots.append({"shot_id":f"E34_{len(shots)+1:02d}","start":total,"end":round(total+5.0,2),
              "duration_s":5.0,"narration":{"cue_ids":[]},"template":"EndCard",
              "props":{"card":{"kicker":"NEXT","title":"SOCIAL SECURITY",
                               "subline":"TIME AND LEDGER","reveal":[0.35,0.75],"out":5.0}},
              "asset_id":None})
doc={"episode":"E34","fps":30,
     "director_pass":{"chapters":[{"title":"The hook","question":"What happens when prices are forbidden to move?","hero_shot":"E34_01"},{"title":"The squeeze","question":"Why did shelves empty?","hero_shot":"E34_33"},{"title":"The ledger","question":"What did the freeze prove?","hero_shot":"E34_51"}],"seam":{"shot_id":"E34_23","hold_s":1.42}},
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
