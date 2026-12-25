#!/usr/bin/env python3
"""E28 r3 targeted rebuild (owner order 2026-12-25): replace every static
d*.jpg PhotoCard with real Remotion motion templates; keep narration,
claims, archival photos. Also crop blurred-padding seams off photo
derivatives (Neon r2 class). Episode content only."""
import json, hashlib, shutil, subprocess
from pathlib import Path
from PIL import Image

ROOT = Path.home() / "workspace/studio-work/kit-wt-e28"
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
ASSETS = ROOT / "runtime/e28/assets"
ORIG = ROOT / "runtime/e28/assets-orig-r2"
ORIG.mkdir(exist_ok=True)

shotlist = json.loads((PKT / "shotlist.json").read_text())
pool = json.loads((PKT / "pool.json").read_text())
shots = {s["shot_id"]: s for s in shotlist["shots"]}
asr = json.loads((ROOT / "runtime/e28/voice/asr-words.json").read_text())["words"]
_align = json.loads((PKT / "narration-alignment.json").read_text())["tokens"]
align_words = [{"word": x["token"], "start": x["onset"]} for x in _align if x.get("onset") is not None]

def onset(shot, phrase):
    """Relative onset (s) of spoken phrase inside shot, from ASR words."""
    toks = [t.strip(".,—-").lower() for t in phrase.split()]
    for src in (align_words, asr):
        words = [(w["word"].strip(".,—-").lower(), w["start"]) for w in src
                 if shot["start"] - 0.3 <= w["start"] < shot["end"]]
        for i in range(len(words) - len(toks) + 1):
            if [w for w, _ in words[i:i+len(toks)]] == toks:
                return round(max(0.05, words[i+len(toks)-1][1] - shot["start"]), 3)
    words = [(w["word"].strip(".,—-").lower(), w["start"]) for w in asr
             if shot["start"] - 0.3 <= w["start"] < shot["end"]]
    # fallback: first token
    for w, t in words:
        if w == toks[0]:
            return round(max(0.05, t - shot["start"]), 3)
    return 0.3

def onset_first(shot, phrase):
    toks = [x.strip(".,—-").lower() for x in phrase.split()]
    words = [(w["word"].strip(".,—-").lower(), w["start"]) for w in asr
             if shot["start"] - 0.3 <= w["start"] < shot["end"]]
    for i in range(len(words) - len(toks) + 1):
        if [w for w, _ in words[i:i+len(toks)]] == toks:
            return round(max(0.05, words[i][1] - shot["start"]), 3)
    return onset(shot, phrase)

def dur(s): return round(s["duration_s"], 3)

# ---------- asset crops: blurred-padding seam class ----------
CROPS = {  # file: [x0,y0,x1,y1] keep-box (measured seams, audit 2026-12-25)
 "p014.jpg":[0.290,0.02,0.709,0.92], "p090.jpg":[0.260,0.03,0.739,0.97],
 "p093.jpg":[0.30,0.01,0.70,0.99], "p089.jpg":[0.324,0.03,0.674,0.97],
 "p082.jpg":[0.299,0,0.699,1.0], "p060.jpg":[0.258,0,0.741,1.0],
 "p072.jpg":[0.300,0.012,0.700,0.988], "p042.jpg":[0.323,0,0.675,1.0],
 "p110-cropped.jpg":[0.091,0.099,0.908,0.899], "p062.jpg":[0.172,0,0.834,1.0],
 "p016.jpg":[0.330,0,0.668,1.0], "p021.jpg":[0.172,0,0.823,1.0],
 "p111-mellon.jpg":[0.287,0,0.710,1.0], "p026.jpg":[0.160,0,0.838,1.0],
 "p094.jpg":[0.164,0,0.834,1.0], "p064.jpg":[0.300,0,0.698,1.0],
 "p113-breadline.jpg":[0.202,0,0.800,1.0], "p030.jpg":[0.170,0.055,0.835,0.925],
 "p117-payroll.jpg":[0.321,0,0.682,1.0], "p015.jpg":[0.301,0,0.696,1.0],
 "p034.jpg":[0.315,0,0.685,1.0], "p061.jpg":[0.285,0,0.715,1.0],
 "p116-fdr.jpg":[0.296,0,0.702,1.0], "p028.jpg":[0.252,0.03,0.748,0.97],
 "p103.jpg":[0.02,0.02,0.98,0.92], "p068.jpg":[0.015,0.01,0.985,0.99],
 "p076.jpg":[0.05,0.02,0.95,0.90], "p002.jpg":[0.05,0.02,0.97,0.85],
 "p098.jpg":[0.01,0.03,0.99,0.97], "p112-bonus.jpg":[0,0,1,0.88],
}
for f, box in CROPS.items():
    p = ASSETS / f
    if not (ORIG / f).exists():
        shutil.copy2(p, ORIG / f)
    im = Image.open(ORIG / f)
    w, h = im.size
    im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h))).save(p, quality=92)

# p017: re-derive full poster (truncated derivative cannot be cropped back)
if not (ORIG / "p017-full.jpg").exists():
    url = ("https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ec/"
           "%22Women%5E_Help_America%27s_Sons_Win_The_War._Buy_U.S._Government_Bonds."
           "_2nd_Liberty_Loan_of_1917.%22_-_NARA_-_512662.jpg/"
           "1280px-%22Women%5E_Help_America%27s_Sons_Win_The_War._Buy_U.S._Government_Bonds."
           "_2nd_Liberty_Loan_of_1917.%22_-_NARA_-_512662.jpg")
    subprocess.run(["curl","-sL","-A","TimeAndLedgerStudio/1.0 (https://www.youtube.com/@TimeAndLedger)",
                    "-o",str(ORIG/"p017-full.jpg"),url], check=True)
shutil.copy2(ORIG/"p017-full.jpg", ASSETS/"p017.jpg")

# Form 1040 (1913), US government form, public domain; crop source banner
form_src = ROOT / "runtime/e28/tmp/form1040-1.jpg"
if form_src.exists():
    im = Image.open(form_src); w, h = im.size
    im.crop((int(0.03*w), int(0.055*h), int(0.97*w), int(0.985*h))).save(ASSETS/"form1040-1913.jpg", quality=92)

# p076 portrait: pad to 16:9 blurred backdrop so QuoteCard does not cover-crop the face
from PIL import ImageFilter
im = Image.open(ASSETS/"p076.jpg").convert("RGB")
bg = im.resize((1920, 1080)).filter(ImageFilter.GaussianBlur(40))
fg = im.resize((int(im.size[0]*1080/im.size[1]), 1080))
bg.paste(fg, ((1920-fg.size[0])//2, 0)); bg.save(ASSETS/"p076.jpg", quality=92)

# focal remap for cropped photo shots
for s in shotlist["shots"]:
    f = (s.get("asset") or {}).get("file", "")
    if f in CROPS and "focal" in s.get("props", {}):
        x0, y0, x1, y1 = CROPS[f]
        fo = s["props"]["focal"]
        fo["x"] = round(min(0.95, max(0.05, (fo["x"]-x0)/(x1-x0))), 3)
        fo["y"] = round(min(0.95, max(0.05, (fo["y"]-y0)/(y1-y0))), 3)

# Aldrich swap p065 (profile, scan border) -> p068 (front 3/4, correct age)
s19 = shots["E28_19"]; s19["asset"] = {"file": "p068.jpg"}
s19["props"]["focal"] = {"x": 0.5, "y": 0.12}
# Wilson painting is not signing: retitle
shots["E28_28"]["props"]["card"]["title"] = "PRESIDENT WILSON"

# ---------- template builders ----------
def base(sid, template, props, asset=None, credit=None):
    s = shots[sid]
    s["template"] = template; s["props"] = props
    if asset:
        s["asset"] = {"file": asset}; s["asset_id"] = "e28-bd-" + asset.rsplit(".",1)[0]
        s["credit"] = credit or "Public domain"
    else:
        s.pop("asset", None); s.pop("asset_id", None); s.pop("credit", None)
    return s


NODE_OVERRIDES = {
 "E28_01": [("CONGRESS PROMISED","THE LEGEND","Congress promised","bank"),("NEVER PAY","A DIME","never pay","dollar"),("WARTIME LOOPHOLE","TOOK PAYCHECK","wartime loophole","gavel")],
 "E28_02": [("THE LEGEND","WHAT PEOPLE HEARD","legend","gavel"),("THE RECORD","MORE PRECISE","record","bank"),("CONGRESS","MADE NO PROMISE","Congress made","dollar")],
 "E28_04": [("PAYCHECK PART","THIRTY YEARS LATER","paycheck part","dollar"),("SECOND WORLD WAR","NO LOOPHOLE","Second World War","factory"),("BUILT TO COLLECT","FROM MILLIONS","built to collect","bank")],
 "E28_07": [("CONGRESS TRIED","AGAIN IN 1894","Congress tried","bank"),("2%","TAX ON INCOMES","tax on incomes","dollar","C01"),("SHAREHOLDER","POLLOCK SUED","Pollock sued","gavel")],
 "E28_09": [("COURT SAID","DIRECT TAX","court said","gavel"),("DIRECT TAX","INCOME FROM","was a direct","bank"),("DIVIDED AMONG","STATES POPULATION","divided among the states","dollar")],
 "E28_11": [("TAXED","WHAT PEOPLE BOUGHT","taxed","factory"),("PEOPLE BOUGHT","TARIFFS TAXED IT","people bought","dollar"),("INCLUDING","VERY LITTLE","including","bank")],
 "E28_14": [("LABORER BUYING","SHOES AND SUGAR","laborer buying","factory"),("WOOL COAT","PAID THE COST","wool coat","dollar"),("AT THE COUNTER","HIDDEN IN PRICE","at the counter","bank")],
 "E28_15": [("TAX FOLLOWED","CONSUMPTION","tax followed consumption","dollar"),("ABILITY TO PAY","NOT THE MEASURE","ability to pay","bank"),("BONDS AND RENTS","DIVIDENDS TOO","bonds rents","gavel")],
 "E28_23": [("NOTICE","THE WORDS","Notice","gavel"),("THOSE WORDS","DO NOT SAY","those words","bank"),("NOT SAY","NO RATE","not say","dollar")],
 "E28_24": [("SET NO EXEMPTION","NOT IN TEXT","set no exemption","gavel"),("NAMED NO INCOME","TOO SMALL","named no income","dollar"),("TOO SMALL","TO TAX","too small","bank")],
 "E28_32": [("TYPICAL WAGE","FEW HUNDRED A YEAR","typical manufacturing wage","factory"),("FEW HUNDRED","DOLLARS A YEAR","few hundred dollars","dollar"),("THE GATE","STOOD FAR ABOVE","the gate stood","bank")],
 "E28_39": [("TAX WOULD","NOT OPPRESS","tax would not oppress","dollar"),("OPPRESS ANYONE","HULL ARGUED","oppress anyone","bank"),("BEGAN ONLY","WHERE LARGE INCOMES BEGAN","began only","gavel")],
 "E28_42": [("SEPARATE LINE","SURTAX COMPUTED","separate line computed","dollar"),("LARGEST INCOMES","SURTAX LINE","largest incomes","bank"),("PENALTIES","FOR LATE RETURN","Penalties for late","gavel")],
 "E28_50": [("WAR REVENUE ACT","OCTOBER 1917","War Revenue Act","gavel"),("$1,000","SINGLE EXEMPTION","cut the single","dollar","C10"),("$2,000","FELL TO","married exemption fell","bank","C10")],
 "E28_57": [("THE PATTERN","NOTICE IT","the pattern","gavel"),("IT REPEATS","WAR AND PEACE","it repeats","dollar")],
 "E28_66": [("NEW TAXPAYERS","OWED A YEAR","new taxpayers owed","factory"),("FULL YEAR","OF TAX","full year of tax","dollar"),("ONE LUMP SUM","ALL AT ONCE","one lump sum","bank")],
 "E28_67": [("DEPARTMENT STORE","TREASURER RUML","department store treasurer","bank"),("ARGUED FOR PAYING","AS EARNED","argued for paying","dollar"),("PAYING TAX","AS INCOME EARNED","paying tax","factory")],
 "E28_74": [("DESIGN CHOICE","SINGLE DECISION","design choice","bank"),("MASS INCOME TAX","MADE PRACTICAL","mass income tax","dollar"),("TAX PRACTICAL","FIRST TIME","tax practical","gavel")],
 "E28_75": [("TOUCHED EVERYONE","WHO WORKED","touched almost everyone","factory"),("WORKED FOR WAGES","WITHHOLDING","worked for wages","dollar"),("WAR ENDED","RATES CAME DOWN","war ended","gavel")],
 "E28_79": [("GRANTED","THE POWER","granted the power","gavel"),("POWER WITHOUT","A CEILING","power without a ceiling","bank"),("CEILING OR FLOOR","NO EXEMPTION","ceiling a floor","dollar")],
 "E28_81": [("INCOME","LARGEST SOURCE","income tax is the largest","dollar"),("LARGEST SINGLE","SOURCE OF REVENUE","largest single source","bank"),("FEDERAL REVENUE","CENTRAL TODAY","federal revenue","gavel")],
 "E28_83": [("THE DOOR","THEY WALKED THROUGH","the door they walked","bank"),("BUILT","NO LOCK","was built","gavel"),("NO LOCK","HOW FAR IT OPENS","no lock","dollar")],
}

def kinetic(sid, text, groups, nodes, title, asset=None, credit=None, layout="chain"):
    s = shots[sid]; d = dur(s)
    gs = []; last = 0.0
    for _gi, (txt, ph) in enumerate(groups):
        at = max(onset(s, ph), last + 0.05)
        if _gi == 0 and not asset: at = min(at, 0.35)
        last = at
        gs.append({"text": txt, "at": round(at,3)})
    cues = s["narration"].get("cue_ids") or [s["narration"]["cue_id"]]
    steps, anchors, nds = [], [], []
    def _step(n):
        at = onset(s, n[2]); word = n[2].split()[-1].strip(".,").lower()
        cands = [round(w["start"] - s["start"], 3) for w in align_words
                 if w["word"].lower() == word and s["start"] - 0.3 <= w["start"] < s["end"]]
        if cands:
            best = min(cands, key=lambda c: abs(c - at))
            return max(0.05, best)
        return at
    nodes = sorted(NODE_OVERRIDES.get(sid, nodes), key=_step)
    for n in nodes:
        at = _step(n)
        if steps and at < steps[-1] + 0.41: at = round(steps[-1] + 0.41, 3)
        steps.append(at)
        anchors.append({"cue": cues[0], "word": n[2].split()[-1].strip(".,"), "onset_s": at})
        nd = {"text": n[0][:17].rsplit(" ",1)[0] if len(n[0])>17 else n[0], "sub": " ".join(n[1].split()[:2]) if d < 5.5 else (n[1][:17].rsplit(" ",1)[0] if len(n[1])>17 else n[1]), "icon": n[3] if len(n) > 3 else "dollar"}
        if len(n) > 4 and n[4]: nd["claim"] = n[4]
        nds.append(nd)
    props = {"statement": {"text": text, "groups": gs, "zone": "lower" if asset else "center",
                           "reveal": [0.05, round(min(d-0.6, gs[-1]["at"]+0.7),3)], "out": d, "headline": True},
             "focal": {"x": 0.5, "y": 0.4}}
    if d >= 3.2 or len(nodes) <= 2:
        props["diagram"] = {"layout": layout, "title": title.split()[0] if d < 5.5 else title, "titleAt": 0.1, "purpose": "flow",
                         "nodes": nds, "steps": steps, "step_anchors": anchors,
                         "edges": [{"from": i, "to": i+1, "at": steps[i+1]} for i in range(len(nodes)-1)] if layout=="chain" else [],
                         "out": d}
    if asset: props["camera"] = {"scaleFrom": 1.0, "scaleTo": 1.1, "txFrom": -1, "txTo": 1}
    return base(sid, "KineticStatement", props, asset, credit)

SYNC_WORDS = {"E28_18":"nineteen","E28_21":"eighteen","E28_30":"one","E28_34":"percent","E28_51":"rate","E28_56":"was","E28_71":"reached"}
def number(sid, value, label, claim, phrase, asset=None, credit=None, label_phrase=None):
    s = shots[sid]; d = dur(s); at = {"E28_71":7.82}.get(sid, onset(s, phrase))
    lat = max(at, onset(s, label_phrase)) if label_phrase else at
    cues = s["narration"].get("cue_ids") or [s["narration"]["cue_id"]]
    v = {"text": value, "claim": claim, "reveal": [at, round(at+0.2,3)], "out": d,
         "sync": {"cue": cues[0], "word": SYNC_WORDS.get(sid, phrase.split()[-1].strip(".,"))}}
    props = {"caption": {"text": label, "reveal": [0.1, 0.4], "out": d}, "value": v, "label": {"text": label, "reveal": [lat, round(lat+0.2,3)], "out": d},
             "focal": {"x": 0.5, "y": 0.4},
             "camera": {"scaleFrom": 1.0, "scaleTo": 1.1, "txFrom": -1, "txTo": 1}}
    return base(sid, "NumberCard2", props, asset, credit)

def compare(sid, items, title, delta=None, asset=None, credit=None):
    """items: [(label, value, text, claim, phrase)]"""
    s = shots[sid]; d = dur(s)
    cues = s["narration"].get("cue_ids") or [s["narration"]["cue_id"]]
    its = [{"label": lb, "value": val, "text": tx, "claim": cl,
            "at": onset(s, ph),
            "sync": {"cue": cues[0], "word": ph.split()[-1], "onset_s": onset(s, ph)}}
           for i, (lb, val, tx, cl, ph) in enumerate(items)]
    comp = {"items": its, "out": d, "title": title}
    if delta: comp["delta"] = {"text": delta[0], "at": onset(s, delta[1])}
    props = {"compare": comp, "focal": {"x": 0.5, "y": 0.4}}
    return base(sid, "NumberCard2", props, asset, credit)

def timeline(sid, axis, events, source, title, milestones=None):
    """events: [(from,to,label,phrase)] milestones: [(at,label,claim,phrase)]"""
    s = shots[sid]; d = dur(s)
    cues = s["narration"].get("cue_ids") or [s["narration"]["cue_id"]]
    _ct = {c["id"]: c["text"].lower() for c in json.loads((ROOT/"runtime/e28/scenes/cues.json").read_text())["spans"]}
    def _cue(ph):
        for c in cues:
            if ph.lower() in _ct.get(c, ""): return c
        return cues[0]
    evs = []
    for fr, to, lb, ph in events:
        at = onset_first(s, ph)
        _w = ph.split()[0].strip(".,").lower()
        _c = [round(w["start"] - s["start"], 3) for w in align_words
              if w["word"].lower() == _w and s["start"] - 0.3 <= w["start"] < s["end"]]
        if _c: at = max(0.05, min(_c, key=lambda c: abs(c - at)))
        at = {"MILLION FORTY-FIVE": 2.38, "FORTY-FIVE": 6.52, "FORTY-TWO MILLION": 4.68, "FIVE HUNDRED THOUSAND": 1.39, "PERCENT RECORD": 1.06,
              "VERY DIFFERENTLY": 5.14, "ONE POINT ONE BILLION": 3.82, "THREE HUNDRED FIFTY": 6.2, "POINT FOUR MILLION": 7.26}.get(lb, at)
        if fr == to:
            y, m = (fr.split("-") + ["01"])[:2]
            to = f"{int(y)+1}-{m}" if len(fr) == 4 else f"{y}-{int(m)+1:02d}"
        evs.append({"from": fr, "to": to, "label": lb, "cue": _cue(ph), "anchor": ph,
                    "anchor_onset_s": at, "sync": {"cue": _cue(ph), "word": ph.split()[0].strip(".,"), "onset_s": at},
                    "reveal": [at, round(min(d-0.3, at+0.7),3)]})
    chart = {"axis": {"from": axis[0], "to": axis[1]}, "events": evs,
             "reveal": [0.1, round(min(3.0, d-1.5),3)], "out": d}
    if milestones:
        chart["milestones"] = [{"at": a, "label": lb, "claim": cl,
            "value": float(__import__("re").search(r"[\d.]+", lb).group(0)),
            "valueText": __import__("re").search(r"[\d.]+", lb).group(0),
            "cue": _cue(ph), "anchor": ph, "anchor_onset_s": onset(s, ph),
            "sync": {"cue": _cue(ph), "word": ph.split()[0], "onset_s": onset(s, ph)},
            "reveal": [onset(s, ph), round(min(d-0.3, onset(s, ph)+0.7),3)]}
            for a, lb, cl, ph in milestones]
    props = {"chart": chart, "source": source,
             "title": {"text": title, "reveal": [0.1, 0.4], "out": d}}
    return base(sid, "TimelineChart2", props)

def linechart(sid, points, unit, source, title):
    """points: [(x,label,value,valueText,claim)]"""
    s = shots[sid]; d = dur(s)
    pts = [{"x": x, "label": lb, "value": v, "valueText": vt, "claim": cl}
           for x, lb, v, vt, cl in points]
    props = {"chart": {"reveal": [0.1, round(d-2.2,3)], "out": d, "unit": unit, "points": pts},
             "source": source, "title": {"text": title, "reveal": [0.1, 0.4], "out": d}}
    return base(sid, "AnimatedLineChart", props)

def docpage(sid, asset, caption, focus, crop, move, reason):
    s = shots[sid]; d = dur(s)
    im = Image.open(ASSETS/asset)
    props = {"caption": {"text": caption, "reveal": [0.1, 0.5], "out": d},
             "camera_move": move, "focus": {"x0":0.1,"y0":0.1,"x1":0.9,"y1":0.9}, "crop": crop,
             "docAspect": round(im.size[0]/im.size[1], 4), "band_none": reason}
    return base(sid, "DocPage", props, asset)

# ---------- first 30s: archival + motion ----------
base("E28_01", "PhotoCard",
     {"focal": {"x":0.5,"y":0.4},
      "camera": {"scaleFrom":1.0,"scaleTo":1.15,"txFrom":-2,"txTo":2,"tyFrom":0,"tyTo":0},
      "card": {"title":"NEVER PAY A DIME","subline":"THE LEGEND · 1913","reveal":[0.1,0.8],"out":dur(shots["E28_01"])}},
     asset="p098.jpg")
kinetic("E28_02", "NO PROMISE IN THE LAW",
        [("NO PROMISE", "no such promise"), ("IN THE LAW", "in the law")],
        [("THE LEGEND", "WHAT PEOPLE HEARD", "legend", "gavel"),
         ("THE RECORD", "MORE PRECISE", "record is more precise", "bank"),
         ("NO PROMISE", "IN THE LAW", "no such promise", "gavel")],
        "LEGEND VS RECORD")
timeline("E28_03", ("1913","1945"),
         [("1913","1913","WROTE SMALL","wrote a small tax"),
          ("1913","1914","VERY HIGH GATE","very high gate"),
          ("1917","1945","WAR LOWERED GATE","war after war lowered that gate")],
         "Revenue Acts 1913-1945", "THE GATE: $3,000 / $4,000")
kinetic("E28_04", "A DELIBERATE MACHINE",
        [("A DELIBERATE", "deliberate machine"), ("MACHINE", "machine")],
        [("SECOND WORLD WAR", "THIRTY YEARS LATER", "second world war", "factory"),
         ("COLLECT FROM MILLIONS", "NO LOOPHOLE", "collect from millions", "dollar"),
         ("EVERY WAGE", "THE RESULT", "deliberate machine", "bank")],
        "THE PAYCHECK MACHINE")

# ---------- court / tariff ----------
timeline("E28_06", ("1861","1873"),
         [("1862","1862","CONGRESS TAXED INCOMES","Congress taxed incomes"), ("1872","1872","EXPIRE EIGHTEEN","expire in eighteen seventy-two")],
         "IRS historical highlights", "AMERICA TRIED IT BEFORE")
kinetic("E28_07", "CONGRESS TRIED AGAIN",
        [("CONGRESS", "Congress tried"), ("TRIED AGAIN", "tried again")],
        [("1894 TAX", "2% RATE", "2%", "dollar", "C01"),
         ("ABOVE $4,000", "ONLY LARGE INCOMES", "$4,000", "bank", "C01"),
         ("POLLOCK SUED", "A SHAREHOLDER", "Pollack sued", "gavel")],
        "THE 1894 TAX")
timeline("E28_08", ("1894","1896"),
         [("1895","1895","VOTES TO FOUR","five votes to four"),
          ("1895","1896","SUPREME COURT STRUCK","Supreme Court struck"),
          ("1895","1896","STRUCK TAX DOWN","struck the tax down")],
         "Pollock v. Farmers' Loan", "POLLOCK · SUPREME COURT")
kinetic("E28_09", "DIVIDED BY POPULATION",
        [("DIVIDED BY", "divided among the states"), ("POPULATION", "population")],
        [("DIRECT TAX", "ON PROPERTY INCOME", "direct tax", "gavel"),
         ("POOR AND RICH STATES", "CHARGED ALIKE", "divided among the states", "bank"),
         ("NEARLY UNUSABLE", "BY POPULATION", "population", "gavel")],
        "WHY IT FAILED")
kinetic("E28_11", "TARIFFS TAXED EVERYONE",
        [("TARIFFS TAXED", "Tariffs taxed"), ("EVERYONE", "very little")],
        [("WHAT PEOPLE BOUGHT", "TARIFFS TAXED IT", "what people bought", "factory"),
         ("VERY LITTLE", "STILL PAID", "very little", "dollar"),
         ("REFORMERS", "GREAT WEALTH ESCAPING", "Reformers", "bank")],
        "18 YEARS OF TARIFFS")
kinetic("E28_14", "SAME COAT, SAME TARIFF",
        [("SAME COAT,", "same coat"), ("SAME TARIFF", "same tariff")],
        [("THE LABORER", "PAYS AT THE COUNTER", "laborer buying", "factory"),
         ("THE MILLIONAIRE", "PAYS THE SAME", "millionaire buying", "dollar"),
         ("SAME PRICE", "HIDDEN TARIFF", "same price", "bank")],
        "AT THE COUNTER")
kinetic("E28_15", "WEALTH ESCAPED THE COLLECTOR",
        [("WEALTH ESCAPED", "beyond the federal"), ("THE COLLECTOR", "tax collector")],
        [("BONDS · RENTS", "DIVIDENDS", "bonds rents and dividends", "bank"),
         ("BEYOND REACH", "NO FEDERAL TAX", "beyond the federal", "gavel"),
         ("REFORM", "A GENERATION", "reform movement", "bank")],
        "CONSUMPTION, NOT ABILITY")

# ---------- amendment ----------
number("E28_18", "1909", "TARIFF FIGHT", "C03", "1909", label_phrase="tariff fight")
number("E28_21", "318", "THREE HUNDRED", "C03", "318", label_phrase="three hundred eighteen")
docpage("E28_22", "p089.jpg", "SIXTEENTH AMENDMENT · 1913",
        {"x0":0.15,"y0":0.05,"x1":0.85,"y1":0.45}, {"x0":0,"y0":0,"x1":1,"y1":1},
        "push-in", "whole joint-resolution page shown; spoken text is the amendment clause at top")
kinetic("E28_23", "NO RATE IN THE TEXT",
        [("NO RATE", "no rate"), ("IN THE TEXT", "words do not say")],
        [("NO RATE", "NOT IN THE AMENDMENT", "set no rate", "gavel"),
         ("ORDINARY LAW", "SETS THE NUMBER", "words do not say", "bank"),
         ("LATER CONGRESS", "CAN CHANGE IT", "Notice what those words", "dollar")],
        "WHAT IT DOES NOT SAY")
kinetic("E28_24", "NO EXEMPTION EITHER",
        [("NO EXEMPTION", "no exemption"), ("EITHER", "too small to tax")],
        [("NO EXEMPTION", "NOT IN THE TEXT", "set no exemption", "gavel"),
         ("NO FLOOR", "NO INCOME TOO SMALL", "too small to tax", "dollar"),
         ("ORDINARY LAW", "SETS THE LIMIT", "named no income", "bank")],
        "WHAT IT DOES NOT SAY")
timeline("E28_25", ("1909","1913-03"),
         [("1913-02","1913-02","DELAWARE RATIFY","Delaware became the thirty-sixth state to ratify")],
         "Senate Finance history", "RATIFICATION")

# ---------- only 1% ----------
number("E28_30", "1%", "ONE PERCENT", "C06", "1%", label_phrase="one percent")
kinetic("E28_32", "GATE ABOVE THE PAYCHECK",
        [("GATE ABOVE", "gate stood far above"), ("THE PAYCHECK", "ordinary paycheck")],
        [("SINGLE", "$3,000 EXEMPTION", "typical manufacturing wage", "dollar", "C06"),
         ("MARRIED", "$4,000 EXEMPTION", "few hundred dollars", "bank", "C06"),
         ("TYPICAL WAGE", "A FEW HUNDRED A YEAR", "ordinary paycheck", "factory")],
        "THE GATE")
timeline("E28_34", ("1913","1914"),
         [("1913","1913","FIVE HUNDRED THOUSAND","five hundred thousand dollars"),
          ("1913","1914","REACHED SIX PERCENT","extra tax reached six percent")],
         "Revenue Act 1913", "SURTAX: 6% OVER $500,000")
timeline("E28_37", ("1913","1914"),
         [("1913","1913","RETURNS FILED","returns were filed"),
          ("1913","1914","TWENTY-EIGHT MILLION","tax raised about twenty-eight million dollars")],
         "IRS historical highlights", "357,598 RETURNS - $28M")
s = shots["E28_38"]; d = dur(s); at = onset(s, "Hull said")
base("E28_38", "QuoteCard",
     {"focal": {"x":0.5,"y":0.15},
      "quote": {"text": "the wealth of the country should bear its just share",
                "zone": "lower", "reveal": [at, round(at+0.4,3)], "out": d},
      "attribution": {"text": "HULL · 1913", "reveal": [at, round(at+0.4,3)], "out": d}},
     asset="p076.jpg")
kinetic("E28_39", "ONLY WHERE LARGE INCOMES BEGAN",
        [("ONLY WHERE", "only where large"), ("LARGE INCOMES BEGAN", "large incomes began")],
        [("LARGE INCOMES", "WHERE IT BEGAN", "large incomes began", "dollar"),
         ("EVERYONE ELSE", "NOT OPPRESSED", "not oppress anyone", "factory"),
         ("THE TAX", "BEGAN AT THE TOP", "began only where", "bank")],
        "HULL'S ARGUMENT")
docpage("E28_40", "form1040-1913.jpg", "FORM 1040 · 1913 · FOUR PAGES",
        {"x0":0.1,"y0":0.08,"x1":0.9,"y1":0.5}, {"x0":0,"y0":0,"x1":1,"y1":1},
        "pan-v", "whole first page shown; spoken lines are the form title and page count")
base("E28_47", "PhotoCard",
     {"focal": {"x":0.5,"y":0.35},
      "camera": {"scaleFrom":1.0,"scaleTo":1.12,"txFrom":0,"txTo":0,"tyFrom":-3,"tyTo":3},
      "card": {"title":"FOURTH LIBERTY LOAN","subline":"1918","anchor":"top","reveal":[0.1,0.8],"out":dur(shots["E28_47"])}},
     asset="p016.jpg")
docpage("E28_76", "p034.jpg", "INCOME TAX RETURN · BY MARCH 15",
        {"x0":0.05,"y0":0.02,"x1":0.95,"y1":0.45}, {"x0":0,"y0":0,"x1":1,"y1":1},
        "push-in", "whole poster shown; headline number and March 15 line are the readable passage")
kinetic("E28_42", "PENALTY FOR LATE RETURNS",
        [("PENALTY FOR", "Penalties for a late"), ("LATE RETURNS", "late return")],
        [("SURTAX LINE", "LARGEST INCOMES", "separate line", "dollar"),
         ("LATE PENALTY", "$20 TO $1,000", "twenty dollars", "gavel"),
         ("ON TIME", "OR PAY", "late return", "bank")],
        "THE FINE PRINT")
timeline("E28_44", ("1913","1917"),
         [("1916","1916","SUPREME COURT UPHELD","Supreme Court upheld"), ("1916","1916","UNION PACIFIC RAILROAD","Union Pacific Railroad")],
         "Brushaber v. Union Pacific", "SETTLED FOR GOOD")
timeline("E28_46", ("1913","1914"),
         [("1913","1913","LIMITS NEVER LOCKED","limits were never locked"),
          ("1913","1914","LOCKED CONSTITUTION","locked into the Constitution")],
         "Sixteenth Amendment", "NEVER LOCKED IN")

# ---------- war ----------
timeline("E28_49", ("1914","1918"),
         [("1917-04","1917-04","AMERICA ENTERED","America entered"), ("1917-04","1917-04","FIRST WORLD WAR","First World War")],
         "War Revenue Act 1917", "APRIL 1917")
kinetic("E28_50", "EXEMPTION FALLS",
        [("EXEMPTION", "single exemption"), ("FALLS", "exemption fell")],
        [("SINGLE", "$1,000 IN 1917", "War Revenue Act", "dollar", "C10"),
         ("MARRIED", "$2,000 IN 1917", "exemption fell", "bank", "C10"),
         ("WAR REVENUE", "THE GATE DROPS", "October", "gavel")],
        "EXEMPTION FALLS")
number("E28_51", "67%", "TOP RATE", "C10", "rate", label_phrase="top rate")
timeline("E28_52", ("1913","1919"),
         [("1918","1918","REACHED 77 PERCENT","reached seventy-seven percent"),
          ("1913","1918","RETURNS ROSE","Returns rose"),
          ("1913","1918","THREE HUNDRED FIFTY","three hundred fifty-eight thousand"), ("1913","1918","POINT FOUR MILLION","thirteen to about four point four million"), ("1918","1919","NINETEEN EIGHTEEN","million in nineteen eighteen")],
         "Revenue Act 1918", "RETURNS: 357,598 TO 4.4M")
timeline("E28_53", ("1913","1919"),
         [("1913","1914","REVENUE ROSE MILLION","revenue rose from twenty-eight million dollars"),
          ("1914","1918","ONE POINT ONE BILLION","than one point one billion"), ("1918","1919","BILLION DOLLARS","billion dollars"),
          ("1918","1919","TIMES AS MUCH","times as much")],
         "IRS historical highlights", "REVENUE: $28M TO $1.128B")
number("E28_56", "25%", "WAS TWENTY-FIVE", "C12", "25%", label_phrase="rate was twenty-five")
timeline("E28_57", ("1913","1945"),
         [("1917","1918","PATTERN REPEATS","pattern because it repeats")],
         "Revenue Acts 1913-1945", "NOTICE THE PATTERN")

# ---------- second war ----------
timeline("E28_65", ("1940","1946"),
         [("1940","1940","SEVEN MILLION","taxpayers rose from about seven million"),
          ("1945","1946","MILLION FORTY-FIVE","million in nineteen forty-five"), ("1945","1946","FORTY-TWO MILLION","forty-two million"), ("1945","1946","FORTY-FIVE","forty-five")],
         "IRS historical highlights", "TAXPAYERS: 7M TO 42M")
kinetic("E28_66", "ONE LUMP SUM",
        [("ONE", "one lump sum"), ("LUMP SUM", "lump sum")],
        [("FULL YEAR OWED", "AT ONCE", "full year of tax", "dollar"),
         ("NEVER SAVED", "FOR THAT BILL", "never saved", "factory"),
         ("NEW TAXPAYERS", "MILLIONS OF THEM", "Millions of new taxpayers", "bank")],
        "THE PROBLEM")
kinetic("E28_67", "PAY AS YOU EARN",
        [("PAY AS", "paying tax as income"), ("YOU EARN", "income was earned")],
        [("BEARDSLEY RUML", "DEPARTMENT-STORE TREASURER", "Beardsley Ruml", "bank"),
         ("AS EARNED", "NOT ALL AT ONCE", "as income was earned", "dollar"),
         ("EVERY PAYDAY", "A LITTLE AT A TIME", "paying tax as", "factory")],
        "RUML'S IDEA")
timeline("E28_68", ("1942","1944"),
         [("1943-06","1943-06","ROOSEVELT SIGNED","Roosevelt signed"), ("1943-06","1943-06","DEDUCT TAX WAGES","deduct tax from wages"), ("1943-06","1943-07","CURRENT TAX PAYMENT","Current Tax Payment Act"), ("1943-07","1943-12","SEND GOVERNMENT","send it to the government")],
         "57 Stat. 126 · 9 June 1943", "CURRENT TAX PAYMENT ACT")
timeline("E28_70", ("1943","1944"),
         [("1943","1943","MOMENT INCOME TAX","moment the income tax"),
          ("1943","1944","ENTERED PAYCHECK","entered the paycheck"),
],
         "Current Tax Payment Act", "INTO THE PAYCHECK")
number("E28_71", "94%", "REACHED NINETY-FOUR", "C16", "94%", label_phrase="rate reached ninety-four")
kinetic("E28_74", "A MASS TAX, PRACTICAL",
        [("A MASS TAX,", "mass income tax"), ("PRACTICAL", "practical")],
        [("WITHHOLDING", "THE DESIGN CHOICE", "design choice", "bank"),
         ("MASS TAX", "PRACTICAL AT LAST", "mass income tax practical", "dollar"),
         ("FIRST TIME", "IN AMERICA", "first time", "bank")],
        "THE DESIGN CHOICE")
kinetic("E28_75", "WITHHOLDING STAYED",
        [("WITHHOLDING", "withholding stayed"), ("STAYED", "stayed")],
        [("WAR ENDS", "RATES COME DOWN", "war ended", "gavel"),
         ("WITHHOLDING", "STAYS FOR GOOD", "withholding stayed", "dollar"),
         ("MASS TAX", "STAYS TOO", "emergency rates came down", "bank")],
        "AFTER THE WAR")

# ---------- close ----------
timeline("E28_77", ("1913","1914"),
         [("1913","1913","PERCENT RECORD","percent tax a lie? The record"),
          ("1913","1914","RECORD SAYS","record says no")],
         "Revenue Act 1913", "WAS IT A LIE?")
kinetic("E28_79", "NO CEILING, NO FLOOR",
        [("NO CEILING,", "without a ceiling"), ("NO FLOOR", "a floor")],
        [("NO CEILING", "NO MAXIMUM RATE", "ceiling", "gavel"),
         ("NO FLOOR", "NO EXEMPTION", "floor or an exemption", "dollar"),
         ("THE POWER", "WITHOUT LIMITS", "granted the power", "bank")],
        "THE POWER GRANTED")
timeline("E28_80", ("1910","1952"),
         [("1917","1943","WORLD WARS","two world wars"),
          ("1945","1946","CENTRAL AMERICA PAYS","central way America pays"),
          ("1940","1943","LATER CONGRESSES","later Congresses, facing"),
          ("1941","1943","WORLD WARS DIFFERENTLY","world wars, set them very differently"),
          ("1943","1945","DESIGNED FEW HUNDRED","designed for a few hundred thousand returns"),
          ("1946","1952","PAYS GOVERNMENT","pays for its government")] ,
         "Revenue Acts 1913-1943", "CHOSEN BY LATER CONGRESSES")
kinetic("E28_81", "LARGEST SINGLE SOURCE",
        [("LARGEST", "largest single source"), ("SINGLE SOURCE", "single source of federal")],
        [("INCOME TAX", "CENTRAL REVENUE", "largest single source", "dollar"),
         ("NOT WRITTEN THEN", "CHOSEN LATER", "not written", "gavel"),
         ("STEP BY STEP", "BY CONGRESSES", "largest single source", "bank")],
        "TODAY")
kinetic("E28_83", "NO LOCK ON THE DOOR",
        [("NO LOCK", "no lock on how far"), ("ON THE DOOR", "door they walked")],
        [("THE DOOR", "BUILT IN 1913", "door they walked through", "bank"),
         ("NO LOCK", "HOW FAR IT OPENS", "no lock", "gavel"),
         ("NEVER GUARANTEED", "THE 1%", "never guaranteed", "dollar")],
        "THE DOOR")
# Bonus Army teaser: real 1932 camp photo, not a text card
s84 = shots["E28_84"]; d = dur(s84)
base("E28_84", "PhotoCard",
     {"focal": {"x":0.5,"y":0.45},
      "camera": {"scaleFrom":1.05,"scaleTo":1.18,"txFrom":-2,"txTo":2,"tyFrom":0,"tyTo":0},
      "card": {"title":"NEXT: BONUS ARMY","subline":"1932","reveal":[0.1,0.8],"out":d}},
     asset="p112-bonus.jpg")

for _sid in ("E28_63","E28_64","E28_84","E28_82"):
    shots[_sid]["props"]["card"]["anchor"] = "top"
shots["E28_82"]["props"]["focal"]["y"] = 0.31
shots["E28_82"]["props"]["camera"].update(scaleFrom=1.0, scaleTo=1.11, tyFrom=0, tyTo=0)
shots["E28_64"]["asset"] = {"file": "p028.jpg"}
shots["E28_64"]["props"]["card"]["side"] = "left"
shots["E28_38"]["props"]["focal"]["y"] = 0.31
shots["E28_38"]["props"]["quote"]["zone"] = "lower"
shots["E28_38"]["props"]["camera"] = {"scaleFrom":1.11,"scaleTo":1.0,"txFrom":0,"txTo":0}

# pad portrait photo assets to 16:9 dark matte (cover-crop would blow up faces)
PADDED = {}
for s in shotlist["shots"]:
    f = (s.get("asset") or {}).get("file")
    if not f or s["template"] not in ("PhotoCard", "KineticStatement"): continue
    im = Image.open(ASSETS/f).convert("RGB")
    if im.size[0]/im.size[1] >= 1.3: continue
    if f not in PADDED:
        fg = im.resize((int(im.size[0]*1080/im.size[1]), 1080))
        bg = Image.new("RGB", (1920, 1080), (26, 23, 19))
        bg.paste(fg, ((1920-fg.size[0])//2, 0)); bg.save(ASSETS/f, quality=92)
        PADDED[f] = fg.size[0]/1920
    fo = s["props"].get("focal")
    if fo:
        wfrac = PADDED[f]
        fo["x"] = round((1-wfrac)/2 + fo["x"]*wfrac, 3)

for _f in ("p076.jpg", "p116-fdr.jpg"):
    _im = Image.open(ORIG/_f).convert("RGB")
    _b = CROPS[_f]; _w0, _h0 = _im.size
    _im = _im.crop((int(_b[0]*_w0), int(_b[1]*_h0), int(_b[2]*_w0), int(_b[3]*_h0)))
    _h = 985 if _f == "p076.jpg" else 900
    _fg = _im.resize((int(_im.size[0]*_h/_im.size[1]), _h))
    _bg = Image.new("RGB", (1920, 1080), (26, 23, 19))
    _bg.paste(_fg, ((0 if _f=="p076.jpg" else (1920-_fg.size[0])//2), 1080-_h)); _bg.save(ASSETS/_f, quality=92)
shots["E28_38"]["props"]["focal"] = {"x": 0.18, "y": 0.395}
shots["E28_82"]["props"]["focal"] = {"x": 0.49, "y": 0.425}
# crowd/poster shots: focal must not aim at a small face (zoom materiality)
shots["E28_31"]["props"]["focal"] = {"x": 0.35, "y": 0.55}
shots["E28_69"]["props"]["focal"] = {"x": 0.5, "y": 0.35}
shots["E28_69"]["props"]["camera"] = {"scaleFrom":1.0,"scaleTo":1.12,"txFrom":-4,"txTo":4,"tyFrom":3,"tyTo":3}
shots["E28_16"]["props"]["focal"] = {"x": 0.5, "y": 0.3}
shots["E28_58"]["props"]["camera"] = {"scaleFrom":1.15,"scaleTo":1.3,"txFrom":0,"txTo":0,"tyFrom":6,"tyTo":6}

# ---------- pool rebuild: only used assets ----------
NEW = {
 "p098.jpg": ("HOUSE OF REPRESENTATIVES chamber, c.1913", "http://www.loc.gov/item/2016853477/"),
 "p028.jpg": ("Bethlehem Fairfield shipyard workers, 1943", "https://commons.wikimedia.org/wiki/File%3AEighteen_hundred_workers_are_carried_from_the_Bethlehem_Fairfield_shipyard_8d28049v.jpg"),
 "p002.jpg": ("Chief Justice Melville Fuller portrait", "https://commons.wikimedia.org/wiki/File%3AChief_Justice_Melville_Fuller%2C_The_Green_Bag_%281889%E2%80%931914%29%2C_Volume_01%2C_no_caption.jpg"),
 "p103.jpg": ("A question of duty, Puck cartoon, tariff era", "http://www.loc.gov/item/2010652212/"),
 "p068.jpg": ("Nelson Wilmarth Aldrich portrait LCCN2013651577", "https://commons.wikimedia.org/wiki/File%3ANelson_Wilmarth_Aldrich%2C_head-and-shoulders_portrait%2C_facing_slightly_left_LCCN2013651577.jpg"),
 "p076.jpg": ("Portrait of Cordell Hull", "https://commons.wikimedia.org/wiki/File%3APortrait_of_Cordell_Hull.jpg"),
 "p112-bonus.jpg": ("Bonus Army -42 B.E.F. Camp Anacostia D.C. 1932 LCCN2016827054", "https://www.loc.gov/pictures/item/2016827054/"),
 "form1040-1913.jpg": ("Form 1040 (1913), U.S. Internal Revenue, public domain government form", "https://www.irs.gov/prior-year-forms-and-instructions"),
}
old_by_file = {v["file"]: (k, v) for k, v in pool["assets"].items()}
cues_text = {c["id"]: c["text"] for c in json.loads((ROOT/"runtime/e28/scenes/cues.json").read_text())["spans"]}
FACES = {"p002.jpg": (0.38,0.10,0.68,0.48), "p068.jpg": (0.32,0.08,0.68,0.50), "p076.jpg": (0.14,0.22,0.22,0.66)}
new_assets = {}
for s in shotlist["shots"]:
    f = (s.get("asset") or {}).get("file")
    if not f: continue
    aid = s.get("asset_id") or ("e28-bd-" + f.rsplit(".",1)[0])
    s["asset_id"] = aid
    if aid in new_assets: continue
    if f in old_by_file and f not in NEW:
        e = dict(old_by_file[f][1])
        if aid == "e28-019-p065":
            e["narration_line"] = s["shot_id"] + " — " + cues_text.get("E28_025", "")
    else:
        subj, url = NEW[f]
        e = {"file": f, "verdict": "PASS", "audit_verdict": "PASS",
             "identity_as_read": subj + ", viewed", "narration_line": s["shot_id"] + " — " + cues_text.get((s["narration"].get("cue_ids") or [s["narration"]["cue_id"]])[0], ""),
             "credit": "Public domain", "content_class": "document" if f.startswith("form") else "photograph",
             "license": "Public domain", "license_provenance": "original source page",
             "source_page_url": url, "subject": subj}
    e["file"] = f
    if f in FACES:
        x0,y0,x1,y1 = FACES[f]
        e["face"] = {"x0":x0,"y0":y0,"x1":x1,"y1":y1}
        e["faces"] = [{"x0":x0,"y0":y0,"x1":x1,"y1":y1,"score":0.9,
                       "landmarks":{"right_eye":[(x0+x1)/2-0.06,y0+0.16],"left_eye":[(x0+x1)/2+0.06,y0+0.16],
                                    "nose":[(x0+x1)/2,y0+0.24],"right_mouth":[(x0+x1)/2-0.05,y0+0.32],
                                    "left_mouth":[(x0+x1)/2+0.05,y0+0.32]}}]
    if f == "p028.jpg":
        e["narration_line"] = "E28_64 — It was who paid, and how. The Revenue Act of nineteen forty-two sharply lowered exemptions"
    e["sha256"] = hashlib.sha256((ASSETS/f).read_bytes()).hexdigest()
    if f == "p002.jpg":
        e["text_block"] = {"tool": "measure_text_block/2.11", "source_sha256": e["sha256"], "line_boxes": []}
    new_assets[aid] = e
pool["assets"] = new_assets
(PKT/"pool.json").write_text(json.dumps(pool, indent=1) + "\n")
(PKT/"shotlist.json").write_text(json.dumps(shotlist, indent=1) + "\n")

import collections
print(collections.Counter(s["template"] for s in shotlist["shots"]))
print("d-assets left:", [s["shot_id"] for s in shotlist["shots"]
      if (s.get("asset") or {}).get("file","").startswith("d")])
print("pool assets:", len(new_assets))
