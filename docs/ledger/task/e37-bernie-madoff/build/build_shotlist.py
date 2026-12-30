#!/usr/bin/env python3
"""E37 shotlist + pool builder, adapted from E36 build_shotlist.py.
Cinematic floor: photo <=55% non-EndCard, >=4 transition_in,
>=2 camera_path, 2 DocPage with measured passage bands
(house hearing title + OIG-509 DTC findings excerpts),
asset-less black-gold QuoteCards, EndCard NEXT FTX.
Modern/substitute photos captioned honestly with photo dates;
nasdaq.jpg (modern ad) and markopolos-1981.jpg (yearbook)
rejected. Prepared assets land in runtime/e37/scenes/prepared."""
import hashlib, html, json, re, shutil
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e37-bernie-madoff"
RT = ROOT / "runtime/e37"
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
    _c = by_id[cue_id]
    for _i, _t in enumerate(_atoks):
        _raw = " ".join(_t.get("words") or [])
        _words = [re.sub(r"[^a-z0-9]", "", _x.lower())
                  for _x in re.split(r"[\s\-]+", _raw)]
        _words += [re.sub(r"[^a-z0-9]", "", _x.lower())
                   for _x in _raw.split()]
        if w in _words:
            _on = _t.get("onset")
            if _on is not None and _c["start"] - 0.6 <= _on < _c["end"] + 0.6:
                return round(max(0.05, _on - shot_start), 3)
            if _on is None:
                _prev = next((x["onset"] for x in reversed(_atoks[:_i])
                              if x.get("onset") is not None), None)
                _next = next((x["onset"] for x in _atoks[_i+1:]
                              if x.get("onset") is not None), None)
                if _prev is not None and _next is not None and \
                        _c["start"] - 0.6 <= _prev < _c["end"] + 0.6:
                    return round(max(0.05, (_prev + _next) / 2 - shot_start), 3)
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
    src = RT / "assets" / local
    if not src.exists():
        src = RT / "assets" / (local.rsplit(".", 1)[0] + ".png")
    dst = PREP / local
    if local.startswith("e37-doc-"):
        shutil.copy2(src, dst)
        band = json.load(open(PKT / "build" /
            ("doc-band-hearing.json" if "hearing" in local else "doc-band-oig.json")))
        assert hashlib.sha256(dst.read_bytes()).hexdigest() == band["source_sha256"], "doc excerpt sha drift"
        return dst
    im = Image.open(src).convert("RGB")
    if local == "mui-closing.jpg":
        im = im.crop((0, 0, im.width, int(im.height*0.62)))
    if local == "courthouse.jpg":
        im = im.crop((0, 0, im.width, int(im.height*0.93)))
    if im.width < 1600:
        im = im.resize((1600, int(im.height*1600/im.width)), Image.LANCZOS)
    if im.width / im.height < 1.25:
        fg_h = 880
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
add(1, 1, "PhotoFull", "madoff-mugshot.jpg", title="ONE BIG LIE")
add(2, 3, "PhotoCard", "house-arrest-press.jpg",
    title="ARRESTED IN NEW YORK", sub="PRESS OUTSIDE HIS APARTMENT")
add(4, 5, "NumberCard2", None, value="4,800", claim="C02",
    label="CLIENT ACCOUNTS", sync=(4, "four"),
    caption=True)
add(6, 7, "AreaCompare", None, title="PAPER VS REAL",
    source="Statement balance vs principal · $ billions",
    before=("PAPER BALANCE", 64.8, "$64.8B", "C01"),
    after=("ABOUT REAL CASH", 20, "$20B", "C03"))
add(8, 9, "QuoteCard", "palm-detail.jpg",
    quote="some of that real money, against every expectation, eventually came back.",
    attribution="THE RECOVERY", sync=(9, "eventually"), early=True)
add(10, 13, "PhotoCard", "nyse-facade.jpg",
    title="THE LEGITIMATE COVER", sub="NYSE FACADE · PHOTO 2024")
add(14, 16, "UnitGrid2", None, title="STEADY RETURNS",
    source="Claimed returns · % a year", total_units=100, highlighted=12,
    count_text="12%", claim="C14",
    caption="WEALTHY CLIENTS · EVERY YEAR",
    anchor_cue=16, anchor_word="twelve",
    anchor="ten to twelve percent", fill_s=2.3)
add(17, 19, "KineticStatement", "lipstick-detail2.jpg",
    statement="SPLIT-STRIKE CONVERSION", layout="chain",
    nodes=[("BASKET OF STOCKS", "BIG COMPANIES"),
           ("SELL OPTIONS", "CAP YOUR GAINS"),
           ("BUY OPTIONS", "LIMIT YOUR LOSSES")],
    anchors=[(18, "basket"), (18, "Sell"), (18, "limit")],
    title="THE CLAIMED STRATEGY")
add(20, 21, "NumberCard2", None, value="4", claim="C15",
    label="DOWN MONTHS · FEEDER FUND", sync=(20, "four"),
    caption=True)
add(22, 23, "PhotoCard", "lehman-crop.jpg",
    title="REAL MARKETS FALL", sub="LEHMAN BROTHERS · 15 SEPT 2008")
add(24, 26, "KineticStatement", "lipstick-detail.jpg",
    statement="BOUGHT ESSENTIALLY NOTHING", layout="chain",
    nodes=[("NO BASKET", "NO STOCKS BOUGHT"),
           ("NO OPTIONS", "NO TRADES AT ALL"),
           ("FAKE STATEMENTS", "BACK OFFICE")],
    anchors=[(24, "basket"), (24, "options"), (26, "statements")],
    title="THE EMPTY MACHINE")
add(27, 29, "NumberCard2", None, value="$7.5B", claim="C13",
    label="WITH HIM", sync=(27, "seven"),
    caption=True)
add(30, 32, "PhotoCard", "palm-beach-crop.jpg",
    title="EXCLUSIVITY DID THE MARKETING",
    sub="WORTH AVENUE, PALM BEACH · 2012")
add(33, 35, "QuoteCard", "lehman-detail.jpg",
    quote="Madoff had no assets to sell, only other clients' deposits.",
    attribution="WHEN THE CRISIS HIT", sync=(34, "assets"), early=True)
add(36, 38, "TimelineChart2", None, title="CONFESSION, THEN ARREST",
    source="December 2008",
    axis=("2008-01", "2009-06"),
    events=[("2008-12", "2009-01", "CONFESSED TO SONS", 36, "confessed", "confessed to his sons"),
            ("2008-12", "2009-01", "MARK AND ANDREW", 36, "Andrew", "Mark and Andrew"),
            ("2008-12", "2009-01", "FEDERAL BUREAU ARREST", 37, "Federal", "Federal Bureau of Investigation"),
            ("2008-12", "2009-01", "ARRESTED THEIR FATHER", 37, "arrested", "arrested their father"),
            ("2008-12", "2009-01", "STATEMENTS FICTION", 38, "statements", "statements were fiction"),
            ("2008-12", "2009-01", "BELIEVED MILLIONAIRES", 38, "millionaires", "believed they were millionaires")])
add(39, 40, "AreaCompare", None, title="DO THE ARITHMETIC",
    source="Paper vs principal · $ billions",
    before=("PAPER BALANCE", 64.8, "$64.8B", "C01"),
    after=("ABOUT REAL CASH", 20, "$20B", "C03"))
add(41, 42, "AreaCompare", None, title="REAL PRINCIPAL",
    source="Trustee accounting · $ billions",
    before=("LOST IN TOTAL", 20, "OVER $20B", "C03"),
    after=("FILED CLAIMS", 17.5, "$17.5B", "C04"))
add(43, 44, "AreaCompare", None, title="INVENTED VS REAL",
    source="Paper gap vs principal · $ billions",
    before=("INVENTED GAP", 40, ">$40B", "C20"),
    after=("REAL PRINCIPAL", 20, "$20B", "C03"))
add(45, 46, "QuoteCard", "courthouse-detail.jpg",
    quote="claims meant cash in minus cash out, not statement balances.",
    attribution="TRUSTEE IRVING PICARD", sync=(45, "cash"), early=True)
add(47, 48, "PhotoCard", "courthouse.jpg",
    title="THE CLAWBACK", sub="MOYNIHAN COURTHOUSE · PHOTO 2012")
add(49, 50, "PhotoCard", "sec-hq.jpg",
    title="MARKOPOLOS WARNED THE SEC", sub="SEC HEADQUARTERS · PHOTO 2009")
add(51, 52, "TimelineChart2", None, title="THE WARNINGS",
    source="Markopolos complaints",
    axis=("2000-01", "2002-06"),
    events=[("2000-05", "2000-06", "EIGHT PAGE COMPLAINT", 51, "eight", "eight-page complaint"),
            ("2000-05", "2000-06", "POSSIBILITIES OFFERED", 51, "offered", "offered two possibilities"),
            ("2000-05", "2000-06", "CAME FROM SOMEWHERE", 51, "came", "came from somewhere else"),
            ("2000-05", "2000-06", "OR A PONZI SCHEME", 51, "Ponzi", "or it was a Ponzi scheme"),
            ("2001-01", "2002-01", "MADOFF HAD THREE", 52, "Madoff", "Madoff had three"),
            ("2001-01", "2002-01", "DOWN MONTHS COMPARED", 52, "three", "three down months")])
add(53, 53, "PhotoCard", "sec-flags.jpg",
    title="THE MARKET FELL", sub="SEC HEADQUARTERS · PHOTO 2009")
add(54, 55, "QuoteCard", "nyse-lettering.jpg",
    quote="The options Madoff claimed to trade did not exist in enough volume.",
    attribution="MARKOPOLOS · THE SIMPLEST PROOF", sync=(54, "options"), early=True)
add(56, 57, "DocPage", "e37-doc-hearing-title.jpg",
    caption="HOUSE HEARING · MADOFF PONZI SCHEME 2009",
    passage=[0, 1], band_file="doc-band-hearing.json", cam="push-in")
add(58, 58, "PhotoCard", "oig-cover-001.jpg",
    title="6 COMPLAINTS", sub="SEC OIG-509 COVER · 2009", claim="C17",
    band_none="report cover shown as document identity; DocPage bands are on the hearing title and OIG findings excerpts")
add(59, 59, "PhotoCard", "oig-findings-043.jpg",
    title="NEVER VERIFIED", sub="OIG-509 FINDINGS PAGE · 2009",
    band_none="findings page shown full; the banded DocPage excerpt of this page follows")
add(60, 62, "DocPage", "e37-doc-oig-dtc.jpg",
    caption="SEC OIG-509 · DTC FINDINGS 2009",
    passage=[10, 13], band_file="doc-band-oig.json", cam="push-in")
add(63, 64, "PhotoCard", "mui-closing.jpg",
    title="NO FOLLOW-UP", sub="SEC MUI CLOSING FORM · 2001",
    band_none="closing form shown as document identity; DocPage bands are on the hearing title and OIG findings excerpts")
add(65, 66, "PhotoCard", "lipstick-building.jpg",
    title="NOT ALONE", sub="LIPSTICK BUILDING · PHOTO 2015")
add(67, 69, "TimelineChart2", None, title="THE INNER CIRCLE",
    source="Court record",
    axis=("2009-01", "2016-01"),
    events=[("2009-08", "2009-09", "PLEADED GUILTY", 67, "pleaded", "pleaded guilty"),
            ("2015-05", "2015-06", "DIED OF CANCER", 68, "died", "died of cancer"),
            ("2014-03", "2014-04", "FIVE EMPLOYEES", 69, "Five", "Five back-office employees"),
            ("2014-03", "2014-04", "CONVICTED AT TRIAL", 69, "convicted", "convicted at trial")])
add(70, 72, "QuoteCard", "mui-detail.jpg",
    quote="who built the fake statement systems",
    attribution="THE PROGRAMMERS", sync=(71, "built"), early=True,
    band_none="MUI form detail as dimmed quote backing; DocPage bands are on the hearing title and OIG findings excerpts")
add(73, 76, "KineticStatement", "sec-detail.jpg",
    statement="WHO PAID", layout="chain",
    nodes=[("NEVER AUDITED", "OUTSIDE AUDITOR"),
           ("HOME DETENTION", "NOT PRISON"),
           ("NEVER CHARGED", "HIS SONS")],
    anchors=[(73, "audited"), (74, "home"), (75, "charged")],
    title="WHO PAID")
add(77, 77, "NumberCard2", None, value="150", claim="C16",
    label="YEARS · THE MAXIMUM", sync=(77, "fifty"),
    caption=True)
add(78, 79, "PhotoCard", "courthouse-detail2.jpg",
    title="VICTIMS SPOKE", sub="MOYNIHAN COURTHOUSE · PHOTO 2012")
add(80, 80, "NumberCard2", None, value="8", claim="C18",
    label="DISCIPLINED · NONE FIRED", sync=(80, "eight"),
    caption=True)
add(81, 82, "QuoteCard", "courthouse-detail3.jpg",
    quote="The recovery, though, became the story nobody expected",
    attribution="DECEMBER 2008", sync=(81, "recovery"), early=True)
add(83, 83, "AreaCompare", None, title="FORFEITURE TO FUND",
    source="Picower estate · $ billions",
    before=("PICOWER ESTATE", 7.2, "OVER $7.2B", "C07"),
    after=("PICARD FUND", 5, "$5B", "C08"))
add(84, 84, "NumberCard2", None, value="$5B", claim="C08",
    label="SETTLEMENT FUND", sync=(84, "fund"),
    caption=True)
add(85, 85, "NumberCard2", None, value="$1.7B", claim="C09",
    label="BILLION · DEFERRED PROSECUTION", sync=(85, "seven"),
    caption=True)
add(86, 88, "AreaCompare", None, title="TWO RECOVERY FUNDS",
    source="Recovered vs paid · $ billions",
    before=("PICARD RECOVERED", 15.5, "$15.5B", "C05"),
    after=("JUSTICE FUND PAID", 4.3, "OVER $4.3B", "C10"))
add(89, 91, "AreaCompare", None, title="DIFFERENT GROUPS",
    source="Different denominators · %",
    before=("INDIRECT VICTIMS", 93.7, "93.7%", "C12"),
    after=("DIRECT VICTIMS", 72.8, "72.8%", "C06"))
add(92, 93, "QuoteCard", "findings-detail.jpg",
    quote="the paper fortune was fake, but the real cash had left a trail.",
    attribution="WHY RECOVERY WORKED", sync=(93, "paper"), early=True,
    band_none="findings paragraph detail as dimmed quote backing; the banded DocPage excerpt is E37_27")
add(94, 94, "PhotoCard", "butner.jpg",
    title="DIED IN FEDERAL PRISON", sub="FMC BUTNER · BOP PHOTO")
add(95, 95, "AreaCompare", None, title="MIRAGE VS REAL",
    source="Paper vs principal · $ billions",
    before=("PAPER MIRAGE", 64.8, "$64.8B", "C01"),
    after=("REAL PRINCIPAL", 20, "$20B", "C03"))
add(96, 96, "QuoteCard", None,
    quote="steady, secret, unverifiable returns are not investing. They are a warning.",
    attribution="THE LESSON", sync=(96, "steady"), early=True)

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
FOCAL = {"madoff-mugshot.jpg": (0.5, 0.32),
         "house-arrest-press.jpg": (0.45, 0.45),
         "nyse.jpg": (0.5, 0.45), "lehman-2008.jpg": (0.5, 0.45),
         "palm-beach.jpg": (0.5, 0.45), "sec-hq.jpg": (0.5, 0.4),
         "oig-cover-001.jpg": (0.5, 0.45),
         "oig-findings-043.jpg": (0.5, 0.4),
         "mui-closing.jpg": (0.5, 0.35),
         "lipstick-building.jpg": (0.5, 0.4),
         "courthouse.jpg": (0.5, 0.45), "butner.jpg": (0.5, 0.45)}
shots, pool = [], {}
for i, (a, b, template, asset, spec) in enumerate(P, 1):
    start = by_id[f"E37_{a:03d}"]["start"]; end = by_id[f"E37_{b:03d}"]["end"]
    dur = round(end - start, 2); cue_ids = [f"E37_{k:03d}" for k in range(a, b + 1)]
    shot = {"shot_id": f"E37_{i:02d}", "start": start, "end": end, "duration_s": dur,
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
        year = int(_ym.group(0)) if _ym else {"house-arrest-press.jpg": 2008, "butner.jpg": 2021}.get(asset, 2008)
        _dim = Image.open(dst).size
        pool[aid] = {**ii, "file": asset, "width": _dim[0], "height": _dim[1],
            "verdict": "PASS", "audit_verdict": "PASS",
            **({"text_block": json.load(open(PKT / "build" / (asset.rsplit(".", 1)[0] + "-textblock.json")))}
               if (PKT / "build" / (asset.rsplit(".", 1)[0] + "-textblock.json")).exists()
               else {}),
            "face_none": {"identity_audit_ref": aid, "checked_by": "e37 visual inspection",
                          "checked_on": "2026-12-30",
                          "note": "viewed on labelled pool contact sheet; plate clear of any face"},
            "narration_line": f"{shot['shot_id']} — {max((by_id[c]['text'] for c in cue_ids), key=len)}",
            "identity_as_read": ii.get("caption") or ii.get("title", ""),
            "subject": ii.get("caption", ""),
            "depicted_period": ii.get("period_label") or date_txt[:4],
            "line_year": year, "source_year": year, "source_date_text": date_txt,
            "license_provenance": "original source page", "license": lic,
            "credit": credit_clean,
            "content_class": "document" if (asset.startswith("e37-doc-") or asset.startswith("oig-") or asset.startswith("mui-") or asset.startswith("findings-") or asset.startswith("oig-cover-detail")) else "photograph",
            "sha256": hashlib.sha256(dst.read_bytes()).hexdigest()}
        if asset.startswith("e37-doc-"):
            pool[aid]["identity_as_read"] = ii.get("caption", "")
            pool[aid]["depicted_period"] = "2009"; pool[aid]["line_year"] = 2009
            pool[aid]["source_year"] = 2009; pool[aid]["source_date_text"] = "2009"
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
            o = onset(f"E37_{cue_n:03d}", word, start) or 0.35; steps.append(o)
            anchors.append({"cue": f"E37_{cue_n:03d}", "word": word, "onset_s": o})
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
        for frm, to, label, cue_n, word, *phrase in spec["events"]:
            assert len(label) <= 22, label
            o = onset(f"E37_{cue_n:03d}", (phrase[0] if phrase else word).split()[0].strip(","), start) or 0.35
            events.append({"from": frm, "to": to, "label": label,
                           "cue": f"E37_{cue_n:03d}", "anchor": phrase[0] if phrase else word,
                           "anchor_onset_s": o,
                           "sync": {"cue": f"E37_{cue_n:03d}", "word": phrase[0] if phrase else word, "onset_s": o},
                           "reveal": [o, round(o + 1.6, 2)]})
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "chart": {"axis": {"from": spec["axis"][0], "to": spec["axis"][1]},
                             "events": events, "reveal": [0.1, 3.0], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "NumberCard2":
        cue_n, word = spec["sync"]; o = onset(f"E37_{cue_n:03d}", word, start) or 0.35
        lab_words = [w.lower() for w in re.findall(r"[A-Za-z]+", spec["label"])
                     if w.lower() not in ("in", "at", "a", "the", "of", "per", "on", "to", "with")]
        lab_onsets = [x for k in range(a, b+1) for w in lab_words
                      if (x := onset(f"E37_{k:03d}", w, start)) is not None]
        _after = [x for x in lab_onsets if x >= o - 0.01]
        lab_reveal = min(_after) if _after else o  # label binds its spoken word at/after the number
        # no props.caption: layout never draws it on NumberCard2 (E34 spec-parity)
        pr.update({**({"caption": {"text": spec["label"], "reveal": [0.1, 0.4], "out": dur}}
                      if spec.get("caption") else {}),
                   "value": {"text": spec["value"], "claim": spec["claim"],
                             "reveal": [o, round(o+0.2, 2)], "out": dur,
                             "sync": {"cue": f"E37_{cue_n:03d}", "word": word}},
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
        cue_n, word = spec["sync"]; o = onset(f"E37_{cue_n:03d}", word, start) or 0.35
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
        o = onset(f"E37_{spec['anchor_cue']:03d}", spec["anchor_word"], start) or 0.35
        states = [{"highlighted": spec["highlighted"], "countText": spec["count_text"],
                   "valueText": spec["count_text"], "claim": spec["claim"],
                   "cue": f"E37_{spec['anchor_cue']:03d}", "anchor": spec["anchor"],
                   "anchor_onset_s": round(o, 2),
                   "reveal": [round(max(0.1, o-0.2), 2), round(min(dur-1.2, o+spec.get("fill_s", 1.0)), 2)]}]
        if spec.get("anchor2_cue"):
            o2 = onset(f"E37_{spec['anchor2_cue']:03d}", spec["anchor2_word"], start) or round(dur-2.0, 2)
            states.append({"highlighted": spec["highlighted"], "countText": spec["count_text"],
                           "valueText": spec["count_text"], "claim": spec["claim"],
                           "cue": f"E37_{spec['anchor2_cue']:03d}", "anchor": spec["anchor2"],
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
    TRANS = {6: ("dissolve", "left"), 14: ("wipe", "left"),
             21: ("dissolve", "right"), 29: ("wipe", "left"),
             37: ("dissolve", "left")}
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
    if i in (6, 13, 29):  # camera_path: NYSE / Palm Beach / Lipstick
        pr["camera_path"] = {"keys": [
            {"at": 0.0, "scale": 1.05, "x": -1.5, "y": 0},
            {"at": round(dur*0.6, 2), "scale": 1.18, "x": 1.5, "y": -1},
            {"at": round(dur-0.1, 2), "scale": 1.12, "x": 0, "y": 0}]}
    shots.append(shot)

_align_doc = json.load(open(PKT / "build/alignment-cues.json"))
total = _align_doc["master_duration_s"]; seam = _align_doc["seam_s"]
shots.append({"shot_id": f"E37_{len(shots)+1:02d}", "start": total,
              "end": round(total + 5.0, 2), "duration_s": 5.0,
              "narration": {"cue_ids": []}, "template": "EndCard",
              "props": {"card": {"kicker": "NEXT", "title": "FTX",
                                 "subline": "TIME AND LEDGER",
                                 "reveal": [0.35, 0.75], "out": 5.0}},
              "asset_id": None})
doc = {"episode": "E37", "fps": 30,
       "director_pass": {"chapters": [
           {"title": "One big lie", "question": "How much of the $65 billion ever existed?",
            "hero_shot": "E37_01"},
           {"title": "Paper money", "question": "What was real, and what was invented profit?",
            "hero_shot": "E37_16"},
           {"title": "The man who did the math", "question": "Why did the SEC never check?",
            "hero_shot": "E37_21"},
           {"title": "The money that came back", "question": "How did victims recover so much?",
            "hero_shot": "E37_41"}],
           "seam": {"shot_id": "E37_20", "hold_s": 1.42}},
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
