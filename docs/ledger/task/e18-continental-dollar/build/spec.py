# Episode 18 — The Continental Dollar: shot spec (Gate 4).
# Pattern copied from E17's spec.py. Owner lessons designed in:
#  (1) Every NumberCard2 counts with anchors bound to the spoken
#      figure words; hero counts DOWN 200,000,000 -> 5,000,000;
#      no card backing is a portrait (plates clear of faces).
#  (2) Every portrait focal is the measured eye line from
#      build/focals.json; every portrait carries a PhotoCard
#      name label.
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

    def KSEG(asset, slices, zone="center"):
        def f(s, e):
            groups, texts = [], []
            for cue, i0, i1 in slices:
                toks = H.cue_text(cue).split()
                seg = toks[i0:i1]
                texts.append(" ".join(seg))
                g = (" ".join(seg), cue, seg[0])
                if i0 > 0:
                    g = g + (toks[i0 - 1],)
                groups.append(g)
            r = H.ks_groups(" ".join(texts), groups, asset, s, e,
                            zone=zone)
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

    def PC(asset, title, subline):
        def f(s, e):
            r = H.pc(asset, title, subline, s, e, title_at=0.05)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def QC(cue, first_word, text, attribution, att_off=(0.85, 1.45)):
        def f(s, e):
            dur = e - s
            q = W_at(cue, first_word, s)
            qr = [0.05, 0.35]
            ar = [0.2, 0.4]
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
            "reveal": [0.4, 19.0], "out": round(dur, 3),
            "unit": "paper $",
            "points": [
                {"x": 1777.0, "label": "JAN 1777", "value": 1.25,
                 "valueText": "1.25", "claim": "C06"},
                {"x": 1778.0, "label": "JAN 1778", "value": 4,
                 "valueText": "4", "claim": "C06"},
                {"x": 1779.0, "label": "JAN 1779", "value": 8,
                 "valueText": "8", "claim": "C06"},
                {"x": 1779.75, "label": "OCT 1779", "value": 30,
                 "valueText": "30", "claim": "C06"},
                {"x": 1780.0, "label": "JAN 1780", "value": 42.5,
                 "valueText": "42.5", "claim": "C06"}]}}
        return H.chart("AnimatedLineChart", "photo-gold-coins",
                       props,
                       "ONE SILVER DOLLAR — THE PHILADELPHIA PRICE",
                       "BEZANSON · PHILADELPHIA SERIES",
                       s, e)


    return {
        "S1": KSW("photo-independence-hall", ["E18_001"]),
        "S2": NC2("photo-note-1779", 40, 0,
                  "PAPER DOLLARS FOR ONE IN SILVER", "C14",
                  [("E18_002", "The", "at", 0),
                   ("E18_002", "forty", "end", 40)]),
        "S3": PC("photo-madison", "JAMES MADISON",
                 "MARCH 20, 1780"),
        "S4": NC2("photo-note-1776", 5000000, 0,
                  "200,000,000 IN CIRCULATION · THE REAL DEBT",
                  "C15",
                  [("E18_003", "200,000,000", "at", 200000000),
                   ("E18_003", "5,000,000", "end", 5000000)],
                  prefix="$")  # label at count start: plate-lead gate (render run 48647188602),
        "S5": NC2("photo-continental-coin", 97.5, 1,
                  "THE LOSS IN EVERY DOLLAR", "C15",
                  [("E18_004", "at", "at", 0),
                   ("E18_004", "cents", "end", 97.5)],
                  unit="¢"),
        "S6": KSW("photo-door-barred", ["E18_005", "E18_006"]),
        "S7": NC2("photo-archive-bundles", 195000000, 0,
                  "WHO LOST", "C15",
                  [("E18_007", "who", "at", 0),
                   ("E18_007", "other", "end", 195000000)],
                  prefix="$"),
        "S8": KSW("photo-money-chest", ["E18_008"]),
        "S9": KSW("photo-declaration", ["E18_009"]),
        "S10": KSW("photo-market-crowd", ["E18_010"]),
        "S11": KSW("photo-note-back", ["E18_011"]),
        "S12": KSW("photo-quill-ink", ["E18_012"]),
        "S13": NC2("photo-note-1775", 2000000, 0,
                   "BILLS OF CREDIT · JUNE 22, 1775", "C01",
                   [("E18_013", "issued", "at", 0),
                    ("E18_013", "dollars", "end", 2000000)],
                   prefix="$"),
        "S14": KSW("photo-map-colonies", ["E18_014"]),
        "S15": DP("doc-continental-bill", "CONTINENTAL CURRENCY"),
        "S16": KSEG("photo-spanish-dollar", [("E18_015", 23, None)]),
        "S17": PC("photo-adams", "JOHN ADAMS",
                  "JULY 1776"),
        "S18": QC("E18_017", "Continental",
                  "\"The Continental Currency is the great "
                  "Pillar, which Supports our Cause.\"",
                  "JOHN ADAMS · JULY 1776"),
        "S19": KSEG("doc-letter-manuscript", [("E18_017", 16, None)]),
        "S20": KSW("photo-printing-press",
                   ["E18_018", "E18_019"]),
        "S21": KSG("photo-state-house", [
            ("It could only ask the states for money —", "E18_020", "It"),
            ("requisitions, which the states often failed to pay in full.", "E18_020", "requisitions,")],
            text="It could only ask the states for money — requisitions, which the states often failed to pay in full."),
        "S22": KSW("photo-ledger-book", ["E18_021", "E18_022"]),
        "S23": KSG("photo-philadelphia-1776", [
            ("Everything that follows comes from that gap:", "E18_023", "Everything"),
            ("a government that could print the promise, but could not tax to keep it.", "E18_023", "a", "gap:")],
            text="Everything that follows comes from that gap: a government that could print the promise, but could not tax to keep it."),
        "S24": KSW("photo-farm-family", ["E18_024"]),
        "S25": KSW("photo-camp", ["E18_025", "E18_026"]),
        "S26": KSG("photo-print-shop", [
            ("So Congress printed. Six million dollars in 1775.", "E18_027", "So")],
            text="So Congress printed. Six million dollars in 1775."),
        "S27": NC2("photo-bank-counter", 13000000, 0,
                   "1776 · THEN 1777", "C03",
                   [("E18_029", "Nineteen", "at", 19000000),
                    ("E18_030", "million", "end", 13000000)],
                   prefix="$"),
        "S28": NC2("photo-coin-scale", 63000000, 0,
                   "PRINTED THAT YEAR", "C03",
                   [("E18_031", "Sixty-three", "at", 0),
                    ("E18_031", "1778,", "end", 63000000)],
                   prefix="$"),
        "S29": NC2("photo-battle", 77, 0,
                   "OF CONGRESSIONAL SPENDING", "C04",
                   [("E18_032", "In", "at", 0),
                    ("E18_032", "percent", "end", 77)],
                   unit="%"),
        "S30": KSW("photo-river-ferry", ["E18_033"]),
        "S31": KSW("photo-note-1778", ["E18_034"]),
        "S32": KSG("photo-soldier", [
            ("Now follow one of those dollars.", "E18_035", "Now"),
            ("A soldier or a supplier is paid in paper.", "E18_036", "A")],
            text="Now follow one of those dollars. A soldier or a supplier is paid in paper."),
        "S33": KSG("photo-merchant-shop", [
            ("He holds it while prices move.", "E18_037", "He"),
            ("He spends it for less than it bought when he "
             "took it.", "E18_038", "He")],
            text="He holds it while prices move. He spends it "
                 "for less than it bought when he took it."),
        "S34": KSW("photo-harbor-ships", ["E18_039", "E18_040"]),
        "S35": KSW("photo-court-debt", ["E18_041"]),
        "S36": QC("E18_042", "deemed,",
                  "\"deemed, published, and treated as an enemy "
                  "of his country\"",
                  "CONGRESS · JANUARY 1776"),
        "S37": KSEG("photo-philadelphia-market",
                    [("E18_042", 23, None)]),
        "S38": KSW("photo-handshake-deal", ["E18_043", "E18_044"]),
        "S39": KSEG("photo-warship", [("E18_045", 0, 14)]),
        "S40": KSEG("photo-ny-harbor", [("E18_045", 14, 25)]),
        "S41": QC("E18_045", "Persons",
                  "\"any Number of counterfeited "
                  "Congress-Notes, for the Price of the Paper "
                  "per Ream\"",
                  "NEW YORK · APRIL 1777"),
        "S42": KSEG("photo-archive-boxes",
                    [("E18_045", 47, None)]),
        "S43": KSW("photo-street-ny-1780", ["E18_046"]),
        "S44": QC("E18_047", "operated",
                  "\"This operated significantly in "
                  "depreciating the whole mass.\"",
                  "FRANKLIN · LATER"),
        "S45": PC("photo-franklin", "BENJAMIN FRANKLIN",
                  "ONE PRESSURE AMONG SEVERAL"),
        "S46": KSW("photo-bread-shop", ["E18_048", "E18_049"]),
        "S47": KSG("photo-clerk-writing", [
            ("Refusing it could cost the lender his whole debt;",
             "E18_050", "Refusing"),
            ("accepting it cost him the drop in value while it "
             "sat in his hands.", "E18_050", "accepting")]),
        "S48": KSW("photo-winter-camp", ["E18_051"]),
        "S49": KSG("photo-price-board", [
            ("The price of the paper tells the story",
             "E18_052", "The"),
            ("before any vote does.", "E18_052", "before")]),
        "S50": CHART,
        "S51": PC("photo-washington", "GEORGE WASHINGTON",
                  "APRIL 1779"),
        "S52": QC("E18_059", "waggon",
                  "\"scarcely purchase a waggon load of "
                  "provision\"",
                  "WASHINGTON · APRIL 1779"),
        "S53": KSEG("photo-letter-writing",
                    [("E18_059", 19, None)]),
        "S54": QC("E18_060", "wonderful",
                  "\"This Currency as we manage it is a "
                  "wonderful Machine\"",
                  "FRANKLIN · APRIL 1779"),
        "S55": QC("E18_061", "imperceptible",
                  "\"a Kind of imperceptible Tax\"",
                  "FRANKLIN · APRIL 1779"),
        "S56": KSEG("photo-widow", [("E18_062", 0, 10)]),
"S57": KSG("photo-supplier-wagon", [
            ("The signal was not hidden.", "E18_062", "signal")],
            text="The signal was not hidden."),
        "S58": KSW("photo-wagon-load", ["E18_063", "E18_064"]),
        "S59": KSW("photo-farm-field", ["E18_065"]),
        "S60": KSW("photo-seal", ["E18_066"]),
        "S61": NC2("photo-note-1777", 40, 0,
                   "CALLED IN · FORTY FOR ONE", "C14",
                   [("E18_067", "On", "at", 0),
                    ("E18_067", "one,", "end", 40)]),
        "S62": KSW("photo-congress-room", ["E18_068"]),
        "S63": KSG("photo-liberty-bell", [
            ("Hold the two facts together, because the order matters.", "E18_069", "Hold"),
            ("The market had already reached forty-two and a half before the vote;", "E18_070", "The"),
            ("the vote ratified a collapse, it did not start one.", "E18_070", "the", "vote;")],
            text="Hold the two facts together, because the order matters. The market had already reached forty-two and a half before the vote; the vote ratified a collapse, it did not start one."),
        "S64": KSG("photo-flag-1777", [
            ("Historians still disagree about the balance of "
             "causes:", "E18_071", "Historians"),
            ("whether the sheer volume of printing did the "
             "greater damage,", "E18_071", "whether"),
            ("or whether credibility broke when Congress "
             "changed the terms, above all in the 1780 vote.",
             "E18_071", "or", "damage,")]),
        "S65": KSW("photo-tax-office", ["E18_072", "E18_073"]),
        "S66": NC2("photo-fugio-cent", 100, 0,
                   "HUNDRED FOR ONE", "C06",
                   [("E18_074", "After", "at", 40),
                    ("E18_074", "hundred", "at", 100)]),
        "S67": KSG("photo-empty-purse", [
            ("By May 1781 they had ceased to circulate",
             "E18_075", "By"),
            ("as money at all.", "E18_075", "as")]),
        "S68": KSW("photo-church-town", ["E18_076"]),
        "S69": DP("doc-scale-1780",
                  "SCALE OF DEPRECIATION OF CONTINENTAL CURRENCY"),
        "S70": KSW("photo-ledger-book-2", ["E18_078", "E18_079"]),
        "S71": KSW("photo-treasury-1790", ["E18_080"]),
        "S72": NC2("doc-funding-act", 100, 0,
                   "PAPER DOLLARS FOR ONE IN SILVER · 1790",
                   "C18",
                   [("E18_081", "A", "at", 0),
                    ("E18_081", "hundred", "at", 100)]),
        "S73": KSEG("photo-burning-paper",
                    [("E18_082", 0, 29)]),
        "S74": NC2("photo-counterfeit-note", 3, 0,
                   "TURNED IN UNDER THE 1790 TERMS", "C19",
                   [("E18_082", "and", "at", 0, 28),
                    ("E18_082", "total", "end", 3)],
                   unit="%"),
        "S75": NC2("photo-ship-cargo", 63, 0,
                   "ACCOUNTED FOR BY 1797 · SENT IN TO BE "
                   "DESTROYED", "C20",
                   [("E18_083", "sixty-three", "at", 0),
                    ("E18_083", "percent", "end", 63)],
                   unit="%"),
        "S76": PC("photo-hamilton", "ALEXANDER HAMILTON",
                  "1790"),
        "S77": NC2("photo-gold-coins-2", 2000000, 0,
                   "ABOUT $80,000,000 FACE STILL OUTSTANDING",
                   "C21",
                   [("E18_084", "eighty", "at", 80000000),
                    ("E18_084", "about", "end", 2000000, 10)],
                   prefix="$"),
        "S77b": QC("E18_085", "who", "\"So who paid?\"", "THE LEDGER"),
        "S78": KSG("photo-street-crowd", [
            ("The holders paid: everyone who took the paper",
             "E18_086", "The"),
            ("at one value and spent it at a lower one,",
             "E18_086", "at")],
            text="The holders paid: everyone who took the "
                 "paper at one value and spent it at a lower "
                 "one,"),
        "S78b": KSEG("photo-holders-crowd",
                     [("E18_086", 18, None)]),
        "S79": KSW("photo-federal-hall",
                   ["E18_087", "E18_088"]),
        "S80": KSW("map-usa-1783",
                   ["E18_089", "E18_090"]),
        "S81": KSW("doc-newspaper-1777", ["E18_091"]),
        "S82": KSW("photo-note-1779-2",
                   ["E18_092", "E18_093"]),
        "S83": KSW("photo-capitol-later", ["E18_094", "E18_095"]),
        "S84": KSW("photo-convention", ["E18_096", "E18_097"]),
        "S85": KSG("photo-convention-room", [
            ("Before that settlement, on the sixteenth of "
             "August, 1787, the Convention struck the words",
             "E18_098", "Before"),
            ("\"and emit bills\" from Congress's borrowing "
             "power, nine states to two.",
             "E18_098", "emit")]),
        "S86": PC("photo-ellsworth", "OLIVER ELLSWORTH",
                  "\"SHUT AND BAR THE DOOR\""),
        "S88": DP("doc-constitution",
                  "THE CONSTITUTION OF THE UNITED STATES"),
        "S89": KSW("photo-soldier-2", ["E18_100"]),
        "S90": KSW("photo-greenback", ["E18_101"]),
"S91": KSG("photo-independence-hall-2", [
            ("The Continental's lesson was written into the "
             "Constitution itself.", "E18_102", "The"),
            ("Whether it was learned is the next question.",
             "E18_103", "Whether")],
            text="The Continental's lesson was written into "
                 "the Constitution itself. Whether it was "
                 "learned is the next question."),
        "S92": lambda s, e: {"template": "EndCard", "props": {
            "card": {"kicker": "NEXT",
                     "title": "THE GREENBACKS",
                     "subline": "The Civil War currency that "
                                "reopened the door.",
                     "reveal": [0.05, 0.16],
                     "out": round(e - s, 3)}}},
    }


def _c(n):
    return (f"E18_{n:03d}", None, None)


def _t(n, idx):
    return (f"E18_{n:03d}", "tok", idx)


DESIGN = [
    ("S1", [_c(1)]), ("S2", [_c(2)]),
    ("S3", [_t(3, 16)]), ("S4", [_t(3, 16)]),
    ("S5", [_c(4)]), ("S6", [_c(5), _c(6)]),
    ("S7", [_c(7)]), ("S8", [_c(8)]), ("S9", [_c(9)]),
    ("S10", [_c(10)]), ("S11", [_c(11)]), ("S12", [_c(12)]),
    ("S13", [_c(13)]), ("S14", [_c(14)]),
    ("S15", [_t(15, 23)]), ("S16", [_t(15, 23)]),
    ("S17", [_c(16)]),
    ("S18", [_t(17, 16)]), ("S19", [_t(17, 16)]),
    ("S20", [_c(18), _c(19)]), ("S21", [_c(20)]),
    ("S22", [_c(21), _c(22)]), ("S23", [_c(23)]),
    ("S24", [_c(24)]), ("S25", [_c(25), _c(26)]),
    ("S26", [_c(27), _c(28)]), ("S27", [_c(29), _c(30)]),
    ("S28", [_c(31)]), ("S29", [_c(32)]), ("S30", [_c(33)]),
    ("S31", [_c(34)]), ("S32", [_c(35), _c(36)]),
    ("S33", [_c(37), _c(38)]), ("S34", [_c(39), _c(40)]),
    ("S35", [_c(41)]),
    ("S36", [_t(42, 23)]), ("S37", [_t(42, 23)]),
    ("S38", [_c(43), _c(44)]),
    ("S39", [_t(45, 14)]), ("S40", [_t(45, 14), _t(45, 25)]),
    ("S41", [_t(45, 25), _t(45, 47)]), ("S42", [_t(45, 47)]),
    ("S43", [_c(46)]),
    ("S44", [_t(47, 14)]), ("S45", [_t(47, 14)]),
    ("S46", [_c(48), _c(49)]), ("S47", [_c(50)]),
    ("S48", [_c(51)]), ("S49", [_c(52)]),
    ("S50", [_c(53), _c(54), _c(55), _c(56), _c(57), _c(58)]),
    ("S51", [_t(59, 6)]), ("S52", [_t(59, 6), _t(59, 19)]),
    ("S53", [_t(59, 19)]),
    ("S54", [_c(60)]), ("S55", [_c(61)]),
    ("S56", [_t(62, 10)]), ("S57", [_t(62, 10)]),
    ("S58", [_c(63), _c(64)]), ("S59", [_c(65)]), ("S60", [_c(66)]),
    ("S61", [_c(67)]), ("S62", [_c(68)]),
    ("S63", [_c(69), _c(70)]), ("S64", [_c(71)]),
    ("S65", [_c(72), _c(73)]), ("S66", [_c(74)]),
    ("S67", [_c(75)]), ("S68", [_c(76)]), ("S69", [_c(77)]),
    ("S70", [_c(78), _c(79)]), ("S71", [_c(80)]),
    ("S72", [_c(81)]),
    ("S73", [_t(82, 29)]), ("S74", [_t(82, 29)]),
    ("S75", [_c(83)]),
    ("S76", [_t(84, 6)]), ("S77", [_t(84, 6)]),
    ("S77b", [_c(85)]), ("S78", [_t(86, 18)]), ("S78b", [_t(86, 18)]), ("S79", [_c(87), _c(88)]),
    ("S80", [_c(89), _c(90)]), ("S81", [_c(91)]),
    ("S82", [_c(92), _c(93)]), ("S83", [_c(94), _c(95)]),
    ("S84", [_c(96), _c(97)]), ("S85", [_c(98)]),
    ("S86", [_t(99, 15)]),
    ("S88", [_t(99, 15)]),
    ("S89", [_c(100)]), ("S90", [_c(101)]),
    ("S91", [_c(102), _c(103)]), ("S92", []),
]
