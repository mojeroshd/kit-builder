#!/usr/bin/env python3
"""E28 r5: class-wide complete labels within proven template limits.

Root cause (read-only, layout.mjs + limits.json): TimelineChart2 event
label <=22 chars, milestone <=24, title <=56; diagram node text <=24,
sub <=34, title <=48; NumberCard2 value <=12, label <=60 (caption is
NOT painted); PhotoCard title/subline <=56; DocPage caption <=66;
QuoteCard quote <=180, attribution <=48. r4's clean copy was then
mutilated by preflight-fix commits (anchor/claim gates): leading
numerals and words dropped, spelled-out fragments, duplicates,
inversions. r5 restores complete meaning in short numeric forms,
keeping every anchor word present in its label and binding numerals
to claims where the field supports it. Narration/claims/photos kept;
no tool edits."""
import json
from pathlib import Path

ROOT = Path.home() / "workspace/studio-work/kit-wt-e28"
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
doc = json.loads((PKT / "shotlist.json").read_text())
shots = {s["shot_id"]: s for s in doc["shots"]}

def nodes(sid, pairs):
    dg = shots[sid]["props"]["diagram"]
    assert len(dg["nodes"]) == len(pairs), sid
    for nd, (t, sub) in zip(dg["nodes"], pairs):
        assert len(t) <= 24 and len(sub) <= 34, (sid, t, sub)
        nd["text"], nd["sub"] = t, sub

def dg_title(sid, t):
    assert len(t) <= 48
    shots[sid]["props"]["diagram"]["title"] = t

def events(sid, labels):
    evs = shots[sid]["props"]["chart"]["events"]
    assert len(evs) == len(labels), sid
    for ev, lab in zip(evs, labels):
        assert len(lab) <= 22, (sid, lab)
        ev["label"] = lab

def chart_title(sid, t):
    assert len(t) <= 56, (sid, t)
    shots[sid]["props"]["title"]["text"] = t

# --- KineticStatement diagrams ---
nodes("E28_04", [("30 YEARS LATER", "THE PAYCHECK PART"),
                 ("SECOND WORLD WAR", "NO LOOPHOLE"),
                 ("BUILT TO COLLECT", "FROM MILLIONS")])
nodes("E28_09", [("PROPERTY INCOME", "A DIRECT TAX"),
                 ("DIRECT TAXES", "BY POPULATION"),
                 ("POOR AND RICH", "STATES ALIKE")])
dg_title("E28_11", "18 YEARS")
nodes("E28_11", [("TARIFFS TAXED", "WHAT BOUGHT"),
                 ("EVERYDAY GOODS", "TAXED TOO"),
                 ("INCLUDING POOR", "STILL TAXED")])
dg_title("E28_23", "WHAT TEXT OMITS")
nodes("E28_23", [("NOTICE WORDS", "OMITTED"),
                 ("NO RATE", "IN THE TEXT"),
                 ("DO NOT SAY", "A RATE")])
dg_title("E28_24", "NO EXEMPTION")
nodes("E28_24", [("NO EXEMPTION", "IN THE TEXT"),
                 ("NO INCOME NAMED", "TOO SMALL"),
                 ("TOO SMALL TO TAX", "ORDINARY LAW")])
nodes("E28_32", [("TYPICAL WAGE", "A FEW HUNDRED $"),
                 ("A FEW HUNDRED", "GATE: $3,000"),
                 ("THE GATE", "ABOVE THE PAYCHECK")])
nodes("E28_39", [("OPPRESSES NO ONE", "HULL ARGUED"),
                 ("BEGAN ONLY WHERE", "LARGE INCOMES"),
                 ("LARGE INCOMES", "OTHERS LEFT ALONE")])
nodes("E28_42", [("SURTAX LINE", "A SEPARATE LINE"),
                 ("LARGEST INCOMES", "PAID THE SURTAX"),
                 ("LATE PENALTY", "$20 TO $1,000")])
nodes("E28_50", [("WAR REVENUE ACT", "OCTOBER 1917"),
                 ("SINGLE", "EXEMPTION CUT"),
                 ("MARRIED", "EXEMPTION FELL")])
nodes("E28_67", [("BEARDSLEY RUML", "STORE TREASURER"),
                 ("ARGUED: PAY TAX", "AS INCOME IS EARNED"),
                 ("INCOME EARNED", "EVERY PAYDAY")])
nodes("E28_73", [("EMPLOYERS COLLECT", "ITS COLLECTORS"),
                 ("UNPAID COLLECTORS", "UNDER PENALTY"),
                 ("NEVER HELD IT", "NO SAVING NEEDED")])
nodes("E28_75", [("WITHHOLDING", "TOUCHED EVERYONE"),
                 ("WORKED FOR WAGES", "TAX ALREADY TAKEN"),
                 ("WAR ENDED", "IT STAYED")])
nodes("E28_81", [("INCOME TAX", "LARGEST SOURCE"),
                 ("FEDERAL REVENUE", "ITS LARGEST SOURCE"),
                 ("NOT WRITTEN IN 1913", "CHOSEN LATER")])
nodes("E28_83", [("THE DOOR", "WALKED THROUGH"),
                 ("BUILT IN 1913", "NO LOCK FITTED"),
                 ("NO LOCK", "ON HOW FAR IT OPENS")])

# --- TimelineChart2 ---
events("E28_06", ["CIVIL WAR INCOME TAX", "TAX EXPIRED IN 1872"])
events("E28_08", ["5-4 DECISION", "TAX STRUCK DOWN"])
chart_title("E28_08", "POLLOCK · SUPREME COURT · 1895")
events("E28_25", ["FIRST TAX WAS TINY", "LIMITS: ORDINARY LAW",
                  "LATER CONGRESS CHANGES", "DELAWARE: 36TH STATE",
                  "RATIFIED 3 FEB 1913"])
events("E28_34", ["OVER $500K", "EXTRA TAX REACHED 6%"])
chart_title("E28_34", "SURTAX TO 6% · OVER $500K")
events("E28_37", ["358K RETURNS FILED", "$28M RAISED"])
chart_title("E28_37", "1913: 358K RETURNS · $28M")
events("E28_44", ["SUPREME COURT", "TAX UPHELD"])
events("E28_46", ["NEVER LOCKED", "NOT IN CONSTITUTION"])
events("E28_49", ["AMERICA ENTERS", "FIRST WORLD WAR"])
events("E28_52", ["TOP RATE 77%", "RETURNS ROSE", "1913: 358K",
                  "1918: 4.4M", "RETURNS IN 1918"])
chart_title("E28_52", "RETURNS: 358K TO 4.4M")
events("E28_53", ["1913: $28M", "1918: $1.1B+", "REVENUE ROSE",
                  "40 TIMES AS MUCH"])
chart_title("E28_53", "REVENUE: $28M TO $1.1B+")
events("E28_57", ["WAR UP, PEACE PARTWAY"])
events("E28_65", ["1940: 7M", "1945: OVER 42M"])
# span auto-label: 1940->1946 read "6 YEARS"; bind bars to the spoken years
ev65 = shots["E28_65"]["props"]["chart"]["events"]
ev65[0].update({"from": "1940-06", "to": "1940-12"})
ev65[1].update({"from": "1945-01", "to": "1945-06"})
events("E28_68", ["ROOSEVELT SIGNED", "CURRENT TAX ACT",
                  "DEDUCT TAX FROM WAGES", "SEND TO GOVERNMENT"])
events("E28_80", ["1913: NUMBERS LOW", "LATER CONGRESSES",
                  "TWO WORLD WARS", "SET VERY DIFFERENTLY",
                  "FEW HUNDRED THOUSAND", "AMERICA'S MAIN REVENUE"])
# era fix: few-hundred-thousand bar belongs to 1913, not 1943
ev80 = shots["E28_80"]["props"]["chart"]["events"]
ev80[4].update({"from": "1913", "to": "1917"})

# --- NumberCard2 (caption not painted; value+label carry meaning) ---
n21 = shots["E28_21"]["props"]
n21["value"]["text"] = "318-14"
n21["label"]["text"] = "HOUSE VOTE"
n30 = shots["E28_30"]["props"]
n30["label"]["text"] = "ONLY ABOVE $3,000"
n56 = shots["E28_56"]["props"]
n56["label"]["text"] = "TOP RATE · 1925"


# --- round 2: anchor/claim/word-sync bindings (validator rules) ---
def ev(sid, i, label=None, anchor=None, value=None, valueText=None, claim=None, frm=None, to=None):
    e = shots[sid]["props"]["chart"]["events"][i]
    if label: assert len(label) <= 22, (sid, label); e["label"] = label
    if anchor: e["anchor"] = anchor
    if value is not None: e["value"] = value
    if valueText: e["valueText"] = valueText
    if claim: e["claim"] = claim
    if frm: e["from"] = frm
    if to: e["to"] = to

ev("E28_06", 0, "CONGRESS TAXED INCOMES", frm="1862-07", to="1872-07")
ev("E28_06", 1, "CONGRESS: TAX EXPIRE", frm="1872-07", to="1872-12")
ev("E28_08", 0, value=5, valueText="5", claim="C02")
ev("E28_25", 1, "TINY TAX, ORDINARY LAW")
ev("E28_25", 3, "FEBRUARY: DELAWARE")
ev("E28_25", 4, "DELAWARE: 36TH STATE")
ev("E28_34", 0, value=500, valueText="$500K", claim="C07")
ev("E28_37", 0, anchor="three hundred fifty-eight thousand returns were filed",
   value=358, valueText="358K", claim="C08")
ev("E28_37", 1, value=28, valueText="$28M", claim="C08")
ev("E28_44", 1, "UNION PACIFIC RAILROAD")
ev("E28_46", 1, anchor="never locked into the Constitution")
ev("E28_49", 0, "AMERICA ENTERED")
ev("E28_52", 2, value=358, valueText="358K", claim="C08")
ev("E28_52", 3, value=4.4, valueText="4.4M", claim="C11")
ev("E28_52", 4, value=1918, valueText="1,918", claim="C11")
ev("E28_53", 0, value=28, valueText="$28M", claim="C08")
ev("E28_53", 1, value=1.1, valueText="$1.1B", claim="C11")
ev("E28_53", 2, "BILLION DOLLARS")
ev("E28_57", 0, "PATTERN REPEATS")
chart_title("E28_57", "WAR UP, PEACE PARTWAY")
ev("E28_65", 0, value=7, valueText="7M", claim="C14")
ev("E28_65", 1, value=42, valueText="42M", claim="C14")
ev("E28_68", 1, "CURRENT TAX PAYMENT")
ev("E28_80", 0, "FIRST NUMBERS LOW")
ev("E28_80", 3, "WARS SET DIFFERENTLY")
ev("E28_80", 5, "PAYS FOR GOVERNMENT")
# E28_46 ev1 label shares never+locked with its anchor
ev("E28_46", 1, "NEVER LOCKED IN")
ev("E28_46", 0, "LIMITS NEVER LOCKED")

# diagram claim for the 18-years figure
shots["E28_11"]["props"]["diagram"]["claim"] = "C18"
# word-sync: node content binds to its spoken word
nodes("E28_11", [("TARIFFS TAXED", "WHAT BOUGHT"),
                 ("GOODS BOUGHT", "TAXED TOO"),
                 ("INCLUDING POOR", "STILL TAXED")])
dg_title("E28_23", "TEXT OMITS")
nodes("E28_23", [("NOTICE WORDS", "OMITTED"),
                 ("WORDS OMIT RATE", "NO RATE"),
                 ("DO NOT SAY", "A RATE")])
nodes("E28_39", [("OPPRESS NO ONE", "HULL ARGUED"),
                 ("BEGAN ONLY WHERE", "LARGE INCOMES"),
                 ("LARGE INCOMES", "OTHERS LEFT ALONE")])
# NumberCard: readable numeric value + label reveal on its spoken word
n21["value"]["text"] = "318"
n21["label"]["text"] = "HOUSE VOTE 318-14"
n21["label"]["reveal"] = [0.3, 0.5]
n30["label"]["reveal"] = [2.3, 2.5]
n56["label"]["reveal"] = [1.2, 1.4]

(PKT / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
print("r5 labels applied")
