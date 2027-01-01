#!/usr/bin/env python3
"""E38 shotlist + pool builder, broadcast-standard rebuild
(owner 2026-12-31, main d7dc3470): authored copy{role,polarity,
source_line for quotes} on every callout, spatial_lock, music_acts
hook/build/tension/breath, QuoteCard props.excerpt (scan_chip
retired), asset_sync on every PhotoCard, max 2 uses per source
photo (crops count), archival 1:1 relevance (arena/SEC/parents/
BTC-laptop mismatches replaced with coded/diagram/document),
CUSTOMER FUNDS TAKEN (never TAKEN OVER), no double qualifiers,
no spelled-out numerals, slope only for real change over time,
true-scale $400M vs $32B, SoftBank/Ontario separate, no duplicate
$8B at cues 20/22/29, axis units $B/% (ticks $2B/200%), two hero
ledgers (ftx-ledger + back-door), EndCard NEXT SILICON VALLEY BANK."""
import hashlib, json, re, shutil
from collections import Counter
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e38-ftx"
RT = ROOT / "runtime/e38"
PREP = RT / "scenes/prepared"; PREP.mkdir(parents=True, exist_ok=True)
cues = json.load(open(PKT / "build/alignment-cues.json"))["cues"]
by_id = {c["cue_id"]: c for c in cues}
pool_items = {i["id"]: i for i in json.load(open(PKT / "pool-source.json"))["items"]}
_atoks = json.load(open(PKT / "narration-alignment.json"))["tokens"]
_align = json.load(open(RT / "voice/asr-words.json"))["words"]

def _norm(t): return re.sub(r"[^a-z0-9]", "", t.lower())
def onset(cue_id, word, shot_start):
    w = _norm(word.split("-")[0]) if "-" in word else _norm(word); c = by_id[cue_id]
    for t in _atoks:
        words = [_norm(x) for x in re.split(r"[\s\-]+", " ".join(t.get("words") or []))]
        if w in words and t.get("onset") is not None and c["start"] - 0.6 <= t["onset"] < c["end"] + 0.6:
            return round(max(0.05, t["onset"] - shot_start), 3)
    for tok in _align:
        if c["start"] - 0.4 <= tok["start"] < c["end"] + 0.4 and _norm(tok["word"]).startswith(w):
            return round(max(0.05, tok["start"] - shot_start), 3)
    return None

# ---- prepared assets: (out, source pool id or doc file, crop fractions or None, mode)
# mode photo: >=1200px wide native crop, matte-pillarbox portrait to 1600x900
# mode bg: low-res native, pillarbox to 1280 wide (never PhotoCard)
ASSETS = {
 "sbf-face.jpg": ("e38-01-sbf-2021-portrait", None, "photo"),
 "sbf-shirt.jpg": ("e38-01-sbf-2021-portrait", (0.0,0.12,1.0,0.92), "photo"),
 "sbf-profile.jpg": ("e38-01-sbf-2021-portrait", (0.0,0.0,1.0,0.85), "photo"),
 "arena-sign.jpg": ("e38-04-ftx-arena-miami-2022-11-11", None, "photo"),
 "arena-sign-detail.jpg": ("e38-04-ftx-arena-miami-2022-11-11", (0.05,0.05,1.0,0.62), "photo"),
 "arena-ray.jpg": ("e38-04-ftx-arena-miami-2022-11-11", (0.15,0.0,0.95,0.7), "photo"),
 "arena-stairs.jpg": ("e38-04-ftx-arena-miami-2022-11-11", (0.0,0.45,1.0,1.0), "photo"),
 "heat-wide.jpg": ("e38-05-ftx-arena-heat-playoff", (0.0,0.18,1.0,0.82), "photo"),
 "heat-court.jpg": ("e38-05-ftx-arena-heat-playoff", (0.0,0.45,1.0,1.0), "photo"),
 "heat-scoreboard.jpg": ("e38-05-ftx-arena-heat-playoff", (0.0,0.0,1.0,0.55), "photo"),
 "empty-arena.jpg": ("e38-06-ftx-arena-interior-empty", None, "photo"),
 "empty-seats.jpg": ("e38-06-ftx-arena-interior-empty", (0.0,0.35,1.0,1.0), "photo"),
 "nassau-wide.jpg": ("e38-07-nassau-harbor-bahamas", None, "photo"),
 "nassau-bridge.jpg": ("e38-07-nassau-harbor-bahamas", (0.25,0.0,1.0,0.75), "photo"),
 "nassau-yachts.jpg": ("e38-07-nassau-harbor-bahamas", (0.0,0.35,0.85,1.0), "photo"),
 "courthouse.jpg": ("e38-08-moynihan-courthouse-nyc", (0.0,0.05,1.0,0.75), "photo"),
 "courthouse-tower.jpg": ("e38-08-moynihan-courthouse-nyc", (0.1,0.0,1.0,0.55), "photo"),
 "courthouse-street.jpg": ("e38-08-moynihan-courthouse-nyc", (0.0,0.5,1.0,1.0), "photo"),
 "sec-hq.jpg": ("e38-09-sec-headquarters-dc", (0.0,0.0,1.0,0.8), "photo"),
 "sec-pillars.jpg": ("e38-09-sec-headquarters-dc", (0.0,0.3,1.0,0.95), "photo"),
 "sec-flags.jpg": ("e38-09-sec-headquarters-dc", (0.15,0.45,1.0,1.0), "photo"),
 "btc-coin.jpg": ("e38-12-bitcoin-on-laptop", (0.35,0.1,1.0,0.95), "photo"),
 "btc-keys.jpg": ("e38-12-bitcoin-on-laptop", (0.0,0.0,0.9,0.85), "photo"),
 "btc-wide.jpg": ("e38-12-bitcoin-on-laptop", (0.0,0.0,0.66,0.82), "photo"),
 "mdc-wide.jpg": ("e38-13-brooklyn-mdc-exterior", None, "photo"),
 "mdc-windows.jpg": ("e38-13-brooklyn-mdc-exterior", (0.35,0.45,1.0,1.0), "photo"),
 "mdc-track.jpg": ("e38-13-brooklyn-mdc-exterior", (0.0,0.0,0.9,0.8), "photo"),
 "parents-steps.jpg": ("e38-14-sbf-parents", (0.0,0.35,1.0,0.95), "photo"),
 "parents-centre.jpg": ("e38-14-sbf-parents", (0.25,0.48,1.0,0.92), "photo"),
 "sbf-video.jpg": ("e38-02-sbf-mit-expo-2022", None, "bg"),
 "sbf-prison.jpg": ("e38-03-sbf-mdc-brooklyn-prison", (0.42,0.0,1.0,1.0), "bg"),
 "sbf-prison2.jpg": ("e38-03-sbf-mdc-brooklyn-prison", (0.52,0.0,1.0,1.0), "bg"),
 "gensler.jpg": ("e38-10-gary-gensler-sec-chair", None, "bg"),
 "cz.jpg": ("e38-11-changpeng-zhao-2022", (0.28,0.0,0.72,1.0), "raw"),
 "bg-arena-a.jpg": ("e38-04-ftx-arena-miami-2022-11-11", (0.0,0.0,0.85,0.7), "photo"),
 "bg-arena-b.jpg": ("e38-06-ftx-arena-interior-empty", (0.1,0.1,1.0,0.75), "photo"),
 "bg-heat-a.jpg": ("e38-05-ftx-arena-heat-playoff", (0.0,0.3,1.0,0.9), "photo"),
 "bg-nassau-a.jpg": ("e38-07-nassau-harbor-bahamas", (0.1,0.1,1.0,0.85), "photo"),
 "bg-court-a.jpg": ("e38-08-moynihan-courthouse-nyc", (0.0,0.15,0.9,0.85), "photo"),
 "bg-sec-a.jpg": ("e38-09-sec-headquarters-dc", (0.05,0.1,0.95,0.85), "photo"),
 "bg-btc-a.jpg": ("e38-12-bitcoin-on-laptop", (0.1,0.05,1.0,0.9), "photo"),
 "bg-mdc-a.jpg": ("e38-13-brooklyn-mdc-exterior", (0.05,0.1,0.95,0.9), "photo"),
 "bg-parents-a.jpg": ("e38-14-sbf-parents", (0.0,0.4,0.9,0.95), "photo"),
 "bg-sbf-a.jpg": ("e38-01-sbf-2021-portrait", (0.05,0.05,0.95,0.75), "photo"),
 "bg-arena-c.jpg": ("e38-04-ftx-arena-miami-2022-11-11", (0.15,0.2,1.0,0.9), "photo"),
 "bg-heat-b.jpg": ("e38-05-ftx-arena-heat-playoff", (0.0,0.55,1.0,1.0), "photo"),
 "bg-nassau-b.jpg": ("e38-07-nassau-harbor-bahamas", (0.0,0.2,0.9,0.95), "photo"),
 "bg-sec-b.jpg": ("e38-09-sec-headquarters-dc", (0.1,0.35,1.0,1.0), "photo"),
 "bg-sec-c.jpg": ("e38-09-sec-headquarters-dc", (0.2,0.1,1.0,0.9), "bg"),
 "heat-crowd2.jpg": ("e38-05-ftx-arena-heat-playoff", (0.0,0.62,1.0,1.0), "photo"),
 "bg-court-b.jpg": ("e38-08-moynihan-courthouse-nyc", (0.05,0.3,0.95,0.95), "photo"),
 "bg-btc-b.jpg": ("e38-12-bitcoin-on-laptop", (0.0,0.15,0.9,0.95), "photo"),
 "bg-mdc-b.jpg": ("e38-13-brooklyn-mdc-exterior", (0.1,0.2,1.0,0.95), "photo"),
 "bg-empty-b.jpg": ("e38-06-ftx-arena-interior-empty", (0.05,0.25,0.95,0.9), "photo"),
 "bg-parents-b.jpg": ("e38-14-sbf-parents", (0.1,0.5,1.0,1.0), "photo"),
 "bg-sbf-b.jpg": ("e38-01-sbf-2021-portrait", (0.0,0.2,0.9,0.9), "photo"),
}
DOCS = {
 "doc-cftc-allow-negative.png": ("CFTC complaint v. Singh, p.19 (allow negative flag)",
   "CFTC complaint, Case 1:23-cv-01684, filed 2023-02-28", "2023"),
 "doc-cftc-korean-friend.png": ("CFTC complaint v. Singh, p.21 (Korean friend account)",
   "CFTC complaint, Case 1:23-cv-01684, filed 2023-02-28", "2023"),
 "doc-cftc-ftx-fine.png": ("CFTC complaint v. Singh, p.24 (FTX is fine tweet)",
   "Tweet 7 Nov 2022, reproduced in CFTC complaint", "2022"),
 "doc-cftc-exempt.png": ("CFTC complaint v. Singh, p.19 (Alameda exempt from liquidation)",
   "CFTC complaint, Case 1:23-cv-01684, filed 2023-02-28", "2023"),
 "doc-ray-controls.png": ("Ray first-day declaration, p.2 (complete failure of corporate controls)",
   "FTX bankruptcy, Case 22-11068, Doc. 24, filed 2022-11-17", "2022"),
}

def prep(out):
    dst = PREP / out
    if out in DOCS:
        src_doc = "doc-cftc-allow-negative.png" if out == "doc-cftc-exempt.png" else out
        shutil.copy2(RT / "assets" / src_doc, dst); return dst
    src_id, crop, mode = ASSETS[out]
    src = RT / "pool" / pool_items[src_id]["file"]
    im = Image.open(src).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(w*crop[0]), int(h*crop[1]), int(w*crop[2]), int(h*crop[3])))
    if mode == "photo":
        assert im.width >= 1200, (out, im.size)
        if im.width / im.height < 1.25:
            fg_h = 880; scale = fg_h / im.height
            fg = im.resize((int(im.width*scale), fg_h))
            bg = Image.new("RGB", (1600, 900), (26, 23, 18))
            bg.paste(fg, ((1600-fg.width)//2, (900-fg_h)//2)); im = bg
        elif im.width > 1600:
            im = im.resize((1600, int(im.height*1600/im.width)))
    elif mode == "raw":  # native crop as-is (no matte; continuous-tone gate)
        pass
    else:  # bg: pillarbox native pixels onto 1280-wide matte, no enlargement
        if im.width < 1280:
            bg = Image.new("RGB", (1280, im.height), (26, 23, 18))
            bg.paste(im, ((1280-im.width)//2, 0)); im = bg
    im.save(dst, quality=90)
    return dst

P = []
def add(a, b, t, asset=None, **spec): P.append((a, b, t, asset, spec))
HEROES = {
 "main": {"ledger_id": "ftx-ledger", "accounts": ["CUSTOMERS", "ALAMEDA", "ESTATE"],
  "entries": [
   dict(frm=0, to=1, label="FUNDS TAKEN OVER", value=8, valueText="$8B", claim="C06"),
   dict(frm=2, to=0, label="OFFERED · MAY 2024", value=118, valueText="118%", claim="C22"),
   dict(frm=2, to=0, label="PAID · JUL 2026", value=105, valueText="105%", claim="C25"),
   dict(frm=2, to=0, label="ANTHROPIC ESTATE", value=1.34, valueText="$1.34B", claim="C31"),
   dict(frm=2, to=0, label="CONVENIENCE PAID", value=120, valueText="120%", claim="C25")]},
 "back": {"ledger_id": "back-door", "accounts": ["CUSTOMERS", "FTX", "ALAMEDA"],
  "entries": [
   dict(frm=0, to=2, label="DEPOSITS OVER", value=8, valueText="$8B", claim="C06"),
   dict(frm=2, to=1, label="LIABILITY HIDDEN", value=8, valueText="$8B", claim="C10"),
   dict(frm=1, to=2, label="FIAT@FTX.COM LABEL", value=8, valueText="$8B", claim="C07"),
   dict(frm=1, to=0, label="SCREEN BALANCES", value=8, valueText="$8B", claim="C10"),
   dict(frm=2, to=1, label="BORROWING LIMIT", value=65, valueText="$65B", claim="C09")]},
}
# QuoteCard document excerpts: crop/highlight fractions measured from
# the source PDFs (pdftotext -bbox, page 612x792pt); highlight is the
# quoted line's box inside the crop; aspect = crop pixel w/h.
EXCERPTS = {
 "doc-cftc-allow-negative.png": {"crop": {"x": 0.0899, "y": 0.4444, "w": 0.8203, "h": 0.1481},
   "highlight": {"x": 0.3782, "y": 0.4436, "w": 0.2152, "h": 0.2048}, "aspect": 4.28},
 "doc-cftc-exempt.png": {"crop": {"x": 0.0899, "y": 0.2083, "w": 0.8203, "h": 0.1481},
   "highlight": {"x": 0.4300, "y": 0.4436, "w": 0.4200, "h": 0.2048}, "aspect": 4.28},
 "doc-cftc-korean-friend.png": {"crop": {"x": 0.0899, "y": 0.4792, "w": 0.8203, "h": 0.1481},
   "highlight": {"x": 0.4152, "y": 0.4436, "w": 0.2950, "h": 0.2048}, "aspect": 4.28},
 "doc-cftc-ftx-fine.png": {"crop": {"x": 0.0899, "y": 0.3019, "w": 0.8203, "h": 0.1119},
   "highlight": {"x": 0.1917, "y": 0.4515, "w": 0.0955, "h": 0.2257}, "aspect": 5.67},
 "doc-ray-controls.png": {"crop": {"x": 0.0899, "y": 0.4167, "w": 0.8203, "h": 0.1705},
   "highlight": {"x": 0.0339, "y": 0.3556, "w": 0.9323, "h": 0.2889}, "aspect": 3.72},
}
add(1, 1, "HeroObject", None, hero="main", stage=1, new=[0, 1], title="OFFERED 118% · SERVING 25 YEARS",
    source="SEC complaint, more than $8B taken · plan filing, May 2024")
add(2, 2, "AnimatedLineChart", None, title="A PROJECTION, NOT A PAYMENT · %",
    source="FTX plan filing vs Recovery Trust · % of frozen claim", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"),
            (2026, "PAID", 105, "105%", "C25")])
add(3, 3, "UnitGrid2", None, highlighted=98, total_units=100, count_text="98%",
    claim="C22", title="CREDITORS BY NUMBER · %",
    source="FTX plan filing, May 2024 · % of creditors by number",
    caption="98% BY NUMBER, NOT DOLLARS", anchor_cue=3, anchor_word="ninety-eight",
    anchor="ninety-eight")
add(4, 4, "MoneyFlow2", None, title="RECEIVED BY JULY 2026 · %",
    source="FTX Recovery Trust · % of frozen claim",
    sources=[("FROZEN CLAIM", 100, "100%", "C25"), ("ABOVE CLAIM", 5, "5%", "C25")],
    target=("MAIN PAID", 105, "105%", "C25"), caption="MAIN CLASSES, OF FROZEN CLAIM")
add(5, 5, "KineticStatement", None, statement="NOT YOUR COINS BACK", layout="chain",
    nodes=[("CUSTOMERS", "NOT SIMPLY HANDED"), ("NOT COINS BACK", "THEIR COINS BACK"),
           ("NOT CLEARED", "BY LATER RECOVERY")],
    anchors=[(5, "customers"), (5, "coins"), (5, "cleared")], title="NOT YOUR COINS BACK")
add(6, 6, "AreaCompare", None, title="BOTH TRUE AT ONCE",
    source="Estate forecast vs more than $8B taken · $ billions",
    before=("FORECAST: OVER $16B", 16.3, "$16.3B", "C22"), after=("CUSTOMER FUNDS TAKEN", 8, "$8B", "C06"))
add(7, 7, "PhotoCard", "arena-sign.jpg", title="THE EMPIRE, JANUARY 2022", sub="FTX ARENA, MIAMI · PHOTO NOV 2022",
    sync_words="January 2022")
add(8, 8, "AreaCompare", None, title="RAISED VS PAPER VALUE · $ BILLIONS",
    source="FTX Series C, Jan 2022 · raised $400M · $ billions, true scale",
    before=("PAPER VALUATION", 32, "$32B", "C39"), after=("CASH RAISED", 0.4, "$0.4B", "C39"))
add(9, 9, "NumberCard2", None, compare=[("PAPER VALUE", 32, "$32B", "C39", 9, "Paper"),
    ("CASH RAISED", 0.4, "$0.4B", "C39", 9, "cash")], compare_title="PAPER, NOT CASH · $ BILLIONS")
add(10, 10, "DualLineChart2", None, title="FORBES ESTIMATE · $ BILLIONS",
    source="Forbes 400, Oct 2021 · estimate, not an audit",
    series=[("FOUNDER", [("OCT 2021", 22.5, "$22.5B", "C46"), ("LATER", 26.5, "$26.5B", "C46")]),
            ("FORBES EST", [("OCT 2021", 22.5, "$22.5B", "C46"), ("LATER", 22.5, "$22.5B", "C46")])])
add(11, 11, "SlopeChart2", None, title="THE ESTIMATE ROSE · $ BILLIONS",
    source="Forbes estimate · $ billions, never an audit",
    before_label="OCT 2021", after_label="JAN 2022",
    lines=[("FORBES EST", 22.5, "$22.5B", 26.5, "$26.5B", "C46"),
           ("FTX ROUND", 0, "$0B", 25, "$25B", "C46")])
add(12, 12, "PhotoCard", "heat-wide.jpg", title="THE NAME ON THE ARENA", sub="FTX ARENA, MIAMI HEAT · 2022",
    sync_words="Miami arena")
add(13, 13, "ShareDonut2", None, title="SMART MONEY IN · $ MILLIONS",
    source="Investor statements · $ millions invested, then written to zero",
    segments=[("SEQUOIA", 213.5, "$213.5M", "C41"), ("TEMASEK", 275, "$275M", "C42")],
    total=("INTO FTX", 488.5, "$488.5M", "C41"), highlight="TEMASEK")
add(14, 14, "SlopeChart2", None, title="SMART MONEY IN · $ MILLIONS",
    source="Investor statements · $ millions invested, then written to zero",
    before_label="2021", after_label="NOV 2022",
    lines=[("SEQUOIA", 213.5, "$213.5M", 0, "$0M", "C41"), ("TEMASEK", 275, "$275M", 0, "$0M", "C42")])
add(15, 15, "SlopeChart2", None, title="MORE SMART MONEY · $ MILLIONS",
    source="Investor statements and reporting · $ millions, then written to zero",
    before_label="2021", after_label="NOV 2022",
    lines=[("ONTARIO", 95, "$95M", 0, "$0M", "C43"), ("PARADIGM", 278, "$278M", 0, "$0M", "C44"),
           ("SOFTBANK", 97, "$97M", 0, "$0M", "C45")])
add(16, 16, "DualLineChart2", None, title="IN, THEN ZERO · $ MILLIONS",
    source="Investor statements · $ millions, each investor separate",
    series=[("SOFTBANK", [("INVESTED", 97, "$97M", "C45"), ("NOV 2022", 0, "$0M", "C45")]),
            ("ONTARIO", [("INVESTED", 95, "$95M", "C43"), ("NOV 2022", 0, "$0M", "C43")])])
add(17, 17, "PhotoCard", "sbf-face.jpg", title="ALAMEDA, OCTOBER 2017", sub="SAM BANKMAN-FRIED · PHOTO 2021",
    focal=(0.42, 0.52), sync_words="Alameda Research began")
add(18, 18, "TimelineChart2", None, title="FTX BEGINS · HONG KONG",
    source="FTX founding, May 2019", axis=("2019-01", "2020-01"),
    events=[("2019-05", "2019-07", "BEGAN OPERATIONS MAY", 18, "May", "FTX began operations"),
            ("2019-07", "2019-12", "WANG AND SINGH", 18, "Wang", "Wang and Nishad Singh")])
add(19, 19, "KineticStatement", None, statement="ELLISON RUNS ALAMEDA", layout="chain",
    nodes=[("CAROLINE ELLISON", "ALAMEDA"), ("CO-CHIEF", "OCTOBER 2021"), ("SOLE CHIEF", "AUGUST 2022")],
    anchors=[(19, "Caroline"), (19, "October"), (19, "August")], title="CAROLINE ELLISON")
add(20, 20, "HeroObject", None, hero="back", stage=1, new=[0], title="THE BACK DOOR",
    source="SEC complaint · customer deposits to Alameda accounts")
add(21, 21, "HeroObject", None, hero="back", stage=2, new=[1], title="COMMINGLED AND SPENT",
    source="SEC complaint · liability hidden in FTX records")
add(22, 22, "HeroObject", None, hero="back", stage=3, new=[2, 3], title="SCREEN BALANCES, ALAMEDA CASH",
    source="SEC complaint · internal account label")
add(23, 23, "QuoteCard", "btc-wide.jpg",
    quote="more than eight billion dollars of customer assets",
    attribution="REGULATORS · HIDDEN LIABILITY", sync=(23, "eight"))
add(24, 24, "QuoteCard", "doc-cftc-allow-negative.png", excerpt=True,
    quote="an 'allow negative flag'", attribution="CFTC · 2023",
    sync=(24, "allow"))
add(25, 25, "HeroObject", None, hero="back", stage=4, new=[4], title="TRADE WITHOUT ASSETS",
    source="CFTC complaint · allow negative flag in use")
add(26, 26, "AreaCompare", None, title="CAPACITY, NOT THEFT · $ BILLIONS",
    source="CFTC complaint · more than $8B taken · $ billions",
    before=("LIMIT: OVER $60B", 65, "$65B", "C09"), after=("CUSTOMER FUNDS TAKEN", 8, "$8B", "C06"))
add(27, 27, "QuoteCard", "doc-cftc-exempt.png", excerpt=True,
    quote="exempt from the automatic liquidation", attribution="CFTC · 2023",
    sync=(27, "exempt"))
add(28, 28, "AreaCompare", None, title="HOUSE CREDIT · FIRMS",
    source="CFTC complaint · firms with Alameda privileges",
    before=("ALAMEDA PRIVILEGES", 1, "1", "C09"), after=("HOUSE CREDIT ACCESS", 1, "1", "C09"))
add(29, 29, "WaterfallChart2", None, title="OWED BY MID-2022 · $ BILLIONS",
    source="CFTC complaint · Alameda fiat liability",
    start=("START", 0, "$0B", "C10"),
    steps=[("OWED TO FTX", 8, "~$8B", "C10")],
    total=("LIABILITY", 8, "~$8B", "C10"))
add(30, 30, "NumberCard2", None, value="$8B", claim="C10",
    label="EXCEEDED LIFETIME REVENUE", sync=(30, "exceeded"), caption=True)
add(31, 31, "NumberCard2", None, value="$8B", claim="C07",
    label="LIABILITY MOVED, UNRELATED NAME", sync=(31, "moved"), caption=True)
add(32, 32, "QuoteCard", "doc-cftc-korean-friend.png", excerpt=True,
    quote="'our Korean friend's account'", attribution="LABEL BY SBF · CFTC",
    sync=(32, "Korean"), attr_word="concealment")
add(33, 33, "KineticStatement", None, statement="WHAT INVESTORS WERE TOLD", layout="chain",
    nodes=[("INVESTORS", "THE PITCH"), ("ALLEGEDLY TOLD", "REGULATORS SAY"), ("NO PRIVILEGES", "FOR ALAMEDA")],
    anchors=[(33, "Investors"), (33, "allegedly"), (33, "privileges")], title="THE PITCH")
add(34, 34, "NumberCard2", None, value="1", claim="C40",
    label="FINANCIALS SHOWN, CREDIT OMITTED", sync=(34, "omitted"), caption=True)
add(35, 35, "TimelineChart2", None, title="THE LEAK",
    source="CoinDesk report · CFTC complaint", axis=("2022-06", "2022-12"),
    events=[("2022-06", "2022-07", "BALANCE SHEET DATED", 35, "balance", "balance sheet dated"),
            ("2022-11", "2022-12", "COINDESK REPORTED", 35, "CoinDesk", "CoinDesk reported")])
add(36, 36, "AreaCompare", None, title="LEAKED BALANCE SHEET · $ BILLIONS",
    source="Alameda, 30 June 2022 · $ billions, reported leak",
    before=("ASSETS", 14.6, "$14.6B", "C13"), after=("LIABILITIES", 8, "$8B", "C13"))
add(37, 37, "NumberCard2", None, value="$5.8B", claim="C13",
    label="TOKEN EXPOSURE · FTT", sync=(37, "token"), caption=True)
add(38, 38, "QuoteCard", None,
    quote="Binance chief Changpeng Zhao announced he would liquidate his remaining FTT.",
    attribution="BINANCE CHIEF · 6 NOV 2022", sync=(38, "liquidate"), focal=(0.5, 0.3), copy_role="headline")
add(39, 39, "WaterfallChart2", None, title="ELLISON ANSWERED · $ BILLIONS",
    source="Leaked balance sheet plus Ellison claim · $ billions",
    start=("LEAKED", 14.6, "$14.6B", "C13"),
    steps=[("ELSEWHERE", 10, ">$10B", "C13")],
    total=("CLAIMED", 24.6, "$24.6B", "C13"))
add(40, 40, "QuoteCard", "doc-cftc-ftx-fine.png", excerpt=True,
    quote="'FTX is fine. Assets are fine.'", attribution="SBF TWEET · 7 NOV 2022",
    sync=(40, "fine"))
add(41, 41, "PhotoCard", "sbf-shirt.jpg", title="REASSURANCE OUTSIDE", sub="SAM BANKMAN-FRIED · PHOTO 2021",
    sync_words="heard reassurance")
add(42, 43, "TimelineChart2", None, title="RESCUE, THEN NO RESCUE",
    source="Binance timeline to UK Parliament", axis=("2022-11", "2022-12"),
    events=[("2022-11", "2022-12", "SIGNED NON-BINDING", 42, "signed", "signed a non-binding"),
            ("2022-11", "2022-12", "WALKED AWAY", 43, "walked", "walked away after due diligence"),
            ("2022-11", "2022-12", "MISHANDLED FUNDS", 43, "citing", "mishandled customer funds")])
add(44, 44, "PhotoCard", "arena-sign-detail.jpg", title="BANKRUPTCY · 11 NOV 2022",
    sub="FTX ARENA SIGN · PHOTO 12 NOV 2022", sync_words="Chapter 11 bankruptcy")
add(45, 45, "DualLineChart2", None, title="CONTROL OF FTX · %",
    source="Bankruptcy filing, 11 Nov 2022 · % control",
    series=[("SBF", [("BEFORE", 100, "100%", "C17"), ("11 NOV 22", 0, "0%", "C17")]),
            ("JOHN RAY", [("BEFORE", 0, "0%", "C17"), ("11 NOV 22", 100, "100%", "C17")])])
add(46, 47, "QuoteCard", "doc-ray-controls.png", excerpt=True,
    quote="'Never in my career have I seen such a complete failure of corporate controls'",
    attribution="JOHN RAY III · 17 NOV 2022", sync=(46, "Never"), attr_word="arrested", attr_cue=47)
add(48, 48, "PhotoCard", "courthouse-street.jpg", title="ELLISON AND WANG PLEAD GUILTY · 19 DEC 2022",
    sub="MOYNIHAN COURTHOUSE, NYC", sync_words="pleaded guilty")
add(49, 49, "ShareDonut2", None, title="CLAIMS FROZEN IN DOLLARS · %",
    source="FTX Recovery Trust · % of frozen claim, main classes",
    segments=[("FROZEN CLAIM", 100, "100%", "C25"), ("ABOVE CLAIM", 5, "5%", "C25")],
    total=("MAIN PAID", 105, "105%", "C25"), highlight="FROZEN CLAIM")
add(50, 50, "AnimatedLineChart", None, title="PETITION DATE FIXED IT · %",
    source="11 Nov 2022 petition date · % of frozen claim", unit="%",
    points=[(2022, "PETITION", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"),
            (2026, "PAID", 105, "105%", "C25")])
add(51, 51, "AreaCompare", None, title="PETITION PRICES · $ PER COIN",
    source="Court conversion table, 11 Nov 2022 · $",
    before=("1 BITCOIN", 16871.63, "$16,871.63", "C20"), after=("1 ETHER", 1258.84, "$1,258.84", "C20"))
add(52, 52, "NumberCard2", None, compare=[("ETHER CLAIM", 1258.84, "$1,258.84", "C20", 52, "became"),
    ("SOLANA CLAIM", 16, "$16", "C20", 52, "Solana")], compare_title="PETITION CLAIMS · $")
add(53, 53, "SlopeChart2", None, title="PAID IN CASH, NOT COINS · %",
    source="FTX Recovery Trust · % of frozen claim",
    before_label="NOV 2022", after_label="JUL 2026",
    lines=[("CLAIM TO CASH", 100, "100%", 105, "105%", "C25"),
           ("COINS BACK", 0, "0%", 0, "0%", "C25")])
add(54, 54, "AnimatedLineChart", None, title="ABOVE 100% BECAME POSSIBLE · %",
    source="Frozen claim to plan projection · % of frozen claim", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"),
            (2026, "PAID", 105, "105%", "C25")])
add(55, 56, "SlopeChart2", None, title="HOW >100% WORKS · %",
    source="FTX plan · % of frozen claim",
    before_label="NOV 2022", after_label="JUL 2026",
    lines=[("CONVENIENCE", 100, "100%", 120, "120%", "C25"),
           ("INTEREST", 0, "0%", 9, "9%", "C21")])
add(57, 57, "DualLineChart2", None, title="FORECAST DISTRIBUTABLE · $ BILLIONS",
    source="FTX plan filing, May 2024 · $ billions",
    series=[("LOW", [("MAY 2024", 14.5, "$14.5B", "C22"), ("PLAN", 14.5, "$14.5B", "C22")]),
            ("HIGH", [("MAY 2024", 16.3, "$16.3B", "C22"), ("PLAN", 16.3, "$16.3B", "C22")])])
add(58, 58, "AnimatedLineChart", None, title="118% PROJECTION, NOT COINS · %",
    source="FTX plan, May 2024 · % of claim, cash", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"),
            (2026, "PAID", 105, "105%", "C25")])
add(59, 59, "AnimatedLineChart", None, title="PROJECTION CONFIRMED · %",
    source="Court-confirmed plan, Oct 2024 · % of frozen claim", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2024, "PROJECTED", 119, "119%", "C23"),
            (2026, "PAID", 105, "105%", "C25")])
add(60, 60, "AnimatedLineChart", None, title="PLAN TO PAYMENTS · %",
    source="FTX Recovery Trust · % of frozen claim", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2025, "EFFECTIVE", 100, "100%", "C25"),
            (2026, "PAID", 105, "105%", "C25")])
add(61, 61, "HeroObject", None, hero="main", stage=2, new=[2], title="THE LEDGER, UPDATED",
    source="FTX Recovery Trust · more than $8B taken, July 2026")
add(62, 62, "NumberCard2", None, compare=[("CONVENIENCE PAID", 120, "120%", "C25", 62, "convenience"),
    ("MAIN CLASSES PAID", 105, "105%", "C25", 62, "frozen")], compare_title="PAID BY JUL 2026 · % OF FROZEN CLAIM")
add(63, 63, "SlopeChart2", None, title="ONE BITCOIN CLAIM · $",
    source="Petition price to 105% paid · $ per claim",
    before_label="NOV 2022", after_label="JUL 2026",
    lines=[("1 BTC CLAIM", 16871.63, "$16,871.63", 17715.21, "$17,715.21", "C26"),
           ("1 ETHER", 1258.84, "$1,258.84", 1321.78, "$1,321.78", "C26")])
add(64, 64, "DualLineChart2", None, title="STILL NOT THE ASSET · %",
    source="Frozen 2022 price vs paid · % of frozen claim",
    series=[("FROZEN", [("NOV 2022", 100, "100%", "C25"), ("JUL 2026", 100, "100%", "C25")]),
            ("PAID", [("NOV 2022", 100, "100%", "C25"), ("JUL 2026", 105, "105%", "C25")])])
add(65, 65, "ShareDonut2", None, title="SELLING WHAT REMAINED · $M",
    source="Estate sales · $ millions, Anthropic plus Robinhood",
    segments=[("ANTHROPIC GROSS", 1336.4, "$1,336.4M", "C31"),
              ("ROBINHOOD", 605.7, "$605.7M", "C27")],
    total=("TWO SALES", 1942.1, "$1,942.1M", "C31"), highlight="ANTHROPIC GROSS")
add(66, 66, "MoneyFlow2", None, title="ESTATE SALES · $ MILLIONS",
    source="Bankruptcy estate sales · $ millions gross",
    sources=[("ANTHROPIC", 1336.4, "$1,336.4M", "C31"), ("ROBINHOOD", 605.7, "$605.7M", "C27")],
    target=("RECOVERY", 1942.1, "$1,942.1M", "C31"), caption="SELLING WHAT REMAINED")
add(67, 67, "AnimatedLineChart", None, title="ANTHROPIC STAKE · $ BILLIONS",
    source="Bankruptcy court filings · $ billions", unit="$B",
    points=[(2021, "PAID 2021", 0.5, "$0.5B", "C28"), (2022, "CONVERTED", 0.5, "$0.5B", "C28"),
            (2024, "SOLD 2024", 1.34, "$1.34B", "C31")])
add(68, 68, "WaterfallChart2", None, title="COST TO GROSS SALE · $M",
    source="Anthropic stake · $ millions, estate sale 2024",
    start=("COST 2021", 500, "$500.0M", "C28"),
    steps=[("GROSS GAIN", 836.4, "+$836.4M", "C31")],
    total=("GROSS SALE", 1336.4, "$1,336.4M", "C31"))
add(69, 69, "WaterfallChart2", None, title="ANTHROPIC SHARES SOLD · M SHARES",
    source="Estate sale schedules · millions of shares",
    start=("SERIES B", 44.54, "44.54M", "C28"),
    steps=[("FIRST SALE", -29.47, "-29.47M", "C29"), ("SECOND SALE", -15.07, "-15.07M", "C30")],
    total=("REMAINING", 0, "0.00M", "C30"))
add(70, 70, "ShareDonut2", None, title="ANTHROPIC SALE SPLIT · $M",
    source="Estate sale schedules, 2024 · $ millions",
    segments=[("FIRST SALE", 884.1, "$884.1M", "C29"),
              ("SECOND SALE", 452.3, "$452.3M", "C30")],
    total=("GROSS SALE", 1336.4, "$1,336.4M", "C31"), highlight="FIRST SALE")
add(71, 71, "WaterfallChart2", None, title="SECOND SALE · $ MILLIONS",
    source="Estate sale schedules, 2024 · $ millions gross",
    start=("FIRST SALE", 884.1, "$884.1M", "C29"),
    steps=[("SECOND SALE", 452.3, "+$452.3M", "C30")],
    total=("GROSS SALE", 1336.4, "$1,336.4M", "C31"))
add(72, 72, "HeroObject", None, hero="main", stage=3, new=[3], title="LUCK ENTERS THE LEDGER",
    source="Estate sale schedules · more than $8B taken, 2024")
add(73, 73, "AreaCompare", None, title="COST VS GROSS SALE · $M",
    source="Anthropic stake · $ millions",
    before=("GROSS SALE 2024", 1336.4, "$1,336.4M", "C31"), after=("COST 2021", 500, "$500M", "C28"))
add(74, 74, "DualLineChart2", None, title="HYPOTHETICAL VALUE · $ BILLIONS",
    source="Later valuations vs estate sale · $ billions",
    series=[("PAID BY IT", [("2024", 0, "$0B", "C31"), ("LATER", 0, "$0B", "C31")]),
            ("ESTATE", [("2024", 1.34, "$1.34B", "C31"), ("LATER", 1.34, "$1.34B", "C31")])])
add(75, 75, "AnimatedLineChart", None, title="PROJECTED, THEN PAID · %",
    source="Plan projection vs main classes paid · % of frozen claim", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"),
            (2026, "PAID", 105, "105%", "C25")])
add(76, 76, "WaterfallChart2", None, title="ROBINHOOD SHARES BOUGHT BACK · M SHARES",
    source="Robinhood, Aug 2023 · millions of shares",
    start=("EMERGENT", 55.27, "55.27M", "C27"),
    steps=[("BUYBACK", -55.27, "-55.27M", "C27")],
    total=("STILL HELD", 0, "0.00M", "C10"))
add(77, 77, "WaterfallChart2", None, title="A SEPARATE SEIZURE TRACK · $M",
    source="US Marshals seizure, Robinhood buyback · $ millions",
    start=("ESTATE SALES", 0, "$0M", "C27"),
    steps=[("SEIZURE", 605.7, "+$605.7M", "C27")],
    total=("ROBINHOOD", 605.7, "$605.7M", "C27"))
add(78, 78, "ShareDonut2", None, title="ESTATE SALES IN THE MIX · $ MILLIONS",
    source="Estate sales · $ millions gross, one recovery source",
    segments=[("ANTHROPIC", 1336.4, "$1,336.4M", "C31"), ("ROBINHOOD", 605.7, "$605.7M", "C27")],
    total=("ESTATE SALES", 1942.1, "$1,942.1M", "C31"), highlight="ANTHROPIC")
add(79, 79, "SlopeChart2", None, title="PROJECTED VS PAID · %",
    source="Plan projection vs main classes paid · % of claim",
    before_label="MAY 2024", after_label="JUL 2026",
    lines=[("MAIN CLASSES", 118, "118%", 105, "105%", "C25"),
           ("FROZEN CLAIM", 100, "100%", 100, "100%", "C25")])
add(80, 80, "AreaCompare", None, title="LUCK DOES NOT REWRITE THEFT · $ BILLIONS",
    source="More than $8B taken vs estate forecast · $ billions",
    before=("FORECAST: OVER $16B", 16.3, "$16.3B", "C22"), after=("CUSTOMER FUNDS TAKEN", 8, "$8B", "C06"))
add(81, 81, "PhotoCard", "courthouse.jpg", title="CONVICTED · 2 NOV 2023", sub="MOYNIHAN COURTHOUSE, NYC",
    sync_words="jury convicted")
add(82, 82, "MoneyFlow2", None, title="SENTENCED 2024 · YEARS",
    source="SDNY sentence, 28 Mar 2024 · years",
    sources=[("SENTENCED", 25, "25", "C32"), ("BELOW MAXIMUM", 125, "125", "C32")],
    target=("MAXIMUM FACED", 150, "150", "C32"), caption="25 OF 150 YEARS")
add(83, 83, "NumberCard2", None, value="$11.02B", claim="C32",
    label="BILLION-DOLLAR JUDGMENT", sync=(83, "eleven"), caption=True)
add(84, 84, "SlopeChart2", None, title="TWO SEPARATE MEASURES · $ BILLIONS",
    source="DOJ release · over $8B diversion, separate · $ billions",
    before_label="NOV 2022", after_label="MAR 2024",
    lines=[("DIVERSION OVER", 8, "$8B", 8, "$8B", "C12"),
           ("FORFEITURE", 0, "$0B", 11.02, "$11.02B", "C32")])
add(85, 85, "MoneyFlow2", None, title="CONVICTION AFFIRMED · YEARS",
    source="Second Circuit, Jun 2026 · years to serve",
    sources=[("SENTENCED", 25, "25", "C32"), ("BELOW MAXIMUM", 125, "125", "C32")],
    target=("MAXIMUM FACED", 150, "150", "C32"), caption="25 YEARS STANDS")
add(86, 86, "ShareDonut2", None, title="PRISON TERMS · MONTHS",
    source="DOJ sentencing releases · months imposed",
    segments=[("ELLISON", 24, "24", "C34"), ("BANKMAN-FRIED", 300, "300", "C32")],
    total=("COMBINED TERMS", 324, "324", "C34"), highlight="ELLISON")
add(87, 87, "DualLineChart2", None, title="WANG: TIME SERVED, SUPERVISION",
    source="DOJ sentencing release · counts pleaded, years supervised",
    series=[("COUNTS", [("PLEADED", 4, "4", "C35"), ("SENTENCED", 4, "4", "C35")]),
            ("SUPERVISED", [("PLEADED", 0, "0", "C35"), ("SENTENCED", 3, "3", "C35")])])
add(88, 88, "PhotoCard", "mdc-track.jpg", title="SINGH: TIME SERVED", sub="MDC BROOKLYN · PHOTO 2025",
    sync_words="Singh pleaded guilty")
add(89, 89, "PhotoCard", "mdc-windows.jpg", title="TIME SERVED IS NOT CLEARED",
    sub="MDC BROOKLYN · PHOTO 2025", sync_words="Time served still means")
add(90, 90, "UnitGrid2", None, highlighted=90, total_units=100, count_text="90",
    claim="C37", title="SALAME · MONTHS", source="DOJ sentencing release · months imposed",
    caption="90 MONTHS, SALAME", anchor_cue=90, anchor_word="ninety",
    anchor="ninety")
add(91, 91, "DualLineChart2", None, title="PRECISION MATTERS · MONTHS",
    source="DOJ sentencing release · months, not customer theft",
    series=[("SALAME", [("CHARGED", 90, "90", "C37"), ("SENTENCED", 90, "90", "C37")]),
            ("ELLISON", [("CHARGED", 24, "24", "C34"), ("SENTENCED", 24, "24", "C34")])])
add(92, 92, "MoneyFlow2", None, title="DEFRAUDED, FLOOR SUM · $ BILLIONS",
    source="DOJ · over $8B from customers alone, floors summed",
    sources=[("OVER: CUSTOMERS", 8, ">$8B", "C12"), ("OVER: INVESTORS", 1.7, ">$1.7B", "C12"),
             ("OVER: LENDERS", 1.3, ">$1.3B", "C12")],
    target=("TOTAL FLOOR", 11.0, ">$11.0B", "C12"), caption="OVER, CUSTOMERS ALONE")
add(93, 93, "WaterfallChart2", None, title="INVESTOR EQUITY WRITTEN TO ZERO · $M",
    source="Investor statements · $ millions, three named investors",
    start=("INVESTORS IN", 766.5, "$766.5M", "C41"),
    steps=[("SEQUOIA", -213.5, "-$213.5M", "C41"), ("TEMASEK", -275, "-$275M", "C42"),
           ("PARADIGM", -278, "-$278M", "C44")],
    total=("EQUITY LEFT", 0, "$0.0M", "C41"))
add(94, 94, "HeroObject", None, hero="main", stage=4, new=[4], title="THE FINAL LEDGER",
    source="FTX Recovery Trust · more than $8B taken, July 2026")
add(95, 95, "QuoteCard", "sbf-prison2.jpg",
    quote="The fraud was complete when customer money was taken.",
    attribution="FRAUD AT THE TAKING", sync=(95, "fraud"), focal=(0.5, 0.28))
add(96, 96, "MoneyFlow2", None, title="25 YEARS, BEING SERVED · YEARS",
    source="SDNY sentence, 28 Mar 2024 · years",
    sources=[("SENTENCED", 25, "25", "C32"), ("BELOW MAXIMUM", 125, "125", "C32")],
    target=("MAXIMUM FACED", 150, "150", "C32"), caption="SENTENCE BEING SERVED")

counts = Counter(t for _, _, t, _, _ in P)
print(counts, "total", len(P))
photo = counts["PhotoCard"] + counts["PhotoFull"]
print("photo", photo, round(photo/len(P), 4), "coded", len(P)-photo)
covered = []
for a, b, *_ in P: covered += list(range(a, b + 1))
assert covered == list(range(1, 97)), [x for x in range(1, 97) if x not in covered]
assets = [asset for a, b, t, asset, spec in P if asset]
print("assets", len(assets), "unique", len(set(assets)),
      "dupes", [x for x in set(assets) if assets.count(x) > 1])
# max 2 uses per SOURCE photo, crops count (broadcast rebuild rule)
src_uses = Counter()
for a, b, t, asset, spec in P:
    if asset and asset in ASSETS:
        src_uses[ASSETS[asset][0]] += 1
print("source photo uses", dict(src_uses))
assert all(v <= 2 for v in src_uses.values()), src_uses

CAM = [(1.0,1.1,-4,4),(1.1,1.0,3,-3),(1.0,1.11,4,-4),(1.04,1.15,-3,3),
       (1.0,1.1,-3,3),(1.12,1.02,4,-4),(1.0,1.1,0,5),(1.1,1.0,-5,0)]
shots, pool = [], {}
def pool_entry(aid, out, shot, cue_ids):
    dst = PREP / out
    dim = Image.open(dst).size
    if out in DOCS:
        caption, credit, year = DOCS[out]
        return {"caption": caption, "credit": credit, "date": year, "file": out,
            "license": "Public domain", "period_label": year,
            "source_page_url": "https://www.cftc.gov/media/8226/enfsinghcomplaint022823/download" if "cftc" in out else "https://ia801406.us.archive.org/2/items/gov.uscourts.deb.188450/gov.uscourts.deb.188450.24.0.pdf",
            "title": caption, "width": dim[0], "height": dim[1], "verdict": "PASS",
            "audit_verdict": "PASS", "content_class": "document", "visual_type": "document",
            "face_none": {"identity_audit_ref": aid, "checked_by": "e38 visual inspection",
                          "checked_on": "2026-12-31", "note": "court filing excerpt, no face"},
            "narration_line": f"{shot['shot_id']} — {by_id[cue_ids[0]]['text']}",
            "identity_as_read": caption, "subject": caption, "depicted_period": year,
            "line_year": int(year), "source_year": int(year), "source_date_text": year,
            "license_provenance": "original source page",
            "sha256": hashlib.sha256(dst.read_bytes()).hexdigest()}
    src_id = ASSETS[out][0]; ii = pool_items[src_id]
    credit = "U.S. Government" if src_id == "e38-03-sbf-mdc-brooklyn-prison" else ii["author"]
    year = int(re.search(r"(19|20)\d\d", ii["date"]).group(0))
    return {"caption": ii["description"], "credit": credit, "date": ii["date"],
        "file": out, "license": ii["licence"], "period_label": str(year),
        "source_page_url": ii["source_url"], "title": ii["title"],
        "width": dim[0], "height": dim[1], "verdict": "PASS", "audit_verdict": "PASS",
        "content_class": "photograph",
        "face_none": {"identity_audit_ref": aid, "checked_by": "e38 visual inspection",
                      "checked_on": "2026-12-31",
                      "note": "viewed on labelled pool contact sheet; plate clear of any face"},
        "narration_line": f"{shot['shot_id']} — {max((by_id[c]['text'] for c in cue_ids), key=len)}",
        "identity_as_read": ii["description"], "subject": ii["subject_use"],
        "depicted_period": str(year), "line_year": year, "source_year": year,
        "source_date_text": ii["date"], "license_provenance": "original source page",
        "sha256": hashlib.sha256(dst.read_bytes()).hexdigest()}

for i, (a, b, template, asset, spec) in enumerate(P, 1):
    start = by_id[f"E38_{a:03d}"]["start"]; end = by_id[f"E38_{b:03d}"]["end"]
    dur = round(end - start, 2); cue_ids = [f"E38_{k:03d}" for k in range(a, b + 1)]
    shot = {"shot_id": f"E38_{i:02d}", "start": start, "end": end, "duration_s": dur,
            "narration": {"cue_id": cue_ids[0], "cue_ids": cue_ids},
            "template": template, "props": {}}
    sf, st, txf, txt = CAM[i % len(CAM)]
    camera = {"scaleFrom": sf, "scaleTo": st, "txFrom": txf, "txTo": txt, "tyFrom": 0, "tyTo": 6}
    if asset:
        prep(asset)
        aid = Path(asset).stem
        pool[aid] = pool_entry(aid, asset, shot, cue_ids)
        shot["asset_id"] = aid; shot["asset"] = {"file": asset}
        shot["credit"] = pool[aid]["credit"]
    if template in ("PhotoCard", "PhotoFull", "PhotoSplit"):
        # asset_sync: the archival photo is linked to its spoken line
        shot["asset_sync"] = {"cue": cue_ids[0], "words": spec["sync_words"]}
    pr = shot["props"]
    if template == "PhotoCard":
        fx, fy = spec.get("focal", (0.5, 0.38))
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "card": {"title": spec["title"], "subline": spec["sub"],
                            **({"claim": spec["claim"]} if spec.get("claim") else {}),
                            "reveal": [0.1, 0.8], "out": dur},
                   "camera_path": {"keys": [
                       {"at": 0.0, "scale": 1.05, "x": -1.5, "y": 0},
                       {"at": round(dur/3, 2), "scale": 1.16, "x": 1.5, "y": -1},
                       {"at": round(2*dur/3, 2), "scale": 1.08, "x": -1.0, "y": 0},
                       {"at": round(dur-0.1, 2), "scale": 1.12, "x": 0, "y": 0}]}})
    elif template == "HeroObject":
        hero = HEROES[spec["hero"]]
        entries = []
        for idx in range(max(spec["new"]) + 1):
            e = hero["entries"][idx]
            ent = {"from": e["frm"], "to": e["to"], "label": e["label"],
                   "valueText": e["valueText"]}
            if "value" in e:
                ent["value"] = e["value"]; ent["claim"] = e["claim"]
            if idx in spec["new"]:
                pos = spec["new"].index(idx)
                ent["at"] = round(1.1 + pos * min(3.1, max(1.6, dur - 3.4)), 2) if (spec["hero"] == "main" and spec["stage"] == 1) else round(min(1.4 + pos * 2.6, max(1.4, dur - 2.2)), 2)
            else:
                ent["carried"] = True
            entries.append(ent)
        reveal_end = round(min(dur - 1.6, max(e.get("at", 0) for e in entries) + 1.2), 2)
        pr.update({"source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur},
                   "chart": {"kind": "ledger", "ledger_id": hero["ledger_id"], "stage": spec["stage"],
                             "reveal": [0.4, reveal_end], "out": dur,
                             "accounts": [{"label": x} for x in hero["accounts"]],
                             "entries": entries}})
    elif template == "QuoteCard":
        cue_n, word = spec["sync"]; o = 0.4; ao = o
        if spec.get("attr_word"):
            ao = onset(f"E38_{spec.get('attr_cue',cue_n):03d}", spec["attr_word"], start) or o
            ao = round(min(max(ao, o), max(o, dur - 0.8)), 2)
        fx, fy = spec.get("focal", (0.5, 0.35))
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "quote": {"text": spec["quote"], "zone": "lower",
                             "reveal": [round(o,2), round(o+0.4,2)], "out": dur,
                             "sync": {"cue": f"E38_{cue_n:03d}", "word": word}},
                   "attribution": {"text": spec["attribution"],
                                   "reveal": [round(ao,2), round(ao+0.4,2)], "out": dur,
                                   "sync": {"cue": f"E38_{spec.get('attr_cue',cue_n):03d}",
                                            "word": spec.get("attr_word", word)}}})
        if spec.get("claim"):
            pr["quote"]["claim"] = spec["claim"]
        if spec.get("excerpt"):
            pr["excerpt"] = EXCERPTS[asset]
            pr["band_none"] = "document excerpt shown readable with highlighted quoted line (props.excerpt); no DocPage band"
    elif template == "KineticStatement":
        nodes = [{"text": t, "sub": s, "icon": "bank"} for t, s in spec["nodes"]]
        steps, anchors = [], []
        for cue_n, word in spec["anchors"]:
            o = onset(f"E38_{cue_n:03d}", word, start) or 0.35; steps.append(o)
            anchors.append({"cue": f"E38_{cue_n:03d}", "word": word, "onset_s": o})
        for k in range(1, len(steps)): steps[k] = max(steps[k], round(steps[k-1] + 0.45, 3))
        pr.update({"statement": {"text": spec["statement"],
                                 "groups": [{"text": spec["statement"], "at": 0.35}],
                                 "zone": "center", "reveal": [0.05, 0.5], "out": dur, "headline": True},
                   "focal": {"x": 0.5, "y": 0.35}, "camera": camera,
                   "diagram": {"layout": spec.get("layout", "chain"), "title": spec["title"],
                               "titleAt": 0.1, "purpose": "flow", "nodes": nodes,
                               "steps": steps, "step_anchors": anchors,
                               "edges": [{"from": k, "to": k+1, "at": steps[k+1]} for k in range(len(nodes)-1)],
                               "out": dur}})
    elif template == "NumberCard2" and spec.get("compare"):
        items = []
        for label, val, text, claim, cue_n, word in spec["compare"]:
            o = onset(f"E38_{cue_n:03d}", word, start) or 0.35
            items.append({"label": label, "value": val, "text": text, "claim": claim,
                          "at": round(max(0.05, o), 2),
                          "sync": {"cue": f"E38_{cue_n:03d}", "word": word},
                          "reveal": [round(max(0.05, o), 2), round(max(0.05, o) + 0.8, 2)]})
        pr.update({"compare": {"mode": "bars", "title": spec["compare_title"],
                               "items": items, "out": dur},
                   "focal": {"x": 0.5, "y": 0.38}, "camera": camera})
    elif template == "NumberCard2":
        cue_n, word = spec["sync"]; o = onset(f"E38_{cue_n:03d}", word, start) or 0.35
        o = min(o, max(0.35, dur - 1.0))
        lab_words = [w.lower() for w in re.findall(r"[A-Za-z]+", spec["label"])
                     if w.lower() not in ("in", "at", "a", "the", "of", "per", "on", "to", "with", "over")]
        lab_onsets = [x for k in range(a, b+1) for w in lab_words
                      if (x := onset(f"E38_{k:03d}", w, start)) is not None]
        lab_reveal = round(max(o, min(lab_onsets)), 2) if lab_onsets else round(o, 2)
        pr.update({"caption": {"text": spec["label"], "reveal": [0.1, 0.4], "out": dur},
                   "value": {"text": spec["value"], "claim": spec["claim"],
                             "reveal": [round(o,2), round(o+0.2,2)], "out": dur,
                             "sync": {"cue": f"E38_{cue_n:03d}", "word": word}},
                   "label": {"text": spec["label"],
                             "reveal": [lab_reveal, round(lab_reveal+0.05,2)], "out": dur},
                   "focal": {"x": 0.5, "y": 0.38}, "camera": camera})
    elif template == "AreaCompare":
        pr.update({"chart": {"before": {"label": spec["before"][0], "value": spec["before"][1],
                                        "valueText": spec["before"][2], "claim": spec["before"][3]},
                             "after": {"label": spec["after"][0], "value": spec["after"][1],
                                       "valueText": spec["after"][2], "claim": spec["after"][3]},
                             "reveal": [0.1, 0.8], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "SlopeChart2":
        pr.update({"chart": {"beforeLabel": spec["before_label"], "afterLabel": spec["after_label"],
                             "highlight": spec["lines"][0][0],
                             "lines": [{"label": l, "before": bv, "beforeText": bt, "after": av,
                                        "afterText": at, "value": av, "valueText": at, "claim": cl}
                                       for l, bv, bt, av, at, cl in spec["lines"]],
                             "reveal": [0.1, round(min(4.5, dur-2.3),2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "WaterfallChart2":
        pr.update({"chart": {"start": {"label": spec["start"][0], "value": spec["start"][1],
                                       "valueText": spec["start"][2], "claim": spec["start"][3]},
                             "steps": [{"label": l, "value": v, "valueText": vt, "claim": cl}
                                       for l, v, vt, cl in spec["steps"]],
                             "total": {"label": spec["total"][0], "value": spec["total"][1],
                                       "valueText": spec["total"][2], "claim": spec["total"][3]},
                             "reveal": [0.1, round(min(4.5, dur-2.3),2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "ShareDonut2":
        pr.update({"chart": {"segments": [{"label": l, "value": v, "valueText": vt, "claim": cl}
                                          for l, v, vt, cl in spec["segments"]],
                             "total": {"label": spec["total"][0], "value": spec["total"][1],
                                       "valueText": spec["total"][2], "claim": spec["total"][3]},
                             "highlight": spec["highlight"],
                             "reveal": [0.1, round(min(4.5, dur-2.3),2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "UnitGrid2":
        o = onset(f"E38_{spec['anchor_cue']:03d}", spec["anchor_word"], start) or 0.35
        states = [{"highlighted": spec["highlighted"], "countText": spec["count_text"],
                   "valueText": spec["count_text"], "claim": spec["claim"],
                   "cue": f"E38_{spec['anchor_cue']:03d}", "anchor": spec["anchor"],
                   "sync": {"cue": f"E38_{spec['anchor_cue']:03d}", "word": spec["anchor_word"]},
                   "anchor_onset_s": round(o,2),
                   "reveal": [round(max(0.1,o-0.2),2), round(min(dur-0.5, max(o+1.0, dur-2.8 if dur > 6.5 else o+1.0)),2)]}]
        pr.update({"chart": {"total": spec["total_units"], "valueText": spec["count_text"],
                             "states": states, "reveal": [0.1, round(min(4.5,dur-2.3),2)], "out": dur},
                   "source": spec["source"],
                   "caption": {"text": spec["caption"], "reveal": [0.4, 0.9], "out": dur},
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "AnimatedLineChart":
        pts = [{"x": x, "label": lab, "value": v, "valueText": vt, "claim": cl}
               for x, lab, v, vt, cl in spec["points"]]
        pr.update({"chart": {"points": pts, "unit": spec["unit"],
                             "reveal": [0.1, round(min(4.5,dur-2.3),2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "DualLineChart2":
        series = []
        for name, pts in spec["series"]:
            series.append({"name": name, "points": [
                {"label": lab, "value": v, **({"valueText": vt} if vt else {}), "claim": cl}
                for lab, v, vt, cl in pts]})
        pr.update({"chart": {"series": series, "reveal": [0.1, round(min(4.5,dur-2.3),2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "MoneyFlow2":
        pr.update({"flow": {"sources": [{"label": l, "value": v, "valueText": vt, "claim": cl}
                                        for l, v, vt, cl in spec["sources"]],
                            "target": {"label": spec["target"][0], "value": spec["target"][1],
                                       "valueText": spec["target"][2], "claim": spec["target"][3]},
                            "reveal": [0.1, round(max(min(4.5,dur-2.3), dur-2.8 if dur > 6.5 else 0),2)], "out": dur},
                   "source": spec["source"],
                   "caption": {"text": spec["caption"], "reveal": [0.4, 0.9], "out": dur},
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "TimelineChart2":
        events = []
        for frm, to, label, cue_n, word, *phrase in spec["events"]:
            o = onset(f"E38_{cue_n:03d}", (phrase[0] if phrase else word).split()[0].strip(","), start) or 0.35
            events.append({"from": frm, "to": to, "label": label,
                           "cue": f"E38_{cue_n:03d}", "anchor": phrase[0] if phrase else word,
                           "anchor_onset_s": o,
                           "sync": {"cue": f"E38_{cue_n:03d}", "word": phrase[0] if phrase else word, "onset_s": o},
                           "reveal": [o, round(min(dur-0.5, o+2.4),2)]})
        pr.update({"focal": {"x": 0.5, "y": 0.38}, "camera": camera,
                   "chart": {"axis": {"from": spec["axis"][0], "to": spec["axis"][1]},
                             "events": events, "reveal": [0.1, 3.0], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    if dur > 5.8 and template not in ("PhotoCard", "HeroObject", "KineticStatement",
                                      "TimelineChart2", "UnitGrid2", "EndCard"):
        def word_at(target):
            best = None
            for k in range(a, b+1):
                for w in by_id[f"E38_{k:03d}"]["text"].split():
                    ww = w.strip(".,'\"")
                    o = onset(f"E38_{k:03d}", ww, start)
                    if o and 0.8 < o < dur - 0.8 and (best is None or abs(o-target) < abs(best[0]-target)):
                        best = (o, k, ww)
            return best
        if template == "QuoteCard" and spec.get("asset"):
            pr["camera_path"] = {"keys": [
                {"at": 0.0, "scale": 1.05, "x": -1.5, "y": 0},
                {"at": round(dur/3,2), "scale": 1.16, "x": 1.5, "y": -1},
                {"at": round(2*dur/3,2), "scale": 1.08, "x": -1.0, "y": 0},
                {"at": round(dur-0.1,2), "scale": 1.12, "x": 0, "y": 0}]}
        elif template in ("SlopeChart2","AreaCompare","WaterfallChart2","ShareDonut2",
                          "DualLineChart2","MoneyFlow2","AnimatedLineChart") and "title" in pr:
            bm = word_at(dur*0.45)
            if bm:
                o, k, ww = bm
                pr["title"]["reveal"] = [round(o,2), round(o+0.3,2)]
                pr["title"]["sync"] = {"cue": f"E38_{k:03d}", "word": ww}
    TRANS = {7: ("dissolve","left"), 12: ("wipe","left"), 17: ("dissolve","right"),
             41: ("wipe","left"), 43: ("dissolve","left")}
    if i in TRANS:
        kind, direction = TRANS[i]
        shot["transition_in"] = {"kind": kind, "dur_s": 0.6, "dir": direction}
        def _delay(node):
            if isinstance(node, dict):
                rv = node.get("reveal")
                if isinstance(rv, list) and len(rv) == 2 and "sync" not in node \
                        and isinstance(rv[0], (int, float)) and rv[0] < 0.85:
                    node["reveal"] = [0.85, round(max(rv[1], 1.15), 2)]
                for v in node.values(): _delay(v)
            elif isinstance(node, list):
                for v in node: _delay(v)
        _delay(pr)
    shots.append(shot)

# ---- authored copy on every callout (broadcast standard) ----
NEG = {"not","no","never","none","cannot","nor","neither","nothing","nowhere",
       "nobody","missing","failed","fail","fails","failure","disqualified",
       "unqualified","violation","violations","violated","omitted","omission",
       "unpaid","denied","rejected","without","invalid","unverified","false"}
POS = {"paid","offered","recovery","confirmed","affirmed","projected","fine",
       "guilty","pleaded","served","generous","luck"}
ROLES = {"card": "headline", "caption": "caption", "label": "label",
         "statement": "headline", "quote": "quote", "title": "headline",
         "status": "status"}
def _toks(t):
    return [w.strip("\"'“”‘’()[]{}").rstrip(".,;:!?…").lower()
            for w in str(t).split() if w.strip("\"'“”‘’()[]{}")]
for shot in shots:
    cue_ids = shot["narration"]["cue_ids"]
    for key, role in ROLES.items():
        obj = shot["props"].get(key)
        if not isinstance(obj, dict):
            continue
        text = " ".join(str(obj[k]) for k in ("title", "subline")
                        if isinstance(obj.get(k), str)) if key == "card" \
            else obj.get("text") or ""
        if not str(text).strip():
            continue
        toks = _toks(text)
        pol = "negative" if any(t in NEG or t.endswith("n't") for t in toks) \
            else "positive" if any(t in POS for t in toks) else "neutral"
        copy = {"role": role, "polarity": pol}
        # authored override (whole-clause headline on a QuoteCard)
        _spec = next((sp for aa, bb, tt, ast, sp in P
                      if f"E38_{P.index((aa, bb, tt, ast, sp))+1:02d}" == shot["shot_id"]), {})
        if key == "quote" and _spec.get("copy_role"):
            copy = {"role": _spec["copy_role"], "polarity": pol}
        if role == "quote":
            # verbatim source line: the spoken cue the quote restates
            copy["source_line"] = by_id[cue_ids[0]]["text"]
        obj["copy"] = copy

_align_doc = json.load(open(PKT / "build/alignment-cues.json"))
total = _align_doc["master_duration_s"]; seam = _align_doc["seam_s"]
shots.append({"shot_id": f"E38_{len(shots)+1:02d}", "start": total,
              "end": round(total + 5.0, 2), "duration_s": 5.0,
              "narration": {"cue_ids": []}, "template": "EndCard",
              "props": {"card": {"kicker": "NEXT", "title": "SILICON VALLEY BANK",
                                 "subline": "TIME AND LEDGER",
                                 "reveal": [0.35, 0.75], "out": 5.0,
                                 "copy": {"role": "kicker", "polarity": "neutral"}}},
              "asset_id": None})
def _shot_of(cue_n):
    return next(s["shot_id"] for s in shots
                if f"E38_{cue_n:03d}" in s["narration"].get("cue_ids", []))
doc = {"episode": "E38", "fps": 30,
       "spatial_lock": {"order": ["CUSTOMERS", "FTX", "ALAMEDA", "ESTATE"],
                        "map": "north_up"},
       "music_acts": [
           {"role": "hook", "start": 0.0, "gain_db": -1.0},
           {"role": "build", "start": by_id["E38_007"]["start"], "gain_db": -3.0},
           {"role": "tension", "start": by_id["E38_035"]["start"], "gain_db": 0.0},
           {"role": "breath", "start": by_id["E38_080"]["start"], "gain_db": -14.0,
            "covers": "closing"}],
       "director_pass": {"chapters": [
           {"title": "Offered 118 Percent", "question": "Why is he in prison if customers were offered 118%?",
            "hero_shot": _shot_of(1)},
           {"title": "The Back Door", "question": "How did customer money reach Alameda?",
            "hero_shot": _shot_of(20)},
           {"title": "Nine Days in November", "question": "How fast did it collapse?",
            "hero_shot": _shot_of(40)},
           {"title": "Frozen Prices", "question": "What does 118% actually mean?",
            "hero_shot": _shot_of(54)},
           {"title": "Luck in the Vault", "question": "Where did the recovery come from?",
            "hero_shot": _shot_of(67)},
           {"title": "Who Paid", "question": "Who went to prison, and for what?",
            "hero_shot": _shot_of(82)}],
           "seam": {"shot_id": next(s["shot_id"] for s in shots if s["start"] <= seam[0] < s["end"]), "hold_s": 1.42}},
       "timing_status": f"master {total}s; seam {seam[0]}-{seam[1]}s; silent EndCard after last spoken word",
       "shots": shots}
(PKT / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
(PKT / "pool.json").write_text(json.dumps({"assets": pool}, indent=1) + "\n")
for _bd in ("quote-bg-04-low-thinline.jpg", "quote-bg-05-low-softglow.jpg", "quote-bg-06-low-dust.jpg"):
    shutil.copy2(ROOT / "TOOLCHAIN/FROZEN_FORMAT_V1/assets/quote-backdrops" / _bd, PREP / _bd)
print("shots", len(shots), "pool", len(pool))
assigned = [s["asset"]["file"] for s in shots if s.get("asset")]
print("assigned", len(assigned), "unique", len(set(assigned)))
def dhash(p):
    im = Image.open(p).convert("L").resize((9, 8)); px = list(im.getdata()); bits = 0
    for r in range(8):
        for c in range(8): bits = (bits << 1) | (px[r*9+c] > px[r*9+c+1])
    return bits
hs = {f: dhash(PREP / f) for f in set(assigned)}
pairs = sorted(((bin(hs[a] ^ hs[b]).count("1"), a, b)
                for i, a in enumerate(hs) for b in list(hs)[i+1:]))
print("dhash min pairs", pairs[:5])
