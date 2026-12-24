# Episode 26 Marshall Plan spec: cues E26_001..102 exactly once + 6.5s EndCard hold.
# Owner content rules: every on-screen number carries a unit
# (value core + unit-first label revealing with the number;
# validator scale table has no T/TRILLION suffix, so the unit
# lives in the label, e.g. $33.08 / TRILLION DOLLARS · ...); DocPage crops are the
# readable passage itself (never signature/empty bottom); DocPage moves cycle
# push-in/pull-out/pan-v/pan-h/pan-zoom with no adjacent repeat; photo cameras
# alternate push-in/pull-out/pan-left/pan-right; NumberCards count only between
# two real spoken values.
# Helpers adapted from E22 spec.py (proven toolchain route).
# Text headline/number/name/question only; numbers reveal on
# spoken value; no count from fabricated zero; QuoteCard
# verbatim fragments only (quotes-plan.json).
import json
from pathlib import Path
_HERE=Path(__file__).resolve().parent
_FOCALS=json.loads((_HERE/"focals.json").read_text()) if (_HERE/"focals.json").exists() else {}
A=json.loads((_HERE/"pool-asset-assignment.json").read_text())
def focal_for(asset):
    return _FOCALS.get(asset,{"x":0.50,"y":0.40})
GENTLE={"scaleFrom":1.0,"scaleTo":1.13,"txFrom":-1.0,"txTo":1.0}
DISSOLVE={"kind":"dissolve","dur_s":0.2}
def build_spec(H):
    W_at = H.W_at

    def reveal(cue, word, s, dur, span=0.45):
        at = round(min(max(W_at(cue, word, s), 0.0), max(dur - 0.05, 0.0)), 3)
        return [at, round(min(dur, at + span), 3)]

    def bound(cue, anchor, s, dur):
        # Full mechanism binding (E21): cue+anchor+onset+reveal.
        at = round(W_at(cue, anchor.split()[0], s), 3)
        return {"cue": cue, "anchor": anchor, "anchor_onset_s": at,
                "sync": {"cue": cue, "word": anchor.split()[0],
                         "onset_s": at},
                "reveal": [at, round(min(dur, at + 0.7), 3)]}

    def PF(sid, caption, cue, word, transition=None,
           camera=None, focal=None):
        def f(s, e):
            dur = round(e - s, 3)
            props = {"focal": focal or focal_for(A[sid]),
                         "camera": camera or GENTLE}
            if caption:
                # Dissolve-in: caption reveals after the
                # 0.3 s transition window (layout
                # TRANSITION-OVERLAP).
                rev = [0.5, 0.9] if transition else [0.1, 0.5]
                props["caption"] = {"text": caption,
                                    "reveal": rev,
                                    "out": dur}
            r = {"template": "PhotoFull", "asset": A[sid], "props": props}
            if transition:
                r["transition_in"] = transition
            return r
        return f

    def PC(sid, title, subline, cue, word, claim=None,
           focal=None, camera=None, reveal_s=0.7, anchor=None,
           value_text=None, transition=None, out_trim=0.0):
        def f(s, e):
            dur = round(e - s, 3)
            at = 0.35 if transition else 0.1
            if claim:
                at = round(min(max(W_at(cue, word, s, after_idx=0), 0.1), max(dur - 0.5, 0.1)), 3)
            r = H.pc(A[sid], title, subline, s, e, title_at=at)
            r["props"]["card"]["reveal"] = [at, round(min(dur, at + reveal_s), 3)]
            if out_trim: r["props"]["card"]["out"] = round(dur - out_trim, 3)
            r["props"]["focal"] = focal or focal_for(A[sid])
            r["props"]["camera"] = camera or GENTLE
            if anchor:
                r["props"]["card"]["anchor"] = anchor
            if claim:
                r["props"]["card"]["claim"] = claim
            if value_text:
                r["props"]["card"]["valueText"] = value_text
                if value_text.upper().startswith("UNDER"):
                    r["props"]["card"]["label"] = "UNDER"
            if transition:
                r["transition_in"] = transition
            return r
        return f

    def DP(sid, caption, cue, word, passage=None, band_none=None,
           move=None, crop=None, focus=None, transition=None, out_trim=0.0):
        if move is None:
            move = "push-in"
        # DocPage caption = the document's own name only.
        # passage=[first,last] measured line indices (builder
        # derives the band via measure_text_block --passage;
        # never authored geometry). band_none names why no
        # printed line is banded (certificate/handwriting/
        # own-graphic table shown whole).
        def f(s, e):
            dur = round(e - s, 3)
            r = {"template": "DocPage", "asset": A[sid],
                 "props": {"caption": {
                     "text": caption,
                     "reveal": [0.35, 0.75] if transition else [0.1, 0.5],
                     "out": round(dur-out_trim,3)},
                     "camera_move": move}}
            if transition:
                r["transition_in"] = transition
            if focus:
                r["props"]["focus"] = focus
            elif not passage:
                # centred push-in focus (validator centre rule)
                r["props"]["focus"] = {"x0": 0.15, "y0": 0.25,
                                       "x1": 0.85, "y1": 0.75}
            if crop:
                r["props"]["crop"] = crop
            if passage:
                r["props_extra_passage"] = {"lines": list(passage)}
            elif band_none:
                r["props_extra_band_none"] = band_none
            return r
        return f

    def KS(sid, text, groups, zone="lower", claim=None, transition=None, focal=None, camera=None, offsets=None, out_trim=0.0):
        # groups: [(group_text, cue, spoken_word)] — each
        # headline group lands on its spoken word.
        def f(s, e):
            r = H.ks_groups(text, groups, A.get(sid), s, e, zone=zone)
            r["props"]["statement"]["headline"] = True
            if out_trim: r["props"]["statement"]["out"] = round(e-s-out_trim,3)
            if claim: r["props"]["statement"]["claim"] = claim
            r["props"]["focal"] = focal or focal_for(A.get(sid))
            r["props"]["camera"] = camera or {"scaleFrom": 1.0,
                                    "scaleTo": 1.05,
                                    "txFrom": -0.5, "txTo": 0.5}
            if offsets:
                for g,o in zip(r["props"]["statement"]["groups"],offsets):
                    g["at"] = round(g["at"]+o,3)
            if transition:
                r["transition_in"] = transition
                r["props"]["statement"]["reveal"] = [transition["dur_s"] + 0.25, transition["dur_s"] + 0.5]
                for g in r["props"]["statement"]["groups"]:
                    g["at"] = round(max(g["at"], transition["dur_s"] + 0.25), 3)
            return r
        return f

    def NC(sid, value_text, label, claim, cue, word,
           count_from=None, label_word=None, focal=None, after_idx=-1, label_after_idx=-1, motion=True, transition=None, voff=0.0, loff=0.0, out_trim=0.0, ty=0.0, vspan=0.45, tx=0.0):
        # NumberCard2: final value reveals exactly when
        # spoken. count_from=(cue, word, value, text) counts
        # only between that real earlier value and the final.
        def f(s, e):
            dur = round(e - s, 3)
            at = round(min(max(W_at(cue, word, s, after_idx=after_idx)+voff,0.0),max(dur-0.05,0.0)),3)
            value = {"text": value_text, "claim": claim,
                     "reveal": [at, round(min(dur, at + vspan), 3)],
                     "out": round(dur-out_trim,3), "sync": {"cue": cue, "word": word}}
            if count_from:
                c0, w0, v0, _t0 = count_from
                a0 = reveal(c0, w0, s, dur)[0]
                value["count"] = True
                value["anchors"] = [
                    {"at": a0, "value": v0,
                     "sync": {"cue": c0, "word": w0}},
                    {"at": at, "value": _num(value_text),
                     "sync": {"cue": cue, "word": word}}]
            r = {"template": "NumberCard2", "asset": A.get(sid),
                    "props": {"value": value,
                              "label": {"text": label,
                                        "reveal": (lambda a:[a,round(min(dur,a+0.45),3)])(round(min(max(W_at(label_word[0],label_word[1],s,after_idx=label_after_idx)+loff,0.0),max(dur-0.05,0.0)),3)) if label_word else value["reveal"],
                                        "out": round(dur-out_trim,3)},
                              "focal": focal or focal_for(A.get(sid)),
                              "camera": {"scaleFrom": 1.0,
                                         "scaleTo": 1.13 if motion else 1.0,
                                         "txFrom": (-1.0 + tx) if motion else tx,
                                         "txTo": (1.0 + tx) if motion else tx,
                                         "tyFrom": ty, "tyTo": ty},
                              **({"camera_path": {"keys": [
                                  {"at": 0, "scale": 1.0, "x": 0, "y": 0},
                                  {"at": dur, "scale": 1.13, "x": 1, "y": 0}]}} if motion else {})}}
            if transition:
                r["transition_in"] = transition
                lab = r["props"]["label"]
                if lab["reveal"][0] < 0.35:
                    lab["reveal"] = [0.35, round(min(dur, 0.8), 3)]
            return r
        return f

    def _num(text):
        import re
        m = re.search(r"[\d,]+(?:\.\d+)?", text)
        return float(m.group(0).replace(",", "")) if m else 0

    def CHART(tpl, sid, title, source, chart_fn,
              transition=None):
        def f(s, e):
            dur = round(e - s, 3)
            r = H.chart(tpl, A.get(sid),
                        {"chart": chart_fn(s, dur)},
                        title, source, s, e)
            if transition:
                r["transition_in"] = transition
            return r
        return f

    def timeline(sid, title, source, axis, events, milestones=None):
        def chart_fn(s, dur):
            def _b(ev):
                ev = dict(ev)
                cue, anchor = ev.pop("cue"), ev.pop("anchor")
                at = round(max(0.0, W_at(cue, anchor.split()[0], s)) + ev.pop("reveal_offset", 0), 3)
                ev.update({"cue": cue, "anchor": anchor,
                           "anchor_onset_s": at,
                           "sync": {"cue": cue,
                                    "word": anchor.split()[0],
                                    "onset_s": at},
                           "reveal": [at, round(min(dur, at + 0.7), 3)]})
                return ev
            c = {"axis": axis, "reveal": [0.1, min(3.0, dur)],
                 "out": dur, "events": [_b(e) for e in events]}
            if milestones:
                c["milestones"] = [_b(m) for m in milestones]
            return c
        return CHART("TimelineChart2", sid, title, source, chart_fn)

    def MAP(sid, label, cue, word, points, camera=None,
            path_reveal_s=2.0):
        def f(s, e):
            dur = round(e - s, 3)
            at = 0.1
            props = {"path": {"points": points},
                    "pathWindow": {"reveal": [0.05, min(dur, path_reveal_s)],
                                   "out": dur}}
            if camera:
                props["camera"] = camera
            if label:
                props["label"] = {
                    "text": label,
                    "reveal": [at, round(min(dur, at + 0.4), 3)],
                    "out": dur}
            return {"template": "MapShot", "asset": A[sid],
                    "props": props}
        return f
    def QC(sid, text, attribution, cue, word, out_trim=0.0):
        def f(s,e):
            dur=round(e-s,3)
            return {"template":"QuoteCard","asset":A[sid],"props":{
                "focal":focal_for(A[sid]),"camera":GENTLE,
                "quote":{"text":text,"zone":"lower","reveal":reveal(cue,word,s,dur,0.4),"out":round(dur-out_trim,3)},
                "attribution":{"text":attribution,"reveal":reveal(cue,word,s,dur,0.4),"out":round(dur-out_trim,3)}}}
        return f
    def UG(sid,title,source,total,highlighted,count_text,claim):
        return CHART("UnitGrid2",sid,title,source,lambda s,dur:{
            "total":total,"highlighted":highlighted,"countText":count_text,
            "claim":claim,"reveal":[0.1,min(3.0,dur)],"out":dur})
    def DONUT(sid,title,source,segments,total,highlight):
        return CHART("ShareDonut2",sid,title,source,lambda s,dur:{
            "segments":segments,"total":total,"highlight":highlight,
            "reveal":[0.1,min(3.0,dur)],"out":dur})


    STILL={"scaleFrom":1.0,"scaleTo":1.02,"txFrom":0.0,"txTo":0.0}
    PULL={"scaleFrom":1.13,"scaleTo":1.0,"txFrom":1.0,"txTo":-1.0}
    PANL={"scaleFrom":1.12,"scaleTo":1.12,"txFrom":6.0,"txTo":-6.0}
    PANR={"scaleFrom":1.12,"scaleTo":1.12,"txFrom":-6.0,"txTo":6.0}
    return {
        "S1": NC("S1",'$13','BILLION DOLLARS · 1948',"C01","E26_001",'billion',label_word=("E26_001",'billion')),
        "S2": PC("S2",'WEST GERMANY','THE ENEMY, REBUILT',"E26_002",'More',camera=PULL),
        "S3": KS("S3",'APPROVED GOODS. MATCHING CURRENCY.',[('APPROVED GOODS. MATCHING CURRENCY.',"E26_003",'Every')],camera=PANL,out_trim=0.6),
        "S4": KS("S4",'GENEROSITY? STRATEGY? INFLUENCE?',[('GENEROSITY? STRATEGY? INFLUENCE?',"E26_004",'So')],camera=PANR),
        "S5": PC("S5",'485,000 + 415,000','GERMAN RESIDENTIAL BUILDINGS',"E26_005",'Start',camera=STILL,claim="C02",value_text='485,000'),
        "S6": PC("S6",'485,000 DESTROYED','415,000 HEAVILY DAMAGED',"E26_006",'In',camera=GENTLE,claim="C02",value_text='485,000'),
        "S7": PC("S7",'20% · 40%','DWELLING UNITS DESTROYED OR DAMAGED',"E26_007",'Together',camera=PULL,claim="C02",value_text='20%'),
        "S8": PC("S8",'7.5 MILLION','HOMELESS GERMAN CIVILIANS',"E26_009",'The',camera=PANL,claim="C02",value_text='7.5'),
        "S9": PC("S9",'30% OF HOMES','BRITAIN DESTROYED OR DAMAGED',"E26_010",'Britain',camera=PANR,claim="C03",value_text='30%'),
        "S10": PC("S10",'20% OF HOMES','FRANCE · BELGIUM · NETHERLANDS',"E26_011",'In',camera=STILL,claim="C03",value_text='20%'),
        "S11": PF("S11",'BRIDGES · RAIL · PORTS',"E26_012",'Bridges',camera=GENTLE),
        "S12": KS("S12",'HUNDREDS OF THOUSANDS OF BUILDINGS',[('HUNDREDS OF THOUSANDS OF BUILDINGS',"E26_013",'Put')],camera=PULL,zone="center"),
        "S13": PC("S13",'HOUSING · BRIDGES · POWER','EVERYTHING AT ONCE',"E26_014",'Rebuilding',camera=PANL),
        "S14": PC("S14",'WINTER 1946-47','COAL COULD NOT MOVE',"E26_015",'Then',camera=PANR,anchor='top',claim="C04",value_text='1946'),
        "S15": PC("S15",'COAL COULD NOT MOVE','RAILROADS FROZEN',"E26_016",'Railroads',camera=STILL,claim="C04",value_text='1947'),
        "S16": PC("S16",'RATIONED BREAD','LONDON · NO HEAT',"E26_017",'Londoners',camera={"scaleFrom":1.0,"scaleTo":1.0,"txFrom":0.0,"txTo":0.0},claim="C04",value_text='1947'),
        "S17": PC("S17",'200 GRAMS','PARIS DAILY BREAD RATION',"E26_018",'Paris',camera=PULL,claim="C04",value_text='200'),
        "S18": PC("S18",'-20% TO -30%','MILK · MEAT · GRAIN',"E26_019",'Harvests',camera=PANL,claim="C04",value_text='-20%'),
        "S19": KS("S19",'PRICED IN DOLLARS',[('PRICED IN DOLLARS',"E26_020",'Europe')],camera=PANR),
        "S20": KS("S20",'A NAME FOR THE SHORTAGE',[('A NAME FOR THE SHORTAGE',"E26_021",'That')],camera=STILL,out_trim=0.9),
        "S21": PC("S21",'$8 BILLION','1947 GOLD AND DOLLAR DEFICIT',"E26_022",'In',camera=GENTLE,claim="C05",value_text='$8'),
        "S22": KS("S22",'TOO SMALL FOR A CONTINENT',[('TOO SMALL FOR A CONTINENT',"E26_023",'Exports')],camera=PULL),
        "S23": KS("S23",'NO IMPORTS. NO PRODUCTION. NO EXPORTS.',[('NO IMPORTS. NO PRODUCTION. NO EXPORTS.',"E26_024",'Without')],camera=PANL),
        "S24": PC("S24",'HUNGER RECRUITS','COMMUNIST PARTIES GROWING',"E26_025",'Hunger',camera=PANR),
        "S25": PC("S25",'$400 MILLION','GREECE AND TURKEY · 1947',"E26_026",'In',camera=STILL,claim="C06",value_text='$400'),
        "S26": KS("S26",'TWO COUNTRIES CANNOT FEED A CONTINENT',[('TWO COUNTRIES CANNOT FEED A CONTINENT',"E26_027",'But')],camera=GENTLE),
        "S27": NC("S27",'5','JUNE 1947 · MARSHALL AT HARVARD',"C07","E26_028",'fifth',label_word=("E26_028",'June'),voff=-0.42),
        "S28": QC("S28",'deterioration of a very grave character','GEORGE MARSHALL · 1947',"E26_029","substantial",out_trim=0.7),
        "S29": KS("S29",'A JOINT EUROPEAN PROGRAM',[('A JOINT EUROPEAN PROGRAM',"E26_031",'Then')],camera=PANR),
        "S30": KS("S30",'ONE SHARED SHOPPING LIST',[('ONE SHARED SHOPPING LIST',"E26_032",'Former')],camera=STILL),
        "S31": PF("S31",'ERNEST BEVIN · INVITES MOSCOW TO PARIS',"E26_033",'Britains',camera=GENTLE),
        "S32": PC("S32",'2 JULY 1947','MOLOTOV WALKS OUT',"E26_034",'On',camera=GENTLE,claim="C08",value_text='2'),
        "S33": PF("S33",'NO WESTERN SCRUTINY',"E26_035",'Moscow',camera={"scaleFrom":1.0,"scaleTo":1.25,"txFrom":-1.0,"txTo":1.0}),
        "S34": PC("S34",'SUMMONED TO MOSCOW','CZECHOSLOVAKIA REVERSES',"E26_036",'Czechoslovakia',camera=PANR,claim="C09",value_text='1947'),
        "S35": KS("S35",'EUROPE SPLIT IN TWO',[('EUROPE SPLIT IN TWO',"E26_037",'Prague')],camera=STILL),
        "S36": KS("S36",'SIXTEEN NATIONS IN PARIS',[('SIXTEEN NATIONS IN PARIS',"E26_038",'Sixteen')],camera=GENTLE),
        "S37": NC("S37",'$22.4','BILLION DOLLARS · FOUR-YEAR NEED',"C10","E26_039",'about',label_word=("E26_039",'need'),vspan=0.45,voff=0.25),
        "S38": NC("S38",'$17','BILLION DOLLARS · TRUMAN REQUEST',"C11","E26_040",'seventeen',label_word=("E26_040",'billion')),
        "S39": PC("S39",'3 APRIL 1948','THE ACT BECOMES LAW',"E26_041",'On',camera={"scaleFrom":1.0,"scaleTo":1.4,"txFrom":-1.0,"txTo":1.0},claim="C11",value_text='3'),
        "S40": KS("S40",'THE MARSHALL PLAN BECAME LAW',[('THE MARSHALL PLAN BECAME LAW',"E26_042",'The')],camera=STILL,zone="center"),
        "S41": PC("S41",'HOFFMAN AND HARRIMAN','WASHINGTON AND PARIS',"E26_043",'Paul',camera=GENTLE,claim="C12",value_text='1948'),
        "S42": PC("S42",'NOT CASH IN HAND','APPROVED GOODS SHIPPED',"E26_044",'America',camera=PULL),
        "S43": KS("S43",'THE COUNTERPART ACCOUNT',[('THE COUNTERPART ACCOUNT',"E26_046",'A')],camera=PANL),
        "S44": NC("S44",'95%','COUNTERPART · AMERICAN AGREEMENT',"C13","E26_047",'Ninety-five',label_word=("E26_047",'counterpart')),
        "S45": PC("S45",'5%','UNITED STATES USE',"E26_048",'Five',camera=STILL,claim="C13",value_text='5%'),
        "S46": KS("S46",'ONE DOLLAR. TWO LEVERS.',[('ONE DOLLAR. TWO LEVERS.',"E26_049",'One')],camera=GENTLE),
        "S47": KS("S47",'THAT WAS DEMANDING THE RECEIPTS',[('THAT WAS DEMANDING THE RECEIPTS',"E26_050",'That')],camera=PULL),
        "S48": PC("S48",'16 APRIL 1948','OEEC FOUNDED IN PARIS',"E26_051",'The',camera=PANL,claim="C14",value_text='16'),
        "S49": DP("S49",'MARSHALL-PLAN-ZUG TIMETABLE · 1951',"E26_053",'They',move="push-in",band_none="own-graphic timetable shown whole; readable table is the passage"),
        "S50": PC("S50",'GERMAN COAL AND STEEL','INSIDE THE WESTERN SYSTEM',"E26_054",'Even',camera={"scaleFrom":1.0,"scaleTo":1.0,"txFrom":0.0,"txTo":0.0}),
        "S51": PC("S51",'$13.3 BILLION','DELIVERED 1948-1952',"E26_055",'Between',camera=PULL,claim="C01",value_text='$13.3',out_trim=0.5),
        "S52": PC("S52",'$13,325.8 MILLION','EXACT COUNTRY TABLE TOTAL',"E26_056",'The',camera=STILL,claim="C01",value_text='$13,325.8'),
        "S53": CHART("BarChart","S53",'COUNTRY ALLOCATIONS, $ BILLIONS','CRS R45079 / USAID country table, $ billions',lambda s,dur:{"bars":[{"label":"UK","value":3.19,"valueText":"$3.19B","claim":"C15"},{"label":"FRANCE","value":2.71,"valueText":"$2.71B","claim":"C15"},{"label":"ITALY","value":1.51,"valueText":"$1.51B","claim":"C15"},{"label":"W GERMANY","value":1.39,"valueText":"$1.39B","claim":"C15"},{"label":"NETHERLANDS","value":1.08,"valueText":"$1.08B","claim":"C15"}],"highlight":'UK',"reveal":[0.1,min(3.0,dur)],"out":dur}),
        "S54": PC("S54",'$11.82B','GRANTS · $1.51B LOANS',"E26_062",'eleven',camera=GENTLE,claim="C16",value_text='$11.82B',focal={"x":0.45,"y":0.42}),
        "S55": KS("S55",'WHY THE NON-COMBATANTS?',[('WHY THE NON-COMBATANTS?',"E26_063",'Aid')],camera=STILL,zone="center",focal={"x":0.5,"y":0.3}),
        "S56": PC("S56",'IRELAND · $147.5 MILLION','NEUTRAL, STILL INCLUDED',"E26_065",'Ireland',camera=GENTLE,claim="C17",value_text='$147.5M'),
        "S57": PC("S57",'SWEDEN · $107.3 MILLION','NEUTRAL, STILL INCLUDED',"E26_066",'Sweden',camera=PULL,claim="C17",value_text='$107.3M'),
        "S58": PC("S58",'ICELAND · $29.3 MILLION','SMALL, STRATEGIC',"E26_067",'Iceland',camera=PANL,claim="C17",value_text='$29.3M'),
        "S59": PC("S59",'TURKEY · $225.1 MILLION','SOUTHEASTERN FLANK',"E26_068",'Turkey',camera=PANR,claim="C17",value_text='$225.1M'),
        "S60": NC("S60",'$706.7M','GREECE · OCCUPATION, THEN CIVIL WAR',"C17","E26_069",'about',label_word=("E26_069",'Greece')),
        "S61": KS("S61",'A TRADING SYSTEM, NOT A BENEFIT',[('A TRADING SYSTEM, NOT A BENEFIT',"E26_070",'logic')],camera=GENTLE),
        "S62": NC("S62",'50%','FOOD · FEED · FERTILIZER · FUEL',"C18","E26_071",'half',label_word=("E26_071",'food-related')),
        "S63": PC("S63",'50% BY 1949','RAW MATERIALS AND MACHINERY',"E26_072",'By',camera=PANL,claim="C18",value_text='50%'),
        "S64": CHART("BarChart","S64",'WHAT THE DOLLARS BOUGHT, %','DeLong 1991 composition, percent of aid',lambda s,dur:{"bars":[{"label":"GOODS+INPUTS","value":60,"valueText":"60%","claim":"C19"},{"label":"FUEL","value":17,"valueText":"17%","claim":"C19"},{"label":"MACHINERY","value":17,"valueText":"17%","claim":"C19"}],"highlight":'GOODS+INPUTS',"reveal":[0.1,min(3.0,dur)],"out":dur}),
        "S65": NC("S65",'139','APPROVED PROJECTS · $2.25 BILLION COST',"C20","E26_077",'thirty-nine',label_word=("E26_077",'projects')),
        "S66": KS("S66",'COUNTERPART PAID THE REST',[('COUNTERPART PAID THE REST',"E26_078",'Counterpart')],camera=GENTLE),
        "S67": PC("S67",'EUROPEAN PAYMENTS UNION','$350 MILLION UNITED STATES BACKING',"E26_079",'In',camera=PULL,claim="C21",value_text='$350M'),
        "S68": NC("S68",'50%','OF QUOTAS GONE · END OF 1949',"C22","E26_082",'fifty',label_word=("E26_082",'gone'),loff=-2.9,voff=-0.44),
        "S69": PC("S69",'TRADE ALMOST DOUBLED','1947 TO END OF 1951',"E26_083",'By',camera=PANR,claim="C22",value_text='75%'),
        "S70": KS("S70",'CONTAINMENT BY LEDGER',[('CONTAINMENT BY LEDGER',"E26_085",'This')],camera=STILL),
        "S71": NC("S71",'30%','INDUSTRIAL TARGET · +15% AGRICULTURE',"C23","E26_086",'thirty',label_word=("E26_086",'industrial'),voff=-0.4),
        "S72": PC("S72",'35%','INDUSTRY ABOVE 1938 · END OF 1951',"E26_087",'thirty-five',camera={"scaleFrom":1.25,"scaleTo":1.4,"txFrom":0.0,"txTo":0.0},claim="C23",value_text='35%',focal={"x":0.78,"y":0.18}),
        "S73": NC("S73",'11%','AGRICULTURAL PRODUCTION · ABOVE PREWAR',"C23","E26_089",'eleven',label_word=("E26_089",'Agricultural'),voff=-0.18),
        "S74": PC("S74",'GNP +33%','FOUR MARSHALL YEARS',"E26_090",'Total',camera=PANR,claim="C24",value_text='+33%'),
        "S75": CHART("BarChart","S75",'DOLLAR DEFICIT, OVER $8B IN 1947','CRS R45079 dollar deficit, $ billions',lambda s,dur:{"bars":[{"label":"1947 · OVER","value":8,"valueText":"$8B","claim":"C05"},{"label":"1949","value":4.5,"valueText":"$4.5B","claim":"C05"},{"label":"1952","value":2.25,"valueText":"$2.25B","claim":"C05"}],"highlight":'1947 · OVER',"reveal":[0.1,min(3.0,dur)],"out":dur}),
        "S76": NC("S76",'20%','INVESTMENT OF GNP · ABOVE PREWAR',"C24","E26_092",'twenty',label_word=("E26_092",'Investment')),
        "S77": KS("S77",'DID IT WORK? MOSTLY, YES.',[('DID IT WORK? MOSTLY, YES.',"E26_093",'So')],camera=PULL),
        "S78": KS("S78",'EUROPE DID MOST OF THE REBUILDING',[('EUROPE DID MOST OF THE REBUILDING',"E26_095",'Europes')],camera=PANL),
        "S79": PC("S79",'NOT EASTERN EUROPE','CONVERTIBILITY WAITED TO 1958',"E26_096",'It',camera=STILL,claim="C27",value_text='1958'),
        "S80": KS("S80",'THE GAP BROKE. TRADE RESTARTED.',[('THE GAP BROKE. TRADE RESTARTED.',"E26_097",'But')],camera=STILL),
        "S81": PC("S81",'31 DECEMBER 1951','ENDED SIX MONTHS EARLY',"E26_098",'The',camera={"scaleFrom":1.0,"scaleTo":1.0,"txFrom":0.0,"txTo":0.0},claim="C25",value_text='31'),
        "S82": KS("S82",'A PARTNER, NOT A RUIN',[('A PARTNER, NOT A RUIN',"E26_099",'The')],camera=PULL),
        "S83": KS("S83",'FOOD FIRST. THEN FACTORIES.',[('FOOD FIRST. THEN FACTORIES.',"E26_100",'Thirteen')],camera=PANL),
        "S84": KS("S84",'THE RECEIPTS WERE THE POINT',[('THE RECEIPTS WERE THE POINT',"E26_101",'The')],camera=PANR),
        "S85": lambda s,e: {"template":"EndCard","asset":None,"transition_in":DISSOLVE,"props":{"card":{"kicker":"NEXT","title":"1929 ONE MAN","reveal":[0.35,0.75],"out":round(e-s,3)}}},
    }

def _c(n): return (f"E26_{n:03d}",None,None)
DESIGN=[
 ("S1",[_c(1)]),
 ("S2",[_c(2)]),
 ("S3",[_c(3)]),
 ("S4",[_c(4)]),
 ("S5",[_c(5)]),
 ("S6",[_c(6)]),
 ("S7",[_c(7),_c(8)]),
 ("S8",[_c(9)]),
 ("S9",[_c(10)]),
 ("S10",[_c(11)]),
 ("S11",[_c(12)]),
 ("S12",[_c(13)]),
 ("S13",[_c(14)]),
 ("S14",[_c(15)]),
 ("S15",[_c(16)]),
 ("S16",[_c(17)]),
 ("S17",[_c(18)]),
 ("S18",[_c(19)]),
 ("S19",[_c(20)]),
 ("S20",[_c(21)]),
 ("S21",[_c(22)]),
 ("S22",[_c(23)]),
 ("S23",[_c(24)]),
 ("S24",[_c(25)]),
 ("S25",[_c(26)]),
 ("S26",[_c(27)]),
 ("S27",[_c(28)]),
 ("S28",[_c(29),_c(30)]),
 ("S29",[_c(31)]),
 ("S30",[_c(32)]),
 ("S31",[_c(33)]),
 ("S32",[_c(34)]),
 ("S33",[_c(35)]),
 ("S34",[_c(36)]),
 ("S35",[_c(37)]),
 ("S36",[_c(38)]),
 ("S37",[_c(39)]),
 ("S38",[_c(40)]),
 ("S39",[_c(41)]),
 ("S40",[_c(42)]),
 ("S41",[_c(43)]),
 ("S42",[_c(44),_c(45)]),
 ("S43",[_c(46)]),
 ("S44",[_c(47)]),
 ("S45",[_c(48)]),
 ("S46",[_c(49)]),
 ("S47",[_c(50)]),
 ("S48",[_c(51),_c(52)]),
 ("S49",[_c(53)]),
 ("S50",[_c(54)]),
 ("S51",[_c(55)]),
 ("S52",[_c(56)]),
 ("S53",[_c(57),_c(58),_c(59),_c(60),_c(61)]),
 ("S54",[_c(62)]),
 ("S55",[_c(63),_c(64)]),
 ("S56",[_c(65)]),
 ("S57",[_c(66)]),
 ("S58",[_c(67)]),
 ("S59",[_c(68)]),
 ("S60",[_c(69)]),
 ("S61",[_c(70)]),
 ("S62",[_c(71)]),
 ("S63",[_c(72)]),
 ("S64",[_c(73),_c(74),_c(75)]),
 ("S65",[_c(76),_c(77)]),
 ("S66",[_c(78)]),
 ("S67",[_c(79),_c(80)]),
 ("S68",[_c(81),_c(82)]),
 ("S69",[_c(83),_c(84)]),
 ("S70",[_c(85)]),
 ("S71",[_c(86)]),
 ("S72",[_c(87),_c(88)]),
 ("S73",[_c(89)]),
 ("S74",[_c(90)]),
 ("S75",[_c(91)]),
 ("S76",[_c(92)]),
 ("S77",[_c(93),_c(94)]),
 ("S78",[_c(95)]),
 ("S79",[_c(96)]),
 ("S80",[_c(97)]),
 ("S81",[_c(98)]),
 ("S82",[_c(99)]),
 ("S83",[_c(100)]),
 ("S84",[_c(101),_c(102)]),
 ("S85",[]),
]
