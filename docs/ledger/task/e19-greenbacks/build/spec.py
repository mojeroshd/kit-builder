# Episode 19 — The Greenbacks: shot spec (scene stage).
# Pattern copied from E18's spec.py; design from build/design.md +
# shotlist-draft.json (89 shots + inserted greatest-amount kinetic
# for cue 24, which the draft skipped, + customs/interest split).
# Every NumberCard2 counts, anchored to spoken figure words; hero
# counts DOWN 100 -> 35; no card backing is a portrait.
# Portrait focals are measured eye lines (build/focals.json).
import json
from pathlib import Path

import build_shotlist as _bs  # noqa: F401

_HERE = Path(__file__).resolve().parent
_FOCALS = json.loads((_HERE / "focals.json").read_text()) \
    if (_HERE / "focals.json").exists() else {}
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

    def NC2(asset, value, decimals, label, claim, anchor_spec,
            prefix="", unit=""):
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
            return r
        return f

    def PC(asset, title, subline):
        def f(s, e):
            r = H.pc(asset, title, subline, s, e, title_at=0.05)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def QC(cue, first_word, text, attribution):
        def f(s, e):
            dur = e - s
            return {"template": "QuoteCard", "asset": None,
                    "props": {
                        "quote": {"text": text, "reveal": [0.05, 0.35],
                                  "out": round(dur, 3)},
                        "attribution": {"text": attribution,
                                        "reveal": [0.2, 0.4],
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

    def CHART_GOLD(s, e):
        dur = e - s
        props = {"chart": {
            "reveal": [0.4, round(max(dur - 1.0, 1.0), 3)],
            "out": round(dur, 3), "unit": "gold ¢",
            "points": [
                {"x": 1862.0, "label": "1862 AVG", "value": 88.3,
                 "valueText": "88.3", "claim": "C10"},
                {"x": 1864.0, "label": "1864 AVG", "value": 49.2,
                 "valueText": "49.2", "claim": "C10"},
                {"x": 1864.52, "label": "11 JULY 1864 LOW",
                 "value": 35, "valueText": "about 35",
                 "claim": "C11"},
                {"x": 1865.0, "label": "1865 AVG", "value": 63.6,
                 "valueText": "63.6", "claim": "C10"},
                {"x": 1878.0, "label": "1878 AVG", "value": 99.2,
                 "valueText": "99.2", "claim": "C10"}]}}
        return H.chart("AnimatedLineChart", "note-100-1863", props,
                       "THE GREENBACK IN GOLD CENTS",
                       "MITCHELL 1908 · ANNUAL AVERAGES + JULY 1864 LOW",
                       s, e)

    def CHART_WHOLESALE(s, e):
        dur = e - s
        props = {"chart": {
            "reveal": [0.4, round(max(dur - 1.0, 1.0), 3)],
            "out": round(dur, 3), "unit": "index",
            "points": [
                {"x": 1860.0, "label": "1860", "value": 93,
                 "valueText": "93", "claim": "C12"},
                {"x": 1865.0, "label": "1865", "value": 185,
                 "valueText": "185", "claim": "C12"},
                {"x": 1879.0, "label": "1879", "value": 90,
                 "valueText": "90", "claim": "C12"}]}}
        return H.chart("AnimatedLineChart", "i-feed-you-all-1875",
                       props, "WHOLESALE PRICES · INDEX 1910-14 = 100",
                       "WARREN-PEARSON / MITCHELL SERIES", s, e)

    return {
        "S1": KSW("note-1-1862", ['E19_001']),
        "S2": NC2("note-100-1863", 35, 0, 'PAPER DOLLARS BOUGHT ABOUT $35 IN GOLD · JULY 1864', "C11", [('E19_002', 'hundred', 'at', 100), ('E19_002', 'thirty-five', 'end', 35)], prefix='$', unit=''),
        "S3": NC2("note-100-1863", 65, 0, 'THE MISSING SHARE · ABOUT', "C11", [('E19_003', 'who', 'at', 0), ('E19_003', 'sixty-five?', 'end', 65)], prefix='$', unit=''),
        "S4": KSW("treasury-cash-room", ['E19_004', 'E19_005']),
        "S5": KSW("federal-soldiers", ['E19_006']),
        "S6": KSW("note-1-1862", ['E19_007']),
        "S7": KSW("wall-street-1867", ['E19_008', 'E19_009']),
        "S8": DP("doc-legal-tender-act-1862", 'LEGAL TENDER ACT OF 1862'),
        "S9": KSW("gold-cert-100-1863", ['E19_012', 'E19_013']),
        "S10": KSW("note-5-1862", ['E19_014']),
        "S11": KSW("note-10-1863", ['E19_015']),
        "S12": KSW("wall-street-1867", ['E19_016', 'E19_017']),
        "S13": KSW("treasury-ca1860", ['E19_018']),
        "S14": PC("chase-brady", 'SALMON P. CHASE', 'SECRETARY OF THE TREASURY'),
        "S15": PC("lincoln-1863", 'ABRAHAM LINCOLN', 'SIGNED 25 FEBRUARY 1862'),
        "S16": NC2("note-5-1862", 150000000, 0, 'UNITED STATES NOTES AUTHORISED · 25 FEBRUARY 1862', "C03", [('E19_021', 'authorised', 'at', 0), ('E19_021', 'million', 'end', 150000000)], prefix='$', unit=''),
        "S17": KSW("demand-5-1861", ['E19_022']),
        "S18": NC2("note-2-1862", 450000000, 0, 'AUTHORISED IN ALL · THREE ACTS', "C07", [('E19_023', 'Two', 'at', 150000000), ('E19_023', 'sixty-two', 'end', 300000000), ('E19_023', 'sixty-three,', 'end', 450000000)], prefix='$', unit=''),
        "S19": KSW("compound-20-1864", ["E19_024"]),
        "S20": KSW("note-1-1862", ['E19_025']),
        "S21": DP("doc-legal-tender-act-1862", 'LEGAL TENDER ACT OF 1862'),
        "S22": KSW("note-20-1863", ['E19_027']),
        "S23": KSW("gold-cert-100-1863", ['E19_028']),
        "S24": KSW("note-50-1862", ['E19_029']),
        "S25": KSW("note-100-1863", ['E19_030']),
        "S26": NC2("note-100-1863", 285, 0, 'GREENBACKS FOR $100 IN GOLD · 11 JULY 1864 · THE PEAK, NOT A TYPICAL DAY', "C11", [('E19_031', 'hundred', 'at', 100), ('E19_031', 'eighty-five', 'end', 285)], prefix='$', unit=''),
        "S27": NC2("note-100-1863", 35, 0, 'PAPER DOLLARS BOUGHT ABOUT $35 IN GOLD', "C11", [('E19_032', 'hundred', 'at', 100), ('E19_032', 'thirty-five', 'end', 35)], prefix='$', unit=''),
        "S28": KSW("fractional-25-1863", ['E19_033', 'E19_034']),
        "S29": KSW("note-20-1863", ['E19_035', 'E19_036']),
        "S30": KSW("federal-soldiers", ['E19_037', 'E19_038']),
        "S31": KSW("note-5-1862", ['E19_039', 'E19_040']),
        "S32": NC2("note-20-1863", 55, 0, 'WAGES · JULY 1865 · ABOUT · ABOVE PRE-WAR', "C13", [('E19_041', 'Second,', 'at', 0), ('E19_042', 'percent', 'end', 55)], prefix='', unit='%'),
        "S33": NC2("note-50-1862", 79, 0, 'RETAIL PRICES · ABOUT · ABOVE 1860 · WHOLESALE HIGHER STILL', "C13", [('E19_043', 'Retail', 'at', 0), ('E19_043', 'percent', 'end', 79)], prefix='', unit='%'),
        "S34": KSW("note-10-1863", ['E19_044', 'E19_045']),
        "S35": KSW("i-feed-you-all-1875", ['E19_046', 'E19_047']),
        "S36": KSW("note-100-1863", ['E19_048']),
        "S37": KSW("note-1000-1863", ['E19_049']),
        "S38": KSW("gold-cert-100-1863", ['E19_050', 'E19_051']),
        "S39": QC("E19_052", 'received', '"received the same as coin, at their par value"', 'LEGAL TENDER ACT OF 1862'),
        "S40": KSW("treasury-cash-room", ['E19_053']),
        "S41": NC2("note-1000-1863", 102000000, 0, "CUSTOMS RECEIPTS · FY ENDING JUNE 1864 · ABOUT", "C14", [("E19_054", "In", "at", 0), ("E19_054", "million,", "end", 102000000)], prefix="$"),
        "S42": NC2("interest-10-1864", 54000000, 0, "TOTAL INTEREST · ABOUT · NOT ALL COIN", "C15", [("E19_054", "against", "at", 102000000), ("E19_054", "million.", "end", 54000000)], prefix="$"),
        "S43": KSW("interest-10-1864", ['E19_055']),
        "S44": KSW("gold-cert-100-1863", ['E19_056', 'E19_057']),
        "S45": KSW("note-50-1862", ['E19_058']),
        "S46": KSW("federal-soldiers", ['E19_059']),
        "S47": NC2("note-100-1863", 65, 0, 'ABOUT $65 · NEVER PAID BY ONE HAND', "C11", [('E19_060', 'The', 'at', 100), ('E19_060', 'sixty-five', 'end', 65)], prefix='$', unit=''),
        "S48": KSW("note-1-1862", ['E19_061']),
        "S49": KSW("wall-street-1867", ['E19_062']),
        "S50": CHART_GOLD,
        "S51": DP("doc-revised-statutes-legal-tender", 'REVISED STATUTES · LEGAL TENDER'),
        "S52": KSW("treasury-ca1860", ['E19_068']),
        "S53": QC("E19_069", 'no', '"no special fund has ever been actually set apart"', 'TREASURY LETTER · DECEMBER 1867'),
        "S54": KSW("treasury-cash-room", ['E19_070', 'E19_071']),
        "S55": NC2("note-50-1862", 65000000, 0, 'INTEREST-BEARING DEBT · 1860 · ABOUT', "C18", [('E19_072', 'Interest-bearing', 'at', 0), ('E19_072', 'million', 'end', 65000000)], prefix='$', unit=''),
        "S56": NC2("note-1000-1863", 2000000000, 0, 'MORE THAN $2 BILLION · AUGUST 1865 · INTEREST ABOUT $151M A YEAR', "C18", [('E19_073', 'By', 'at', 65000000), ('E19_073', 'billion,', 'end', 2000000000)], prefix='$', unit=''),
        "S57": KSW("gold-cert-100-1863", ['E19_074']),
        "S58": KSW("chase-chief-justice", ['E19_075']),
        "S59": DP("doc-legal-tender-act-1862", 'HEPBURN v. GRISWOLD'),
        "S60": KSW("note-1-1869", ['E19_077', 'E19_078']),
        "S61": PC("strong-justice", 'WILLIAM STRONG', 'MAY 1871 · FIVE TO FOUR'),
        "S62": PC("chase-chief-justice", 'SALMON P. CHASE', 'CHIEF JUSTICE · DISSENTING'),
        "S63": QC("E19_080", 'this', '"this opinion was erroneous"', 'SALMON P. CHASE · DISSENTING, 1871'),
        "S64": QC("E19_081", 'at', '"at the earliest practicable period"', 'PUBLIC CREDIT ACT · MARCH 1869'),
        "S65": NC2("note-20-1863", 356000000, 0, 'OUTSTANDING · FEBRUARY 1868 · DOWN FROM $450M AUTHORISED', "C19", [('E19_082', 'From', 'at', 450000000), ('E19_082', 'million', 'end', 356000000)], prefix='$', unit=''),
        "S66": NC2("note-50-1862", 382000000, 0, 'BACK OUT AFTER THE PANIC OF 1873', "C20", [('E19_083', 'After', 'at', 356000000), ('E19_083', 'million', 'end', 382000000)], prefix='$', unit=''),
        "S67": KSW("greenback-factors-1880", ['E19_084']),
        "S68": NC2("note-1-1878", 346681016, 0, 'CONTRACTION HALTED · 31 MAY 1878 · REDEEMED NOTES PAID OUT AGAIN', "C26", [('E19_085', 'That', 'at', 382000000), ('E19_085', 'million', 'end', 346681016)], prefix='$', unit=''),
        "S69": KSW("note-1-1878", ['E19_086', 'E19_087']),
        "S70": KSW("treasury-ca1860", ['E19_088', 'E19_089']),
        "S71": KSW("refunding-10-1879", ['E19_090']),
        "S72": NC2("gold-cert-100-1863", 92000000, 0, 'BONDS SOLD FOR GOLD · NET PROCEEDS · ABOUT', "C27", [('E19_091', 'About', 'at', 0), ('E19_091', 'million', 'end', 92000000)], prefix='$', unit=''),
        "S73": NC2("note-100-1863", 41000000, 0, 'ACCUMULATED SURPLUS · ABOUT', "C27", [('E19_092', 'About', 'at', 0), ('E19_092', 'million', 'end', 41000000)], prefix='$', unit=''),
        "S74": NC2("note-1000-1863", 133000000, 0, 'EARMARKED · ROUGHLY 40% OF NOTES OUTSTANDING', "C27", [('E19_093', 'Together,', 'at', 92000000), ('E19_093', 'million', 'end', 133000000)], prefix='$', unit=''),
        "S75": NC2("treasury-cash-room", 4000000, 0, 'ONLY ABOUT $4M REDEEMED BY MAY 1879', "C28", [('E19_094', 'And', 'at', 133000000), ('E19_095', 'million', 'end', 4000000)], prefix='$', unit=''),
        "S76": KSW("note-1-1878", ['E19_096', 'E19_097']),
        "S77": CHART_WHOLESALE,
        "S78": NC2("note-100-1863", 2, 0, 'A FIXED DEBT COST ABOUT DOUBLE · IN WHOLESALE GOODS', "C29", [('E19_099', 'therefore', 'at', 1), ('E19_099', 'double,', 'end', 2)], prefix='', unit='×'),
        "S79": KSW("i-feed-you-all-1875", ['E19_100']),
        "S80": KSW("wall-street-1867", ['E19_101', 'E19_102']),
        "S81": KSW("federal-soldiers", ['E19_103', 'E19_104']),
        "S82": KSW("gold-cert-100-1863", ['E19_105', 'E19_106']),
        "S83": KSW("note-1-1862", ['E19_107', 'E19_108']),
        "S84": KSW("note-100-1863", ['E19_109', 'E19_110']),
        "S85": KSW("note-1-1862", ['E19_111']),
        "S86": KSW("note-1-1878", ['E19_112', 'E19_113']),
        "S87": KSW("wall-street-1867", ['E19_114', 'E19_115']),
        "S88": KSW("gold-cert-100-1863", ['E19_116']),
        "S89": KSW("note-5-1862", ['E19_117', 'E19_118']),
        "S90": KSW("note-10-1863", ['E19_119', 'E19_120']),
        "S91": lambda s, e: {"template": "EndCard", "props": {
            "card": {"kicker": "NEXT", "title": "THE VOLCKER SHOCK",
                     "subline": "Another American fight over the value of money.",
                     "reveal": [0.05, 0.16], "out": round(e - s, 3)}}},
    }


def _c(n):
    return (f"E19_{n:03d}", None, None)


def _t(n, idx):
    return (f"E19_{n:03d}", "tok", idx)


DESIGN = [
    ("S1", [_c(1)]),
    ("S2", [_c(2)]),
    ("S3", [_c(3)]),
    ("S4", [_c(4), _c(5)]),
    ("S5", [_c(6)]),
    ("S6", [_c(7)]),
    ("S7", [_c(8), _c(9)]),
    ("S8", [_c(10), _c(11)]),
    ("S9", [_c(12), _c(13)]),
    ("S10", [_c(14)]),
    ("S11", [_c(15)]),
    ("S12", [_c(16), _c(17)]),
    ("S13", [_c(18)]),
    ("S14", [_c(19)]),
    ("S15", [_c(20)]),
    ("S16", [_c(21)]),
    ("S17", [_c(22)]),
    ("S18", [_c(23)]),
    ("S19", [_c(24)]),
    ("S20", [_c(25)]),
    ("S21", [_c(26)]),
    ("S22", [_c(27)]),
    ("S23", [_c(28)]),
    ("S24", [_c(29)]),
    ("S25", [_c(30)]),
    ("S26", [_c(31)]),
    ("S27", [_c(32)]),
    ("S28", [_c(33), _c(34)]),
    ("S29", [_c(35), _c(36)]),
    ("S30", [_c(37), _c(38)]),
    ("S31", [_c(39), _c(40)]),
    ("S32", [_c(41), _c(42)]),
    ("S33", [_c(43)]),
    ("S34", [_c(44), _c(45)]),
    ("S35", [_c(46), _c(47)]),
    ("S36", [_c(48)]),
    ("S37", [_c(49)]),
    ("S38", [_c(50), _c(51)]),
    ("S39", [_c(52)]),
    ("S40", [_c(53)]),
    ("S41", [_t(54, 20)]),
    ("S42", [_t(54, 20)]),
    ("S43", [_c(55)]),
    ("S44", [_c(56), _c(57)]),
    ("S45", [_c(58)]),
    ("S46", [_c(59)]),
    ("S47", [_c(60)]),
    ("S48", [_c(61)]),
    ("S49", [_c(62)]),
    ("S50", [_c(63), _c(64), _c(65)]),
    ("S51", [_c(66), _c(67)]),
    ("S52", [_c(68)]),
    ("S53", [_c(69)]),
    ("S54", [_c(70), _c(71)]),
    ("S55", [_c(72)]),
    ("S56", [_c(73)]),
    ("S57", [_c(74)]),
    ("S58", [_c(75)]),
    ("S59", [_c(76)]),
    ("S60", [_c(77), _c(78)]),
    ("S61", [_c(79)]),
    ("S62", [_t(80, 12)]),
    ("S63", [_t(80, 12)]),
    ("S64", [_c(81)]),
    ("S65", [_c(82)]),
    ("S66", [_c(83)]),
    ("S67", [_c(84)]),
    ("S68", [_c(85)]),
    ("S69", [_c(86), _c(87)]),
    ("S70", [_c(88), _c(89)]),
    ("S71", [_c(90)]),
    ("S72", [_c(91)]),
    ("S73", [_c(92)]),
    ("S74", [_c(93)]),
    ("S75", [_c(94), _c(95)]),
    ("S76", [_c(96), _c(97)]),
    ("S77", [_c(98)]),
    ("S78", [_c(99)]),
    ("S79", [_c(100)]),
    ("S80", [_c(101), _c(102)]),
    ("S81", [_c(103), _c(104)]),
    ("S82", [_c(105), _c(106)]),
    ("S83", [_c(107), _c(108)]),
    ("S84", [_c(109), _c(110)]),
    ("S85", [_c(111)]),
    ("S86", [_c(112), _c(113)]),
    ("S87", [_c(114), _c(115)]),
    ("S88", [_c(116)]),
    ("S89", [_c(117), _c(118)]),
    ("S90", [_c(119), _c(120)]),
    ("S91", []),
]
