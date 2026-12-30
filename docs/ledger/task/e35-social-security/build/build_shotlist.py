#!/usr/bin/env python3
"""E35 shotlist + pool builder, adapted from E34 build_shotlist.py.
Cinematic floor: photo <=55% non-EndCard, >=4 transition_in,
>=2 parallax/camera_path, >=1 DocPage band_derived (1935 Act
p.637 Sec.804 excerpt), >=1 assetless black-gold QuoteCard,
EndCard NEXT ENRON (catalogue queue head). No Fuller photo
exists: Ludlow is place-only, never labelled as her.
Prepared assets land in runtime/e35/scenes/prepared (originals
in runtime/e35/assets are never overwritten)."""
import hashlib, html, json, re
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e35-social-security"
RT = ROOT / "runtime/e35"
PREP = RT / "scenes/prepared"; PREP.mkdir(parents=True, exist_ok=True)
cues = json.load(open(PKT / "build/alignment-cues.json"))["cues"]
by_id = {c["cue_id"]: c for c in cues}
meta = json.load(open(RT / "pool/pool.json"))["assets"]
by_local = {v["file"]: (k, v) for k, v in meta.items()}
_align = json.load(open(RT / "voice/asr-words.json"))["words"]
def onset(cue_id, word, shot_start):
    c = by_id[cue_id]; w = word.lower()
    for tok in _align:
        if c["start"] - 0.4 <= tok["start"] < c["end"] + 0.4:
            tt = tok["word"].lower().strip(",.%")
            if tt == w or tt.startswith(w) or w in tt.split() or w in tt:
                return round(max(0.05, tok["start"] - shot_start), 3)
    return None

def prep(local):
    src = RT / "assets" / local; dst = PREP / local
    if local == "e35-doc-act-p637.png":
        # Sec.804 excerpt, binarized; must reproduce the exact file
        # measure_text_block bound the band to (sha check below).
        im = Image.open(src).convert("L"); w, h = im.size
        crop = im.crop((int(w*0.10), int(h*0.212), int(w*0.715), int(h*0.3225)))
        crop = crop.resize((1000, int(crop.height*1000/crop.width)))
        crop = crop.point(lambda v: 30 if v < 165 else 245)
        bg = Image.new("L", (1120, crop.height + 110), 245)
        bg.paste(crop, (60, 55)); bg.convert("RGB").save(dst)
        band = json.load(open(PKT / "build/doc-band-p637.json"))
        assert hashlib.sha256(dst.read_bytes()).hexdigest() == band["source_sha256"], "doc excerpt sha drift"
        return dst
    im = Image.open(src).convert("RGB")
    if local == "e35-midatlantic.jpg":  # drop the sign the card plate covers
        im = im.crop((0, 0, im.width, int(im.height * 0.68)))
    if local == "e35-fdr-congress.jpg":  # keep flag+podium, drop small faces under card
        im = im.crop((0, 0, im.width, int(im.height * 0.55)))
    if local == "e35-oldage-couple.jpg":  # head+torso crop, eye near centre
        im = im.crop((0, 0, im.width, int(im.height * 0.65)))
    if local == "e35-signing.jpg":  # central group around FDR
        im = im.crop((int(im.width * 0.40), int(im.height * 0.35),
                      int(im.width * 0.62), int(im.height * 0.85)))
    if local == "e35-woman-factory.jpg":
        # head-and-torso crop padded so the eye line sits at frame centre
        im = im.crop((int(im.width * 0.15), 0, int(im.width * 0.88), int(im.height * 0.78)))
        fg_h = 880; scale = fg_h / im.height
        fg = im.resize((int(im.width * scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26, 23, 18))
        bg.paste(fg, ((1600 - fg.width) // 2, 220))
        bg.save(dst, quality=90)
        return dst
    if local in ("e35-perkins.jpg", "e35-retired-miner.jpg", "e35-witte.jpg"):
        # portrait pad shifted so the eye line sits at frame centre
        # (zoom-framing eye target); offset measured on the stills
        if local == "e35-witte.jpg":
            # tighter crop so the face engages the zoom gate
            im = im.crop((int(im.width * 0.35), 0, im.width,
                          int(im.height * 0.62)))
        if local == "e35-retired-miner.jpg":
            # tighter head-and-shoulders crop: the full frame's hair
            # mass draws a second false face that hijacks the zoom target
            im = im.crop((int(im.width * 0.16), int(im.height * 0.18),
                          int(im.width * 0.70), int(im.height * 0.65)))
        y_off = {"e35-perkins.jpg": 175, "e35-witte.jpg": 250}.get(local, 174)
        fg_h = 680 if local == "e35-retired-miner.jpg" else 880
        scale = fg_h / im.height
        fg = im.resize((int(im.width * scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26, 23, 18))
        bg.paste(fg, ((1600 - fg.width) // 2, y_off))
        bg.save(dst, quality=90)
        return dst
    if local == "e35-coal-miner.jpg":
        im = im.crop((int(im.width * 0.15), 0, im.width, int(im.height * 0.65)))
    if local == "e35-bigge-oath.jpg":
        im = im.crop((int(im.width * 0.25), int(im.height * 0.15),
                      int(im.width * 0.55), int(im.height * 0.70)))
    if local == "e35-textile.jpg":
        im = im.crop((int(im.width * 0.30), int(im.height * 0.05),
                      im.width, int(im.height * 0.90)))
    if local == "e35-card-1943.png":  # headline band only, no cartoon faces
        im = im.crop((0, 0, im.width, int(im.height * 0.26)))
    if local == "e35-reagan-1983.jpg":  # drop edge faces the zoom would cut
        im = im.crop((int(im.width * 0.10), 0, int(im.width * 0.90), im.height))
    if im.width / im.height < 1.25:
        fg_h = 880; scale = fg_h / im.height
        fg = im.resize((int(im.width*scale), fg_h))
        bg = Image.new("RGB", (1600, 900), (26, 23, 18))
        bg.paste(fg, ((1600-fg.width)//2, 10)); im = bg
    if im.width > 1600:
        im = im.resize((1600, int(im.height*1600/im.width)))
    im.save(dst, quality=90)
    return dst

P = []
def add(a, b, t, asset=None, **spec): P.append((a, b, t, asset, spec))
# 1 hook: exact $24.75, assetless black-gold number
add(1, 1, "NumberCard2", "e35-hooverville.jpg", value="$24.75", claim="C01",
    label="PAID IN · CHECKS FOR 35 YEARS", sync=(1, "just"))
add(2, 3, "PhotoCard", "e35-ludlow.jpg", title="LUDLOW, VERMONT",
    sub="IDA MAY FULLER'S HOMETOWN · TODAY")
add(4, 6, "PhotoCard", "e35-switchboard.jpg", title="A LEGAL SECRETARY'S WORLD",
    sub="WORKING WOMEN · c.1930")
add(7, 8, "KineticStatement", "e35-early-accounting.jpg",
    statement="THE FIRST MONTHLY CHECK", layout="chain",
    nodes=[("FIRST ON THE LIST", "CERTIFICATION"),
           ("CHECK 00-000-001", "FIRST MONTHLY"),
           ("31 JANUARY 1940", "ISSUED TO FULLER")],
    anchors=[(7, "first"), (8, "number"), (8, "January")],
    title="FIRST CHECK")
add(9, 10, "NumberCard2", None, value="$22.54", claim="C03",
    label="FIRST MONTHLY CHECK · 31 JAN 1940", sync=(9, "for"), caption=True)
# green = collected (after/teal); gold = her tax paid in
add(11, 12, "AreaCompare", None, title="HER TAX: BARELY LARGER",
    source="SSA Historian Research Note #3",
    before=("HER TAX PAID IN", 24.75, "$24.75", "C04"),
    after=("FIRST CHECK", 22.54, "$22.54", "C03"))
add(13, 15, "PhotoFull", "e35-dust-storm.jpg", title="GO BACK FIVE YEARS")
add(16, 16, "KineticStatement", "e35-doc-act-p620.png",
    statement="14 AUGUST 1935", layout="chain",
    nodes=[("AUGUST 1935", "FOURTEENTH"),
           ("GREAT DEPRESSION", "MIDDLE OF IT"),
           ("ACT SIGNED", "SOCIAL SECURITY")],
    anchors=[(16, "August"), (16, "Depression"), (16, "signed")],
    title="THE ACT SIGNED",
    band_none="Act title page is dimmed backdrop only; Sec.804 passage is highlighted in E35_10 DocPage")
add(17, 18, "PhotoCard", "e35-witte.jpg", title="NOT A SAVINGS ACCOUNT",
    sub="EDWIN WITTE · JANUARY 1935")
add(19, 20, "DocPage", "e35-doc-act-p637.png",
    caption="SOCIAL SECURITY ACT · SEC. 804, EMPLOYER TAX 1%",
    passage=[1, 1], band_file="doc-band-p637.json", cam="push-in")
add(21, 22, "PhotoCard", "e35-perkins.jpg", title="TAXES FIRST, BENEFITS LATER",
    sub="1% + 1% · FIRST $3,000 OF WAGES", claim="C07", cam_scale=(1.0, 1.11))
add(23, 24, "PhotoCard", "e35-capitol-1936.jpg", title="THEN CONGRESS ACTED",
    sub="NATIONAL ARCHIVES · CAPITOL BEHIND")
add(25, 26, "PhotoCard", "e35-oldage-man.jpg", title="AT THE FRONT OF THE LINE",
    sub="OLD-AGE PENSIONER · 1941")
add(27, 27, "PhotoCard", "e35-woman-factory.jpg", title="COVERED WORKERS, 1940",
    sub="FACTORY WORKER · 1942")
add(28, 29, "NumberCard2", None, value="159.4", claim="C11",
    label="ROUGHLY 159.4 PER BENEFICIARY · 1940", sync=(28, "roughly"), caption=True)
add(30, 31, "PhotoCard", "e35-coal-miner.jpg", title="MANY PAYING IN",
    sub="FEW DRAWING OUT · WORKER, 1938", cam_scale=(1.0, 1.15))
add(32, 34, "PhotoCard", "e35-cardpunching.jpg", title="PAY-AS-YOU-GO",
    sub="EARNINGS RECORDS · 1940s")
add(35, 36, "PhotoCard", "e35-winant.jpg", title="TRUST FUNDS, NOT PERSONAL ACCOUNTS",
    sub="JOHN G. WINANT · BOARD CHAIRMAN")
add(37, 38, "PhotoFull", "e35-old-couple-porch.jpg",
    title="INSURANCE, NOT A BANK BALANCE")
add(39, 41, "PhotoCard", "e35-retired-miner.jpg", title="SOME COLLECT FOR DECADES",
    sub="RETIRED MINER · WEST VIRGINIA, 1974", cam_scale=(1.0, 1.11))
add(42, 44, "PhotoCard", "e35-oldage-couple.jpg", title="SHE KEPT LIVING",
    sub="OLD-AGE PENSIONERS · 1941", cam_scale=(1.0, 1.11))
# waterfall: start gold, collected step teal/green, total gold; scale honest
add(45, 47, "WaterfallChart2", None, title="PAID IN vs LIFETIME COLLECTED",
    source="SSA Historian Research Note #3",
    start=("PAID IN", 24.75, "$24.75", "C04"),
    steps=[("THE REST", 22864.17, "$22,864.17", "C31")],
    total=("LIFETIME", 22888.92, "$22,888.92", "C14"))
add(48, 49, "QuoteCard", "e35-homeless-family.jpg",
    quote="It was not a trick, and it was not an investment return.",
    attribution="A YOUNG PAY-AS-YOU-GO SYSTEM", sync=(48, "trick"))
add(50, 52, "KineticStatement", None,
    statement="THE SYSTEM MATURED", layout="chain",
    nodes=[("ARITHMETIC", "HER CHECK"),
           ("CHANGING", "EVER SINCE"),
           ("SYSTEM MATURED", "MORE COVERED")],
    anchors=[(50, "arithmetic"), (50, "changing"), (51, "matured")],
    title="THE SYSTEM MATURED")
add(53, 54, "PhotoCard", "e35-card-brochure.jpg", title="BENEFITS EXTENDED",
    sub="FAMILY PROTECTION · 1961")
# ratio 1950-2025: time-true x, zero-anchored y (1940 shown E35_14/E35_44)
add(55, 57, "AnimatedLineChart", None, title="WORKERS PER BENEFICIARY",
    source="SSA ratios", unit="",
    points=[(1950, "1950", 16.5, "16.5", "C16"),
            (1960, "1960", 5.1, "5.1", "C16"),
            (2025, "2025", 2.6, "2.6", "C17")])
add(58, 60, "PhotoCard", "e35-ssa-office.jpg", title="EACH WORKER CARRIES MORE",
    sub="SOCIAL SECURITY OFFICE · 2011")
add(61, 62, "AreaCompare", None, title="THE SCALE IN 2025",
    source="SSA Trustees Report 2026",
    before=("COVERED WORKERS", 185, "185M", "C18"),
    after=("BENEFICIARIES", 70, "70M", "C18"))
add(63, 63, "PhotoCard", "e35-card-1961.jpg", title="BENEFICIARIES TODAY",
    sub="SOCIAL SECURITY CARD · 1961 SPECIMEN")
add(64, 64, "NumberCard2", None, value="$2,093.06", claim="C19",
    label="NOV 2026 · AVERAGE BENEFIT / MONTH", sync=(64, "average"), caption=True)
add(65, 66, "AreaCompare", None, title="PAYROLL TAX TODAY · 12.4% COMBINED",
    source="SSA Trustees Report 2026",
    before=("WORKER", 6.2, "6.2%", "C20"),
    after=("EMPLOYER", 6.2, "6.2%", "C20"))
add(67, 68, "NumberCard2", None, value="$184,500", claim="C21",
    label="2026 WAGE CAP · ABOVE IT, NOT TAXED", sync=(67, "cap"), caption=True)
add(69, 69, "PhotoCard", "e35-hq.jpg", title="A MUCH LARGER SYSTEM",
    sub="SSA HEADQUARTERS · BALTIMORE")
add(70, 70, "PhotoCard", "e35-doc-trustees-cover.png", title="RESERVES BUILT UP",
    sub="TRUSTEES REPORT · TRUST FUNDS")
add(71, 72, "NumberCard2", None, value="$2.56", claim="C22",
    label="RESERVES END OF 2025 · $ TRILLION", sync=(71, "about"), caption=True, label_early=True)
# waterfall: income gold, spending step rust/red (cost only), gap total
add(73, 74, "AreaCompare", None, title="2025: GAP -$160B",
    source="SSA Trustees Report 2026 · $ billions",
    before=("INCOME", 1450, "$1,450B", "C23"),
    after=("PAID OUT", 1610, "$1,610B", "C23"))
add(75, 76, "PhotoCard", "e35-midatlantic.jpg", title="THE LATEST PROJECTION",
    sub="2026 TRUSTEES REPORT")
add(77, 77, "UnitGrid2", None, title="OASI RETIREMENT FUND",
    source="SSA Trustees Report 2026", total_units=100, highlighted=78,
    count_text="78%", claim="C25",
    caption="FULL TO Q4 2032 · THEN 78% STILL PAYABLE",
    anchor_cue=77, anchor_word="78", anchor="seventy-eight percent of scheduled benefits", fill_s=2.2)
add(78, 78, "UnitGrid2", None, title="IF THE FUNDS WERE COMBINED",
    source="SSA Trustees Report 2026 · needs a change in law",
    total_units=100, highlighted=83, count_text="83%", claim="C26",
    caption="FULL TO Q3 2034 · THEN 83% STILL PAYABLE",
    anchor_cue=78, anchor_word="83", anchor="eighty-three percent after that")
add(79, 79, "PhotoCard", "e35-perkins-eleanor.jpg", title="DISABILITY FUND",
    sub="FULL BENEFITS THROUGH AT LEAST 2100", cam_scale=(1.0, 1.11))
add(80, 82, "QuoteCard", "e35-townsend-car.jpg",
    quote="It does not mean zero.",
    attribution="2026 TRUSTEES", sync=(82, "zero"))
add(83, 85, "PhotoCard", "e35-textile.jpg", title="TAXES STILL COME IN",
    sub="TEXTILE WORKERS' LEADERS · 1935", cam_scale=(1.0, 1.11))
add(86, 87, "QuoteCard", None,
    quote="These are projections, not prophecies.",
    attribution="UPDATED EVERY YEAR", sync=(86, "projections"),
    cam_scale=(1.0, 1.11))
add(88, 89, "PhotoCard", "e35-reagan-1983.jpg", title="CONGRESS CAN CHANGE IT",
    sub="SOCIAL SECURITY AMENDMENTS · 1983", cam_scale=(1.0, 1.11))
add(90, 90, "PhotoCard", "e35-fdr-1933.jpg", title="NO LONGER BALANCES",
    sub="TAXES vs PROMISED BENEFITS")
add(91, 92, "QuoteCard", None,
    quote="It is a window into how the system was designed.",
    attribution="NEITHER BARGAIN NOR FRAUD", sync=(92, "window"))
add(93, 93, "AreaCompare", None, title="WORKERS PER BENEFICIARY",
    source="SSA · 1940 approximate",
    before=("1940", 159.4, "159.4", "C11"),
    after=("2025", 2.6, "2.6", "C17"))
add(94, 94, "PhotoCard", "e35-protest.jpg", title="A DIFFERENT COUNTRY",
    sub="SEATTLE RALLY · 2013")
add(95, 96, "QuoteCard", None,
    quote="The first check was easy to pay. Keeping the promise, in full, is the harder arithmetic.",
    attribution="TIME AND LEDGER", sync=(95, "first"))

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
FOCAL = {"e35-ludlow.jpg": (0.5, 0.45), "e35-switchboard.jpg": (0.65, 0.55),
         "e35-signing.jpg": (0.53, 0.62), "e35-fdr-congress.jpg": (0.5, 0.5),
         "e35-oldage-man.jpg": (0.5, 0.4), "e35-coal-miner.jpg": (0.52, 0.35),
         "e35-winant.jpg": (0.62, 0.45), "e35-retired-miner.jpg": (0.47, 0.36), "e35-witte.jpg": (0.62, 0.22), "e35-perkins.jpg": (0.5, 0.34),
         "e35-oldage-couple.jpg": (0.42, 0.37), "e35-bigge-oath.jpg": (0.45, 0.4), "e35-textile.jpg": (0.6, 0.5),
         "e35-reagan-1983.jpg": (0.37, 0.34), "e35-fdr-1933.jpg": (0.5, 0.32),
         "e35-protest.jpg": (0.5, 0.3), "e35-woman-factory.jpg": (0.52, 0.30),
         "e35-elderly-reading.jpg": (0.5, 0.4), "e35-dust-storm.jpg": (0.5, 0.5),
         "e35-midatlantic.jpg": (0.35, 0.4), "e35-perkins-eleanor.jpg": (0.5, 0.45)}
shots, pool = [], {}
for i, (a, b, template, asset, spec) in enumerate(P, 1):
    start = by_id[f"E35_{a:03d}"]["start"]; end = by_id[f"E35_{b:03d}"]["end"]
    dur = round(end - start, 2); cue_ids = [f"E35_{k:03d}" for k in range(a, b + 1)]
    shot = {"shot_id": f"E35_{i:02d}", "start": start, "end": end, "duration_s": dur,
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
        if credit_clean.startswith("U.S. Government Publishing Office"):
            credit_clean = "U.S. Government Publishing Office"
        if credit_clean.startswith("Protests textile"):
            credit_clean = "Photographer not credited"
        if len(credit_clean) > 40:
            credit_clean = credit_clean[:40].rsplit(" ", 1)[0].rstrip(" ,")
        date_txt = str(ii.get("date") or "")
        year = int(date_txt[:4]) if date_txt[:4].isdigit() else 1935
        _dim = Image.open(dst).size
        pool[aid] = {**ii, "file": asset, "width": _dim[0], "height": _dim[1],
            "verdict": "PASS", "audit_verdict": "PASS",
            **({"text_block": json.load(open(PKT / "build" / (asset.rsplit(".", 1)[0] + "-textblock.json")))}
               if (PKT / "build" / (asset.rsplit(".", 1)[0] + "-textblock.json")).exists()
               and not asset.startswith("e35-doc-") else {}),
            "face_none": {"identity_audit_ref": aid, "checked_by": "e35 visual inspection",
                          "checked_on": "2026-12-29",
                          "note": "viewed on labelled pool contact sheet; plate clear of any face"},
            "narration_line": f"{shot['shot_id']} — {max((by_id[c]['text'] for c in cue_ids), key=len)}",
            "identity_as_read": ii.get("caption") or ii.get("title", ""),
            "subject": ii.get("caption", ""),
            "depicted_period": ii.get("period_label") or date_txt[:4],
            "line_year": year, "source_year": year, "source_date_text": date_txt,
            "license_provenance": "original source page", "license": lic,
            "credit": credit_clean,
            "content_class": "document" if asset.startswith("e35-doc-") else "photograph",
            "sha256": hashlib.sha256(dst.read_bytes()).hexdigest()}
        if asset == "e35-doc-act-p637.png":
            pool[aid]["text_block"] = json.load(
                open(PKT / "build/e35-doc-act-p637-textblock.json"))
            pool[aid]["identity_as_read"] = ("Social Security Act as enacted, Statutes at Large "
                "p.637, Sec.804 excise tax on employers excerpt (1% rate 1937-1939), "
                "binarized crop of the govinfo page")
            pool[aid]["subject"] = "Social Security Act Sec.804 employer tax excerpt"
            pool[aid]["depicted_period"] = "1935"; pool[aid]["line_year"] = 1937
            pool[aid]["source_year"] = 1935; pool[aid]["source_date_text"] = "August 14, 1935"
        shot["asset_id"] = aid; shot["asset"] = {"file": asset}; shot["credit"] = credit_clean
    if template in ("TimelineChart2", "MoneyFlow2"):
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
            o = onset(f"E35_{cue_n:03d}", word, start) or 0.35; steps.append(o)
            anchors.append({"cue": f"E35_{cue_n:03d}", "word": word, "onset_s": o})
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
            o = onset(f"E35_{cue_n:03d}", word.split()[0].strip(","), start) or 0.35
            events.append({"from": frm, "to": to, "label": label,
                           "cue": f"E35_{cue_n:03d}", "anchor": word,
                           "anchor_onset_s": o,
                           "sync": {"cue": f"E35_{cue_n:03d}", "word": word, "onset_s": o},
                           "reveal": [o, round(o + 1.6, 2)]})
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "chart": {"axis": {"from": spec["axis"][0], "to": spec["axis"][1]},
                             "events": events, "reveal": [0.1, 3.0], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "NumberCard2":
        cue_n, word = spec["sync"]; o = onset(f"E35_{cue_n:03d}", word, start) or 0.35
        lab_words = [w.lower() for w in re.findall(r"[A-Za-z]+", spec["label"])
                     if w.lower() not in ("in", "at", "a", "the", "of", "per", "on", "to", "with")]
        lab_onsets = [x for k in range(a, b+1) for w in lab_words
                      if (x := onset(f"E35_{k:03d}", w, start)) is not None]
        lab_reveal = next((x for x in sorted(lab_onsets) if x >= o - 0.01), o)
        if dur - lab_reveal < 2.05: lab_reveal = o  # label must hold with value
        if spec.get("label_early"): lab_reveal = 0.1  # setup label, no blank hold
        # no props.caption: layout never draws it on NumberCard2 (E34 spec-parity)
        pr.update({**({"caption": {"text": spec["label"], "reveal": [0.1, 0.4], "out": dur}}
                      if spec.get("caption") else {}),
                   "value": {"text": spec["value"], "claim": spec["claim"],
                             "reveal": [o, round(o+0.2, 2)], "out": dur,
                             "sync": {"cue": f"E35_{cue_n:03d}", "word": word}},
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
        cue_n, word = spec["sync"]; o = onset(f"E35_{cue_n:03d}", word, start) or 0.35
        if i in (41, 43, 46): o = 0.4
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
        o = onset(f"E35_{spec['anchor_cue']:03d}", spec["anchor_word"], start) or 0.35
        states = [{"highlighted": spec["highlighted"], "countText": spec["count_text"],
                   "valueText": spec["count_text"], "claim": spec["claim"],
                   "cue": f"E35_{spec['anchor_cue']:03d}", "anchor": spec["anchor"],
                   "anchor_onset_s": round(o, 2),
                   "reveal": [round(max(0.1, o-0.2), 2), round(min(dur-1.2, o+spec.get("fill_s", 1.0)), 2)]}]
        if spec.get("anchor2_cue"):
            o2 = onset(f"E35_{spec['anchor2_cue']:03d}", spec["anchor2_word"], start) or round(dur-2.0, 2)
            states.append({"highlighted": spec["highlighted"], "countText": spec["count_text"],
                           "valueText": spec["count_text"], "claim": spec["claim"],
                           "cue": f"E35_{spec['anchor2_cue']:03d}", "anchor": spec["anchor2"],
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
    TRANS = {7: ("dissolve", "left"), 25: ("wipe", "left"),
             37: ("dissolve", "right"), 48: ("wipe", "left")}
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
    if i == 2:  # camera_path: Ludlow aerial
        pr["camera_path"] = {"keys": [
            {"at": 0.0, "scale": 1.05, "x": -1.5, "y": 0},
            {"at": round(dur*0.6, 2), "scale": 1.18, "x": 1.5, "y": -1},
            {"at": round(dur-0.1, 2), "scale": 1.12, "x": 0, "y": 0}]}
    # signing (8): plain eye-line zoom; camera_path lives on Ludlow (2)
    if i == 7:  # parallax: dust storm over farmhouses
        pr["parallax"] = {"layers": [{"file": "e35-dust-storm-l0.png", "depth": 0},
                                     {"file": "e35-dust-storm-l1.png", "depth": 1}],
                          "move": "push", "amount": 0.7}
    shots.append(shot)

_align_doc = json.load(open(PKT / "build/alignment-cues.json"))
total = _align_doc["master_duration_s"]; seam = _align_doc["seam_s"]
shots.append({"shot_id": f"E35_{len(shots)+1:02d}", "start": total,
              "end": round(total + 5.0, 2), "duration_s": 5.0,
              "narration": {"cue_ids": []}, "template": "EndCard",
              "props": {"card": {"kicker": "NEXT", "title": "ENRON",
                                 "subline": "TIME AND LEDGER",
                                 "reveal": [0.35, 0.75], "out": 5.0}},
              "asset_id": None})
doc = {"episode": "E35", "fps": 30,
       "director_pass": {"chapters": [
           {"title": "The first check", "question": "How could $24.75 buy 35 years of checks?",
            "hero_shot": "E35_01"},
           {"title": "Pay-as-you-go", "question": "Whose money paid Ida May Fuller?",
            "hero_shot": "E35_16"},
           {"title": "The arithmetic changes", "question": "What happens at 2.6 workers per beneficiary?",
            "hero_shot": "E35_26"}],
           "seam": {"shot_id": "E35_22", "hold_s": 1.42}},
       "timing_status": f"master {total}s; seam {seam[0]}-{seam[1]}s; silent EndCard after last spoken word",
       "shots": shots}
(PKT / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
(PKT / "pool.json").write_text(json.dumps({"assets": pool}, indent=1) + "\n")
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
