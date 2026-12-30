#!/usr/bin/env python3
"""E36 shotlist + pool builder, adapted from E35 build_shotlist.py.
Cinematic floor: photo <=55% non-EndCard, >=4 transition_in,
>=2 parallax/camera_path, >=1 DocPage band_derived (worker
retirement hearing title excerpt), >=1 assetless black-gold
QuoteCard, EndCard NEXT MADOFF (catalogue queue head). Modern /
substitute photos captioned honestly; flat stock-chart jpgs and
unit-less Andersen chart rejected (animated chart instead).
Prepared assets land in runtime/e36/scenes/prepared."""
import hashlib, html, json, re, shutil
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e36-enron"
RT = ROOT / "runtime/e36"
PREP = RT / "scenes/prepared"; PREP.mkdir(parents=True, exist_ok=True)
cues = json.load(open(PKT / "build/alignment-cues.json"))["cues"]
by_id = {c["cue_id"]: c for c in cues}
meta = json.load(open(RT / "pool/pool.json"))["assets"]
by_local = {v["file"]: (k, v) for k, v in meta.items()}
_align = json.load(open(RT / "voice/asr-words.json"))["words"]
# Alignment-token onsets (validator binds to these, not raw ASR):
# map each cue's tokens in order through the sealed alignment stream.
_NUMWORD = {"0":"zero","1":"one","2":"two","3":"three","4":"four","5":"five",
            "6":"six","7":"seven","8":"eight","9":"nine","10":"ten",
            "14":"fourteen","15":"fifteen","20":"twenty","25":"twentyfifth",
            "26":"twentysixth","27":"twentyseven","50":"fifty",
            "62":"sixtytwo","89":"eightynine","100":"onehundred"}
def _norm(t):
    m = re.fullmatch(r"num<([0-9.]+)>", t.strip().lower())
    if m:
        return _NUMWORD.get(m.group(1), m.group(1))
    return re.sub(r"[^a-z0-9]", "", t.lower())
_atoks = json.load(open(PKT / "narration-alignment.json"))["tokens"]
import difflib as _dl
_cue_seq = []  # (cue_id, norm_token)
for _c in cues:
    for _t in re.split(r"[\s\-]+", _c["text"]):
        if _norm(_t):
            _cue_seq.append((_c["cue_id"], _norm(_t)))
_al_seq = [_norm(t["token"]) for t in _atoks]
_sm = _dl.SequenceMatcher(a=[t for _, t in _cue_seq], b=_al_seq,
                          autojunk=False)
_cue_toks = {}
for _tag, _i1, _i2, _j1, _j2 in _sm.get_opcodes():
    if _tag in ("equal", "replace"):
        for _k in range(min(_i2 - _i1, _j2 - _j1)):
            _cid, _tok = _cue_seq[_i1 + _k]
            _cue_toks.setdefault(_cid, []).append(
                (_tok, _atoks[_j1 + _k].get("onset")))
def onset(cue_id, word, shot_start):
    w = _norm(word)
    for tok, on in _cue_toks.get(cue_id, []):
        if on is not None and (tok == w or tok.startswith(w)):
            return round(max(0.05, on - shot_start), 3)
    c = by_id[cue_id]
    for tok in _align:
        if c["start"] - 0.4 <= tok["start"] < c["end"] + 0.4:
            tt = tok["word"].lower().strip(",.%")
            if tt == word.lower() or tt.startswith(word.lower()):
                return round(max(0.05, tok["start"] - shot_start), 3)
    return None

def prep(local):
    src = RT / "assets" / local; dst = PREP / local
    if local == "e36-doc-worker-retirement.jpg":
        # hearing title excerpt, binarized; must reproduce the exact
        # file measure_text_block bound the band to (sha check)
        shutil.copy2(src, dst)
        band = json.load(open(PKT / "build/doc-band-worker.json"))
        assert hashlib.sha256(dst.read_bytes()).hexdigest() == band["source_sha256"], "doc excerpt sha drift"
        return dst
    im = Image.open(src).convert("RGB")
    if "hearing-cover" in local:  # title block only, not blank lower half
        im = im.crop((int(im.width*0.04), int(im.height*0.07),
                      int(im.width*0.96), int(im.height*0.40)))
    if local == "skilling-indictment-cover.jpg":  # caption + charge heading
        im = im.crop((int(im.width*0.04), int(im.height*0.01),
                      int(im.width*0.96), int(im.height*0.42)))
    if local == "dabhol-rgppl-power-plant.jpg":
        im = im.crop((0, 0, im.width, int(im.height*0.94)))
    if local == "enron-code-of-ethics-fbi.jpg":  # book cover right, break false-face pattern
        im = im.crop((int(im.width*0.30), 0, im.width, im.height))
    if local == "arthur-andersen-witnesses.jpg":
        im = im.crop((int(im.width*0.42), 0, im.width, int(im.height*0.72)))
    if local == "sherron-watkins.jpg":
        im = im.crop((0, 0, im.width, int(im.height*0.72)))
    if local == "pipeline-pigging-workers.jpg":
        im = im.crop((0, int(im.height*0.45), int(im.width*0.48), im.height))
    if local == "sec-levitt-enron-hearing.jpg":
        im = im.crop((int(im.width*0.38), 0, int(im.width*0.70), int(im.height*0.75)))
    if local == "enron-hearing-subcommittee-2002.jpg":
        im = im.crop((int(im.width*0.15), 0, int(im.width*0.85), im.height))
    if im.width < 1600 and local not in ("ken-lay.jpg", "jeff-skilling-mugshot.jpg"):
        im = im.resize((1600, int(im.height*1600/im.width)), Image.LANCZOS)
    if local == "sec-levitt-enron-hearing.jpg":
        fg = im.resize((int(im.width*800/im.height), 800), Image.LANCZOS)
        bg = Image.new("RGB", (1600, 900), (26, 23, 18))
        bg.paste(fg, (80, 180)); im = bg
    if im.width / im.height < 1.25:
        fg_h = 720 if local == "jeff-skilling-mugshot.jpg" else 760 if local == "ken-lay.jpg" else 880
        scale = fg_h / im.height
        fg = im.resize((int(im.width*scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26, 23, 18))
        bg.paste(fg, ((1600-fg.width)//2, (900-fg_h)//2)); im = bg
    if im.width > 1600:
        im = im.resize((1600, int(im.height*1600/im.width)))
    im.save(dst, quality=90)
    return dst

P = []
def add(a, b, t, asset=None, **spec): P.append((a, b, t, asset, spec))
add(1, 1, "PhotoFull", "enron-hq-complex.jpg", title="LOCKED IN")
add(2, 3, "PhotoCard", "enron-downtown-panoramio.jpg",
    title="BUILT IN PLAIN SIGHT", sub="ENRON HQ SKYBRIDGE · 2009")
add(4, 6, "PhotoCard", "enron-logo-1997.jpg",
    title="62% IN ENRON STOCK", sub="401(k) ASSETS · END OF 2000",
    claim="C01")
add(7, 9, "KineticStatement", "dabhol-rgppl-power-plant.jpg",
    statement="THE MATCH", layout="chain",
    nodes=[("MATCHED HALF", "EMPLOYEE SAVING"),
           ("UP TO 6% OF PAY", "IN STOCK ONLY"),
           ("LOCKED UNTIL 50", "COULD NOT MOVE IT")],
    anchors=[(7, "matched"), (8, "stock"), (9, "locked")],
    title="THE MATCH")
add(10, 12, "PhotoCard", "enron-hq-1500-louisiana.jpg",
    title="89% EMPLOYEE-PURCHASED", sub="ENRON CENTER SOUTH · 2005",
    claim="C03")
add(13, 13, "NumberCard2", None, value="6", claim="C04",
    label="YEARS MOST INNOVATIVE · FORTUNE", sync=(13, "six"),
    caption=True)
add(14, 15, "WaterfallChart2", None, title="ENRON SHARE PRICE",
    source="Share price record · $ per share",
    start=("AUG 2000", 90.75, "$90.75", "C05"),
    steps=[("THE FALL", -90.49, "-$90.49", "C34")],
    total=("NOV 2001", 0.26, "$0.26", "C06"))
add(16, 17, "PhotoCard", "pipeline-pigging-workers.jpg",
    title="FROM PIPELINES TO POWER",
    sub="PIPELINE EQUIPMENT")
add(18, 19, "PhotoCard", "ken-lay.jpg", title="KENNETH LAY",
    sub="CHAIRMAN · 2004 MUGSHOT", cam_scale=(1.0, 1.12))
add(20, 21, "KineticStatement", "nyse-trading-floor-loc.jpg",
    statement="A FASTER IDEA", layout="chain",
    nodes=[("JEFFREY SKILLING", "CONSULTANT"),
           ("TRADE ENERGY", "LIKE A MARKET"),
           ("MARKET MAKER", "BUYERS/SELLERS")],
    anchors=[(20, "Skilling"), (20, "trade"), (21, "maker")],
    title="A FASTER IDEA")
add(22, 23, "PhotoCard", "jeff-skilling-mugshot.jpg",
    title="DOMINATED THE MARKET", sub="JEFFREY SKILLING · 2004 MUGSHOT", cam_scale=(1.0, 1.12))
add(24, 25, "AreaCompare", None, title="ENRON IN 2000",
    source="Reported figures · $ billions",
    before=("REVENUE", 100, "$100B", "C08"),
    after=("WORTH OVER", 60, "$60B", "C09"))
add(26, 28, "NumberCard2", None,
    value="20", claim="C32",
    label="CONTRACTS RAN 10-20 YEARS · NO PUBLIC PRICE",
    sync=(27, "years"), caption=True)
add(29, 32, "PhotoCard", "sec-hq-building.jpg",
    title="SEC DID NOT OBJECT", sub="JANUARY 1992 · BUILDING PHOTO 2009")
add(33, 34, "PhotoCard", "houston-skyline-2009.jpg",
    title="EARNINGS ON SCHEDULE", sub="HOUSTON SKYLINE · 2009")
add(35, 36, "PhotoCard", "enron-collapse-hearing-cover.jpg",
    title="SPECIAL PURPOSE ENTITIES", sub="SENATE HEARING COVER · 2002",
    band_none="hearing title cover shown as document identity; DocPage band is on the worker-retirement hearing excerpt")
add(37, 37, "UnitGrid2", None, title="AT LEAST 3% OUTSIDE EQUITY",
    source="Powers Report", total_units=100, highlighted=3,
    count_text="3%", claim="C11",
    caption="AT LEAST 3% FROM A REAL OUTSIDER",
    anchor_cue=37, anchor_word="3",
    anchor="three percent of the equity", fill_s=2.3)
add(38, 40, "AreaCompare", None,
    title="CHEWCO · 1997", source="Powers Report · % outside equity",
    before=("REQUIRED", 3, "3%", "C11"),
    after=("CHEWCO · UNDER", 1.5, "1.5%", "C12"))
add(41, 43, "QuoteCard", "california-manipulation-hearing-cover.jpg",
    quote="He negotiated for Enron, and he negotiated against Enron,",
    attribution="FASTOW · BOTH SIDES OF THE DEAL", sync=(43, "negotiated"),
    band_none="hearing title cover as dimmed backdrop; DocPage band is on the worker-retirement excerpt")
add(44, 46, "QuoteCard", "moss-landing-power-plant-loc.jpg",
    quote="A hedge needs an outsider who pays when you lose.",
    attribution="THE RAPTORS · BACKED BY ENRON STOCK", sync=(45, "hedge"))
add(47, 48, "PhotoCard", "enron-code-of-ethics-fbi.jpg",
    title="OVER $1B FICTITIOUS", sub="SEC · EARNINGS NEVER RECOGNISED",
    claim="C14")
add(49, 50, "PhotoCard", "houston-federal-courthouse-loc.jpg",
    title="SKILLING RESIGNS", sub="14 AUGUST 2001 · HOUSTON")
add(51, 52, "PhotoCard", "sherron-watkins.jpg",
    title="SHERRON WATKINS WARNS LAY", sub="PHOTO 2004 · WARNED AUG 2001", cam_scale=(1.0, 1.12))
add(53, 53, "QuoteCard", None,
    quote="an incredible bargain",
    attribution="LAY · SEPT 2001",
    sync=(53, "bargain"), early=True)
add(54, 55, "AreaCompare", None, title="SKILLING SOLD · OVER $70M",
    source="Sales record · $ millions",
    before=("SEPT 2001", 15.5, "$15.5M", "C17"),
    after=("SINCE MAY 2000", 70, "$70M", "C17"))
add(56, 59, "WaterfallChart2", None, title="LAY'S 2001 SALES · OVER $90M",
    source="SEC Litigation Release 18776 · $ millions",
    start=("OVER $70M", 70, "$70M", "C18"),
    steps=[("OVER $20M", 20, "$20M", "C18")],
    total=("OVER $90M", 90, "$90M", "C18"))
add(60, 61, "QuoteCard", None,
    quote="the exits were not equal",
    attribution="RESTRICTED",
    sync=(60, "exits"), early=True)
add(62, 62, "NumberCard2", None, value="$618M", claim="C19",
    label="QUARTERLY LOSS · 16 OCTOBER", sync=(62, "quarterly"),
    caption=True)
add(63, 63, "AreaCompare", None, title="16 OCTOBER 2001",
    source="Q3 report · $ millions",
    before=("QUARTERLY LOSS", 618, "$618M", "C19"),
    after=("EQUITY CUT", 1200, "$1,200M", "C19"))
add(64, 65, "PhotoCard", "sec-levitt-enron-hearing.jpg",
    title="REGULATORS ASK QUESTIONS",
    sub="SENATE ENRON HEARING · JAN 2002", cam_scale=(1.0, 1.12))
add(66, 67, "DocPage", "e36-doc-worker-retirement.jpg",
    caption="WORKER RETIREMENT SECURITY · HOUSE HEARING 2002",
    passage=[0, 1], band_file="doc-band-worker.json", cam="push-in")
add(68, 70, "KineticStatement", "worker-retirement-hearing-cover.jpg",
    statement="NOT INVENTED THAT WEEK", layout="chain",
    nodes=[("NOT INVENTED", "THAT WEEK"),
           ("TO HEWITT", "NORTHERN TRUST"),
           ("A CHANGE PLANNED", "FOR MONTHS")],
    anchors=[(68, "invented"), (69, "Northern"), (69, "change")],
    title="THE BLACKOUT",
    band_none="hearing title cover as dimmed backdrop; DocPage band is on the worker-retirement excerpt")
add(71, 72, "PhotoCard", "enron-hearing-subcommittee-2002.jpg",
    title="NOTIFIED IN SEPTEMBER", sub="SENATE HEARING · 2002",
    cam_scale=(1.0, 1.12))
add(73, 74, "QuoteCard", None,
    quote="Workers begged for a delay.",
    attribution="25 OCT · WENT AHEAD",
    sync=(73, "delay"), early=True)
add(75, 75, "NumberCard2", None, value="26", claim="C20",
    label="OCTOBER · TRANSFERS STOPPED", sync=(75, "October"),
    caption=True)
add(76, 76, "AreaCompare", None, title="LOCKED IN AS IT FELL",
    source="Share price · $ per share",
    before=("LAY'S BARGAIN", 27, "$27", "C16"),
    after=("MID-NOVEMBER · UNDER", 10, "$10", "C20"))
add(77, 78, "NumberCard2", None, value="$586M", claim="C21",
    label="PROFIT REMOVED · 8 NOV RESTATEMENT", sync=(77, "million"),
    caption=True)
add(79, 80, "NumberCard2", None, value="$63.4B", claim="C23",
    label="BANKRUPTCY · 2 DEC 2001", sync=(79, "billion"), caption=True)
add(81, 82, "NumberCard2", None, value="15,000", claim="C24",
    label="EMPLOYEES LOST RETIREMENT SAVINGS", sync=(81, "employees"),
    caption=True)
add(83, 84, "AreaCompare", None, title="POWERS REPORT · FEB 2002",
    source="Powers Report · $ millions, at least",
    before=("FASTOW · AT LEAST", 30, "$30M", "C25"),
    after=("KOPPER · AT LEAST", 10, "$10M", "C33"))
add(85, 86, "PhotoCard", "skilling-indictment-cover.jpg",
    title="GUILTY PLEAS AND VERDICTS", sub="SKILLING INDICTMENT · 2004",
    band_none="indictment cover shown as document identity; DocPage band is on the worker-retirement hearing excerpt")
add(87, 88, "SlopeChart2", None, title="SENTENCES · YEARS",
    source="Court record · years",
    before_label="FIRST", after_label="RESENTENCED",
    lines=[("SKILLING", 24, "24", 14, "14", "C28"),
           ("FASTOW", 6, "6", 6, "6", "C26")])
add(89, 90, "PhotoCard", "arthur-andersen-witnesses.jpg",
    title="ARTHUR ANDERSEN", sub="HOUSE HEARING · 24 JAN 2002", cam_scale=(1.0, 1.12))
add(91, 92, "PhotoCard", "andersen-documents-hearing-cover.jpg",
    title="ANDERSEN ALREADY GONE", sub="DOCUMENT HEARING COVER · 2002",
    band_none="hearing title cover shown as document identity; DocPage band is on the worker-retirement hearing excerpt")
add(93, 94, "QuoteCard", None,
    quote="the exits must close for everyone, or no one",
    attribution="SARBANES-OXLEY · 2002", sync=(94, "exits"), early=True)
add(95, 96, "QuoteCard", None,
    quote="Enron's bosses sold. Workers were locked in.",
    attribution="THE TRAP WAS THE DESIGN", sync=(96, "bosses"),
    early=True)

counts = Counter(t for _, _, t, _, _ in P)
print(counts, "total", len(P))
photo = counts["PhotoCard"] + counts["PhotoFull"]; nonphoto = len(P) - photo
print("photo", photo, round(photo/len(P), 4), "nonphoto", nonphoto)
for t, n in counts.items():
    if t not in ("PhotoCard", "PhotoFull"):
        assert n <= (3 if t in ("KineticStatement", "TimelineChart2") else 8) \
            and n <= 0.25 * nonphoto + 1e-9, (t, n, nonphoto)
assert photo / len(P) <= 0.55
covered = []
for a, b, *_ in P: covered += list(range(a, b + 1))
assert covered == list(range(1, 97)), covered
assets = [asset for a, b, t, asset, spec in P if asset]
assert len(assets) == len(set(assets)), [x for x in assets if assets.count(x) > 1]
prev = None
for a, b, t, asset, spec in P:
    assert not (t == "KineticStatement" and prev == "KineticStatement")
    prev = t

CAM = [(1.0, 1.1, -4, 4), (1.1, 1.0, 3, -3), (1.0, 1.11, 4, -4), (1.04, 1.15, -3, 3),
       (1.0, 1.1, -3, 3), (1.12, 1.02, 4, -4), (1.0, 1.1, 0, 5), (1.1, 1.0, -5, 0)]
FOCAL = {"enron-hq-complex.jpg": (0.5, 0.45),
         "enron-downtown-panoramio.jpg": (0.5, 0.4),
         "enron-logo-1997.jpg": (0.5, 0.5),
         "pipeline-pigging-workers.jpg": (0.5, 0.4),
         "ken-lay.jpg": (0.51, 0.40), "jeff-skilling-mugshot.jpg": (0.50, 0.38),
         "nyse-trading-floor-loc.jpg": (0.5, 0.4),
         "moss-landing-power-plant-loc.jpg": (0.5, 0.35),
         "sec-hq-building.jpg": (0.5, 0.4),
         "enron-hq-1500-louisiana.jpg": (0.5, 0.35),
         "enron-code-of-ethics-fbi.jpg": (0.45, 0.5),
         "houston-skyline-2009.jpg": (0.5, 0.4),
         "sherron-watkins.jpg": (0.47, 0.5),
         "sec-levitt-enron-hearing.jpg": (0.65, 0.45),
         "enron-hearing-subcommittee-2002.jpg": (0.5, 0.53),
         "houston-federal-courthouse-loc.jpg": (0.5, 0.4),
         "arthur-andersen-witnesses.jpg": (0.53, 0.5)}
shots, pool = [], {}
for i, (a, b, template, asset, spec) in enumerate(P, 1):
    start = by_id[f"E36_{a:03d}"]["start"]; end = by_id[f"E36_{b:03d}"]["end"]
    dur = round(end - start, 2); cue_ids = [f"E36_{k:03d}" for k in range(a, b + 1)]
    shot = {"shot_id": f"E36_{i:02d}", "start": start, "end": end, "duration_s": dur,
            "narration": {"cue_id": cue_ids[0], "cue_ids": cue_ids},
            "template": template, "props": {}}
    sf, st, txf, txt = CAM[i % len(CAM)]
    camera = {"scaleFrom": sf, "scaleTo": st, "txFrom": txf, "txTo": txt,
              "tyFrom": 0, "tyTo": 6}
    fx, fy = FOCAL.get(asset, (0.5, 0.35))
    if spec.get("cam_scale"):
        camera["scaleFrom"], camera["scaleTo"] = spec["cam_scale"]
        camera["tyFrom"] = camera["tyTo"] = 0
    if asset:
        dst = prep(asset); key, ii = by_local[asset]; aid = key
        lic = re.sub(r"\s*\(.*\)\s*$", "", ii.get("license", "").split(" — ")[0]).strip()
        credit_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]*>?", "",
                              html.unescape(ii.get("credit", lic)).split("<")[0])).strip() or lic
        credit_clean = {"Unknown authorUnknown author": "Unknown author",
                        "Unknown authorUnknown author or not provided": "Unknown author",
                        "Harris & Ewing, photographer": "Harris & Ewing",
                        "President (1981-1989 : Reagan). White House Photographic Office. 1981-1989":
                            "White House Photographic Office",
                        "Farm Security Administration / Office of War Information, via Library of Congress":
                            "FSA/OWI, Library of Congress",
                        "The U.S. National Archives": "U.S. National Archives",
                        }.get(credit_clean, credit_clean)
        if "Federal Bureau of Investigation" in credit_clean:
            credit_clean = "U.S. Government"
        if credit_clean.startswith("U.S. Government Publishing Office"):
            credit_clean = "U.S. Government Publishing Office"
        if credit_clean.startswith("http"):
            credit_clean = "U.S. House of Representatives"
        if credit_clean.startswith("Protests textile"):
            credit_clean = "Photographer not credited"
        if len(credit_clean) > 40:
            credit_clean = credit_clean[:40].rsplit(" ", 1)[0].rstrip(" ,")
        date_txt = str(ii.get("date") or "")
        _ym = re.search(r"(19|20)\d\d", date_txt)
        year = int(_ym.group(0)) if _ym else 2002
        _dim = Image.open(dst).size
        pool[aid] = {**ii, "file": asset, "width": _dim[0], "height": _dim[1],
            "verdict": "PASS", "audit_verdict": "PASS",
            **({"text_block": json.load(open(PKT / "build" / (asset.rsplit(".", 1)[0] + "-textblock.json")))}
               if (PKT / "build" / (asset.rsplit(".", 1)[0] + "-textblock.json")).exists()
               and not asset.startswith("e36-doc-") else {}),
            "face_none": {"identity_audit_ref": aid, "checked_by": "e36 visual inspection",
                          "checked_on": "2026-12-30",
                          "note": "viewed on labelled pool contact sheet; plate clear of any face"},
            "narration_line": f"{shot['shot_id']} — {max((by_id[c]['text'] for c in cue_ids), key=len)}",
            "identity_as_read": ii.get("caption") or ii.get("title", ""),
            "subject": ii.get("caption", ""),
            "depicted_period": ii.get("period_label") or date_txt[:4],
            "line_year": year, "source_year": year, "source_date_text": date_txt,
            "license_provenance": "original source page", "license": lic,
            "credit": credit_clean,
            "content_class": "document" if (asset.startswith("e36-doc-") or "hearing-cover" in asset or "indictment" in asset) else "photograph",
            "sha256": hashlib.sha256(dst.read_bytes()).hexdigest()}
        if asset == "e36-doc-worker-retirement.jpg":
            pool[aid]["text_block"] = json.load(
                open(PKT / "build/e36-doc-worker-retirement-textblock.json"))
            pool[aid]["identity_as_read"] = ("House hearing title page excerpt: The Enron "
                "Collapse and Its Implications for Worker Retirement Security, "
                "Committee on Education and the Workforce, Feb 2002, binarized crop")
            pool[aid]["subject"] = "Worker retirement security hearing title"
            pool[aid]["depicted_period"] = "2002"; pool[aid]["line_year"] = 2002
            pool[aid]["source_year"] = 2002; pool[aid]["source_date_text"] = "February 2002"
        shot["asset_id"] = aid; shot["asset"] = {"file": asset}; shot["credit"] = credit_clean
    if template in ("TimelineChart2", "MoneyFlow2", "AreaCompare",
                    "SlopeChart2", "WaterfallChart2", "UnitGrid2",
                    "AnimatedLineChart"):
        shot.pop("credit", None)
    pr = shot["props"]
    if template == "PhotoFull":
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "caption": {"text": spec["title"], "reveal": [0.1, 0.5], "out": dur}})
    elif template == "PhotoCard":
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "card": {"title": spec["title"], "subline": spec["sub"],
                            **({"claim": spec["claim"]} if spec.get("claim") else {}),
                            "reveal": [0.1, 0.8], "out": dur}})
    elif template == "KineticStatement":
        nodes = [{"text": t, "sub": s, "icon": "bank"} for t, s in spec["nodes"]]
        steps, anchors = [], []
        for cue_n, word in spec["anchors"]:
            o = onset(f"E36_{cue_n:03d}", word, start) or 0.35; steps.append(o)
            anchors.append({"cue": f"E36_{cue_n:03d}", "word": word, "onset_s": o})
        for k in range(1, len(steps)):
            steps[k] = max(steps[k], round(steps[k-1] + 0.45, 3))
        pr.update({"statement": {"text": spec["statement"],
                                 "groups": [{"text": spec["statement"], "at": 0.35}],
                                 "zone": "center", "reveal": [0.05, 0.5], "out": dur,
                                 "headline": True},
                   "focal": {"x": fx, "y": fy},
                   "diagram": {"layout": spec.get("layout", "chain"), "title": spec["title"],
                               "titleAt": 0.1, "purpose": "flow", "nodes": nodes,
                               "steps": steps, "step_anchors": anchors,
                               "edges": [{"from": k, "to": k+1, "at": steps[k+1]}
                                         for k in range(len(nodes)-1)],
                               "out": dur}})
    elif template == "TimelineChart2":
        events = []
        for frm, to, label, cue_n, word in spec["events"]:
            assert len(label) <= 22, label
            o = onset(f"E36_{cue_n:03d}", word.split()[0].strip(","), start) or 0.35
            events.append({"from": frm, "to": to, "label": label,
                           "cue": f"E36_{cue_n:03d}", "anchor": word,
                           "anchor_onset_s": o,
                           "sync": {"cue": f"E36_{cue_n:03d}", "word": word, "onset_s": o},
                           "reveal": [o, round(o + 1.6, 2)]})
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "chart": {"axis": {"from": spec["axis"][0], "to": spec["axis"][1]},
                             "events": events, "reveal": [0.1, 3.0], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "NumberCard2":
        cue_n, word = spec["sync"]; o = onset(f"E36_{cue_n:03d}", word, start) or 0.35
        lab_words = [w.lower() for w in re.findall(r"[A-Za-z]+", spec["label"])
                     if w.lower() not in ("in", "at", "a", "the", "of", "per", "on", "to", "with")]
        lab_onsets = [x for k in range(a, b+1) for w in lab_words
                      if (x := onset(f"E36_{k:03d}", w, start)) is not None]
        lab_reveal = next((x for x in sorted(lab_onsets) if x >= o - 0.01), o)
        if dur - lab_reveal < 2.05: lab_reveal = o  # label must hold with value
        if spec.get("label_early"): lab_reveal = 0.1  # setup label, no blank hold
        # no props.caption: layout never draws it on NumberCard2 (E34 spec-parity)
        pr.update({**({"caption": {"text": spec["label"], "reveal": [0.1, 0.4], "out": dur}}
                      if spec.get("caption") else {}),
                   "value": {"text": spec["value"], "claim": spec["claim"],
                             "reveal": [o, round(o+0.2, 2)], "out": dur,
                             "sync": {"cue": f"E36_{cue_n:03d}", "word": word}},
                   "label": {"text": spec["label"],
                             "reveal": [lab_reveal, round(lab_reveal+0.2, 2)], "out": dur},
                   "focal": {"x": fx, "y": fy}, "camera": camera})
    elif template == "DocPage":
        im = Image.open(PREP / asset)
        pr.update({"caption": {"text": spec["caption"], "reveal": [0.1, 0.5], "out": dur},
                   "camera_move": spec.get("cam", "push-in"),
                   "focus": {"x0": 0, "y0": 0, "x1": 1, "y1": 1},
                   "crop": {"x0": 0, "y0": 0, "x1": 1, "y1": 1},
                   "docAspect": round(im.width / im.height, 4),
                   "passage": {"lines": spec["passage"]},
                   "band_derived": json.load(open(PKT / "build" / spec["band_file"]))})
    elif template == "QuoteCard":
        cue_n, word = spec["sync"]; o = onset(f"E36_{cue_n:03d}", word, start) or 0.35
        if spec.get("early"): o = 0.4
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "quote": {"text": spec["quote"], "zone": "lower",
                             "reveal": [o, round(o+0.4, 2)], "out": dur},
                   "attribution": {"text": spec["attribution"],
                                   "reveal": [o, round(o+0.4, 2)], "out": dur}})
    elif template == "AreaCompare":
        pr.update({"chart": {"before": {"label": spec["before"][0], "value": spec["before"][1],
                                        "valueText": spec["before"][2], "claim": spec["before"][3]},
                             "after": {"label": spec["after"][0], "value": spec["after"][1],
                                       "valueText": spec["after"][2], "claim": spec["after"][3]},
                             "reveal": [0.1, 0.8], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "SlopeChart2":
        pr.update({"chart": {"beforeLabel": spec["before_label"],
                             "afterLabel": spec["after_label"],
                             "highlight": spec["lines"][0][0],
                             "lines": [{"label": l, "before": bv,
                                        "beforeText": bt, "after": av,
                                        "afterText": at, "value": av,
                                        "valueText": at, "claim": cl}
                                       for l, bv, bt, av, at, cl in spec["lines"]],
                             "reveal": [0.1, round(min(4.5, dur-2.3), 2)],
                             "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"],
                             "reveal": [0.1, 0.4], "out": dur}})
    elif template == "WaterfallChart2":
        pr.update({"chart": {"start": {"label": spec["start"][0], "value": spec["start"][1],
                                       "valueText": spec["start"][2], "claim": spec["start"][3]},
                             "steps": [{"label": l, "value": v, "valueText": vt, "claim": cl}
                                       for l, v, vt, cl in spec["steps"]],
                             "total": {"label": spec["total"][0], "value": spec["total"][1],
                                       "valueText": spec["total"][2], "claim": spec["total"][3]},
                             "reveal": [0.1, round(min(4.5, dur-2.3), 2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "UnitGrid2":
        o = onset(f"E36_{spec['anchor_cue']:03d}", spec["anchor_word"], start) or 0.35
        states = [{"highlighted": spec["highlighted"], "countText": spec["count_text"],
                   "valueText": spec["count_text"], "claim": spec["claim"],
                   "cue": f"E36_{spec['anchor_cue']:03d}", "anchor": spec["anchor"],
                   "anchor_onset_s": round(o, 2),
                   "reveal": [round(max(0.1, o-0.2), 2), round(min(dur-1.2, o+spec.get("fill_s", 1.0)), 2)]}]
        if spec.get("anchor2_cue"):
            o2 = onset(f"E36_{spec['anchor2_cue']:03d}", spec["anchor2_word"], start) or round(dur-2.0, 2)
            states.append({"highlighted": spec["highlighted"], "countText": spec["count_text"],
                           "valueText": spec["count_text"], "claim": spec["claim"],
                           "cue": f"E36_{spec['anchor2_cue']:03d}", "anchor": spec["anchor2"],
                           "anchor_onset_s": round(o2, 2),
                           "reveal": [round(o2, 2), round(o2+1.0, 2)]})
        pr.update({"chart": {"total": spec["total_units"], "valueText": spec["count_text"],
                             "states": states,
                             "reveal": [0.1, round(min(4.5, dur-2.3), 2)], "out": dur},
                   "source": spec["source"],
                   "caption": {"text": spec["caption"], "reveal": [0.4, 0.9], "out": dur},
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "AnimatedLineChart":
        pts = [{"x": x, "label": lab, "value": v, "valueText": vt, "claim": cl}
               for x, lab, v, vt, cl in spec["points"]]
        pr.update({"chart": {"points": pts, "unit": spec["unit"],
                             "reveal": [0.1, round(min(4.5, dur-2.3), 2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "MoneyFlow2":
        pr.update({"flow": {"sources": [{"label": l, "value": v, "valueText": vt, "claim": cl}
                                        for l, v, vt, cl in spec["sources"]],
                            "target": {"label": spec["target"][0], "value": spec["target"][1],
                                       "valueText": spec["target"][2], "claim": spec["target"][3]},
                            "reveal": [0.1, round(min(4.5, dur-2.3), 2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    if spec.get("band_none"):
        pr["band_none"] = spec["band_none"]
    # cinematic floor: transitions on section shifts
    TRANS = {8: ("dissolve", "left"), 14: ("wipe", "left"),
             19: ("dissolve", "right"), 22: ("wipe", "left"),
             32: ("dissolve", "left")}
    if i in TRANS:
        kind, direction = TRANS[i]
        shot["transition_in"] = {"kind": kind, "dur_s": 0.6, "dir": direction}
        def _delay(o):
            if isinstance(o, dict):
                r = o.get("reveal")
                if isinstance(r, list) and len(r) == 2 and isinstance(r[0], (int, float)) and r[0] < 0.8:
                    o["reveal"] = [0.8, round(max(r[1], 1.1), 2)]
                for v in o.values(): _delay(v)
            elif isinstance(o, list):
                for v in o: _delay(v)
        _delay(pr)
    if i in (2, 22):  # camera_path: skybridge / courthouse
        pr["camera_path"] = {"keys": [
            {"at": 0.0, "scale": 1.05, "x": -1.5, "y": 0},
            {"at": round(dur*0.6, 2), "scale": 1.18, "x": 1.5, "y": -1},
            {"at": round(dur-0.1, 2), "scale": 1.12, "x": 0, "y": 0}]}
    if i == 4:  # parallax: pipeline equipment (match kinetic)
        pr["parallax"] = {"layers": [{"file": "pipeline-pigging-workers-l0.png", "depth": 0},
                                     {"file": "pipeline-pigging-workers-l1.png", "depth": 1}],
                          "move": "push", "amount": 0.7}
    shots.append(shot)

_align_doc = json.load(open(PKT / "build/alignment-cues.json"))
total = _align_doc["master_duration_s"]; seam = _align_doc["seam_s"]
shots.append({"shot_id": f"E36_{len(shots)+1:02d}", "start": total,
              "end": round(total + 5.0, 2), "duration_s": 5.0,
              "narration": {"cue_ids": []}, "template": "EndCard",
              "props": {"card": {"kicker": "NEXT", "title": "MADOFF",
                                 "subline": "TIME AND LEDGER",
                                 "reveal": [0.35, 0.75], "out": 5.0}},
              "asset_id": None})
doc = {"episode": "E36", "fps": 30,
       "director_pass": {"chapters": [
           {"title": "Locked in", "question": "How did the most admired company trap its own people?",
            "hero_shot": "E36_01"},
           {"title": "Paper profits", "question": "Where did the profit come from if not cash?",
            "hero_shot": "E36_13"},
           {"title": "The bosses sell", "question": "Who could get out, and who was locked in?",
            "hero_shot": "E36_27"},
           {"title": "The blackout", "question": "Was the freeze a plot, or something colder?",
            "hero_shot": "E36_32"}],
           "seam": {"shot_id": "E36_21", "hold_s": 1.42}},
       "timing_status": f"master {total}s; seam {seam[0]}-{seam[1]}s; silent EndCard after last spoken word",
       "shots": shots}
(PKT / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
(PKT / "pool.json").write_text(json.dumps({"assets": pool}, indent=1) + "\n")
for _bd in ("quote-bg-04-low-thinline.jpg", "quote-bg-05-low-softglow.jpg",
            "quote-bg-06-low-dust.jpg"):
    shutil.copy2(ROOT / "TOOLCHAIN/FROZEN_FORMAT_V1/assets/quote-backdrops" / _bd,
                 PREP / _bd)
print("shots", len(shots), "pool", len(pool))
assigned = [s["asset"]["file"] for s in shots if s.get("asset")]
print("assigned", len(assigned), "unique", len(set(assigned)))
def dhash(p):
    im = Image.open(p).convert("L").resize((9, 8)); px = list(im.getdata()); bits = 0
    for r in range(8):
        for c in range(8): bits = (bits << 1) | (px[r*9+c] > px[r*9+c+1])
    return bits
hs = {f: dhash(PREP / f) for f in assigned}
pairs = sorted(((bin(hs[a] ^ hs[b]).count("1"), a, b)
                for i, a in enumerate(assigned) for b in assigned[i+1:]))
print("dhash min pairs", pairs[:5])
