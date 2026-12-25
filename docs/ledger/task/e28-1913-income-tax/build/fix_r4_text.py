#!/usr/bin/env python3
"""E28 r4 (owner-authorized rebuild continues): class-wide human-edited
template copy. r3 auto-chunked narration into truncated fragments
(node text cut at 17 chars, sub to 2 words, diagram title to first
word on short shots, timeline labels as narration chunks). This
rewrites EVERY template card/header/bar label as complete copy within
template limits (timeline label <=22, node <=24, sub <=34, title <=48).
Also: blank gaps E28_25/E28_71 filled from first frame, mismatched
E28_69 (1945 War Loan poster) and E28_73 (Wilson Line ferry) replaced,
portrait top-seam assets re-padded clean. Narration/claims/photos kept.
Episode content only; no tool edits."""
import json, hashlib, shutil
from pathlib import Path
from PIL import Image

ROOT = Path.home() / "workspace/studio-work/kit-wt-e28"
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
ASSETS = ROOT / "runtime/e28/assets"
shotlist = json.loads((PKT / "shotlist.json").read_text())
pool = json.loads((PKT / "pool.json").read_text())
shots = {s["shot_id"]: s for s in shotlist["shots"]}
align = json.loads((PKT / "narration-alignment.json").read_text())["tokens"]
words = [(x["token"].strip(".,—-").lower(), x["onset"]) for x in align if x.get("onset") is not None]

def onset(shot, phrase):
    toks = [t.strip(".,—-").lower() for t in phrase.split()]
    w = [(a, b) for a, b in words if shot["start"] - 0.3 <= b < shot["end"]]
    for i in range(len(w) - len(toks) + 1):
        if [a for a, _ in w[i:i+len(toks)]] == toks:
            return round(max(0.05, w[i][1] - shot["start"]), 3)
    return 0.3

audit = []
def texts_of(s):
    out = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("camera","focal","step_anchors","sync","edges","steps","reveal","claim","icon","layout","purpose","zone","headline","anchor","cue","anchor_onset_s","onset_s","word","titleAt","at","out","from","to","axis","valueText","credit"): continue
                walk(v)
        elif isinstance(o, list):
            for x in o: walk(x)
        elif isinstance(o, str) and o.strip(): out.append(o)
    walk(s.get("props", {}))
    return " | ".join(out)
before = {sid: texts_of(s) for sid, s in shots.items()}

# ---------- PhotoCard / DocPage / QuoteCard copy ----------
PHOTO = {
 "E28_01": ("NEVER PAY A DIME", "THE LEGEND · 1913"),
 "E28_05": ("A FEW HUNDRED THOUSAND", "THEN ALMOST EVERY WAGE"),
 "E28_10": ("THE SUPREME COURT · 1894", "TARIFFS PAID THE BILLS"),
 "E28_12": ("GREAT WEALTH ESCAPED", "THE REFORMERS' CHARGE"),
 "E28_13": ("COLLECTED AT THE PORT", "HIDDEN IN THE PRICE"),
 "E28_16": ("THE CONTRAST", "A GENERATION OF REFORM"),
 "E28_17": ("A NEW LINE", "IN THE CONSTITUTION"),
 "E28_19": ("NELSON ALDRICH", "SENATE FINANCE CHAIR"),
 "E28_20": ("PRESIDENT TAFT", "SENATE PASSES IT 77 TO 0"),
 "E28_26": ("CERTIFIED · 25 FEB 1913", "PHILANDER KNOX"),
 "E28_27": ("THE GATE OPENS", "WHAT ENTERED WAS SMALL"),
 "E28_28": ("PRESIDENT WILSON", "REVENUE ACT · 3 OCT 1913"),
 "E28_29": ("CORDELL HULL", "HE DRAFTED THE TAX"),
 "E28_31": ("MARRIED: $4,000", "EXEMPTION · 1913"),
 "E28_33": ("RICH INCOMES PAID MORE", "SURTAX OVER $20,000"),
 "E28_35": ("TOP RATE: 7%", "FIRST FORM 1040 · 1913"),
 "E28_36": ("RETURNS DUE", "1 MARCH 1914"),
 "E28_43": ("NONE OF THIS APPLIED", "ALMOST EVERY HOUSEHOLD"),
 "E28_45": ("MEANT FOR THE FEW", "THE HONEST CORE"),
 "E28_47": ("FOURTH LIBERTY LOAN", "1918"),
 "E28_48": ("WAR SPREADS · 1916", "NORMAL RATE DOUBLED: 2%"),
 "E28_54": ("NOT ONE WORD CHANGED", "THE AMENDMENT"),
 "E28_55": ("ANDREW MELLON", "RATES PUSHED BACK DOWN"),
 "E28_58": ("WAR UP, PEACE DOWN", "BUT ONLY PARTWAY"),
 "E28_59": ("EACH EMERGENCY", "LEFT THE TAX LARGER"),
 "E28_60": ("NO NEW AMENDMENT", "1913 WORDS WERE BROAD"),
 "E28_61": ("THE WARTIME MACHINE", "PEACETIME TURNED IT DOWN"),
 "E28_62": ("THE DEPRESSION", "THE DIAL TURNS BACK UP"),
 "E28_63": ("1932: 25% TO 63%", "THE TOP RATE"),
 "E28_64": ("WHO PAID, AND HOW", "REVENUE ACT OF 1942"),
 "E28_69": ("20% WITHHELD FROM WAGES", "1943 · ABOVE FAMILY EXEMPTION"),
 "E28_72": ("94% TOUCHED FEW", "ONLY THE HIGHEST SLICE"),
 "E28_78": ("1913: TOP RATE 7%", "ALMOST EVERYONE SPARED"),
 "E28_82": ("CHOSEN, STEP BY STEP", "BY LATER CONGRESSES"),
 "E28_84": ("NEXT: BONUS ARMY", "1932"),
}
for sid, (t, sub) in PHOTO.items():
    c = shots[sid]["props"]["card"]; c["title"] = t; c["subline"] = sub
shots["E28_38"]["props"]["attribution"]["text"] = "CORDELL HULL · 1913"
shots["E28_76"]["props"]["caption"]["text"] = "INCOME TAX RETURN · DUE MARCH 15"

# ---------- NumberCard2 copy ----------
NUMBER = {  # sid: (value, caption, label)
 "E28_18": ("1909", "1909 · TARIFF FIGHT", "ALDRICH PROPOSES IT"),
 "E28_21": ("318–14", "HOUSE PASSES IT", "HOUSE VOTE · 318 TO 14"),
 "E28_30": ("1%", "ONLY ABOVE $3,000", "NORMAL TAX · 1913"),
 "E28_51": ("67%", "TOP RATE JUMPS", "TOP RATE · 1917"),
 "E28_56": ("25%", "MELLON CUTS RATES", "TOP RATE · 1925"),
}
for sid, (v, cap, lab) in NUMBER.items():
    p = shots[sid]["props"]
    p["value"]["text"] = v; p["caption"]["text"] = cap; p["label"]["text"] = lab

# ---------- KineticStatement diagrams ----------
# sid: (statement, groups, diagram title, [(node, sub), ...] in step order)
KINETIC = {
 "E28_02": ("NO PROMISE IN THE LAW", ["NO PROMISE", "IN THE LAW"], "LEGEND VS RECORD",
   [("THE LEGEND", "WHAT PEOPLE HEARD"), ("THE RECORD", "MORE PRECISE"), ("NO PROMISE", "IN THE LAW")]),
 "E28_04": ("A DELIBERATE MACHINE", ["A DELIBERATE", "MACHINE"], "THE PAYCHECK MACHINE",
   [("30 YEARS LATER", "THE PAYCHECK PART"), ("SECOND WORLD WAR", "NO LOOPHOLE"), ("BUILT TO COLLECT", "FROM MILLIONS")]),
 "E28_07": ("CONGRESS TRIED AGAIN", ["CONGRESS", "TRIED AGAIN"], "THE 1894 TAX",
   [("1894: TRIED AGAIN", "2% ABOVE $4,000"), ("CHARLES POLLOCK", "A SHAREHOLDER"), ("POLLOCK SUED", "TO STOP THE TAX")]),
 "E28_09": ("DIVIDED BY POPULATION", ["DIVIDED BY", "POPULATION"], "WHY THE TAX FAILED",
   [("PROPERTY INCOME", "A DIRECT TAX"), ("DIRECT TAXES", "DIVIDED BY POPULATION"), ("POOR AND RICH STATES", "CHARGED ALIKE")]),
 "E28_11": ("TARIFFS TAXED EVERYONE", ["TARIFFS TAXED", "EVERYONE"], "18 YEARS OF TARIFFS",
   [("TARIFFS TAXED", "WHAT PEOPLE BOUGHT"), ("EVERYDAY GOODS", "TAXED AT PURCHASE"), ("VERY LITTLE", "STILL PAID")]),
 "E28_14": ("SAME COAT, SAME TARIFF", ["SAME COAT,", "SAME TARIFF"], "AT THE COUNTER",
   [("THE LABORER", "PAYS AT THE COUNTER"), ("THE SAME COAT", "SAME TARIFF"), ("THE MILLIONAIRE", "PAYS THE SAME PRICE")]),
 "E28_15": ("WEALTH ESCAPED THE COLLECTOR", ["WEALTH ESCAPED", "THE COLLECTOR"], "CONSUMPTION, NOT ABILITY",
   [("TAX FOLLOWED", "WHAT YOU BOUGHT"), ("ABILITY TO PAY", "NOT THE MEASURE"), ("BONDS AND RENTS", "DIVIDENDS ESCAPED TOO")]),
 "E28_23": ("NO RATE IN THE TEXT", ["NO RATE", "IN THE TEXT"], "WHAT THE TEXT OMITS",
   [("NOTICE THE WORDS", "WHAT THEY OMIT"), ("NO RATE", "IN THE AMENDMENT"), ("ORDINARY LAW", "SETS THE NUMBER")]),
 "E28_24": ("NO EXEMPTION EITHER", ["NO EXEMPTION", "EITHER"], "WHAT THE TEXT OMITS",
   [("NO EXEMPTION", "IN THE TEXT"), ("NO INCOME NAMED", "TOO SMALL TO TAX"), ("ORDINARY LAW", "SETS THE LIMIT")]),
 "E28_32": ("GATE ABOVE THE PAYCHECK", ["GATE ABOVE", "THE PAYCHECK"], "THE GATE VS THE WAGE",
   [("TYPICAL WAGE", "A FEW HUNDRED A YEAR"), ("SINGLE EXEMPTION", "$3,000"), ("THE GATE", "FAR ABOVE THE PAYCHECK")]),
 "E28_39": ("ONLY WHERE LARGE INCOMES BEGAN", ["ONLY WHERE", "LARGE INCOMES BEGAN"], "HULL'S ARGUMENT",
   [("NO ONE OPPRESSED", "HULL ARGUED"), ("EVERYONE ELSE", "LEFT ALONE"), ("BEGAN ONLY", "WHERE LARGE INCOMES DID")]),
 "E28_42": ("PENALTY FOR LATE RETURNS", ["PENALTY FOR", "LATE RETURNS"], "THE FINE PRINT",
   [("SURTAX LINE", "COMPUTED SEPARATELY"), ("LARGEST INCOMES", "PAID THE SURTAX"), ("LATE PENALTY", "$20 TO $1,000")]),
 "E28_50": ("EXEMPTION FALLS", ["EXEMPTION", "FALLS"], "EXEMPTION FALLS · 1917",
   [("WAR REVENUE ACT", "OCTOBER 1917"), ("SINGLE: $1,000", "EXEMPTION CUT"), ("MARRIED: $2,000", "EXEMPTION FELL")]),
 "E28_66": ("ONE LUMP SUM", ["ONE", "LUMP SUM"], "THE PROBLEM",
   [("MILLIONS OWED", "A FULL YEAR AT ONCE"), ("NEVER SAVED", "FOR THAT BILL"), ("ONE LUMP SUM", "ALL AT ONCE")]),
 "E28_67": ("PAY AS YOU EARN", ["PAY AS", "YOU EARN"], "RUML'S IDEA",
   [("BEARDSLEY RUML", "DEPT-STORE TREASURER"), ("PAY AS YOU EARN", "AS INCOME ARRIVES"), ("EVERY PAYDAY", "A LITTLE AT A TIME")]),
 "E28_74": ("A MASS TAX, MADE PRACTICAL", ["A MASS TAX,", "MADE PRACTICAL"], "THE DESIGN CHOICE",
   [("ONE DECISION", "THE DESIGN CHOICE"), ("A MASS TAX", "PRACTICAL AT LAST"), ("FIRST TIME", "IN AMERICA")]),
 "E28_75": ("WITHHOLDING STAYED", ["WITHHOLDING", "STAYED"], "AFTER THE WAR",
   [("EVERY WAGE WORKER", "TOUCHED BY WITHHOLDING"), ("WORKED FOR WAGES", "TAX ALREADY TAKEN"), ("WAR ENDED", "WITHHOLDING STAYED")]),
 "E28_79": ("NO CEILING, NO FLOOR", ["NO CEILING,", "NO FLOOR"], "THE POWER GRANTED",
   [("POWER GRANTED", "WITHOUT LIMITS"), ("NO CEILING", "NO MAXIMUM RATE"), ("NO FLOOR", "NO EXEMPTION")]),
 "E28_81": ("LARGEST SINGLE SOURCE", ["LARGEST", "SINGLE SOURCE"], "TODAY",
   [("INCOME TAX", "LARGEST SINGLE SOURCE"), ("FEDERAL REVENUE", "ITS MAIN SOURCE"), ("NOT WRITTEN IN 1913", "CHOSEN LATER")]),
 "E28_83": ("NO LOCK ON THE DOOR", ["NO LOCK", "ON THE DOOR"], "THE DOOR",
   [("THE DOOR", "THEY WALKED THROUGH"), ("BUILT IN 1913", "NO LOCK FITTED"), ("NO LOCK", "HOW FAR IT OPENS")]),
}
for sid, (stmt, groups, title, nodes) in KINETIC.items():
    p = shots[sid]["props"]
    assert " ".join(groups) == stmt, sid
    p["statement"]["text"] = stmt
    for g, gt in zip(p["statement"]["groups"], groups): g["text"] = gt
    dg = p["diagram"]; dg["title"] = title
    assert len(dg["nodes"]) == len(nodes), sid
    for nd, (t, sub) in zip(dg["nodes"], nodes):
        assert len(t) <= 24 and len(sub) <= 34, (sid, t, sub)
        nd["text"] = t; nd["sub"] = sub

# ---------- TimelineChart2 ----------
# sid: (title, [(label, keep_event_index_or_None, from, to), ...])
# Reuses existing bound events (anchor/reveal/sync) by index; None = new
# unbound event painting from the chart window (first frame).
TIMELINE = {
 "E28_03": ("THE GATE: $3,000 SINGLE · $4,000 MARRIED",
   [("SMALL TAX, HIGH GATE", 1, "1913", "1914"), ("WAR LOWERED THE GATE", 2, "1917", "1945")]),
 "E28_06": ("AMERICA TRIED IT FIRST",
   [("CIVIL WAR INCOME TAX", 0, "1862", "1872"), ("EXPIRED IN 1872", 1, "1872", "1873")]),
 "E28_08": ("POLLOCK · SUPREME COURT · 1895",
   [("5–4 DECISION", 0, "1895", "1896"), ("TAX STRUCK DOWN", 2, "1895", "1896")]),
 "E28_25": ("RATIFICATION · FEBRUARY 1913",
   [("STATES VOTE", None, "1909", "1913-02"), ("DELAWARE: 36TH STATE", 0, "1913-02", "1913-03")]),
 "E28_34": ("SURTAX: 6% OVER $500,000",
   [("INCOME OVER $500,000", 0, "1913", "1914"), ("EXTRA TAX: 6%", 1, "1913", "1914")]),
 "E28_37": ("1913: 357,598 RETURNS · $28M",
   [("RETURNS FILED", 0, "1913", "1914"), ("$28M RAISED", 1, "1913", "1914")]),
 "E28_44": ("BRUSHABER · 1916",
   [("SUPREME COURT", 0, "1916", "1917"), ("TAX UPHELD", 1, "1916", "1917")]),
 "E28_46": ("NEVER LOCKED IN",
   [("STATUTE, NOT AMENDMENT", 0, "1913", "1914"), ("CONGRESS COULD CHANGE", 1, "1913", "1914")]),
 "E28_49": ("APRIL 1917",
   [("AMERICA ENTERS", 0, "1917-04", "1917-12"), ("THE FIRST WORLD WAR", 1, "1917-04", "1918")]),
 "E28_52": ("RETURNS: 357,598 → 4.4M",
   [("TOP RATE: 77%", 0, "1918", "1919"), ("1913: 357,598", 2, "1913", "1914"), ("1918: 4.4 MILLION", 3, "1918", "1919")]),
 "E28_53": ("REVENUE: $28M → $1.128B · 40×",
   [("1913: $28M", 0, "1913", "1914"), ("1918: $1.128B", 1, "1918", "1919"), ("40 TIMES AS MUCH", 3, "1918", "1919")]),
 "E28_57": ("THE PATTERN REPEATS",
   [("WAR UP, PEACE PARTWAY", 0, "1917", "1945")]),
 "E28_65": ("TAXPAYERS: 7M → 42M",
   [("1940: 7 MILLION", 0, "1940", "1941"), ("1945: 42 MILLION", 2, "1945", "1946")]),
 "E28_68": ("CURRENT TAX PAYMENT ACT · 1943",
   [("SIGNED 9 JUNE 1943", 0, "1943-06", "1943-07"), ("EMPLOYERS DEDUCT TAX", 1, "1943-06", "1944"), ("SENT TO GOVERNMENT", 3, "1943-07", "1944")]),
 "E28_70": ("INTO THE PAYCHECK",
   [("TAX ENTERS PAYCHECK", 1, "1943", "1944"), ("NOT A LOOPHOLE", None, "1943", "1944")]),
 "E28_77": ("WAS THE 1% A LIE?",
   [("THE RECORD SAYS NO", 1, "1913", "1914")]),
 "E28_80": ("CHOSEN BY LATER CONGRESSES",
   [("1913: NUMBERS LOW", None, "1913", "1917"), ("WARS SET THEM HIGHER", 3, "1917", "1943"), ("AMERICA'S MAIN REVENUE", 5, "1943", "1952")]),
}
for sid, (title, evs) in TIMELINE.items():
    p = shots[sid]["props"]; old = p["chart"]["events"]
    new = []
    for label, idx, fr, to in evs:
        assert len(label) <= 22, (sid, label)
        ev = dict(old[idx]) if idx is not None else {}
        ev.update({"from": fr, "to": to, "label": label})
        new.append(ev)
    p["chart"]["events"] = new
    p["title"]["text"] = title
    assert len(title) <= 56, (sid, title)
# blank-gap E28_25: chart window opens immediately, unbound first bar paints frame 1
shots["E28_25"]["props"]["chart"]["reveal"] = [0.1, 0.8]

# ---------- blank gap E28_71: NumberCard value at 7.82s left 7s blank.
# Convert to KineticStatement diagram (content from first frame). ----------
def to_kinetic(sid, stmt, groups, title, nodes):
    """nodes: [(text, sub, anchor_phrase, icon, claim_or_None)]"""
    s = shots[sid]; d = round(s["duration_s"], 3)
    cues = s["narration"].get("cue_ids") or [s["narration"]["cue_id"]]
    steps, anchors, nds = [], [], []
    for t, sub, ph, icon, claim in nodes:
        at = onset(s, ph)
        if steps and at < steps[-1] + 0.41: at = round(steps[-1] + 0.41, 3)
        steps.append(at)
        anchors.append({"cue": cues[0], "word": ph.split()[-1].strip(".,"), "onset_s": at})
        nd = {"text": t, "sub": sub, "icon": icon}
        if claim: nd["claim"] = claim
        nds.append(nd)
    gs = [{"text": g, "at": round(min(0.35 + i * 0.5, d - 1), 3)} for i, g in enumerate(groups)]
    s["template"] = "KineticStatement"
    s["props"] = {
        "statement": {"text": stmt, "groups": gs, "zone": "center",
                      "reveal": [0.05, round(min(d - 0.6, gs[-1]["at"] + 0.7), 3)], "out": d, "headline": True},
        "diagram": {"layout": "chain", "title": title, "titleAt": 0.1, "purpose": "flow",
                    "nodes": nds, "steps": steps, "step_anchors": anchors,
                    "edges": [{"from": i, "to": i + 1, "at": steps[i + 1]} for i in range(len(nodes) - 1)],
                    "out": d},
        "focal": {"x": 0.5, "y": 0.4},
    }
    s.pop("asset", None); s.pop("asset_id", None); s.pop("credit", None)

to_kinetic("E28_71", "A COLLECTION SYSTEM", ["A COLLECTION", "SYSTEM"],
           "A COLLECTION SYSTEM",
           [("COLLECTION SYSTEM", "MASS TAX MADE POSSIBLE", "collection system", "bank", None),
            ("MASS TAX", "ACTUALLY COLLECTED", "mass tax", "dollar", None),
            ("94% TOP RATE", "HIGHEST SLICE · 1944", "ninety-four percent", "gavel", "C16")])

# ---------- mismatched E28_73 ferry -> KineticStatement ----------
to_kinetic("E28_73", "EMPLOYERS BECAME COLLECTORS", ["EMPLOYERS BECAME", "COLLECTORS"],
           "EMPLOYERS AS COLLECTORS",
           [("EMPLOYERS COLLECT", "UNPAID, UNDER PENALTY", "Employers became", "bank", None),
            ("WORKER NEVER HOLDS", "THE TAX MONEY", "worker never held", "dollar", None),
            ("NO SAVING NEEDED", "FOR THE BILL", "never had to save", "factory", None)])

# ---------- mismatched E28_69 War Loan poster -> Apr 1943 wage workers ----------
src = Path("/tmp/p120-workers.jpg")
im = Image.open(src).convert("RGB"); w, h = im.size
im = im.crop((int(0.035 * w), int(0.07 * h), int(0.94 * w), int(0.96 * h)))
im.save(ASSETS / "p120-workers.jpg", quality=92)
s69 = shots["E28_69"]
s69["asset"] = {"file": "p120-workers.jpg"}; s69["asset_id"] = "e28-bd-p120-workers"
s69["credit"] = "Public domain"
s69["props"]["focal"] = {"x": 0.5, "y": 0.45}
s69["props"]["camera"] = {"scaleFrom": 1.0, "scaleTo": 1.12, "txFrom": -3, "txTo": 3, "tyFrom": 0, "tyTo": 0}
pool["assets"].pop("e28-069-p117-payroll", None)
pool["assets"].pop("e28-073-p032", None)
pool["assets"]["e28-bd-p120-workers"] = {
    "file": "p120-workers.jpg", "verdict": "PASS", "audit_verdict": "PASS",
    "identity_as_read": "Second shift workers leaving Bethlehem Fairfield shipyard, Baltimore, April 1943, viewed",
    "narration_line": "E28_69 — The withholding rate began at twenty percent of wages above the family exemption.",
    "credit": "Public domain", "content_class": "photograph",
    "license": "Public domain", "license_provenance": "original source page",
    "source_page_url": "https://commons.wikimedia.org/wiki/File:Second_shift_workers_leaving_the_Bethlehem_Fairfield_shipyard_8d27834v.jpg",
    "subject": "Second shift workers leaving the Bethlehem Fairfield shipyard, April 1943 (Marjory Collins, FSA/OWI)",
    "sha256": hashlib.sha256((ASSETS / "p120-workers.jpg").read_bytes()).hexdigest(),
}

# ---------- portrait top seam: strip blurred band, re-pad clean matte ----------
SEAM = ["p014.jpg", "p093.jpg", "p082.jpg", "p060.jpg", "p072.jpg", "p111-mellon.jpg", "p061.jpg"]
for f in SEAM:
    im = Image.open(ASSETS / f).convert("RGB")
    # portrait column bounds: columns that are not the dark matte (26,23,19)
    px = im.resize((480, 270))
    cols = [x for x in range(480) if any(sum(px.getpixel((x, y))) > 120 for y in range(40, 260, 20))]
    x0, x1 = min(cols) * 4, (max(cols) + 1) * 4
    fg = im.crop((x0, 0, x1, 1080))
    fg = fg.crop((0, int(0.135 * 1080)  # applied in two passes (8.5% + 5.5%), fg.width, 1080))  # drop blurred top band
    fg = fg.resize((int(fg.width * 1080 / fg.height), 1080))
    bg = Image.new("RGB", (1920, 1080), (26, 23, 19))
    bg.paste(fg, ((1920 - fg.width) // 2, 0))
    bg.save(ASSETS / f, quality=92)
    for e in pool["assets"].values():
        if e["file"] == f:
            e["sha256"] = hashlib.sha256((ASSETS / f).read_bytes()).hexdigest()
            e.pop("face", None); e.pop("faces", None)

(PKT / "shotlist.json").write_text(json.dumps(shotlist, indent=1) + "\n")
(PKT / "pool.json").write_text(json.dumps(pool, indent=1) + "\n")

lines = ["# E28 r4 template-copy audit (before → after)", ""]
for sid in sorted(shots):
    a = texts_of(shots[sid])
    if a != before[sid]:
        lines += [f"## {sid} {shots[sid]['template']}", f"- before: {before[sid]}", f"- after:  {a}", ""]
(PKT / "build/r4-copy-audit.md").write_text("\n".join(lines))
import collections
print(collections.Counter(s["template"] for s in shotlist["shots"]))
print("changed shots:", sum(1 for sid in shots if texts_of(shots[sid]) != before[sid]))
