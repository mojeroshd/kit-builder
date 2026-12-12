# Episode 20 — Volcker Shock: shot spec. ~82 shots, every asset
# used once. NumberCards count and land on the spoken figure;
# anchors carry the claim id. DocPage caption is the document's
# own name only. Portraits are PhotoCards with name+role.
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
    W_at, W_end = H.W_at, H.W_end

    def KSW(asset, cues, zone="center"):
        def f(s, e):
            r = H.ks_words2(cues, asset, s, e, zone=zone)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def KSEG(asset, cue, i0, i1, zone="center"):
        def f(s, e):
            r = H.ks_words_seg([(cue, i0, i1)], asset, s, e, zone=zone)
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
                dt = spec[5] if len(spec) > 5 else 0.0
                at = (W_at(cue, tok, s, after) if kind == "at"
                      else W_end(cue, tok, s, after))
                anchors.append({"at": round(at + dt, 3), "value": val})
            r = H.nc(asset, value, decimals, label, anchors, s, e,
                     prefix=prefix, unit=unit, template="NumberCard2")
            r["props"]["value"]["claim"] = claim
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def PC(asset, title, subline, out_trim=0.0):
        def f(s, e):
            r = H.pc(asset, title, subline, s, e, title_at=0.05)
            if out_trim:
                r["props"]["card"]["out"] = round(e - s - out_trim, 3)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def QC(text, attribution):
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
                        "band_none": "contact sheet as document evidence; narration quotes no line from this page",
                        "caption": {"text": caption,
                                    "reveal": [round(dur - hold - 0.8, 3),
                                               round(dur - hold, 3)],
                                    "out": round(dur, 3)},
                        "focus": {"x0": round(0.5 - half, 4),
                                  "y0": round(0.5 - half, 4),
                                  "x1": round(0.5 + half, 4),
                                  "y1": round(0.5 + half, 4)}}}
        return f

    return {
        "S1": NC2("present-mortgage", 7.23, 2, '30-YEAR MORTGAGE · DECEMBER 2026', "C01", [('E20_001', 'average', 'at', 0), ('E20_001', 'percent', 'end', 7.23)], unit='%'),
        "S2": KSW("house-1981", ['E20_002']),
        "S2B": PC("fed-gate", 'OCTOBER 1981', 'THE WALL, HIGHER'),
        "S3": NC2("mortgage-house-2", 18.63, 2, '30-YEAR MORTGAGE · WEEK OF 9 OCTOBER 1981', "C10", [('E20_004', 'reached', 'at', 7.23), ('E20_004', 'percent', 'end', 18.63)], unit='%'),
        "S4": NC2("loan-calc", 1559, 0, '$100,000 LOAN · 18.63%', "C11", [('E20_005', 'about', 'at', 0), ('E20_005', 'dollars', 'end', 1559)], prefix='$'),
        "S5": NC2("present-rate", 681, 0, 'SAME LOAN AT 7.23% · ABOUT', "C11", [('E20_006', 'about', 'at', 1559), ('E20_006', 'dollars.', 'end', 681)], prefix='$'),
        "S6": KSW("pressure-fed", ['E20_008']),
        "S7": KSW("central-bank", ['E20_009', 'E20_010']),
        "S8": KSW("builder-frame", ['E20_011', 'E20_012']),
        "S9": KSW("old-borrower", ['E20_013']),
        "S10": KSW("factory-floor", ['E20_014']),
        "S11": DP("carter-volcker", 'SWEARING IN CEREMONY · 6 AUGUST 1979'),
        "S12": NC2("gas-line-1979", 11.8, 1, 'INFLATION · AUGUST 1979 · CPI YEAR OVER YEAR', "C04", [('E20_016', 'running', 'at', 0), ('E20_016', 'percent', 'end', 11.8)], unit='%'),
        "S13": KSW("bank-exterior", ['E20_017']),
        "S14": KSW("fomc-room", ['E20_018']),
        "S15": PC("fed-building", '6 OCTOBER 1979', 'UNSCHEDULED FOMC MEETING'),
        "S16": NC2("congress-law", 12, 0, 'DISCOUNT RATE · 6 OCTOBER 1979', "C06", [('E20_020', 'raised', 'at', 11), ('E20_020', 'percent,', 'end', 12)], unit='%'),
        "S17": QC('"Markets called it the Saturday Night Special."', 'OCTOBER 1979'),
        "S18": KSW("eccles-1", ['E20_023']),
        "S19": KSW("gold-bars-1", ['E20_024', 'E20_025']),
        "S20": KSW("treasury-bill", ['E20_026', 'E20_027']),
        "S21": KSW("lender-desk", ['E20_028']),
        "S21B": KSEG("market-trading", 'E20_029', 0, 22),
        "S21C": KSEG("prime-bank", 'E20_029', 22, 41),
        "S22": KSW("retreat-road", ['E20_030']),
        "S23": NC2("bank-interior-70s", 11.43, 2, 'FEDERAL FUNDS · SEPTEMBER 1979', "C08", [('E20_031', 'averaged', 'at', 0), ('E20_031', 'percent', 'end', 11.43)], unit='%'),
        "S24": NC2("economy-city", 17.61, 2, 'FUNDS · APRIL 1980', "C08", [('E20_032', 'By', 'at', 11.43), ('E20_032', 'one', 'end', 17.61)], unit='%'),
        "S25": PC("carter-portrait", 'JIMMY CARTER', 'PRESIDENT · CREDIT CONTROLS, MARCH 1980'),
        "S26": PC("volcker-hero", 'PAUL VOLCKER', 'FEDERAL RESERVE CHAIRMAN'),
        "S27": NC2("fed-steps", 19.10, 2, 'FEDERAL FUNDS · JUNE 1981 · HIGHEST MONTHLY AVERAGE', "C08", [('E20_036', 'averaged', 'at', 17.61), ('E20_036', 'percent', 'end', 19.10)], unit='%'),
        "S28": NC2("thrift-bank", 20.50, 2, 'PRIME RATE · AUGUST 1981', "C09", [('E20_037', 'averaged', 'at', 0), ('E20_037', 'percent', 'end', 20.50)], unit='%'),
        "S29": NC2("buyer-new-rate", 16.64, 2, 'MORTGAGES · 1981 AVERAGE', "C10", [('E20_038', 'Mortgages', 'at', 0), ('E20_039', 'percent,', 'end', 16.64)], unit='%'),
        "S30": NC2("cpi-groceries", 13.5, 1, 'CPI · 1980 AVERAGE · PEAK 14.8%', "C12", [('E20_040', 'Inflation,', 'at', 0), ('E20_041', 'percent', 'end', 13.5, 10)], unit='%'),
        "S31": NC2("supermarket-70s", 3.2, 1, 'CPI · 1983 ANNUAL AVERAGE', "C12", [('E20_042', 'fall', 'at', 13.5), ('E20_042', 'percent', 'end', 3.2)], unit='%'),
        "S32": KSW("cure-city", ['E20_043', 'E20_044']),
        "S33": KSW("homebuyer-keys", ['E20_045']),
        "S34": NC2("housing-starts", 1062200, 0, 'HOUSING STARTS · 1982 · DOWN FROM 1978', "C16", [('E20_046', 'from', 'at', 2020300), ('E20_046', 'thousand', 'end', 1062200)]),
        "S35": KSW("lumber-2x4", ['E20_047']),
        "S36": KSW("car-lot", ['E20_048']),
        "S37": KSW("tractor-protest", ['E20_049']),
        "S38": KSW("workers-jobs", ['E20_050']),
        "S39": NC2("goods-industry", 90, 0, 'SHARE OF 1982 JOB LOSSES · GOODS PRODUCERS', "C18", [('E20_051', 'held', 'at', 30), ('E20_051', 'percent', 'end', 90, 5)], unit='%'),
        "S40": NC2("auto-plant", 24, 0, 'UNEMPLOYMENT · AUTOS · END OF 1982', "C18", [('E20_052', 'unemployment', 'at', 22), ('E20_052', 'percent', 'end', 24, 5)], unit='%'),
        "S41": NC2("unemployment-line", 10.8, 1, 'UNEMPLOYMENT · NOVEMBER + DECEMBER 1982', "C13", [('E20_053', 'reached', 'at', 0), ('E20_053', 'percent', 'end', 10.8)], unit='%'),
        "S42": NC2("payroll-office", 2.83, 2, 'PAYROLLS FELL · JULY 1981 TO DECEMBER 1982', "C14", [('E20_054', 'by', 'at', 0), ('E20_054', 'thousand', 'end', 2.83)], unit='M'),
        "S43": KSW("nebraska-field", ['E20_055', 'E20_056']),
        "S44": KSW("export-port", ['E20_057']),
        "S45": NC2("farm-field2", 29, 0, 'REAL FARMLAND VALUE · 1980 TO 1984', "C19", [('E20_058', 'average', 'at', 0), ('E20_058', 'percent', 'end', 29)], unit='%'),
        "S46": KSW("farmhouse-old", ['E20_059']),
        "S47": NC2("bank-failure", 68, 0, 'AG BANK FAILURES · 1985', "C19", [('E20_060', 'from', 'at', 7), ('E20_060', 'eighty-four', 'end', 32), ('E20_060', 'sixty-eight', 'end', 68)], unit=''),
        "S48": KSW("farmland-fall", ['E20_061', 'E20_062']),
        "S49": KSW("capitol-congress", ['E20_063', 'E20_064']),
        "S50": PC("congress-hearing", 'THE POLITICAL BILL', 'CONGRESS ACCUSES THE FED'),
        "S51": KSW("capitol-dome2", ['E20_067']),
        "S52": KSW("house-leader", ['E20_068']),
        "S53": KSW("rate-chart-back", ['E20_069']),
        "S54": NC2("unemp-claims", 10.8, 1, 'UNEMPLOYMENT · THE TEST OF THE POLICY', "C13", [('E20_070', 'toward', 'at', 0), ('E20_070', 'percent', 'end', 10.8)], unit='%'),
        "S55": KSW("saver-book", ['E20_071']),
        "S56": QC('"unfair to the small saver"', 'PRESIDENT CARTER · 1979'),
        "S57": KSW("saver-ceiling", ['E20_073']),
        "S58": KSW("capped-saver", ['E20_074']),
        "S59": NC2("bond-cert", 90, 0, 'MONEY MARKET FUNDS · 1980', "C21", [('E20_075', 'from', 'at', 36), ('E20_075', 'eighty,', 'end', 90)], unit=''),
        "S60": KSW("house-wall", ['E20_076']),
        "S61": KSW("house-suburb", ['E20_077', 'E20_078']),
        "S62": KSW("homebuyer-18", ['E20_079']),
        "S63": KSW("bond-buyer", ['E20_080']),
        "S64": NC2("discount-window", 15.32, 2, '10-YEAR TREASURY YIELD · SEPTEMBER 1981', "C22", [('E20_081', 'averaged', 'at', 0), ('E20_081', 'percent', 'end', 15.32)], unit='%'),
        "S65": NC2("treasury-bond", 10.54, 2, '10-YEAR TREASURY YIELD · DECEMBER 1982', "C22", [('E20_082', 'averaged', 'at', 15.32), ('E20_082', 'percent,', 'end', 10.54)], unit='%'),
        "S66": KSW("refinance-desk", ['E20_083']),
        "S67": KSW("cash-bonds", ['E20_084']),
        "S68": KSW("dollar-imports", ['E20_085', 'E20_086']),
        "S69": KSW("ohio-store", ['E20_087']),
        "S70": KSW("ledger-positions", ['E20_088', 'E20_089']),
        "S71": NC2("credibility-fed", 5.1, 1, 'CPI · OCTOBER 1982 · YEAR OVER YEAR', "C25", [('E20_090', 'fallen', 'at', 14.8), ('E20_090', 'percent', 'end', 5.1)], unit='%'),
        "S72": NC2("housing-rebound", 1703000, 0, 'HOUSING STARTS · 1983', "C16", [('E20_091', 'rebounded', 'at', 1062200), ('E20_091', 'thousand', 'end', 1703000)]),
        "S73": PC("reagan-portrait", 'RONALD REAGAN', 'PRESIDENT · REAPPOINTED VOLCKER, JUNE 1983'),
        "S74": KSW("ledger-settle", ['E20_093', 'E20_094']),
        "S75": NC2("modern-house", 18.63, 2, 'NEW HOMEBUYER · 1981', "C10", [('E20_095', 'The', 'at', 0), ('E20_095', 'percent.', 'end', 18.63)], unit='%'),
        "S76": KSW("construction-frame", ['E20_097']),
        "S77": KSW("farmer-land", ['E20_098']),
        "S78": KSW("farm-borrow", ['E20_099']),
        "S79": KSW("saver-passbook", ['E20_100', 'E20_101']),
        "S80": KSW("family-house-old", ['E20_102', 'E20_103']),
        "S81": KSW("saver-market", ['E20_104']),
        "S82": KSW("receipt-ledger", ['E20_105']),
        "S83": KSW("ledger-question", ['E20_106', 'E20_107']),
        "S84": KSW("capitol-west", ['E20_108']),
        "S85": KSEG("farm-land-1", 'E20_109', 0, 22),
        "S85B": KSEG("positions-people", 'E20_109', 22, 40),
        "S86": PC("volcker-painting", 'PAUL VOLCKER', 'FEDERAL RESERVE CHAIRMAN · 1979-1987'),
        "S87": KSW("fed-exterior", ['E20_112']),
        "S87B": PC("hearing-room", 'THE PETRODOLLAR', 'NEXT EPISODE'),
        "S88": lambda s, e: {"template": "EndCard", "props": {
            "card": {"kicker": "NEXT", "title": "THE PETRODOLLAR",
                     "subline": "Another American fight over the value of money.",
                     "reveal": [0.05, 0.16], "out": round(e - s, 3)}}},
    }


def _c(n):
    return (f"E20_{n:03d}", None, None)


def _t(n, idx):
    return (f"E20_{n:03d}", "tok", idx)


DESIGN = [
    ("S1", [_c(1)]), ("S2", [_c(2)]), ("S2B", [_c(3)]), ("S3", [_c(4)]),
    ("S4", [_c(5)]), ("S5", [_c(6), _c(7)]), ("S6", [_c(8)]),
    ("S7", [_c(9), _c(10)]), ("S8", [_c(11), _c(12)]),
    ("S9", [_c(13)]), ("S10", [_c(14)]), ("S11", [_c(15)]),
    ("S12", [_c(16)]), ("S13", [_c(17)]), ("S14", [_c(18)]),
    ("S15", [_c(19)]), ("S16", [_c(20)]), ("S17", [_c(21), _c(22)]),
    ("S18", [_c(23)]), ("S19", [_c(24), _c(25)]),
    ("S20", [_c(26), _c(27)]), ("S21", [_c(28)]), ("S21B", [_t(29, 0)]), ("S21C", [_t(29, 22)]),
    ("S22", [_c(30)]), ("S23", [_c(31)]), ("S24", [_c(32)]),
    ("S25", [_c(33)]), ("S26", [_c(34), _c(35)]),
    ("S27", [_c(36)]), ("S28", [_c(37)]),
    ("S29", [_c(38), _c(39)]), ("S30", [_c(40), _c(41)]),
    ("S31", [_c(42)]), ("S32", [_c(43), _c(44)]),
    ("S33", [_c(45)]), ("S34", [_c(46)]), ("S35", [_c(47)]),
    ("S36", [_c(48)]), ("S37", [_c(49)]), ("S38", [_c(50)]),
    ("S39", [_c(51)]), ("S40", [_c(52)]), ("S41", [_c(53)]),
    ("S42", [_c(54)]), ("S43", [_c(55), _c(56)]),
    ("S44", [_c(57)]), ("S45", [_c(58)]), ("S46", [_c(59)]),
    ("S47", [_c(60)]), ("S48", [_c(61), _c(62)]),
    ("S49", [_c(63), _c(64)]), ("S50", [_c(65), _c(66)]),
    ("S51", [_c(67)]), ("S52", [_c(68)]),
    ("S53", [_c(69)]), ("S54", [_c(70)]), ("S55", [_c(71)]),
    ("S56", [_c(72)]), ("S57", [_c(73)]), ("S58", [_c(74)]),
    ("S59", [_c(75)]), ("S60", [_c(76)]),
    ("S61", [_c(77), _c(78)]), ("S62", [_c(79)]),
    ("S63", [_c(80)]), ("S64", [_c(81)]), ("S65", [_c(82)]),
    ("S66", [_c(83)]), ("S67", [_c(84)]),
    ("S68", [_c(85), _c(86)]), ("S69", [_c(87)]),
    ("S70", [_c(88), _c(89)]), ("S71", [_c(90)]),
    ("S72", [_c(91)]), ("S73", [_c(92)]),
    ("S74", [_c(93), _c(94)]), ("S75", [_c(95), _c(96)]),
    ("S76", [_c(97)]), ("S77", [_c(98)]), ("S78", [_c(99)]),
    ("S79", [_c(100), _c(101)]), ("S80", [_c(102), _c(103)]),
    ("S81", [_c(104)]), ("S82", [_c(105)]),
    ("S83", [_c(106), _c(107)]), ("S84", [_c(108)]),
    ("S85", [_t(109, 0)]), ("S85B", [_t(109, 22)]), ("S86", [_c(110), _c(111)]),
    ("S87", [_c(112)]), ("S87B", [_c(113)]), ("S88", []),
]
