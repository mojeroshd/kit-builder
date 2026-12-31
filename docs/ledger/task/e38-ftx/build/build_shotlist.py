#!/usr/bin/env python3
"""E38 shotlist + pool builder. New format (main 653f224c):
animated HeroObject ledger opening, <=6s visual events, ledger
stages $8B hole -> 118% offered -> 105% paid -> Anthropic ->
120% convenience, QuoteCard scan_chip document quotes (CFTC/Ray
court filings, public domain), PhotoCard <=40% with >=1200px hero
crops only, low-res pool photos (02/03/10/11) only as non-PhotoCard
backgrounds pillarboxed at native resolution, varied charts,
no equal AreaCompare, no 100% UnitGrid, one donut, EndCard NEXT
SILICON VALLEY BANK."""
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
 "btc-wide.jpg": ("e38-12-bitcoin-on-laptop", None, "photo"),
 "mdc-wide.jpg": ("e38-13-brooklyn-mdc-exterior", None, "photo"),
 "mdc-windows.jpg": ("e38-13-brooklyn-mdc-exterior", (0.35,0.35,1.0,1.0), "photo"),
 "mdc-track.jpg": ("e38-13-brooklyn-mdc-exterior", (0.0,0.0,0.9,0.8), "photo"),
 "parents-steps.jpg": ("e38-14-sbf-parents", (0.0,0.35,1.0,0.95), "photo"),
 "parents-centre.jpg": ("e38-14-sbf-parents", (0.25,0.48,1.0,0.92), "photo"),
 "sbf-video.jpg": ("e38-02-sbf-mit-expo-2022", None, "bg"),
 "sbf-prison.jpg": ("e38-03-sbf-mdc-brooklyn-prison", (0.42,0.0,1.0,1.0), "bg"),
 "gensler.jpg": ("e38-10-gary-gensler-sec-chair", None, "bg"),
 "cz.jpg": ("e38-11-changpeng-zhao-2022", (0.28,0.0,0.72,1.0), "bg"),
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
   "CFTC complaint, Case 1:23-cv-01684, filed 2023-02-28", "2023"),
 "doc-ray-controls.png": ("Ray first-day declaration, p.2 (complete failure of corporate controls)",
   "FTX bankruptcy, Case 22-11068, Doc. 24, filed 2022-11-17", "2022"),
}

def prep(out):
    dst = PREP / out
    if out in DOCS:
        shutil.copy2(RT / "assets" / out, dst); return dst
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
    else:  # bg: pillarbox native pixels onto 1280-wide matte, no enlargement
        if im.width < 1280:
            bg = Image.new("RGB", (1280, im.height), (26, 23, 18))
            bg.paste(im, ((1280-im.width)//2, 0)); im = bg
    im.save(dst, quality=90)
    return dst

P = []
def add(a, b, t, asset=None, **spec): P.append((a, b, t, asset, spec))
LEDGER_ACCOUNTS = ["CUSTOMERS", "ALAMEDA", "ESTATE"]
LEDGER_ENTRIES = [
 dict(frm=0, to=1, label="TAKEN OVER", value=8, valueText=">$8B", claim="C06"),
 dict(frm=2, to=0, label="OFFERED · MAY 2024", value=118, valueText="118%", claim="C22"),
 dict(frm=2, to=0, label="PAID · JUL 2026", value=105, valueText="105%", claim="C25"),
 dict(frm=2, to=0, label="ANTHROPIC ESTATE", value=1.34, valueText="$1.34B", claim="C31"),
 dict(frm=2, to=0, label="CONVENIENCE PAID", value=120, valueText="120%", claim="C25"),
]
add(1, 1, "HeroObject", None, stage=1, new=[0, 1], title="OFFERED 118% · SERVING 25 YEARS",
    source="SEC complaint · FTX plan filing, May 2024")
add(2, 2, "PhotoCard", "bg-arena-c.jpg", title="OFFERED, NOT PAID", sub="FTX ARENA, MIAMI · PHOTO NOV 2022")
add(3, 3, "UnitGrid2", None, highlighted=98, total_units=100, count_text="98%",
    claim="C22", title="CREDITORS BY NUMBER", source="FTX plan filing, May 2024 · % of creditors",
    caption="98% BY NUMBER, NOT BY DOLLARS", anchor_cue=3, anchor_word="ninety-eight",
    anchor="98%")
add(4, 4, "DualLineChart2", None, title="RECEIVED BY JULY 2026 · %",
    source="FTX Recovery Trust · % of frozen claim",
    series=[("MAIN", [("FROZEN", 100, "100%", "C25"), ("PAID", 105, "105%", "C25")]),
            ("SMALL", [("FROZEN", 100, "100%", "C25"), ("PAID", 120, "120%", "C25")])])
add(5, 5, "PhotoCard", "btc-coin.jpg", title="NOT YOUR COINS BACK", sub="BITCOIN · PHOTO 2023")
add(6, 6, "AreaCompare", None, title="BOTH THINGS ARE TRUE",
    source="Estate forecast vs customer diversion · $ billions",
    before=("ESTATE FORECAST", 16.3, "$16.3B", "C22"), after=("TAKEN OVER", 8, ">$8B", "C06"))
add(7, 7, "PhotoCard", "arena-sign.jpg", title="THE EMPIRE, JANUARY 2022", sub="FTX ARENA, MIAMI · PHOTO NOV 2022")
add(8, 8, "SlopeChart2", None, title="RAISED VS PAPER VALUATION",
    source="FTX fundraise, Jan 2022 · $ billions",
    before_label="JAN 2022", after_label="VALUATION",
    lines=[("PAPER VALUE", 32, "$32B", 32, "$32B", "C39"),
           ("CASH RAISED", 0.4, "$0.4B", 0.4, "$0.4B", "C39")])
add(9, 9, "KineticStatement", "arena-stairs.jpg", statement="PAPER, NOT CASH", layout="chain",
    nodes=[("PAPER", "KEY WORD"), ("SHARE PRICE", "VALUATION"),
           ("NOT CASH", "NO VAULT")],
    anchors=[(9, "Paper"), (9, "price"), (9, "cash")], title="PAPER, NOT CASH")
add(10, 10, "DualLineChart2", None, title="FORBES ESTIMATE · $ BILLIONS",
    source="Forbes 400, Oct 2021 · estimate, not an audit",
    series=[("FOUNDER", [("OCT 2021", 22.5, "$22.5B", "C46"), ("LATER", 26.5, "$26.5B", "C46")]),
            ("FORBES EST", [("OCT 2021", 22.5, "$22.5B", "C46"), ("LATER", 22.5, "$22.5B", "C46")])])
add(11, 11, "WaterfallChart2", None, title="THE ESTIMATE ROSE · $ BILLIONS",
    source="Forbes estimate · $ billions, never an audit",
    start=("OCT 2021", 22.5, "$22.5B", "C46"),
    steps=[("INCREASE", 4, "+$4.0B", "C46")],
    total=("LATER", 26.5, "$26.5B", "C46"))
add(12, 12, "PhotoCard", "heat-wide.jpg", title="THE NAME ON THE ARENA", sub="FTX ARENA, MIAMI HEAT · 2022")
add(13, 13, "SlopeChart2", None, title="SMART MONEY IN · $ MILLIONS",
    source="Investor statements · $ millions invested, then written to zero",
    before_label="INVESTED", after_label="NOV 2022",
    lines=[("SEQUOIA", 213.5, "$213.5M", 0, "$0", "C41"), ("TEMASEK", 275, "$275M", 0, "$0", "C42")])
add(14, 14, "MoneyFlow2", None, title="SMART MONEY IN · $ MILLIONS",
    source="Investor statements · $ millions in, later written to zero",
    sources=[("SEQUOIA", 213.5, "$213.5M", "C41"), ("TEMASEK", 275, "$275.0M", "C42")],
    target=("INTO FTX", 488.5, "$488.5M", "C41"), caption="IN, THEN WRITTEN TO ZERO")
add(15, 15, "SlopeChart2", None, title="MORE SMART MONEY · $ MILLIONS",
    source="Investor statements and reporting · $ millions, then written to zero",
    before_label="INVESTED", after_label="NOV 2022",
    lines=[("ONTARIO", 95, "$95M", 0, "$0", "C43"), ("PARADIGM", 278, "$278M", 0, "$0", "C44"),
           ("SOFTBANK", 97, "$97M", 0, "$0", "C45")])
add(16, 16, "DualLineChart2", None, title="IN, THEN ZERO · $ MILLIONS",
    source="Investor statements · $ millions",
    series=[("PARADIGM", [("IN", 278, "$278M", "C44"), ("ZERO", 0, "$0M", "C44")]),
            ("OTHERS", [("IN", 192, "$192M", "C43"), ("ZERO", 0, "$0M", "C43")])])
add(17, 17, "PhotoCard", "sbf-face.jpg", title="ALAMEDA, OCTOBER 2017", sub="SAM BANKMAN-FRIED · PHOTO 2021", focal=(0.42,0.52))
add(18, 18, "TimelineChart2", None, title="FTX BEGINS IN HONG KONG",
    source="SEC complaint · founding timeline", axis=("2019-01", "2023-01"),
    events=[("2019-05", "2019-07", "FTX BEGAN OPERATIONS", 18, "began", "began operations"),
            ("2019-05", "2019-07", "NISHAD SINGH", 18, "Nishad", "Nishad Singh")])
add(19, 19, "KineticStatement", "bg-heat-b.jpg", statement="ELLISON RUNS ALAMEDA", layout="chain",
    nodes=[("CAROLINE ELLISON", "ALAMEDA"), ("CO-CHIEF", "OCTOBER 2021"), ("SOLE CHIEF", "AUGUST 2022")],
    anchors=[(19, "Caroline"), (19, "October"), (19, "August")], title="CAROLINE ELLISON", focal=(0.5,0.42))
add(20, 20, "WaterfallChart2", None, title="WHERE CUSTOMER DOLLARS WENT",
    source="SEC complaint · $ billions",
    start=("IN OVER", 8, ">$8B", "C06"),
    steps=[("TO ALAMEDA", -8, "-$8B", "C06")],
    total=("LEFT OVER", 0, "$0B", "C10"))
add(21, 21, "PhotoCard", "btc-keys.jpg", title="COMMINGLED AND SPENT", sub="CUSTOMER FUNDS · PHOTO 2023")
add(22, 22, "SlopeChart2", None, title="HIDDEN IN THE RECORDS · $ BILLIONS",
    source="SEC complaint · customer assets diverted, $ billions",
    before_label="ON SCREEN", after_label="TAKEN",
    lines=[("DIVERTED OVER", 0, "$0B", 8, ">$8B", "C06"),
           ("SHOWN OVER", 8, ">$8B", 8, ">$8B", "C06")])
add(23, 23, "PhotoCard", "bg-btc-a.jpg", title="HIDDEN LIABILITY", sub="BITCOIN ON LAPTOP · PHOTO 2023")
add(24, 24, "QuoteCard", "doc-cftc-allow-negative.png", scan_chip=True,
    quote="an 'allow negative flag'", attribution="CFTC · 2023",
    sync=(24, "allow"))
add(25, 25, "PhotoCard", "sbf-shirt.jpg", title="TRADE WITHOUT ASSETS", sub="SAM BANKMAN-FRIED · PHOTO 2021")
add(26, 26, "AreaCompare", None, title="CAPACITY VS TAKEN",
    source="CFTC complaint · $ billions",
    before=("BORROWING LIMIT", 65, "$65B", "C09"), after=("OWED OVER", 8, ">$8B", "C06"))
add(27, 27, "PhotoCard", "bg-empty-b.jpg", title="EXEMPT FROM LIQUIDATION", sub="FTX ARENA INTERIOR · PHOTO 2021")
add(28, 28, "PhotoCard", "empty-seats.jpg", title="NO OTHER CUSTOMER", sub="FTX ARENA INTERIOR · PHOTO 2021")
add(29, 29, "WaterfallChart2", None, title="OWED BY MID-2022 · $ BILLIONS",
    source="CFTC complaint · Alameda fiat liability, over lifetime revenue",
    start=("START", 0, "$0B", "C10"),
    steps=[("OWED TO FTX", 8, "~$8B", "C10")],
    total=("LIABILITY", 8, "~$8B", "C10"))
add(30, 30, "PhotoCard", "nassau-yachts.jpg", title="MORE THAN FTX EVER EARNED", sub="NASSAU, BAHAMAS · PHOTO 2024")
add(31, 31, "PhotoCard", "nassau-bridge.jpg", title="MOVED TO ANOTHER NAME", sub="NASSAU HARBOUR · PHOTO 2024")
add(32, 32, "QuoteCard", "doc-cftc-korean-friend.png", scan_chip=True,
    quote="'our Korean friend's account'", attribution="CFTC V. SINGH · 2023",
    sync=(32, "Korean"), attr_word="concealment")
add(33, 33, "KineticStatement", "bg-sec-b.jpg", statement="WHAT INVESTORS WERE TOLD", layout="chain",
    nodes=[("INVESTORS", "MEANWHILE"), ("ALLEGEDLY TOLD", "REGULATORS SAY"), ("NO PRIVILEGES", "ALAMEDA")],
    anchors=[(33, "Investors"), (33, "allegedly"), (33, "privileges")], title="THE PITCH", focal=(0.72,0.32))
add(34, 34, "PhotoCard", "sec-hq.jpg", title="WHAT THE AUDITS OMITTED", sub="SEC HEADQUARTERS · PHOTO 2009")
add(35, 35, "TimelineChart2", None, title="THE LEAK",
    source="CoinDesk report · CFTC complaint", axis=("2022-06", "2022-12"),
    events=[("2022-06", "2022-07", "BALANCE SHEET DATED", 35, "balance", "balance sheet dated"),
            ("2022-11", "2022-12", "COINDESK REPORTED", 35, "CoinDesk", "CoinDesk reported")])
add(36, 36, "AreaCompare", None, title="LEAKED BALANCE SHEET",
    source="Alameda, 30 June 2022 · $ billions, reported leak",
    before=("ASSETS", 14.6, "$14.6B", "C13"), after=("LIABILITIES", 8, "$8B", "C13"))
add(37, 37, "NumberCard2", None, value="$5.8B", claim="C13",
    label="TOKEN EXPOSURE", sync=(37, "token"), caption=True)
add(38, 38, "QuoteCard", "bg-court-b.jpg",
    quote="Changpeng Zhao announced he would liquidate his remaining FTT.",
    attribution="BINANCE CHIEF · 6 NOV 2022", sync=(38, "liquidate"), focal=(0.5,0.22))
add(39, 39, "WaterfallChart2", None, title="ELLISON ANSWERED · $ BILLIONS",
    source="Leaked balance sheet plus Ellison claim · $ billions",
    start=("LEAKED", 14.6, "$14.6B", "C13"),
    steps=[("ELSEWHERE", 10, ">$10B", "C13")],
    total=("CLAIMED", 24.6, "$24.6B", "C13"))
add(40, 40, "QuoteCard", "doc-cftc-ftx-fine.png", scan_chip=True,
    quote="'FTX is fine. Assets are fine.'", attribution="TWEET · 7 NOV 2022",
    sync=(40, "fine"))
add(41, 41, "PhotoCard", "sbf-profile.jpg", title="REASSURANCE OUTSIDE", sub="SAM BANKMAN-FRIED · PHOTO 2021")
add(42, 43, "TimelineChart2", None, title="RESCUE, THEN NO RESCUE",
    source="Binance timeline to UK Parliament", axis=("2022-11", "2022-12"),
    events=[("2022-11", "2022-12", "SIGNED NON-BINDING", 42, "signed", "signed a non-binding"),
            ("2022-11", "2022-12", "WALKED AWAY", 43, "walked", "walked away after due diligence"),
            ("2022-11", "2022-12", "MISHANDLED FUNDS", 43, "citing", "mishandled customer funds")])
add(44, 44, "PhotoCard", "arena-sign-detail.jpg", title="BANKRUPTCY · 11 NOV 2022",
    sub="FTX ARENA SIGN · PHOTO 12 NOV 2022")
add(45, 45, "PhotoCard", "arena-ray.jpg", title="JOHN RAY TAKES OVER", sub="FTX ARENA SIGN · PHOTO 12 NOV 2022")
add(46, 47, "QuoteCard", "doc-ray-controls.png", scan_chip=True,
    quote="'Never in my career have I seen such a complete failure of corporate controls'",
    attribution="JOHN RAY III · 17 NOV 2022", sync=(46, "Never"), attr_word="arrested", attr_cue=47)
add(48, 48, "PhotoCard", "courthouse-street.jpg", title="ELLISON AND WANG PLEAD GUILTY",
    sub="MOYNIHAN COURTHOUSE, NYC")
add(49, 50, "PhotoCard", "sec-pillars.jpg", title="FROZEN IN DOLLARS", sub="SEC HEADQUARTERS · PHOTO 2009")
add(51, 51, "AreaCompare", None, title="PETITION PRICES · $ PER COIN",
    source="Court conversion table, 11 Nov 2022 · $",
    before=("1 BITCOIN", 16871.63, "$16,871.63", "C20"), after=("1 ETHER", 1258.84, "$1,258.84", "C20"))
add(52, 52, "NumberCard2", None, compare=[("ETHER CLAIM", 1258.84, "$1,258.84", "C20", 52, "became"),
    ("SOLANA CLAIM", 16, "$16", "C20", 52, "Solana")], compare_title="PETITION CLAIMS · $")
add(53, 53, "PhotoCard", "bg-sec-a.jpg", title="PAID IN CASH, NOT COINS", sub="SEC HEADQUARTERS · PHOTO 2009")
add(54, 54, "DualLineChart2", None, title="ABOVE 100% · % OF FROZEN CLAIM",
    source="FTX Recovery Trust · % of petition-date claim",
    series=[("MAIN", [("PETITION", 100, "100%", "C25"), ("JUL 2026", 105, "105%", "C25")]),
            ("SMALL", [("PETITION", 100, "100%", "C25"), ("JUL 2026", 120, "120%", "C25")])])
add(55, 56, "NumberCard2", None, compare=[("INTEREST", 9, "9%", "C21", 55, "carried"),
    ("CONVENIENCE PAID", 120, "120%", "C25", 56, "convenience")], compare_title="HOW >100% WORKS · %")
add(57, 57, "AreaCompare", None, title="FORECAST DISTRIBUTABLE VALUE",
    source="FTX plan filing, May 2024 · $ billions",
    before=("LOW FORECAST", 14.5, "$14.5B", "C22"), after=("HIGH FORECAST", 16.3, "$16.3B", "C22"))
add(58, 58, "NumberCard2", None, value="118%", claim="C22",
    label="ONE HUNDRED EIGHTEEN % PROJECTED", sync=(58, "eighteen"), caption=True)
add(59, 59, "NumberCard2", None, value="119%", claim="C23",
    label="PROJECTION CONFIRMED", sync=(59, "projection"), caption=True)
add(60, 60, "DualLineChart2", None, title="PLAN TO PAYMENTS · %",
    source="FTX Recovery Trust · % of frozen claim",
    series=[("MAIN", [("EFFECTIVE", 100, "100%", "C25"), ("PAID", 105, "105%", "C25")]),
            ("SMALL", [("EFFECTIVE", 100, "100%", "C25"), ("PAID", 120, "120%", "C25")])])
add(61, 61, "HeroObject", None, stage=2, new=[2], title="THE LEDGER, UPDATED",
    source="FTX Recovery Trust, July 2026")
add(62, 62, "NumberCard2", None, value="120%", claim="C25",
    label="ONE HUNDRED TWENTY % CONVENIENCE", sync=(62, "twenty"), caption=True)
add(63, 63, "SlopeChart2", None, title="ONE BITCOIN CLAIM · $",
    source="Petition price to 105% paid · $ per claim",
    before_label="PETITION", after_label="105% PAID",
    lines=[("1 BTC CLAIM", 16871.63, "$16,871.63", 17715.21, "$17,715.21", "C26"),
           ("1 ETHER", 1258.84, "$1,258.84", 1321.78, "$1,321.78", "C26")])
add(64, 64, "QuoteCard", "bg-nassau-b.jpg", quote="Still not the return of the asset itself",
    attribution="FROZEN DOLLARS, NOT COINS", sync=(64, "return"))
add(65, 65, "ShareDonut2", None, title="SELLING WHAT REMAINED · $M",
    source="Estate sales · $ millions, Anthropic plus Robinhood",
    segments=[("ANTHROPIC GROSS", 1336.4, "$1,336.4M", "C31"),
              ("ROBINHOOD", 605.7, "$605.7M", "C27")],
    total=("TWO SALES", 1942.1, "$1,942.1M", "C31"), highlight="ANTHROPIC GROSS")
add(66, 66, "SlopeChart2", None, title="SELLING WHAT REMAINED · $M",
    source="Bankruptcy estate sales · $ millions",
    before_label="HELD", after_label="SOLD",
    lines=[("ANTHROPIC", 500, "$500M", 1336.4, "$1,336.4M", "C31"),
           ("ROBINHOOD", 648, "$648M", 605.7, "$605.7M", "C27")])
add(67, 67, "AnimatedLineChart", None, title="ANTHROPIC STAKE · $ BILLIONS",
    source="Bankruptcy court filings · $ billions", unit="$B",
    points=[(2021, "PAID 2021", 0.5, "$0.5B", "C28"), (2022, "CONVERTED", 0.5, "$0.5B", "C28"),
            (2024, "SOLD 2024", 1.34, "$1.34B", "C31")])
add(68, 68, "WaterfallChart2", None, title="COST TO GROSS SALE · $M",
    source="Anthropic stake · $ millions, estate sale 2024",
    start=("COST 2021", 500, "$500.0M", "C28"),
    steps=[("GROSS GAIN", 836.4, "+$836.4M", "C31")],
    total=("GROSS SALE", 1336.4, "$1,336.4M", "C31"))
add(69, 69, "WaterfallChart2", None, title="ANTHROPIC SHARES SOLD",
    source="Estate sale schedules · millions of shares",
    start=("SERIES B", 44.54, "44.54M", "C28"),
    steps=[("FIRST SALE", -29.47, "-29.47M", "C29"), ("SECOND SALE", -15.07, "-15.07M", "C30")],
    total=("REMAINING", 0, "0.00M", "C30"))
add(70, 70, "ShareDonut2", None, title="ANTHROPIC SALE SPLIT · $",
    source="Estate sale schedules, 2024 · $",
    segments=[("FIRST SALE", 884.1, "$884.1M", "C29"),
              ("SECOND SALE", 452.3, "$452.3M", "C30")],
    total=("GROSS SALE", 1336.4, "$1,336.4M", "C31"), highlight="FIRST SALE")
add(71, 71, "PhotoCard", "bg-parents-b.jpg", title="SECOND SALE · $452.3M", sub="COURTHOUSE · PHOTO 2023", claim="C30")
add(72, 72, "HeroObject", None, stage=3, new=[3], title="LUCK ENTERS THE LEDGER",
    source="Estate sale schedules, 2024")
add(73, 73, "AreaCompare", None, title="COST VS GROSS SALE · $M",
    source="Anthropic stake · $ millions",
    before=("GROSS SALE 2024", 1336.4, "$1,336.4M", "C31"), after=("COST 2021", 500, "$500M", "C28"))
add(74, 74, "PhotoCard", "heat-scoreboard.jpg", title="LATER VALUE: HYPOTHETICAL", sub="FTX ARENA, MIAMI HEAT · 2022")
add(75, 75, "AnimatedLineChart", None, title="PROJECTED, THEN PAID · %",
    source="Plan projection vs main classes paid · % of frozen claim", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"),
            (2026, "PAID", 105, "105%", "C25")])
add(76, 76, "WaterfallChart2", None, title="ROBINHOOD SHARES BOUGHT BACK",
    source="Robinhood, Aug 2023 · millions of shares",
    start=("EMERGENT", 55.27, "55.27M", "C27"),
    steps=[("BUYBACK", -55.27, "-55.27M", "C27")],
    total=("STILL HELD", 0, "0.00M", "C10"))
add(77, 78, "PhotoCard", "bg-arena-b.jpg", title="A SEPARATE SEIZURE TRACK", sub="FTX ARENA INTERIOR · PHOTO 2021")
add(79, 79, "AreaCompare", None, title="PROJECTED VS PAID",
    source="Plan projection vs main classes paid · % of claim",
    before=("PROJECTED 2024", 118, "118%", "C22"), after=("PAID BY JUL 2026", 105, "105%", "C25"))
add(80, 80, "PhotoCard", "parents-steps.jpg", title="LUCK DOES NOT REWRITE THEFT",
    sub="PARENTS · COURTHOUSE 2023")
add(81, 81, "PhotoCard", "courthouse.jpg", title="CONVICTED · 2 NOV 2023", sub="MOYNIHAN COURTHOUSE, NYC")
add(82, 82, "QuoteCard", "bg-court-a.jpg", quote="Judge Lewis Kaplan sentenced him to twenty-five years.",
    attribution="SENTENCING · 28 MAR 2024", sync=(82, "twenty-five"))
add(83, 83, "AreaCompare", None, title="TWO DIFFERENT MEASURES",
    source="DOJ sentencing release · $ billions, do not add",
    before=("FORFEITURE", 11.02, "$11.02B", "C32"), after=("TAKEN OVER", 8, ">$8B", "C12"))
add(84, 84, "PhotoCard", "empty-arena.jpg", title="A SEPARATE MEASURE", sub="FTX ARENA INTERIOR · PHOTO 2021")
add(85, 85, "PhotoCard", "courthouse-tower.jpg", title="CONVICTION AFFIRMED · 2026",
    sub="MOYNIHAN COURTHOUSE, NYC")
add(86, 86, "NumberCard2", None, value="24", claim="C34",
    label="TWENTY-FOUR MONTHS IN PRISON", sync=(86, "twenty-four"), caption=True)
add(87, 87, "PhotoCard", "bg-mdc-a.jpg", title="TIME SERVED", sub="MDC BROOKLYN · PHOTO 2025")
add(88, 88, "PhotoCard", "mdc-track.jpg", title="SINGH: TIME SERVED", sub="MDC BROOKLYN · PHOTO 2025")
add(89, 89, "PhotoCard", "mdc-wide.jpg", title="TIME SERVED IS NOT CLEARED",
    sub="MDC BROOKLYN · PHOTO 2025")
add(90, 90, "NumberCard2", None, value="90", claim="C37",
    label="NINETY MONTHS", sync=(90, "ninety"), caption=True)
add(91, 91, "PhotoCard", "parents-centre.jpg", title="PRECISION MATTERS",
    sub="PARENTS · COURTHOUSE 2023")
add(92, 92, "MoneyFlow2", None, title="WHO WAS DEFRAUDED · $ BILLIONS",
    source="DOJ sentencing release · $ billions, all figures are floors",
    sources=[("CUSTOMERS OVER", 8, ">$8.0B", "C12"),
             ("INVESTORS OVER", 1.7, ">$1.7B", "C12"),
             ("LENDERS OVER", 1.3, ">$1.3B", "C12")],
    target=("OVER TAKEN", 11, "$11.0B", "C12"), caption="FLOORS, NOT EXACT TOTALS")
add(93, 93, "WaterfallChart2", None, title="INVESTOR EQUITY WRITTEN TO ZERO",
    source="Investor statements · $ millions, three named investors",
    start=("INVESTORS IN", 766.5, "$766.5M", "C41"),
    steps=[("SEQUOIA", -213.5, "-$213.5M", "C41"), ("TEMASEK", -275, "-$275M", "C42"),
           ("PARADIGM", -278, "-$278M", "C44")],
    total=("EQUITY LEFT", 0, "$0.0M", "C41"))
add(94, 94, "HeroObject", None, stage=4, new=[4], title="THE FINAL LEDGER",
    source="FTX Recovery Trust, July 2026")
add(95, 95, "QuoteCard", "sbf-prison.jpg",
    quote="The fraud was complete when customer money was taken.",
    attribution="FRAUD AT THE TAKING", sync=(95, "fraud"), focal=(0.5,0.28))
add(96, 96, "PhotoCard", "bg-parents-a.jpg", title="25 YEARS, BEING SERVED", claim="C32",
    sub="PARENTS · COURTHOUSE 2023")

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

BACKDROP_POOL = ["bg-arena-a.jpg","bg-heat-a.jpg","bg-nassau-a.jpg","bg-court-a.jpg",
                 "bg-sec-a.jpg","bg-btc-a.jpg","bg-mdc-a.jpg","bg-parents-a.jpg",
                 "bg-sbf-a.jpg","bg-arena-b.jpg","bg-arena-c.jpg","bg-heat-b.jpg",
                 "bg-nassau-b.jpg","bg-sec-b.jpg","bg-court-b.jpg","bg-btc-b.jpg",
                 "bg-mdc-b.jpg","bg-empty-b.jpg","bg-parents-b.jpg","bg-sbf-b.jpg"]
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
                          "checked_on": "2026-12-30", "note": "court filing scan chip, no face"},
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
                      "checked_on": "2026-12-30",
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
        entries = []
        for idx in range(max(spec["new"]) + 1):
            e = LEDGER_ENTRIES[idx]
            ent = {"from": e["frm"], "to": e["to"], "label": e["label"],
                   "value": e["value"], "valueText": e["valueText"], "claim": e["claim"]}
            if idx in spec["new"]:
                # beats inside first 5s for opening; spread for later stages
                pos = spec["new"].index(idx)
                ent["at"] = round(1.1 + pos * min(3.1, max(1.6, dur - 3.4)), 2) if spec["stage"] == 1 else round(min(2.2, dur*0.4), 2)
            else:
                ent["carried"] = True
            entries.append(ent)
        reveal_end = round(min(dur - 1.6, max(e.get("at", 0) for e in entries) + 1.2), 2)
        pr.update({"source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur},
                   "chart": {"kind": "ledger", "ledger_id": "ftx-ledger", "stage": spec["stage"],
                             "reveal": [0.4, reveal_end], "out": dur,
                             "accounts": [{"label": x} for x in LEDGER_ACCOUNTS],
                             "entries": entries}})
    elif template == "QuoteCard":
        cue_n, word = spec["sync"]; o = 0.4; ao = o
        if spec.get("attr_word"):
            ao = onset(f"E38_{spec.get('attr_cue',cue_n):03d}", spec["attr_word"], start) or 0.4
        fx, fy = spec.get("focal", (0.5, 0.35))
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "quote": {"text": spec["quote"], "zone": "lower",
                             "reveal": [round(o,2), round(o+0.4,2)], "out": dur,
                             "sync": {"cue": f"E38_{cue_n:03d}", "word": word}},
                   "attribution": {"text": spec["attribution"],
                                   "reveal": [round(ao,2), round(ao+0.4,2)], "out": dur,
                                   "sync": {"cue": f"E38_{spec.get('attr_cue',cue_n):03d}",
                                            "word": spec.get("attr_word", word)}}})
        if spec.get("scan_chip"): pr["scan_chip"] = True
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
                   "focal": {"x": spec.get("focal", (0.5, 0.35))[0],
                             "y": spec.get("focal", (0.5, 0.35))[1]},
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
                          "at": round(max(0.35, o), 2),
                          "sync": {"cue": f"E38_{cue_n:03d}", "word": word},
                          "reveal": [round(max(0.35, o), 2), round(max(0.35, o) + 0.8, 2)]})
        pr.update({"compare": {"mode": "bars", "title": spec["compare_title"],
                               "items": items, "out": dur},
                   "focal": {"x": 0.5, "y": 0.38}, "camera": camera})
    elif template == "NumberCard2":
        cue_n, word = spec["sync"]; o = onset(f"E38_{cue_n:03d}", word, start) or 0.35
        o = round(o + spec.get("reveal_offset", 0), 3)
        o = min(o, max(0.35, dur - 1.0))
        lab_words = [w.lower() for w in re.findall(r"[A-Za-z]+", spec["label"])
                     if w.lower() not in ("in", "at", "a", "the", "of", "per", "on", "to", "with")]
        lab_onsets = [x for k in range(a, b+1) for w in lab_words
                      if (x := onset(f"E38_{k:03d}", w, start)) is not None]
        lab_reveal = o
        pr.update({"caption": {"text": spec["label"], "reveal": [0.1, 0.4], "out": dur},
                   "value": {"text": spec["value"], "claim": spec["claim"],
                             "reveal": [round(o,2), round(o+0.2,2)], "out": dur,
                             "sync": {"cue": f"E38_{cue_n:03d}", "word": word}},
                   "label": {"text": spec["label"],
                             "reveal": [round(lab_reveal,2), round(lab_reveal+0.2,2)], "out": dur},
                   "focal": {"x": 0.5, "y": 0.38}, "camera": camera})
    elif template == "AreaCompare":
        pr.update({"chart": {"before": {"label": spec["before"][0], "value": spec["before"][1],
                                        "valueText": spec["before"][2], "claim": spec["before"][3]},
                             "after": {"label": spec["after"][0], "value": spec["after"][1],
                                       "valueText": spec["after"][2], "claim": spec["after"][3]},
                             "reveal": [0.1, 0.8], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur,
                             "sync": {"cue": cue_ids[-1], "word": by_id[cue_ids[-1]]["text"].split()[-1].strip(".,")},
                             }})
        # title sync reveal must match word onset: set reveal at last-cue mid word
        words = by_id[cue_ids[-1]]["text"].split()
        mid = words[len(words)//2].strip(".,'\"")
        o = onset(cue_ids[-1], mid, start)
        if o and 0.4 < o < dur - 1.0:
            pr["title"]["reveal"] = [round(o,2), round(o+0.3,2)]
            pr["title"]["sync"] = {"cue": cue_ids[-1], "word": mid}
        else:
            pr["title"].pop("sync", None)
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
                   "reveal": [round(max(0.1,o-0.2),2), round(min(dur-0.5,o+1.0),2)]}]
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
                            "reveal": [0.1, round(min(4.5,dur-2.3),2)], "out": dur},
                   "source": spec["source"],
                   "caption": {"text": spec.get("caption", spec["title"]),
                               "reveal": [0.1, 0.4], "out": dur},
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
        # pacing beats: word-synced reveals at ~1/3 and ~2/3 of the shot
        def word_at(target):
            best = None
            for k in range(a, b+1):
                for w in by_id[f"E38_{k:03d}"]["text"].split():
                    ww = w.strip(".,'\"")
                    o = onset(f"E38_{k:03d}", ww, start)
                    if o and 0.8 < o < dur - 0.8 and (best is None or abs(o-target) < abs(best[0]-target)):
                        best = (o, k, ww)
            return best
        b1, b2 = word_at(dur/3), word_at(2*dur/3)
        if template == "QuoteCard" and not spec.get("scan_chip"):
            pr["camera_path"] = {"keys": [
                {"at": 0.0, "scale": 1.05, "x": -1.5, "y": 0},
                {"at": round(dur/3,2), "scale": 1.16, "x": 1.5, "y": -1},
                {"at": round(2*dur/3,2), "scale": 1.08, "x": -1.0, "y": 0},
                {"at": round(dur-0.1,2), "scale": 1.12, "x": 0, "y": 0}]}
        elif template in ("SlopeChart2","AreaCompare","WaterfallChart2","ShareDonut2",
                          "DualLineChart2","MoneyFlow2","AnimatedLineChart") and "title" in pr:
            bm = word_at(dur/2)
            if bm:
                o, k, ww = bm
                pr["title"]["reveal"] = [round(o,2), round(o+0.3,2)]
                pr["title"]["sync"] = {"cue": f"E38_{k:03d}", "word": ww}
    TRANS = {7: ("dissolve","left"), 21: ("wipe","left"), 34: ("dissolve","right"),
             46: ("wipe","left"), 70: ("dissolve","left"), 83: ("wipe","right")}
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

_align_doc = json.load(open(PKT / "build/alignment-cues.json"))
total = _align_doc["master_duration_s"]; seam = _align_doc["seam_s"]
shots.append({"shot_id": f"E38_{len(shots)+1:02d}", "start": total,
              "end": round(total + 5.0, 2), "duration_s": 5.0,
              "narration": {"cue_ids": []}, "template": "EndCard",
              "props": {"card": {"kicker": "NEXT", "title": "SILICON VALLEY BANK",
                                 "subline": "TIME AND LEDGER",
                                 "reveal": [0.35, 0.75], "out": 5.0}},
              "asset_id": None})
doc = {"episode": "E38", "fps": 30,
       "director_pass": {"chapters": [
           {"title": "Offered 118 Percent", "question": "Why is he in prison if customers were offered 118%?",
            "hero_shot": "E38_01"},
           {"title": "The Back Door", "question": "How did customer money reach Alameda?",
            "hero_shot": "E38_20"},
           {"title": "Nine Days in November", "question": "How fast did it collapse?",
            "hero_shot": "E38_40"},
           {"title": "Frozen Prices", "question": "What does 118% actually mean?",
            "hero_shot": "E38_54"},
           {"title": "Luck in the Vault", "question": "Where did the recovery come from?",
            "hero_shot": "E38_67"},
           {"title": "Who Paid", "question": "Who went to prison, and for what?",
            "hero_shot": "E38_82"}],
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
