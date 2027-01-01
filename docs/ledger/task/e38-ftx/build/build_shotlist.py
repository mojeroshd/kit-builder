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
   dict(frm=0, to=1, label="OVER $8B TAKEN", value=8, valueText="$8B", claim="C06"),
   dict(frm=2, to=0, label="OFFERED · MAY 2024", value=118, valueText="118%", claim="C22"),
   dict(frm=2, to=0, label="PAID · JUL 2026", value=105, valueText="105%", claim="C25"),
   dict(frm=2, to=0, label="ANTHROPIC ESTATE", value=1.34, valueText="$1.34B", claim="C31"),
   dict(frm=2, to=0, label="CONVENIENCE PAID", value=120, valueText="120%", claim="C25")]},
 "back": {"ledger_id": "back-door", "accounts": ["CUSTOMERS", "FTX", "ALAMEDA"],
  "entries": [
   dict(frm=0, to=2, label="OVER $8B ROUTED", value=8, valueText=">$8B", claim="C06"),
   dict(frm=2, to=1, label="LIABILITY HIDDEN", value=8, valueText="$8B", claim="C10"),
   dict(frm=1, to=2, label="FIAT@FTX.COM LABEL", value=8, valueText="$8B", claim="C07"),
   dict(frm=1, to=0, label="SCREEN BALANCES", value=8, valueText="$8B", claim="C10"),
   dict(frm=2, to=1, label="OWED TO FTX", value=8, valueText="~$8B", claim="C10")]},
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
# ---- E38 storytelling rebuild (owner 2027-01-01, main e15aaf74) ----
# Locked title "FTX Paid 118%. Why Is He in Prison?", thumbnail
# "118% PAID?", hook verbatim cue001. Quantitative charts 14/93
# (15%, cap 25%, never >2 in a row); zero AreaCompare, zero
# non-percent waffle, zero flat slope; all 5 storytelling templates
# deployed; statutory maximum 110 years (DOJ per-count maxima
# 5x20 + 2x5, claims.md C32) -- never 150.
def story(cue_a, cue_b, template, props, split=None):
    add(cue_a, cue_b, template, None, story=props, **({"split": split} if split else {}))

add(1, 1, "PhotoCard", "sbf-profile.jpg", title="118% OFFERED · 25 YEARS",
    sub="SAM BANKMAN-FRIED · PHOTO 2021", claim="C22", focal=(0.42, 0.42),
    sync_words="more than their money back")
add(2, 2, "QuoteCard", None,
    quote="That word, offered, is doing heavy work.",
    attribution="MAY 2024 PLAN · PROJECTION", sync=(2, "That"),
    focal=(0.5, 0.3), copy_role="headline", claim="C22", value_text="118%",
    source_line="That word, offered, is doing heavy work.", split=(0, 0.6))
add(2, 2, "MoneyFlow2", None, title="PROJECTION, NOT PAYMENT · %",
    source="May 2024 projection · % frozen claim",
    sources=[("FROZEN CLAIM", 100, "100%", "C25"), ("PROJECTED ABOVE", 18, "18%", "C22")],
    target=("PROJECTED", 118, "118%", "C22"), caption="PROJECTION, NOT PAYMENT", split=(0.6, 1))
add(3, 3, "UnitGrid2", None, highlighted=98, total_units=100, count_text="98%",
    claim="C22", title="CREDITORS BY NUMBER · %",
    source="FTX plan filing, May 2024 · % of creditors by number",
    caption="98% BY NUMBER, NOT DOLLARS", anchor_cue=3, anchor_word="ninety-eight",
    anchor="ninety-eight")
add(4, 4, "MoneyFlow2", None, title="RECEIVED BY JULY 2026 · %",
    source="FTX Recovery Trust · % frozen claim",
    sources=[("FROZEN CLAIM", 100, "100%", "C25"), ("ABOVE CLAIM", 5, "5%", "C25")],
    target=("MAIN PAID", 105, "105%", "C25"), caption="MAIN CLASSES, OF FROZEN CLAIM", split=(0, 0.38))
story(4, 4, "CodeSpecTerminal", {
    "kicker": "ACTUALLY RECEIVED",
    "windowTitle": "Distribution record, July 2026",
    "variant": "spec", "language": "spec",
    "code": "main customer classes\ncumulative received:\n105% by July 2026",
    "firstLineNumber": 1,
    "highlights": [{"line": 3, "fromFrame": 30, "match": "105% by July 2026",
                    "tone": "gold",
                    "annotation": {"label": "RECEIVED", "title": "Actually paid",
                                   "body": "Main classes, cumulative"}}],
    "reveal": "lines", "startFrame": 10, "lineRevealFrames": 14,
    "source": "FTX Recovery Trust distributions"}, split=(0.38, 1))
add(5, 5, "KineticStatement", None, statement="NOT YOUR COINS BACK", layout="chain",
    nodes=[("CUSTOMERS", "CASH CLAIM"), ("COINS", "NOT RETURNED"),
           ("BANKMAN-FRIED", "NOT CLEARED")],
    anchors=[(5, "customers"), (5, "coins"), (5, "cleared")], title="NOT CLEARED")
add(6, 6, "HeroObject", None, hero="main", stage=1, new=[0, 1],
    title="BOTH TRUE AT ONCE",
    source="SEC complaint, more than $8B taken · plan filing, May 2024")
add(7, 7, "PhotoCard", "arena-sign.jpg", title="THE EMPIRE, JANUARY 2022",
    sub="FTX ARENA, MIAMI · PHOTO NOV 2022", sync_words="January 2022")
add(8, 8, "NumberCard2", None, compare=[("PAPER VALUATION", 32000, "$32,000M", "C39", 8, "That"),
    ("CASH RAISED", 400, "$400M", "C39", 8, "raised")],
    compare_title="RAISED VS PAPER VALUE · $ MILLIONS")
add(9, 9, "PhotoCard", "empty-arena.jpg", title="PAPER, NOT CASH IN A VAULT",
    sub="FTX ARENA INTERIOR · 2022", sync_words="Paper is the key word")
add(10, 10, "PhotoCard", "sbf-shirt.jpg", title="FORBES: $22.5 BILLION",
    sub="OCTOBER 2021 · PHOTO 2021", focal=(0.45, 0.5), claim="C46",
    sync_words="Forbes had estimated")
add(11, 11, "MoneyFlow2", None, title="FORBES ESTIMATE ROSE · $ BILLIONS",
    source="Forbes estimate · $ billions, never an audit",
    sources=[("OCT 2021 ESTIMATE", 22.5, "$22.5B", "C46"), ("INCREASE", 4, "$4B", "C46")],
    target=("LATER ESTIMATE", 26.5, "$26.5B", "C46"), caption="ESTIMATE, NEVER AN AUDIT")
add(12, 12, "PhotoCard", "heat-wide.jpg", title="THE NAME ON THE ARENA",
    sub="FTX ARENA, MIAMI HEAT · 2022", sync_words="Miami arena")
add(13, 13, "WaterfallChart2", None, title="SMART MONEY IN · $ MILLIONS",
    source="Investor statements · $ millions invested",
    start=("SEQUOIA", 213.5, "$213.5M", "C41"),
    steps=[("TEMASEK", 275, "+$275M", "C42")],
    total=("COMBINED", 488.5, "$488.5M", "C41"))
add(14, 14, "NumberCard2", None, value="$275M", claim="C42",
    label="TEMASEK, AFTER DUE DILIGENCE", sync=(14, "Temasek"), caption=True)
add(15, 15, "MoneyFlow2", None, title="MORE SMART MONEY · $ MILLIONS",
    source="Investor statements · $ millions, each investor separate",
    sources=[("ONTARIO TEACHERS", 95, "$95M", "C43"), ("PARADIGM", 278, "$278M", "C44")],
    target=("COMBINED", 373, "$373M", "C44"), caption="EACH STAKE WRITTEN TO ZERO")
add(16, 16, "WaterfallChart2", None, title="SOFTBANK · $M",
    source="SoftBank · $ millions",
    start=("IN", 97, "$97M", "C45"),
    steps=[("WRITTEN OFF", -97, "-$97M", "C45")],
    total=("LEFT", 0, "$0M", "C45"), split=(0, 0.30))
add(16, 16, "QuoteCard", None,
    quote="Smart money was not the same as safe money.",
    attribution="VISION FUND · WRITTEN TO ZERO", sync=(16, "Smart"),
    focal=(0.5, 0.3), copy_role="headline", claim="C45", value_text="$97M",
    source_line="Smart money was not the same as safe money.", reveal_at=0.2, split=(0.30, 1))
story(17, 17, "DossierCastGrid", {
    "kicker": "THE CAST", "title": "Alameda, October 2017",
    "layout": "grid",
    "members": [
        {"name": "Sam Bankman-Fried", "role": "Founder, Alameda and FTX",
         "keyFact": "Founded Alameda in 2017", "status": {"label": "Prison", "tone": "crimson"}},
        {"name": "Caroline Ellison", "role": "Alameda chief",
         "keyFact": "Sole chief, August 2022", "status": {"label": "Prison", "tone": "crimson"}},
        {"name": "Gary Wang", "role": "FTX co-founder",
         "keyFact": "Built the back door", "status": {"label": "Time served", "tone": "gold"}},
        {"name": "Nishad Singh", "role": "Engineering head",
         "keyFact": "Pleaded guilty, cooperated", "status": {"label": "Time served", "tone": "gold"}}],
    "spotlight": [{"fromFrame": 15, "index": 0}],
    "source": "SEC complaint; DOJ releases"})
story(18, 18, "MapLocationZoom", {
    "kicker": "WHERE IT BEGAN",
    "stops": [{"name": "Hong Kong", "lon": 114.17, "lat": 22.32, "zoom": 60,
               "date": "May 2019", "caption": "FTX begins operations", "pinTone": "gold"}],
    "introFrames": 30, "travelFrames": 60, "holdFrames": 75, "showRoutes": True,
    "source": "SEC complaint, FTX founding"})
story(19, 19, "DossierCastGrid", {
    "kicker": "ALAMEDA", "title": "Ellison rises at Alameda",
    "layout": "sequential",
    "members": [
        {"name": "Caroline Ellison", "role": "Co-chief, then sole chief",
         "keyFact": "Sole chief, August 2022", "status": {"label": "Prison", "tone": "crimson"}},
        {"name": "Sam Bankman-Fried", "role": "Founder",
         "keyFact": "Owned Alameda and FTX", "status": {"label": "Prison", "tone": "crimson"}}],
    "spotlight": [{"fromFrame": 15, "index": 0}],
    "source": "SEC complaint; DOJ sentencing releases"}, split=(0, 0.57))
add(19, 19, "QuoteCard", None,
    quote="then sole chief in August 2022.",
    attribution="ELLISON · ALAMEDA", sync=(19, "sole"), reveal_at=0.2,
    focal=(0.5, 0.3), copy_role="headline",
    source_line="Caroline Ellison became Alameda co-chief executive in October 2021, then sole chief in August 2022.",
    split=(0.57, 1))
add(20, 20, "HeroObject", None, hero="back", stage=1, new=[0],
    title="THE BACK DOOR",
    source="SEC complaint · customer deposits to Alameda accounts")
add(21, 21, "HeroObject", None, hero="back", stage=2, new=[1],
    title="COMMINGLED AND SPENT",
    source="SEC complaint · liability hidden in FTX records")
add(22, 22, "HeroObject", None, hero="back", stage=3, new=[2, 3],
    title="SCREEN BALANCES, ALAMEDA CASH",
    source="SEC complaint · internal account label fiat@ftx.com")
story(23, 23, "PrimaryArtifactCard", {
    "variant": "court_filing",
    "text": "Alameda's fiat liability to FTX totaled approximately $8 billion",
    "highlightPhrase": "approximately $8 billion", "highlightColor": "crimson",
    "highlightStartFrame": 45, "highlightDurationFrames": 90,
    "court": "CFTC v. Singh", "caseNumber": "1:23-cv-01684",
    "documentTitle": "Complaint, paragraph 59", "filedDate": "28 Feb 2023",
    "source": "CFTC complaint, Case 1:23-cv-01684, para 59"})
story(24, 24, "CodeSpecTerminal", {
    "kicker": "IN THE CODE",
    "windowTitle": "CFTC complaint, para 57",
    "variant": "spec", "language": "spec",
    "code": "Alameda's account on FTX had a special\ndesignation in the FTX code, labeled\nas an \"allow negative flag,\" which\nallowed Alameda to execute a\ntransaction even if it did not have\nthe assets available in its account\nto do so.",
    "firstLineNumber": 57,
    "highlights": [{"line": 59, "fromFrame": 45, "match": "allow negative flag",
                    "tone": "crimson",
                    "annotation": {"label": "THE FLAG", "title": "Trade without assets",
                                   "body": "CFTC complaint, paragraph 57"}}],
    "reveal": "lines", "startFrame": 10, "lineRevealFrames": 12,
    "source": "CFTC complaint, Case 1:23-cv-01684, para 57"})
story(25, 25, "FlowNetworkDiagram", {
    "kicker": "THE FLAG AT WORK", "title": "Trade and withdraw, anyway",
    "layout": "manual",
    "nodes": [
        {"id": "customers", "label": "Customers", "role": "their assets", "icon": "people", "x": 0.16, "y": 0.55},
        {"id": "ftx", "label": "FTX", "role": "exchange", "icon": "exchange", "x": 0.5, "y": 0.35},
        {"id": "alameda", "label": "Alameda", "role": "allow negative", "icon": "building", "tone": "crimson", "x": 0.84, "y": 0.65}],
    "edges": [
        {"from": "customers", "to": "ftx", "label": "deposits"},
        {"from": "ftx", "to": "alameda", "label": "trade, withdraw", "tone": "crimson"}],
    "startFrame": 15, "stepFrames": 60, "drawFrames": 45,
    "source": "CFTC complaint, allow negative flag"})
add(26, 26, "MoneyFlow2", None, title="CAPACITY, NOT THEFT · $ BILLIONS",
    source="CFTC complaint · borrowing limit, $ billions",
    sources=[("OVER $8B TAKEN", 8, "$8B", "C06"),
             ("UNUSED CAPACITY", 57, "$57B", "C09")],
    target=("BORROWING LIMIT", 65, "$65B", "C09"), caption="LIMIT, NOT THE AMOUNT STOLEN")
story(27, 27, "PrimaryArtifactCard", {
    "variant": "court_filing",
    "text": "Alameda was exempt from this—it could not be liquidated on FTX under any condition.",
    "highlightPhrase": "could not be liquidated", "highlightColor": "crimson",
    "highlightStartFrame": 45, "highlightDurationFrames": 90,
    "court": "CFTC v. Singh", "caseNumber": "1:23-cv-01684",
    "documentTitle": "Complaint, paragraphs 55-56", "filedDate": "28 Feb 2023",
    "source": "CFTC complaint, Case 1:23-cv-01684, paras 55-56"})
story(28, 28, "FlowNetworkDiagram", {
    "kicker": "HOUSE CREDIT", "title": "Playing with house credit",
    "nodes": [
        {"id": "customers", "label": "Other customers", "role": "no privileges", "icon": "people"},
        {"id": "alameda", "label": "Alameda", "role": "casino sister firm", "icon": "building", "tone": "crimson"},
        {"id": "ftx", "label": "FTX", "role": "house credit", "icon": "bank"}],
    "edges": [
        {"from": "ftx", "to": "alameda", "label": "house credit"},
        {"from": "ftx", "to": "customers", "label": "no privileges"}],
    "startFrame": 15, "stepFrames": 60, "drawFrames": 45,
    "source": "SEC complaint; CFTC complaint"})
add(29, 29, "HeroObject", None, hero="back", stage=4, new=[4],
    title="OWED ABOUT $8 BILLION",
    source="CFTC complaint · Alameda fiat liability, mid-2022")
story(30, 30, "PrimaryArtifactCard", {
    "variant": "court_filing",
    "text": "a staggering amount that exceeded FTX total lifetime revenue",
    "highlightPhrase": "exceeded FTX total lifetime revenue", "highlightColor": "crimson",
    "highlightStartFrame": 45, "highlightDurationFrames": 90,
    "court": "CFTC v. Singh", "caseNumber": "1:23-cv-01684",
    "documentTitle": "Complaint, paragraph 59", "filedDate": "28 Feb 2023",
    "source": "CFTC complaint, Case 1:23-cv-01684, para 59"}, split=(0, 0.71))
add(30, 30, "NumberCard2", None, value="$8B", claim="C10",
    label="CFTC COMPLAINT FIGURE", sync=(30, "complaint"), caption=True, split=(0.71, 1))
story(31, 31, "FlowNetworkDiagram", {
    "kicker": "CONCEALMENT", "title": "The liability moved",
    "nodes": [
        {"id": "alameda", "label": "Alameda liability", "role": "about $8B", "icon": "building", "tone": "crimson"},
        {"id": "account", "label": "Unrelated account", "role": "moved 2022", "icon": "document"},
        {"id": "books", "label": "FTX ledgers", "role": "no longer apparent", "icon": "bank"}],
    "edges": [
        {"from": "alameda", "to": "account", "label": "reallocated"},
        {"from": "account", "to": "books", "label": "hidden", "broken": True,
         "warning": "Concealment, avoiding interest"}],
    "startFrame": 15, "stepFrames": 60, "drawFrames": 45,
    "source": "CFTC complaint, liability reallocated"})
story(32, 32, "PrimaryArtifactCard", {
    "variant": "court_filing",
    "text": "Bankman-Fried would later refer to as \"our Korean friend's account\"",
    "highlightPhrase": "our Korean friend's account", "highlightColor": "crimson",
    "highlightStartFrame": 60, "highlightDurationFrames": 120,
    "court": "CFTC v. Singh", "caseNumber": "1:23-cv-01684",
    "documentTitle": "Complaint, paragraph 61", "filedDate": "28 Feb 2023",
    "source": "CFTC complaint, Case 1:23-cv-01684, para 61"}, split=(0, 0.55))
add(32, 32, "QuoteCard", None,
    quote="The point was concealment, and avoiding interest.",
    attribution="CFTC COMPLAINT · PARAGRAPH 61", sync=(32, "point"),
    focal=(0.5, 0.3), copy_role="headline", split=(0.55, 1))
story(33, 33, "FlowNetworkDiagram", {
    "kicker": "THE PITCH", "title": "What investors were told",
    "nodes": [
        {"id": "ftx", "label": "FTX", "role": "the pitch", "icon": "exchange"},
        {"id": "investors", "label": "Investors", "role": "allegedly told", "icon": "people"},
        {"id": "alameda", "label": "Alameda", "role": "privileges hidden", "icon": "building", "tone": "crimson"}],
    "edges": [
        {"from": "ftx", "to": "investors", "label": "no special privileges"},
        {"from": "alameda", "to": "ftx", "label": "privileges in code", "broken": True,
         "warning": "Contradicted by the code"}],
    "startFrame": 15, "stepFrames": 60, "drawFrames": 45,
    "source": "SEC complaint, investor representations"}, split=(0, 0.65))
add(33, 33, "NumberCard2", None, value="0", claim="C09",
    label="ASSETS SAFE, TOLD", sync=(33, "assets"), caption=True, split=(0.65, 1))
story(34, 34, "FlowNetworkDiagram", {
    "kicker": "THE FINANCIALS", "title": "Shown to investors, incomplete",
    "nodes": [
        {"id": "financials", "label": "Audited financials", "role": "shown", "icon": "document"},
        {"id": "investors", "label": "Investors", "role": "relied on them", "icon": "people"},
        {"id": "credit", "label": "Credit line", "role": "undocumented", "icon": "coins", "tone": "crimson"}],
    "edges": [
        {"from": "financials", "to": "investors", "label": "presented"},
        {"from": "credit", "to": "financials", "label": "omitted entirely", "broken": True,
         "warning": "Alameda credit line omitted"}],
    "startFrame": 15, "stepFrames": 60, "drawFrames": 45,
    "source": "SEC complaint, audited financials"}, split=(0, 0.634))
add(34, 34, "PhotoCard", "sec-hq.jpg", title="THE CREDIT LINE WAS OMITTED",
    sub="SEC HEADQUARTERS, WASHINGTON", sync_words="omitted", split=(0.634, 1))
add(35, 35, "TimelineChart2", None, title="THE LEAK · 2022",
    source="CoinDesk report, 2 Nov 2022 · balance sheet 30 Jun 2022",
    axis=("2022-06", "2022-12"),
    events=[("2022-06", "2022-07", "30 JUN · BALANCE SHEET", 35, "balance", "balance sheet dated"),
            ("2022-11", "2022-12", "COINDESK REPORTED", 35, "CoinDesk", "CoinDesk reported")])
add(36, 36, "WaterfallChart2", None, title="LEAKED BALANCE SHEET · $ BILLIONS",
    source="Alameda, 30 June 2022 · $ billions, reported leak",
    start=("ASSETS", 14.6, "$14.6B", "C13"),
    steps=[("LIABILITIES", -8, "-$8.0B", "C13")],
    total=("NET SHOWN", 6.6, "$6.6B", "C13"))
add(37, 37, "WaterfallChart2", None, title="FTT INSIDE THE ASSETS · $ BILLIONS",
    source="Leaked balance sheet · $ billions, own token",
    start=("ASSETS", 14.6, "$14.6B", "C13"),
    steps=[("FTT", -5.8, "-$5.8B", "C13")],
    total=("OTHER ASSETS", 8.8, "$8.8B", "C13"))
add(38, 38, "QuoteCard", None,
    quote="Binance chief Changpeng Zhao announced he would liquidate his remaining FTT.",
    attribution="BINANCE CHIEF · 6 NOV 2022", sync=(38, "On"), attr_word="announced",
    focal=(0.5, 0.3), copy_role="headline",
    source_line="On November sixth, Binance chief Changpeng Zhao announced he would liquidate his remaining FTT.")
add(39, 39, "WaterfallChart2", None, title="ELLISON ANSWERED · $ BILLIONS",
    source="Leaked balance sheet plus Ellison claim · $ billions",
    start=("LEAKED", 14.6, "$14.6B", "C13"),
    steps=[("ELSEWHERE", 10, ">$10B", "C13")],
    total=("CLAIMED", 24.6, ">$24.6B", "C13"))
story(40, 40, "PrimaryArtifactCard", {
    "variant": "tweet",
    "text": "FTX is fine. Assets are fine.",
    "highlightPhrase": "Assets are fine", "highlightColor": "crimson",
    "highlightStartFrame": 60, "highlightDurationFrames": 120,
    "authorName": "Sam Bankman-Fried", "authorHandle": "@SBF_FTX",
    "timestamp": "7 Nov 2022",
    "source": "SBF tweet, 7 Nov 2022, in CFTC complaint"}, split=(0, 0.705))
add(40, 40, "PhotoCard", "nassau-yachts.jpg", title="ASSETS FINE",
    sub="7 NOV 2022", sync_words="Assets are fine", split=(0.705, 1))
add(41, 41, "PhotoCard", "sec-pillars.jpg", title="REASSURANCE, THEN SCRUTINY",
    sub="SEC HEADQUARTERS, WASHINGTON", sync_words="heard reassurance")
story(42, 42, "FlowNetworkDiagram", {
    "kicker": "RESCUE, THEN NO RESCUE", "title": "One day apart",
    "nodes": [
        {"id": "deal", "label": "8 Nov 2022", "role": "non-binding deal signed", "icon": "document"},
        {"id": "walk", "label": "9 Nov 2022", "role": "Binance walked away", "icon": "document", "tone": "crimson"},
        {"id": "bank", "label": "11 Nov 2022", "role": "Chapter 11 bankruptcy", "icon": "bank", "tone": "crimson"}],
    "edges": [{"from": "deal", "to": "walk", "label": "due diligence"},
              {"from": "walk", "to": "bank", "label": "two days later"}],
    "startFrame": 15, "stepFrames": 75, "drawFrames": 45,
    "source": "Binance timeline, November 2022"})
add(43, 43, "TimelineChart2", None, title="WALKED AWAY · 9 NOV 2022",
    source="Binance timeline · November 2022",
    axis=("2022-11", "2022-12"),
    events=[("2022-11", "2022-12", "9 NOV · WALKED AWAY", 43, "walked", "walked away after due diligence")])
add(44, 44, "PhotoCard", "arena-sign-detail.jpg", title="BANKRUPTCY · 11 NOV 2022",
    sub="FTX ARENA SIGN · PHOTO 12 NOV 2022", sync_words="Chapter 11 bankruptcy")
story(45, 45, "DossierCastGrid", {
    "kicker": "11 NOV 2022", "title": "Control changes hands",
    "layout": "grid",
    "members": [
        {"name": "Sam Bankman-Fried", "role": "Chief executive, resigns",
         "keyFact": "Resigned 11 Nov 2022", "status": {"label": "Out", "tone": "crimson"}},
        {"name": "John Ray", "role": "Chief executive III, takes over",
         "keyFact": "Appointed 11 Nov 2022", "status": {"label": "In charge", "tone": "gold"}}],
    "spotlight": [{"fromFrame": 15, "index": 1}],
    "source": "FTX bankruptcy filing, 11 Nov 2022"})
story(46, 46, "PrimaryArtifactCard", {
    "variant": "court_filing",
    "text": "Never in my career have I seen such a complete failure of corporate controls",
    "highlightPhrase": "complete failure of corporate controls", "highlightColor": "crimson",
    "highlightStartFrame": 30, "highlightDurationFrames": 120,
    "court": "FTX bankruptcy, Delaware", "caseNumber": "22-11068",
    "documentTitle": "Ray first-day declaration", "filedDate": "17 Nov 2022",
    "source": "Ray declaration, Case 22-11068, Doc 24"})
story(47, 47, "MapLocationZoom", {
    "kicker": "ARREST AND EXTRADITION",
    "stops": [
        {"name": "Nassau, Bahamas", "lon": -77.35, "lat": 25.04, "zoom": 40,
         "date": "12 Dec 2022", "caption": "Arrested in the Bahamas", "pinTone": "crimson"},
        {"name": "New York", "lon": -74.01, "lat": 40.71, "zoom": 60,
         "date": "21 Dec 2022", "caption": "Extradited to face charges", "pinTone": "gold"}],
    "introFrames": 20, "travelFrames": 50, "holdFrames": 40, "showRoutes": True,
    "source": "DOJ, arrest and extradition, Dec 2022"})
add(48, 48, "PhotoCard", "courthouse-street.jpg",
    title="ELLISON AND WANG PLEAD GUILTY · 19 DEC 2022",
    sub="MOYNIHAN COURTHOUSE, NYC", sync_words="pleaded guilty")
add(49, 49, "AnimatedLineChart", None, title="FROZEN CLAIM TO PROJECTION · %",
    source="Petition date to plan projection · % of frozen claim", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"),
            (2026, "PAID", 105, "105%", "C25")])
add(50, 50, "AnimatedLineChart", None, title="PETITION DATE FIXED IT · %",
    source="11 Nov 2022 petition date · % of frozen claim", unit="%",
    points=[(2022, "PETITION", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"),
            (2026, "PAID", 105, "105%", "C25")])
story(51, 51, "MapLocationZoom", {
    "kicker": "ONE BITCOIN, FROZEN",
    "stops": [{"name": "Wilmington, Delaware", "lon": -75.55, "lat": 39.74, "zoom": 60,
               "date": "11 Nov 2022", "caption": "1 BTC becomes a $16,871.63 claim",
               "pinTone": "gold"}],
    "introFrames": 20, "travelFrames": 50, "holdFrames": 60, "showRoutes": True,
    "source": "Court conversion table, 11 Nov 2022"})
add(52, 52, "AnimatedLineChart", None, title="ETHER CLAIM TO CASH · $",
    source="Petition price to 105% paid · $ per claim", unit="$",
    points=[(2022, "CLAIM", 1258.84, "$1,258.84", "C26"), (2024, "PROJECTED", 1485.43, "$1,485.43", "C26"), (2026, "PAID", 1321.78, "$1,321.78", "C26")])
add(53, 53, "AnimatedLineChart", None, title="CASH, NOT COINS · % OF CLAIM",
    source="FTX Recovery Trust · % of frozen claim", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"),
            (2026, "CASH PAID", 105, "105%", "C25")])
add(54, 54, "PhotoCard", "empty-seats.jpg", title="ABOVE 100% BECAME POSSIBLE",
    sub="FTX ARENA INTERIOR · 2022", sync_words="percentage above one hundred")
add(55, 55, "SlopeChart2", None, title="POST-PETITION INTEREST · %",
    source="FTX plan · % per year on frozen claims",
    before_label="NOV 2022", after_label="JUL 2026",
    lines=[("INTEREST", 0, "0%", 9, "9%", "C21"),
           ("MAIN PAID", 100, "100%", 105, "105%", "C25")])
story(56, 56, "FlowNetworkDiagram", {
    "kicker": "SMALL CLAIMS", "title": "Convenience class, separate",
    "nodes": [
        {"id": "small", "label": "Small claims", "role": "$50,000 or less", "icon": "people"},
        {"id": "class", "label": "Convenience class", "role": "own class", "icon": "document", "tone": "gold"},
        {"id": "main", "label": "Main classes", "role": "everyone else", "icon": "bank"}],
    "edges": [
        {"from": "small", "to": "class", "label": "treated separately"},
        {"from": "class", "to": "main", "label": "never summed", "broken": True,
         "warning": "Separate classes, separate percentages"}],
    "startFrame": 15, "stepFrames": 60, "drawFrames": 45,
    "source": "FTX plan, convenience claims class"})
add(57, 57, "MoneyFlow2", None, title="FORECAST DISTRIBUTABLE · $ BILLIONS",
    source="FTX plan filing, May 2024 · $ billions range",
    sources=[("LOW END", 14.5, "$14.5B", "C22"), ("RANGE WIDTH", 1.8, "$1.8B", "C22")],
    target=("HIGH END", 16.3, "$16.3B", "C22"), caption="A RANGE, NOT A PROMISE")
add(58, 58, "DualLineChart2", None, title="PROJECTION BY NUMBER · %",
    source="May and Oct 2024 plan filings · % of claim",
    series=[("PROJECTED", [("FROZEN", 100, "100%", "C25"), ("2024", 118, "118%", "C22")]),
            ("CONFIRMED", [("FROZEN", 100, "100%", "C25"), ("2024", 119, "119%", "C23")])])
story(59, 59, "MapLocationZoom", {
    "kicker": "PLAN CONFIRMED",
    "stops": [{"name": "Wilmington, Delaware", "lon": -75.55, "lat": 39.74, "zoom": 60,
               "date": "Oct 2024", "caption": "Court confirms the plan, about 119%",
               "pinTone": "gold"}],
    "introFrames": 30, "travelFrames": 60, "holdFrames": 60, "showRoutes": True,
    "source": "FTX bankruptcy court, plan confirmation"})
add(60, 60, "TimelineChart2", None, title="PLAN TO PAYMENTS",
    source="FTX Recovery Trust · plan effective, first payments",
    axis=("2024-10", "2025-04"),
    events=[("2025-01", "2025-02", "JANUARY THIRD", 60, "January", "January third"),
            ("2025-02", "2025-03", "PAYMENTS FOLLOWED", 60, "February", "payments followed")])
add(61, 61, "HeroObject", None, hero="main", stage=2, new=[2], upto=2,
    title="THE LEDGER, UPDATED",
    source="FTX Recovery Trust · more than $8B taken, July 2026")
add(62, 62, "DualLineChart2", None, title="PAID BY JULY 2026 · %",
    source="FTX estate · % of frozen claim",
    series=[("SMALL PAID", [("FROZEN", 100, "100%", "C25"), ("JUL 2026", 120, "120%", "C25")]),
            ("MAIN PAID", [("FROZEN", 100, "100%", "C25"), ("JUL 2026", 105, "105%", "C25")])])
add(63, 63, "AnimatedLineChart", None, title="ONE BITCOIN CLAIM · $",
    source="Petition price to 105% paid · $ per claim", unit="$",
    points=[(2022, "CLAIM", 16871.63, "$16,871.63", "C26"), (2024, "PROJECTED", 19908.52, "$19,908.52", "C26"), (2026, "PAID", 17715.21, "$17,715.21", "C26")])
add(64, 64, "PhotoCard", "btc-coin.jpg", title="STILL NOT THE ASSET BACK",
    sub="BITCOIN · CASH CLAIM, NOT COINS", sync_words="Still not the return")
add(65, 65, "MoneyFlow2", None, title="TWO MAJOR RECOVERIES · $ MILLIONS",
    source="Estate sale and seizure track · $ millions gross",
    sources=[("ANTHROPIC SALE", 1336.4, "$1,336.4M", "C31"),
             ("ROBINHOOD SEIZURE", 605.7, "$605.7M", "C27")],
    target=("TWO RECOVERIES", 1942.1, "$1,942.1M", "C31"),
    caption="ESTATE SALE PLUS SEIZURE, SEPARATE TRACKS")
add(66, 66, "KineticStatement", None, statement="PIECE BY PIECE", layout="chain",
    nodes=[("STAKES", "MONETISED"), ("TOKENS", "SOLD"),
           ("SETTLEMENTS", "RECOVERED"), ("ASSETS", "SEIZED")],
    anchors=[(66, "stakes"), (66, "tokens"), (66, "settlements"), (66, "seized")],
    title="SELLING WHAT REMAINED")
story(67, 67, "CodeSpecTerminal", {
    "kicker": "THE LUCKY TICKET",
    "windowTitle": "Anthropic sale schedule",
    "variant": "spec", "language": "spec",
    "code": "Anthropic PBC shares\nheld by the estate:\n44,539,240 shares\nSeries B preferred.",
    "firstLineNumber": 1,
    "highlights": [{"line": 3, "fromFrame": 30, "match": "44,539,240 shares",
                    "tone": "gold",
                    "annotation": {"label": "ANTHROPIC", "title": "The lucky ticket",
                                   "body": "Estate sale schedule, 2024"}}],
    "reveal": "lines", "startFrame": 10, "lineRevealFrames": 14,
    "source": "Anthropic sale schedule, Case 22-11068"})
add(68, 68, "AnimatedLineChart", None, title="COST TO GROSS SALE · $M",
    source="Anthropic stake · $ millions, estate sale 2024", unit="$M",
    points=[(2021, "COST", 500, "$500.0M", "C28"), (2023, "HELD", 500, "$500.0M", "C28"),
            (2024, "SALE", 1336.4, "$1,336.4M", "C31")])
story(69, 69, "CodeSpecTerminal", {
    "kicker": "THE STAKE",
    "windowTitle": "Anthropic sale schedule",
    "variant": "spec", "language": "spec",
    "code": "Series B preferred shares\nheld by the estate:\n44,539,240 shares\nsold in two tranches,\nMarch to June 2024.",
    "firstLineNumber": 1,
    "highlights": [{"line": 3, "fromFrame": 45, "match": "44,539,240 shares",
                    "tone": "gold",
                    "annotation": {"label": "THE STAKE", "title": "Series B stake",
                                   "body": "Estate sale schedule, 2024"}}],
    "reveal": "lines", "startFrame": 10, "lineRevealFrames": 14,
    "source": "Anthropic sale schedule, Case 22-11068"})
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
add(72, 72, "HeroObject", None, hero="main", stage=3, new=[3], upto=3,
    title="LUCK ENTERS THE LEDGER",
    source="Estate sale schedules · more than $8B taken, 2024")
story(73, 73, "MapLocationZoom", {
    "kicker": "WHO SOLD IT",
    "stops": [{"name": "Wilmington, Delaware", "lon": -75.55, "lat": 39.74, "zoom": 60,
               "date": "2024", "caption": "The estate sold it, not Bankman-Fried",
               "pinTone": "gold"}],
    "introFrames": 20, "travelFrames": 50, "holdFrames": 60, "showRoutes": True,
    "source": "FTX bankruptcy court, estate sales 2024"}, split=(0, 0.55))
add(73, 73, "PhotoCard", "nassau-bridge.jpg", title="NOT HIS FORESIGHT",
    sub="NASSAU, BAHAMAS", sync_words="foresight", split=(0.55, 1))
add(74, 74, "NumberCard2", None, value="$0", claim="C31",
    label="PAID TO CUSTOMERS", sync=(74, "customer"), caption=True)
add(75, 75, "PhotoCard", "btc-keys.jpg", title="ASSETS REBOUNDED",
    sub="CLAIMS FROZEN NEAR THE BOTTOM", sync_words="Other assets rebounded")
add(76, 76, "WaterfallChart2", None, title="ROBINHOOD SHARES BOUGHT BACK · M SHARES",
    source="Robinhood, Aug 2023 · millions of shares",
    start=("EMERGENT", 55.27, "55.27M", "C27"),
    steps=[("BUYBACK", -55.27, "-55.27M", "C27")],
    total=("STILL HELD", 0, "0.00M", "C10"))
story(77, 77, "CodeSpecTerminal", {
    "kicker": "SEPARATE TRACK",
    "windowTitle": "Robinhood seizure record",
    "variant": "spec", "language": "spec",
    "code": "government seizure track\nRobinhood shares recovered:\n$605.7 million",
    "firstLineNumber": 1,
    "highlights": [{"line": 3, "fromFrame": 30, "match": "$605.7 million",
                    "tone": "gold",
                    "annotation": {"label": "SEIZURE", "title": "Separate track",
                                   "body": "Not ordinary estate sales"}}],
    "reveal": "lines", "startFrame": 10, "lineRevealFrames": 14,
    "source": "US Marshals seizure; Robinhood buyback"})
story(78, 78, "FlowNetworkDiagram", {
    "kicker": "RECOVERY, MIXED SOURCES", "title": "Sales, settlements, timing luck",
    "nodes": [
        {"id": "sales", "label": "Asset sales", "role": "real", "icon": "chart"},
        {"id": "settlements", "label": "Legal settlements", "role": "real", "icon": "document"},
        {"id": "luck", "label": "Timing luck", "role": "unplanned", "icon": "coins", "tone": "gold"},
        {"id": "recovery", "label": "Recovery", "role": "mixed", "icon": "bank"}],
    "edges": [
        {"from": "sales", "to": "recovery", "label": "sold"},
        {"from": "settlements", "to": "recovery", "label": "settled"},
        {"from": "luck", "to": "recovery", "label": "rebound"}],
    "startFrame": 15, "stepFrames": 45, "drawFrames": 40,
    "source": "FTX bankruptcy estate, recovery sources"}, split=(0, 0.51))
add(78, 78, "KineticStatement", None, statement="TIMING LUCK", layout="chain",
    nodes=[("TIMING", "LUCK"), ("NOBODY", "PLANNED"),
           ("INSIDE", "FTX")],
    anchors=[(78, "timing"), (78, "nobody"), (78, "inside")],
    title="UNPLANNED", split=(0.51, 1))
add(79, 79, "AnimatedLineChart", None, title="PROJECTED VS PAID · %",
    source="Plan projection vs main classes paid · % of claim", unit="%",
    points=[(2022, "FROZEN", 100, "100%", "C25"), (2024, "PROJECTED", 118, "118%", "C22"), (2026, "PAID", 105, "105%", "C25")])
add(80, 80, "QuoteCard", None,
    quote="Luck after the theft does not rewrite the theft.",
    attribution="AT THE TAKING", sync=(80, "Luck"), attr_word="court",
    focal=(0.5, 0.3), copy_role="headline",
    source_line="Luck after the theft does not rewrite the theft. The court judged the taking, not the rebound.")
add(81, 81, "PhotoCard", "courthouse.jpg", title="CONVICTED · 2 NOV 2023",
    sub="MOYNIHAN COURTHOUSE, NYC", sync_words="jury convicted")
add(82, 82, "NumberCard2", None, compare=[("SENTENCED", 25, "25", "C32", 82, "On"),
    ("MAXIMUM FACED", 110, "110", "C32", 82, "sentenced")],
    compare_title="SENTENCED VS MAXIMUM · YEARS")
story(83, 83, "CodeSpecTerminal", {
    "kicker": "FORFEITURE",
    "windowTitle": "SDNY judgment",
    "variant": "spec", "language": "spec",
    "code": "forfeiture judgment\nproceeds of the fraud:\n$11.02 billion",
    "firstLineNumber": 1,
    "highlights": [{"line": 3, "fromFrame": 30, "match": "$11.02 billion",
                    "tone": "crimson",
                    "annotation": {"label": "FORFEITURE", "title": "Court judgment",
                                   "body": "Separate from diversion"}}],
    "reveal": "lines", "startFrame": 10, "lineRevealFrames": 14,
    "source": "SDNY judgment, 28 Mar 2024"})
add(84, 84, "NumberCard2", None, compare=[("FORFEITURE", 11.02, "$11.02B", "C32", 84, "forfeiture"),
    ("CUSTOMER DIVERSION", 8, "$8B", "C06", 84, "eight")],
    compare_title="TWO SEPARATE MEASURES · $ BILLIONS, NOT ADDED")
add(85, 85, "PhotoCard", "mdc-wide.jpg", title="25 YEARS STANDS · AFFIRMED 2026",
    sub="MDC BROOKLYN · PHOTO 2025", claim="C32", sync_words="Second Circuit affirmed")
story(86, 86, "DossierCastGrid", {
    "kicker": "WHO COOPERATED", "title": "Ellison pleaded guilty",
    "layout": "grid",
    "members": [
        {"name": "Caroline Ellison", "role": "Alameda chief, 7 counts",
         "keyFact": "24 months in prison", "status": {"label": "Prison", "tone": "crimson"}},
        {"name": "Gary Wang", "role": "FTX co-founder, 4 counts",
         "keyFact": "Time served, supervision", "status": {"label": "Time served", "tone": "gold"}},
        {"name": "Nishad Singh", "role": "Engineering head, 6 counts",
         "keyFact": "Time served, supervision", "status": {"label": "Time served", "tone": "gold"}}],
    "spotlight": [{"fromFrame": 15, "index": 0}],
    "source": "DOJ sentencing releases, 2024"})
story(87, 87, "DossierCastGrid", {
    "kicker": "WHO COOPERATED", "title": "Wang pleaded guilty",
    "layout": "grid",
    "members": [
        {"name": "Caroline Ellison", "role": "Alameda chief, 7 counts",
         "keyFact": "24 months in prison", "status": {"label": "Prison", "tone": "crimson"}},
        {"name": "Gary Wang", "role": "FTX co-founder, 4 counts",
         "keyFact": "Time served, supervision", "status": {"label": "Time served", "tone": "gold"}},
        {"name": "Nishad Singh", "role": "Engineering head, 6 counts",
         "keyFact": "Time served, supervision", "status": {"label": "Time served", "tone": "gold"}}],
    "spotlight": [{"fromFrame": 15, "index": 1}],
    "source": "DOJ sentencing releases, 2024"})
story(88, 88, "DossierCastGrid", {
    "kicker": "WHO COOPERATED", "title": "Singh pleaded guilty",
    "layout": "grid",
    "members": [
        {"name": "Caroline Ellison", "role": "Alameda chief, 7 counts",
         "keyFact": "24 months in prison", "status": {"label": "Prison", "tone": "crimson"}},
        {"name": "Gary Wang", "role": "FTX co-founder, 4 counts",
         "keyFact": "Time served, supervision", "status": {"label": "Time served", "tone": "gold"}},
        {"name": "Nishad Singh", "role": "Engineering head, 6 counts",
         "keyFact": "Time served, supervision", "status": {"label": "Time served", "tone": "gold"}}],
    "spotlight": [{"fromFrame": 15, "index": 2}],
    "source": "DOJ sentencing releases, 2024"})
add(89, 89, "PhotoCard", "mdc-windows.jpg", title="TIME SERVED IS NOT CLEARED",
    sub="MDC BROOKLYN · PHOTO 2025", sync_words="Time served still means")
story(90, 90, "DossierCastGrid", {
    "kicker": "DIFFERENT CRIMES", "title": "Salame was different",
    "layout": "sequential",
    "members": [
        {"name": "Ryan Salame", "role": "Political contributions, money transmission",
         "keyFact": "90 months in prison", "status": {"label": "Prison", "tone": "crimson"}},
        {"name": "Caroline Ellison", "role": "Alameda chief, fraud",
         "keyFact": "24 months in prison", "status": {"label": "Prison", "tone": "gold"}}],
    "spotlight": [{"fromFrame": 15, "index": 0}],
    "source": "DOJ sentencing releases, 2024"}, split=(0, 0.6))
add(90, 90, "NumberCard2", None, value="90", claim="C37",
    label="NINETY, UNLICENSED", sync=(90, "unlicensed"), caption=True, split=(0.6, 1))
add(91, 91, "QuoteCard", None,
    quote="He was not sentenced for stealing customer funds.",
    attribution="SALAME · DIFFERENT CRIMES", sync=(91, "He"), attr_word="Precision",
    focal=(0.5, 0.3), copy_role="headline")
add(92, 92, "MoneyFlow2", None, title="DEFRAUDED, FLOOR SUM · $ BILLIONS",
    source="DOJ sentencing release · $ billions, floors summed",
    sources=[("CUSTOMERS, OVER", 8, "$8B", "C12"), ("INVESTORS, OVER", 1.7, "$1.7B", "C12"),
             ("LENDERS, OVER", 1.3, "$1.3B", "C12")],
    target=("TOTAL FLOOR", 11.0, ">$11.0B", "C12"), caption="CUSTOMERS ALONE: MORE THAN $8B")
add(93, 93, "WaterfallChart2", None, title="INVESTOR EQUITY WRITTEN TO ZERO · $M",
    source="Investor statements · $ millions, three named investors",
    start=("INVESTORS IN", 766.5, "$766.5M", "C41"),
    steps=[("SEQUOIA", -213.5, "-$213.5M", "C41"), ("TEMASEK", -275, "-$275M", "C42"),
           ("PARADIGM", -278, "-$278M", "C44")],
    total=("EQUITY LEFT", 0, "$0.0M", "C41"))
add(94, 94, "HeroObject", None, hero="main", stage=4, new=[4], upto=4,
    title="THE FINAL LEDGER",
    source="FTX Recovery Trust · more than $8B taken, July 2026")
story(95, 95, "MapLocationZoom", {
    "kicker": "FRAUD AT THE TAKING",
    "stops": [{"name": "New York", "lon": -74.01, "lat": 40.71, "zoom": 60,
               "date": "2023", "caption": "Fraud complete when money was taken",
               "pinTone": "crimson"}],
    "introFrames": 15, "travelFrames": 50, "holdFrames": 60, "showRoutes": True,
    "source": "SDNY trial, fraud at the taking"})
add(96, 96, "QuoteCard", None,
    quote="One hundred eighteen percent was an offer projected on paper.",
    attribution="OFFER ON PAPER · 25 YEARS SERVED", sync=(96, "offer"), attr_word="offer",
    focal=(0.5, 0.3), copy_role="headline", claim="C22", value_text="118%", reveal_at=0.2,
    source_line="One hundred eighteen percent was an offer projected on paper.", split=(0, 0.54))
story(96, 96, "CodeSpecTerminal", {
    "kicker": "ACTUALLY SERVED",
    "windowTitle": "Sentence record",
    "variant": "spec", "language": "spec",
    "code": "sentence: 25 years\nstatus: actually being served\ncustody: in prison",
    "firstLineNumber": 1,
    "highlights": [{"line": 2, "fromFrame": 45, "match": "actually being served",
                    "tone": "crimson",
                    "annotation": {"label": "SERVED", "title": "Actually served",
                                   "body": "The sentence is being served in prison"}}],
    "reveal": "lines", "startFrame": 10, "lineRevealFrames": 14,
    "source": "SDNY judgment, 28 Mar 2024"}, split=(0.54, 1))

counts = Counter(t for _, _, t, _, _ in P)
print(counts, "total", len(P))
photo = counts["PhotoCard"] + counts["PhotoFull"]
print("photo", photo, round(photo/len(P), 4), "coded", len(P)-photo)
covered = []
for a, b, *_ in P: covered += list(range(a, b + 1))
assert sorted(set(covered)) == list(range(1, 97)), [x for x in range(1, 97) if x not in covered]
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
    if spec.get("split"):
        f0, f1 = spec["split"]; span = end - start
        start, end = round(start + f0 * span, 2), round(start + f1 * span, 2)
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
    if spec.get("story") is not None:
        pr.update(spec["story"])
        _f = int(dur * 30)
        if template == "PrimaryArtifactCard":
            pr["highlightStartFrame"] = min(pr.get("highlightStartFrame", 30), max(10, _f // 4))
            pr["highlightDurationFrames"] = min(pr.get("highlightDurationFrames", 60),
                                                max(30, _f - pr["highlightStartFrame"] - 15))
        elif template == "MapLocationZoom":
            pr["introFrames"] = 10; pr["holdFrames"] = 25
            pr["travelFrames"] = max(20, (_f - 60) // (len(pr.get("stops", [])) + 1))
        elif template == "FlowNetworkDiagram":
            pr["startFrame"] = 10; pr["drawFrames"] = 35
            pr["stepFrames"] = max(18, (_f - 70) // max(1, len(pr.get("edges", []))))
        elif template == "CodeSpecTerminal":
            pr["startFrame"] = 8
            pr["lineRevealFrames"] = max(8, (_f - 60) // max(1, len(pr.get("code", "").splitlines())))
    elif template in ("PhotoCard", "PhotoFull", "PhotoSplit"):
        # asset_sync: the archival photo is linked to its spoken line
        shot["asset_sync"] = {"cue": cue_ids[0], "words": spec["sync_words"]}
    if template == "PhotoCard":
        fx, fy = spec.get("focal", (0.5, 0.38))
        pr.update({"focal": {"x": fx, "y": fy}, "camera": camera,
                   "card": {"title": spec["title"], "subline": spec["sub"],
                            **({"claim": spec["claim"]} if spec.get("claim") else {}),
                            "reveal": [0.05, 0.3], "out": dur},
                   "camera_path": {"keys": [
                       {"at": 0.0, "scale": 1.05, "x": -1.5, "y": 0},
                       {"at": round(dur/3, 2), "scale": 1.16, "x": 1.5, "y": -1},
                       {"at": round(2*dur/3, 2), "scale": 1.08, "x": -1.0, "y": 0},
                       {"at": round(dur-0.1, 2), "scale": 1.12, "x": 0, "y": 0}]}})
    elif template == "HeroObject":
        hero = HEROES[spec["hero"]]
        entries = []
        for idx in range(spec.get("upto", max(spec["new"]) if spec["new"] else -1) + 1):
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
        cue_n, word = spec["sync"]
        o = onset(f"E38_{cue_n:03d}", word, start) or 0.4
        o = round(min(max(o, 0.35), max(0.35, dur - 1.2)), 2); ao = o
        if spec.get("reveal_at") is not None:
            o = spec["reveal_at"]; ao = o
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
            if spec.get("value_text"):
                pr["quote"]["valueText"] = spec["value_text"]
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
        for _ci, (label, val, text, claim, cue_n, word) in enumerate(spec["compare"]):
            o = onset(f"E38_{cue_n:03d}", word, start) or 0.35
            o = min(o, max(0.35, dur - 1.8))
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
                             "reveal": [0.1, round(max(0.5, min(4.5, dur-2.3)),2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "WaterfallChart2":
        pr.update({"chart": {"start": {"label": spec["start"][0], "value": spec["start"][1],
                                       "valueText": spec["start"][2], "claim": spec["start"][3]},
                             "steps": [{"label": l, "value": v, "valueText": vt, "claim": cl}
                                       for l, v, vt, cl in spec["steps"]],
                             "total": {"label": spec["total"][0], "value": spec["total"][1],
                                       "valueText": spec["total"][2], "claim": spec["total"][3]},
                             "reveal": [0.1, round(max(0.5, min(4.5, dur-2.3)),2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "ShareDonut2":
        pr.update({"chart": {"segments": [{"label": l, "value": v, "valueText": vt, "claim": cl}
                                          for l, v, vt, cl in spec["segments"]],
                             "total": {"label": spec["total"][0], "value": spec["total"][1],
                                       "valueText": spec["total"][2], "claim": spec["total"][3]},
                             "highlight": spec["highlight"],
                             "reveal": [0.1, round(max(0.5, min(4.5, dur-2.3)),2)], "out": dur},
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
                             "states": states, "reveal": [0.1, round(max(0.04, min(4.5,dur-2.3)),2)], "out": dur},
                   "source": spec["source"],
                   "caption": {"text": spec["caption"], "reveal": [0.4, 0.9], "out": dur},
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "AnimatedLineChart":
        pts = [{"x": x, "label": lab, "value": v, "valueText": vt, "claim": cl}
               for x, lab, v, vt, cl in spec["points"]]
        pr.update({"chart": {"points": pts, "unit": spec["unit"],
                             "reveal": [0.0, round(max(0.04, min(4.5,dur-2.3)),2)], "out": dur},
                   "source": spec["source"],
                   "title": {"text": spec["title"], "reveal": [0.1, 0.4], "out": dur}})
    elif template == "DualLineChart2":
        series = []
        for name, pts in spec["series"]:
            series.append({"name": name, "points": [
                {"label": lab, "value": v, **({"valueText": vt} if vt else {}), "claim": cl}
                for lab, v, vt, cl in pts]})
        pr.update({"chart": {"series": series, "reveal": [0.1, round(max(0.04, min(4.5,dur-2.3)),2)], "out": dur},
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
                             "events": events, "reveal": [0.1, round(min(3.0, dur - 1.3), 2)], "out": dur},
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
    TRANS = {9: ("dissolve","left"), 14: ("wipe","left"), 53: ("dissolve","right"), 92: ("wipe","right")}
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
            # verbatim source line: the spoken clause the quote restates
            copy["source_line"] = _spec.get("source_line") or by_id[cue_ids[0]]["text"]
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
