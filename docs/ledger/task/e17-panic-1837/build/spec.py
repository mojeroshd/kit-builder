# Episode 17 — The Panic of 1837: shot spec (Gate 4, v3).
# Pattern copied from E16's spec.py; DocPage shape from E15's.
# Owner findings from E16 designed in:
#  (1) Every NumberCard2 counts with anchors bound to the spoken
#      figure words. The frozen value cap (12 chars) cannot carry
#      the exact-cents figures ($37,468,859.97 = 14 chars): the
#      three Ledger/hhero cards count to the dollar figure and
#      their labels carry the exact certified figure with cents;
#      the fourth-instalment card (9,367,214.98 = 12 chars without
#      the $ prefix) counts to the exact figure itself.
#  (2) Every portrait shot's props.focal is the measured face/eye
#      position from build/focals.json (eye line at face-box top +
#      0.40 x height), never the frame centre.
import json
from pathlib import Path

import build_shotlist as _bs

_HERE = Path(__file__).resolve().parent
_FOCALS = json.loads((_HERE / "focals.json").read_text())
PAGE_FOCAL = {"x": 0.50, "y": 0.40}


def focal_for(asset):
    return _FOCALS.get(asset, PAGE_FOCAL)


def build_spec(H):
    A, W_at, W_end = H.anchors_for, H.W_at, H.W_end

    def KSW(asset, cues, zone="center"):
        def f(s, e):
            r = H.ks_words2(cues, asset, s, e, zone=zone)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def KSEG(asset, slices, zone="center"):
        def f(s, e):
            r = H.ks_words_seg(slices, asset, s, e, zone=zone)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def KSG(asset, groups, text=None):
        def f(s, e):
            cue = groups[0][1]
            r = H.ks_groups(text or H.cue_text(cue), groups,
                            asset, s, e)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def NC2(asset, value, decimals, label, claim, anchor_spec,
            prefix="", unit="", label_at_final=False):
        def f(s, e):
            anchors = []
            for spec in anchor_spec:
                cue, tok, kind, val = spec[:4]
                after = spec[4] if len(spec) > 4 else -1
                at = (W_at(cue, tok, s, after) if kind == "at"
                      else W_end(cue, tok, s, after))
                anchors.append({"at": at, "value": val})
            r = H.nc(asset, value, decimals, label, anchors, s, e,
                     template="NumberCard2")
            r["props"]["value"]["claim"] = claim
            r["props"]["focal"] = focal_for(asset)
            if prefix:
                r["props"]["value"]["prefix"] = prefix
            if unit:
                r["props"]["value"]["unit"] = unit
            if label_at_final:
                fa = anchors[-1]["at"]
                r["props"]["label"]["reveal"] = [
                    round(fa, 3), round(min(fa + 0.7, e - s), 3)]
            return r
        return f

    def QC(cue, first_word, text, attribution, att_off=(0.85, 1.45)):
        def f(s, e):
            dur = e - s
            q = W_at(cue, first_word, s)
            qr = [max(0.05, q - 1.75), max(0.35, q - 1.15)]
            ar = [min(q + att_off[0], dur - 0.7),
                  min(q + att_off[1], dur - 0.1)]
            return {"template": "QuoteCard", "asset": None,
                    "props": {
                        "quote": {"text": text, "reveal": qr,
                                  "out": round(dur, 3)},
                        "attribution": {"text": attribution,
                                        "reveal": ar,
                                        "out": round(dur, 3)}}}
        return f

    def DP(asset, caption, zoom=1.7):
        def f(s, e):
            dur = e - s
            hold = max(2.4, len(caption.split()) / 2.5) + 0.3
            half = round(1 / (2 * zoom), 4)
            return {"template": "DocPage", "asset": asset,
                    "props": {
                        "camera_move": "push-in",
                        "caption": {"text": caption,
                                    "reveal": [round(dur - hold - 0.8, 3),
                                               round(dur - hold, 3)],
                                    "out": round(dur, 3)},
                        "focus": {"x0": round(0.5 - half, 4),
                                  "y0": round(0.5 - half, 4),
                                  "x1": round(0.5 + half, 4),
                                  "y1": round(0.5 + half, 4)}}}
        return f

    def CHART(s, e):
        dur = e - s
        props = {"chart": {
            "reveal": [0.4, 15.0], "out": round(dur, 3), "unit": "$M",
            "points": [
                {"x": 1836.667, "label": "SEP 1 '36", "value": 7.2,
                 "valueText": "$7.2M", "claim": "C15"},
                {"x": 1837.167, "label": "MAR 1 '37", "value": 2.8,
                 "valueText": "$2.8M", "claim": "C15"},
                {"x": 1837.333, "label": "MAY 1 '37", "value": 1.5,
                 "valueText": "$1.5M", "claim": "C15"}]}}
        return H.chart("AnimatedLineChart", "photo-treasury-vault", props,
                       "NEW YORK'S COIN — THE VAULT CLOCK",
                       "ROUSSEAU · JOURNAL OF ECONOMIC HISTORY",
                       s, e)

    VB = "VAN BUREN · 1837"
    return {
        "S1": NC2("photo-woodbury", 37468859, 0,
                  "THE CERTIFIED SURPLUS · $37,468,859.97", "C09",
                  [("E17_001", "thirty-seven", "at", 0),
                   ("E17_001", "cents", "end", 37468859)],
                  prefix="$", label_at_final=True),
        "S2": KSW("doc-woodbury-letter", ["E17_003"]),
        "S3": KSW("photo-capitol-1837", ["E17_004", "E17_005"]),
        "S4": KSW("photo-treasury-building", ["E17_006", "E17_007"]),
        "S5": KSW("photo-custom-house", ["E17_008", "E17_009"]),
        "S6": KSW("photo-gold-eagle",
                  ["E17_010", "E17_011", "E17_012"]),
        "S7": KSW("photo-banknotes-pile", ["E17_013"]),
        "S8": KSW("photo-ny-bank-interior", ["E17_014"]),
        "S9": KSG("photo-merchants-exchange", [
            ("Three other pressures were closing on the same stock "
             "of coin:", "E17_015", "Three"),
            ("an order that public land be paid for in gold and "
             "silver;", "E17_015", "an"),
            ("a Bank of England raising its price for money;",
             "E17_015", "Bank"),
            ("and a cotton price beginning to slide.",
             "E17_015", "cotton")]),
        "S10": KSW("photo-treasury-construction", ["E17_016", "E17_017"]),
        "S11": KSW("photo-writing-desk", ["E17_018", "E17_019"]),
        "S12": KSW("photo-bank-monster", ["E17_020"]),
        "S13": NC2("photo-banknote", 140000000, 0,
                   "MORE THAN · NOTES", "C04",
                   [("E17_021", "circulation", "at", 0),
                    ("E17_021", "ninety-five", "at", 95000000),
                    ("E17_021", "million", "at", 140000000)],
                   prefix="$"),
        "S14": NC2("photo-first-bank", 457000000, 0,
                   "MORE THAN · LOANS", "C04",
                   [("E17_021", "three", "at", 324000000),
                    ("E17_021", "fifty-", "end", 457000000)],
                   prefix="$"),
        "S15": DP("doc-deposit-act",
                  "AN ACT TO REGULATE THE DEPOSITES OF THE PUBLIC MONEY"),
        "S16": KSW("photo-senate-declaration", ["E17_023"]),
        "S17": KSEG("photo-scales", [("E17_024", 0, 17)]),
        "S18": KSEG("photo-partners-desk", [("E17_024", 17, None)]),
        "S19": KSG("map-usa-1840", [
            ("Now watch the machine run.", "E17_025", "Now"),
            ("A state's share had to be standing in the right bank, in the right state,", "E17_026", "A"),
            ('before each instalment fell due.', "E17_026", "before")],
            text=H.cue_text("E17_025") + " " +
            H.cue_text("E17_026")),
        "S20": NC2("photo-bank-plan", 38000000, 0,
                   "ABOUT · SHIFTED BALANCES", "C06",
                   [("E17_027", "about", "at", 0),
                    ("E17_027", "dollars", "end", 38000000)],
                   prefix="$"),
        "S21": NC2("photo-mint-philadelphia", 26000000, 0,
                   "BY THE NEW YEAR", "C06",
                   [("E17_027", "some", "at", 0),
                    ("E17_027", "it", "end", 26000000)],
                   prefix="$"),
        "S22": KSW("photo-archive-docs", ["E17_028", "E17_029"]),
        "S23": KSW("photo-vault-transfer", ["E17_030"]),
        "S24": CHART,
        "S25": KSW("photo-pet-cartoon", ["E17_036"]),
        "S26": KSW("map-public-lands", ["E17_037", "E17_038"]),
        "S27": QC("E17_039", "to",
                  "\"to discourage the ruinous extension of bank "
                  "issues and bank credits\"",
                  "SPECIE CIRCULAR · JULY 11, 1836"),
        "S28": NC2("photo-western-land", 3480000, 0,
                   "NEARLY · LAND RECEIPTS", "C14",
                   [("E17_039", "three", "at", 0),
                    ("E17_039", "quarter", "at", 3480000)],
                   prefix="$"),
        "S29": KSW("photo-buffalo-street", ["E17_040"]),
        "S30": NC2("photo-bank-of-england", 4.0, 1,
                   "ENGLAND'S BULLION", "C16",
                   [("E17_041", "eight", "at", 7.8),
                    ("E17_041", "four", "at", 4.0)],
                   prefix="£"),
        "S31": NC2("photo-london-boe", 5, 1, "THE BANK RATE", "C16",
                   [("E17_042", "four", "at", 4),
                    ("E17_042", "half", "at", 4.5),
                    ("E17_042", "five", "end", 5)],
                   unit="%", label_at_final=False),
        "S32": KSW("photo-storm-sea", ["E17_043"]),
        "S33": KSW("photo-cotton-press", ["E17_044"]),
        "S34": NC2("photo-ny-harbor", 600000000, 0,
                   "OVER · COTTON PRODUCTION", "C19",
                   [("E17_045", "three", "at", 300000000),
                    ("E17_045", "over", "at", 600000000)],
                   unit=" LB"),
        "S35": NC2("photo-exchange-philadelphia", 10, 0,
                   "BELOW · NEW ORLEANS PRICE", "C19",
                   [("E17_045", "eighteen", "at", 18),
                    ("E17_045", "ten", "end", 10)],
                   unit="¢"),
        "S36": KSW("photo-almanac", ["E17_046"]),
        "S37": KSW("photo-vault-doorway",
                   ["E17_047", "E17_048", "E17_049"]),
        "S38": KSW("photo-closed-shop", ["E17_050", "E17_051"]),
        "S39": KSW("photo-bank-building-savannah", ["E17_052"]),
        "S40": KSW("photo-van-buren-a", ["E17_053"], zone="lower"),
        "S41": NC2("photo-panic-crowd", 600000, 0,
                   "MAY 8 · WITHDRAWN", "C22",
                   [("E17_054", "came", "at", 0),
                    ("E17_054", "thousand", "at", 600000)],
                   prefix="$"),
        "S42": NC2("photo-wall-street-crowd", 700000, 0,
                   "MAY 9 · WITHDRAWN", "C22",
                   [("E17_054", "8,", "at", 0),
                    ("E17_054", "May", "at", 700000, 38)],
                   prefix="$"),
        "S43": KSW("photo-farm-wagons", ["E17_055", "E17_056"]),
        "S44": KSW("map-usa-1837", ["E17_057"]),
        "S45": KSW("photo-ny-street",
                   ["E17_058", "E17_059", "E17_060"]),
        "S46": KSEG("doc-niles-register", [("E17_061", 0, 10)]),
        "S47": QC("E17_061", "as",
                  "\"as usual, in payment of debts, and in deposite\"",
                  "THE NEW YORK BANKS · MAY 10, 1837",
                  att_off=(0.85, 1.45)),
        "S48": KSW("photo-bank-window", ["E17_062"]),
        "S49": DP("doc-treasury-report",
                  "ANNUAL REPORT OF THE SECRETARY OF THE TREASURY",
                  zoom=1.6),
        "S50": NC2("photo-archive-boxes", 27063430, 0,
                   "ACKNOWLEDGED $27,063,430.80 · UNACKNOWLEDGED "
                   "$1,165,575.18", "C10",
                   [("E17_066", "twenty-seven", "at", 0),
                    ("E17_066", "dollars;", "end", 27063430)],
                   prefix="$"),
        "S51": NC2("photo-boardroom", 28101044, 0,
                   "WHAT REACHED THE STATES · $28,101,044.91", "C11",
                   [("E17_067", "twenty-eight", "at", 0),
                    ("E17_067", "states", "end", 28101044)],
                   prefix="$"),
        "S52": NC2("photo-van-buren-b", 9367214.98, 2,
                   "THE FOURTH INSTALMENT · WITHHELD", "C09",
                   [("E17_068", "nine", "at", 0),
                    ("E17_068", "dollars", "end", 9367214.98)]),
        "S53": KSW("photo-senate-debate", ["E17_069"]),
        "S54": KSW("photo-capitol-stereo", ["E17_070"]),
        "S55": KSW("photo-capitol-dome", ["E17_071", "E17_072"]),
        "S56": KSW("photo-congress-1860", ["E17_073"]),
        "S57": KSW("photo-white-house", ["E17_074"]),
        "S58": KSG("photo-congress-session", [
            ('and proposed the divorce:', "E17_075", "and"),
            ('the government would collect, keep and spend its own money through', "E17_075", "the", "divorce:")],
            text='and proposed the divorce: the government would collect, keep and spend its own money through'),
        "S59": QC("E17_075", "overaction",
                  "\"overaction in all the departments of business\"",
                  VB),
        "S60": QC("E17_075", "excessive",
                  "\"excessive issues of bank paper\"", VB,
                  att_off=(0.1, 0.55)),
        "S61": QC("E17_075", "officers",
                  "\"officers of the Government\"", VB),
        "S62": NC2("photo-capitol-1846", 10000000, 0,
                   "TREASURY NOTES AUTHORISED", "C28",
                   [("E17_076", "Until", "at", 0),
                    ("E17_076", "dollars", "end", 10000000)],
                   prefix="$"),
        "S63": KSW("photo-senate-chamber", ["E17_077", "E17_078"]),
        "S64": KSW("photo-gold-shipment-coin", ["E17_079"]),
        "S65": NC2("photo-money-chest", 1000000, 0,
                   "NEARLY · GOLD TO AMERICA", "C31",
                   [("E17_080", "cut", "at", 0),
                    ("E17_080", "pounds", "at", 1000000)],
                   prefix="£"),
        "S66": KSW("photo-winter-philadelphia",
                   ["E17_081", "E17_082"]),
        "S67": KSEG("photo-biddle", [("E17_083", 0, 25)],
                    zone="lower"),
        "S68": NC2("photo-us-bank-philadelphia", 4.2, 1,
                   "THE COIN SHARE", "C32",
                   [("E17_083", "while", "at", 0),
                    ("E17_083", "percent", "at", 4.2)],
                   unit="%"),
        "S69": KSW("photo-second-bank", ["E17_084", "E17_085"]),
        "S70": KSW("map-usa-1836", ["E17_086"]),
        "S71": KSW("photo-bank-elevation", ["E17_087", "E17_088"]),
        "S72": NC2("photo-empty-vault", 158000000, 0,
                   "THE COUNTRY'S MONEY", "C35",
                   [("E17_089", "two", "at", 240000000),
                    ("E17_089", "fifty-eight", "at", 158000000)],
                   prefix="$"),
        "S73": NC2("photo-fire-ruins", 194, 0,
                   "OF 729 BANKS · GONE", "C35",
                   [("E17_089", "of", "at", 0),
                    ("E17_089", "banks", "end", 194)]),
        "S74": KSEG("photo-canal", [("E17_089", 38, None)]),
        "S75": KSW("photo-subtreasury", ["E17_090"]),
        "S76": KSW("photo-us-mint", ["E17_091", "E17_092"]),
        "S77": KSG("photo-bank-closed-australia", [
            ("A government's money has to sit somewhere; 1837", "E17_093", "A"),
            ('taught what happens when it sits in banks that cannot move it.', "E17_093", "1837")]),
        "S78": lambda s, e: {"template": "EndCard", "props": {
            "card": {"kicker": "NEXT",
                     "title": "THE CONTINENTAL DOLLAR",
                     "subline": "The paper money of the revolution.",
                     "reveal": [0.05, 0.16], "out": round(e - s, 3)}}},
    }


def _c(n):
    return (f"E17_{n:03d}", None, None)


def _t(n, idx):
    return (f"E17_{n:03d}", "tok", idx)


DESIGN = [
    ("S1", [_c(1), _c(2)]),
    ("S2", [_c(3)]),
    ("S3", [_c(4), _c(5)]),
    ("S4", [_c(6), _c(7)]),
    ("S5", [_c(8), _c(9)]),
    ("S6", [_c(10), _c(11), _c(12)]),
    ("S7", [_c(13)]),
    ("S8", [_c(14)]),
    ("S9", [_c(15)]),
    ("S10", [_c(16), _c(17)]),
    ("S11", [_c(18), _c(19)]),
    ("S12", [_c(20)]),
    ("S13", [_t(21, 29)]),
    ("S14", [_t(21, 29)]),
    ("S15", [_c(22)]),
    ("S16", [_c(23)]),
    ("S17", [_t(24, 17)]),
    ("S18", [_t(24, 17)]),
    ("S19", [_c(25), _c(26)]),
    ("S20", [_t(27, 29)]),
    ("S21", [_t(27, 29)]),
    ("S22", [_c(28), _c(29)]),
    ("S23", [_c(30)]),
    ("S24", [_c(31), _c(32), _c(33), _c(34), _c(35)]),
    ("S25", [_c(36)]),
    ("S26", [_c(37), _c(38)]),
    ("S27", [_t(39, 15)]),
    ("S28", [_t(39, 15)]),
    ("S29", [_c(40)]),
    ("S30", [_c(41)]),
    ("S31", [_c(42)]),
    ("S32", [_c(43)]),
    ("S33", [_c(44)]),
    ("S34", [_t(45, 18)]),
    ("S35", [_t(45, 18)]),
    ("S36", [_c(46)]),
    ("S37", [_c(47), _c(48), _c(49)]),
    ("S38", [_c(50), _c(51)]),
    ("S39", [_c(52)]),
    ("S40", [_c(53)]),
    ("S41", [_t(54, 38)]),
    ("S42", [_t(54, 38)]),
    ("S43", [_c(55), _c(56)]),
    ("S44", [_c(57)]),
    ("S45", [_c(58), _c(59), _c(60)]),
    ("S46", [_t(61, 10)]),
    ("S47", [_t(61, 10)]),
    ("S48", [_c(62)]),
    ("S49", [_c(63), _c(64), _c(65)]),
    ("S50", [_c(66)]),
    ("S51", [_c(67)]),
    ("S52", [_c(68)]),
    ("S53", [_c(69)]),
    ("S54", [_c(70)]),
    ("S55", [_c(71), _c(72)]),
    ("S56", [_c(73)]),
    ("S57", [_c(74)]),
    ("S59", [_t(75, 12)]),
    ("S60", [_t(75, 12), _t(75, 19)]),
    ("S58", [_t(75, 19), _t(75, 34)]),
    ("S61", [_t(75, 34)]),
    ("S62", [_c(76)]),
    ("S63", [_c(77), _c(78)]),
    ("S64", [_c(79)]),
    ("S65", [_c(80)]),
    ("S66", [_c(81), _c(82)]),
    ("S67", [_t(83, 25)]),
    ("S68", [_t(83, 25)]),
    ("S69", [_c(84), _c(85)]),
    ("S70", [_c(86)]),
    ("S71", [_c(87), _c(88)]),
    ("S72", [_t(89, 24)]),
    ("S73", [_t(89, 24), _t(89, 38)]),
    ("S74", [_t(89, 38)]),
    ("S75", [_c(90)]),
    ("S76", [_c(91), _c(92)]),
    ("S77", [_c(93)]),
    ("S78", []),
]
