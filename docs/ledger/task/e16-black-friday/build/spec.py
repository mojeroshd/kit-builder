#!/usr/bin/env python3
"""E16 shot spec — Black Friday, 1869.

Design authority: build/design.md (its trigger audit,
downgrade list and sourcing amendments govern; amendment
A10 records the cap-driven splits, the three PhotoFull
beats and the unanchored cards).

- Quotes: exactly TWO verbatim quotations in the episode —
  the quotes-plan's C17 (Julia Grant's letter) and C18
  (Gould's "I am undone"), each carried by an asset-less
  QuoteCard. Card texts are the plan's texts verbatim,
  quotation marks included.
- No chart template in this episode (design trigger audit:
  the timeline axis is month-resolution and September 1869
  collides at one x; the float/vault whole is derived, not
  claimed; the waterfall's step figure could not bind).
- Claim binding: every displayed figure carries its claim
  id. Qualified values carry the qualifier's screen form
  first in the card label (S6/S8 ABOUT for C22/C04, S35
  NEARLY for C19, S48 ESTIMATED for C30's estimate form).
- Cards whose spoken figure is delivered faster than the
  counter-flicker minimum (S6, S24), whose figure's spoken
  phrase is not the card's exact value (S35, S37), whose
  value is a range (S48), or whose shot also carries the
  setup sentence (S43) take NO count anchors — they bind
  by claim id and designated value, the E15 S29 pattern.
- NumberCards carry NO kicker in this episode (the standing
  authoring position since E15).
- Bands: no passage bands are authored (design downgrade
  7 — no DocPage passage is read line-by-line in the
  narration), so every document-class asset takes the
  standard band_none texture declaration from the builder.
- FOCAL: filled from face-measurements.json (the principal
  measured face's eye line) by the authoring step; assets
  without a measured face take PAGE_FOCAL.
"""

import json
from pathlib import Path

_FOCALS_PATH = Path(__file__).with_name("focals.json")
FOCAL = json.loads(_FOCALS_PATH.read_text()) \
    if _FOCALS_PATH.exists() else {}
PAGE_FOCAL = {"x": 0.50, "y": 0.40}


def focal_for(asset):
    return FOCAL.get(asset, PAGE_FOCAL)


def build_spec(H):
    ks_words, ks_words2 = H.ks_words, H.ks_words2
    ks_words_seg = H.ks_words_seg
    nc, pf = H.nc, H.pf
    A, W_at = H.anchors_for, H.W_at

    def KSW(cues, asset, zone="center", camera=None):
        def f(s, e):
            b = (ks_words(cues[0], asset, s, e, zone) if len(cues) == 1
                 else ks_words2(cues, asset, s, e, zone))
            b["props"]["focal"] = focal_for(asset)
            if camera:
                b["props"]["camera"] = camera
            return b
        return f

    def KSEG(cue, tok_from, tok_to, asset, zone="center"):
        def f(s, e):
            b = ks_words_seg([(cue, tok_from, tok_to)], asset,
                             s, e, zone)
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def KSG(cue_list, asset, zone="center"):
        def f(s, e):
            groups = []
            for c in cue_list:
                t = H.cue_text(c)
                groups.append((t, c, t.split()[0]))
            text = " ".join(g[0] for g in groups)
            b = H.ks_groups(text, groups, asset, s, e, zone)
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def NC(asset, value, decimals, label, anchors, claim,
           prefix="", unit="", vbind=None):
        def f(s, e):
            b = nc(asset, value, decimals, label, anchors, s, e,
                   prefix=prefix, unit=unit, template="NumberCard2")
            b["props"]["focal"] = focal_for(asset)
            b["props"]["value"]["claim"] = claim
            if vbind is not None:
                b["props"]["value"]["value"] = vbind[0]
                b["props"]["value"]["valueText"] = vbind[1]
            return b
        return f

    def PF(asset):
        def f(s, e):
            b = pf(asset)
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def docpage(asset, caption, start, end, zoom=1.7,
                camera_move="push-in"):
        dur = round(end - start, 3)
        props = {"camera_move": camera_move}
        if caption:
            cap_words = len(caption.split())
            need = max(2.4, cap_words / 2.5)
            cap_end = round(dur - need - 0.15, 3)
            cap_reveal = [round(max(0.05, cap_end - 0.8), 3),
                          cap_end]
            props["caption"] = {"text": caption,
                                "reveal": cap_reveal, "out": dur}
        w = round(1.0 / zoom, 4)
        props["focus"] = {"x0": round(0.5 - w / 2, 4),
                          "y0": round(0.5 - w / 2, 4),
                          "x1": round(0.5 + w / 2, 4),
                          "y1": round(0.5 + w / 2, 4)}
        return {"template": "DocPage", "asset": asset,
                "props": props}

    def DP(asset, caption, zoom=None, move="push-in"):
        if zoom is None:
            zoom = 1.3 if move in ("pan-v", "pan-zoom") else 1.7
        def f(s, e):
            return docpage(asset, caption, s, e, zoom=zoom,
                           camera_move=move)
        return f

    def MS(asset):
        # No props.path, no props.focal (the E15 map ruling):
        # the period map itself carries the shot.
        def f(s, e):
            return {"template": "MapShot", "asset": asset,
                    "props": {}}
        return f

    GENTLE = {"scaleFrom": 1.0, "scaleTo": 1.08,
              "txFrom": -2.0, "txTo": 2.0}
    STILL = {"scaleFrom": 1.01, "scaleTo": 1.05,
             "txFrom": 0.0, "txTo": 0.0}

    S = {}
    # ---- Exhibit ----
    S["S1a"] = KSEG("E16_001", 0, 9, "photo-gold-board")
    S["S1b"] = KSEG("E16_001", 9, None, "photo-panic-floor")
    S["S2"] = KSW(["E16_002", "E16_003"], "photo-gold-indicator")
    S["S3"] = KSW(["E16_004", "E16_005"], "photo-gold-room-b")
    S["S4"] = KSW(["E16_006", "E16_007", "E16_008"],
                  "photo-washington")
    S["S5"] = KSW(["E16_009", "E16_010"], "photo-treasury-vault")
    # ---- Question ----
    S["S6"] = NC("photo-gold-bars", 15000000, 0,
                 "ABOUT · THE GOLD OUTSIDE THE VAULTS", None,
                 "C22", prefix="$")
    S["S7"] = KSW(["E16_014"], "photo-gould-a", "lower")
    S["S8"] = NC("photo-gold-vault", 100000000, 0,
                 "ABOUT · IN THE TREASURY'S VAULTS", None, "C04",
                 prefix="$")
    S["S9"] = KSW(["E16_018", "E16_019", "E16_020"],
                  "photo-wall-street", camera=STILL)
    S["S10"] = KSW(["E16_021", "E16_022"], "photo-grant-a",
                   "lower")
    # ---- Rules ----
    S["S11"] = KSW(["E16_023", "E16_024"], "photo-greenback")
    S["S12a"] = KSW(["E16_025"], "photo-coin-1869-rev")
    S["S12b"] = KSW(["E16_026"], "photo-gold-room-c")
    S["S13a"] = KSW(["E16_027"], "photo-greenback-50")
    S["S13b"] = KSW(["E16_028", "E16_029"], "photo-coin-1869")
    S["S14"] = KSW(["E16_030", "E16_031"], "photo-boutwell-a",
                   "lower")
    S["S15"] = DP("doc-public-credit-act",
                  "PUBLIC CREDIT ACT · MARCH 18, 1869")
    # ---- Machine ----
    S["S16"] = KSG(["E16_033", "E16_034"], "photo-gold-room-e")
    S["S17"] = KSW(["E16_035"], "photo-gold-room-f")
    S["S18"] = KSW(["E16_036", "E16_037", "E16_038"],
                   "photo-gold-hoard")
    S["S19"] = MS("map-erie")
    S["S20"] = KSW(["E16_040"], "photo-steamer", camera=GENTLE)
    S["S21"] = KSW(["E16_041", "E16_042"], "photo-grant-b",
                   "lower")
    S["S22"] = KSW(["E16_043", "E16_044"], "photo-gould-b",
                   "lower")
    # ---- Warning ----
    S["S23"] = KSW(["E16_045", "E16_046"], "photo-grant-c",
                   "lower", camera=GENTLE)
    S["S24"] = NC("photo-gold-coins-b", 1500000, 0,
                  "CARRIED IN CORBIN'S NAME", None, "C09",
                  prefix="$")
    S["S25a"] = KSW(["E16_048"], "photo-butterfield", "lower")
    S["S25b"] = KSW(["E16_049"], "doc-check-1869")
    S["S26a"] = KSEG("E16_050", 0, 24, "photo-porter", "lower")
    S["S26b"] = KSEG("E16_050", 24, None, "photo-julia-grant",
                     "lower")
    S["S27a"] = KSW(["E16_051"], "photo-treasury-building")
    S["S27b"] = KSW(["E16_052", "E16_053"], "photo-brokers-reading")
    S["S28"] = KSW(["E16_054"], "doc-erie-cert")
    S["S29"] = DP("doc-tribune-sep8",
                  "NEW-YORK TRIBUNE · SEPTEMBER 8, 1869",
                  move="pan-v")
    S["S30"] = KSW(["E16_056", "E16_057"], "photo-washington-pa")
    # ---- Break ----
    S["S31"] = KSW(["E16_058", "E16_059"], "photo-grant-d",
                   "lower")
    def _s32(s, e):
        dur = round(e - s, 3)
        onset = W_at("E16_060", "very", s)
        reveal_start = max(0.3, min(onset - 1.75, 0.45))
        return {"template": "QuoteCard", "asset": None,
                "props": {
                    "quote": {
                        "text": "\"very much annoyed by your "
                                "speculations. You must close "
                                "them as quick as you can.\"",
                        "reveal": [round(reveal_start, 3),
                                   round(onset - 1.15, 3)],
                        "out": dur},
                    "attribution": {
                        "text": "JULIA GRANT · TO JENNIE CORBIN, "
                                "SEPTEMBER 1869",
                        "reveal": [round(onset + 0.85, 3),
                                   round(onset + 1.45, 3)],
                        "out": dur}}}
    S["S32"] = _s32
    S["S33"] = KSW(["E16_062"], "photo-gould-c", "lower",
                   camera=GENTLE)
    def _s34(s, e):
        dur = round(e - s, 3)
        onset = W_at("E16_064", "I", s)
        reveal_start = max(0.3, min(onset - 1.75, 0.45))
        return {"template": "QuoteCard", "asset": None,
                "props": {
                    "quote": {
                        "text": "\"I am undone if that letter "
                                "gets out.\"",
                        "reveal": [round(reveal_start, 3),
                                   round(onset - 1.15, 3)],
                        "out": dur},
                    "attribution": {
                        "text": "JAY GOULD · TO ABEL CORBIN, "
                                "SEPTEMBER 1869",
                        "reveal": [round(onset + 0.85, 3),
                                   round(onset + 1.45, 3)],
                        "out": dur}}}
    S["S34"] = _s34
    S["S35"] = NC("doc-tribune-sep25", 239000000, 0,
                  "NEARLY · CLEARED IN ONE DAY · SEPTEMBER 23",
                  None, "C19", prefix="$")
    S["S36"] = KSW(["E16_066", "E16_067", "E16_068"],
                   "photo-fisk-a", "lower")
    S["S37"] = NC("photo-boutwell-b", 4000000, 0,
                  "THE TREASURY WOULD SELL", None, "C21",
                  prefix="$")
    S["S38"] = PF("photo-gold-room-hero")
    S["S39"] = KSW(["E16_071"], "photo-brown", "lower")
    S["S40"] = PF("photo-telegraph")
    S["S41"] = KSW(["E16_074", "E16_075"], "photo-vault-door",
                   camera=GENTLE)
    # ---- Ledger ----
    S["S42a"] = KSW(["E16_076"], "photo-nast-fall")
    S["S42b"] = KSW(["E16_077"], "photo-gold-bags")
    S["S43"] = NC("photo-stock-board", 20, 0,
                  "STOCKS · THE WEEK THAT FOLLOWED", None, "C27",
                  prefix="-", unit="%", vbind=(20, "20%"))
    S["S44"] = KSW(["E16_080", "E16_081"], "doc-herald-sep25-news")
    S["S45"] = KSW(["E16_082"], "photo-courthouse", camera=GENTLE)
    S["S46"] = KSW(["E16_083", "E16_084"], "photo-tammany")
    S["S47"] = KSW(["E16_085"], "photo-wheat", "lower")
    S["S48"] = NC("doc-herald-sep25", 11, 0,
                  "ESTIMATED · THE PROFIT GOULD TOOK OUT", None,
                  "C30", prefix="$", unit="-12M",
                  vbind=(11000000, "11,000,000"))
    # ---- Echo ----
    S["S49"] = DP("doc-report-title",
                  "HOUSE REPORT NO. 31 · MARCH 1, 1870")
    S["S50"] = KSW(["E16_090", "E16_091"], "photo-garfield",
                   "lower")
    S["S51"] = KSW(["E16_092"], "photo-henry-adams", "lower")
    S["S52"] = KSW(["E16_093"], "photo-fisk-b", "lower",
                   camera=GENTLE)
    def _s53(s, e):
        b = nc("photo-double-eagle", 20.67, 2,
               "THE MINT PRICE · AN OUNCE OF GOLD",
               A("E16_094", "twenty", "cents", 0, 20.67, s),
               s, e, prefix="$", template="NumberCard2")
        b["props"]["focal"] = focal_for("photo-double-eagle")
        b["props"]["value"]["claim"] = "C02"
        return b
    S["S53"] = _s53
    S["S54a"] = KSW(["E16_095", "E16_096"], "photo-double-eagle-1933")
    S["S54b"] = KSW(["E16_097"], "photo-treasury-1869b")
    S["S54c"] = PF("photo-double-eagle-1933-rev")
    S["S55"] = lambda s, e: {
        "template": "EndCard", "asset": None,
        "props": {"card": {
            "kicker": "NEXT",
            "title": "THE PANIC OF 1837",
            "subline": "The first great panic of the republic.",
            "reveal": [0.05, 0.16], "out": round(e - s, 3)}}}
    return S


def _seg(cue):
    return (cue, None, None)


_CUES = {
    "S1a": [("E16_001", "tok", 9)],
    "S1b": [("E16_001", "tok", 9)],
    "S2": ["E16_002", "E16_003"],
    "S3": ["E16_004", "E16_005"],
    "S4": ["E16_006", "E16_007", "E16_008"],
    "S5": ["E16_009", "E16_010"],
    "S6": ["E16_011", "E16_012", "E16_013"],
    "S7": ["E16_014"], "S8": ["E16_015", "E16_016", "E16_017"],
    "S9": ["E16_018", "E16_019", "E16_020"],
    "S10": ["E16_021", "E16_022"],
    "S11": ["E16_023", "E16_024"],
    "S12a": ["E16_025"], "S12b": ["E16_026"],
    "S13a": ["E16_027"], "S13b": ["E16_028", "E16_029"],
    "S14": ["E16_030", "E16_031"], "S15": ["E16_032"],
    "S16": ["E16_033", "E16_034"], "S17": ["E16_035"],
    "S18": ["E16_036", "E16_037", "E16_038"],
    "S19": ["E16_039"], "S20": ["E16_040"],
    "S21": ["E16_041", "E16_042"],
    "S22": ["E16_043", "E16_044"],
    "S23": ["E16_045", "E16_046"], "S24": ["E16_047"],
    "S25a": ["E16_048"], "S25b": ["E16_049"],
    "S26a": [("E16_050", "tok", 24)],
    "S26b": [("E16_050", "tok", 24)],
    "S27a": ["E16_051"], "S27b": ["E16_052", "E16_053"],
    "S28": ["E16_054"], "S29": ["E16_055"],
    "S30": ["E16_056", "E16_057"],
    "S31": ["E16_058", "E16_059"],
    "S32": ["E16_060", "E16_061"], "S33": ["E16_062"],
    "S34": ["E16_063", "E16_064"], "S35": ["E16_065"],
    "S36": ["E16_066", "E16_067", "E16_068"],
    "S37": ["E16_069"], "S38": ["E16_070"], "S39": ["E16_071"],
    "S40": ["E16_072", "E16_073"],
    "S41": ["E16_074", "E16_075"],
    "S42a": ["E16_076"], "S42b": ["E16_077"],
    "S43": ["E16_078", "E16_079"],
    "S44": ["E16_080", "E16_081"],
    "S45": ["E16_082"], "S46": ["E16_083", "E16_084"],
    "S47": ["E16_085"],
    "S48": ["E16_086", "E16_087", "E16_088"],
    "S49": ["E16_089"], "S50": ["E16_090", "E16_091"],
    "S51": ["E16_092"], "S52": ["E16_093"], "S53": ["E16_094"],
    "S54a": ["E16_095", "E16_096"], "S54b": ["E16_097"],
    "S54c": ["E16_098"],
}

DESIGN = []
for sid, cues in _CUES.items():
    segs = []
    for c in cues:
        if isinstance(c, tuple):
            segs.append(c)
        else:
            segs.append(_seg(c))
    DESIGN.append((sid, segs))
DESIGN.append(("S55", []))
