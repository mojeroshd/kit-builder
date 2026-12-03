#!/usr/bin/env python3
"""Lab screening shot spec — The Rescue, by the Numbers.

Design: runtime/lab-plan-2026-12-03/design.md §3 (locked). One shot
per narration paragraph; every figure traces to the lab claim table
(packet claim-table.md = design §2). Chart reveal windows follow the
design: [0.04, 0.92] of the shot; titles via the builder's chart()
helper ([0.25, 0.95], the sealed-episode pattern).
"""


def _rev(dur):
    return [round(0.04 * dur, 3), round(0.92 * dur, 3)]


def build_spec(H):
    chart = H.chart
    S = {}

    # LAB_01 — PhotoFull control over the Morgan portrait. Focal =
    # the centre of E11's recorded face box for this asset
    # (0.2276–0.6875, 0.1742–0.5583); caption per the golden pattern.
    def _s01(s, e):
        dur = round(e - s, 3)
        return {"template": "PhotoFull", "asset": "photo-morgan",
                "props": {"focal": {"x": 0.458, "y": 0.366},
                          "caption": {"text": "J. P. MORGAN — 1901",
                                      "reveal": [0.4, 1.2], "out": dur}}}
    S["LAB_01"] = _s01

    # LAB_02 — MoneyFlow: near-equal sources 58.63 vs 58.54 (0.15%
    # apart), 3 sources, derived target total (claim table §2).
    def _s02(s, e):
        dur = round(e - s, 3)
        return chart("MoneyFlow", "doc-book-055",
                     {"flow": {
                         "sources": [
                             {"label": "1894 ISSUE NO. 1", "value": 58.63,
                              "valueText": "$58.6M"},
                             {"label": "1894 ISSUE NO. 2", "value": 58.54,
                              "valueText": "$58.5M"},
                             {"label": "THE CONTRACT'S GOLD", "value": 65.12,
                              "valueText": "$65.1M"}],
                         "target": {"label": "TAKEN IN, 1894–95",
                                    "value": 182.29, "valueText": "$182.3M"},
                         "reveal": _rev(dur), "out": dur}},
                     "THREE OPERATIONS CARRIED THE RESCUE",
                     "U.S. Treasury Annual Report 1895; United States "
                     "Bonds and Currency (1915)",
                     s, e)
    S["LAB_02"] = _s02

    # LAB_03 — DualLineChart: reserve vs the flat 100 fund line;
    # crossing FEB–JUL 1895; peak callout 7.6 above the flat line.
    def _s03(s, e):
        dur = round(e - s, 3)
        labels = ["JUL 1894", "FEB 1895", "JUL 1895", "DEC 1895"]
        reserve = [64.9, 41.3, 107.6, 79.3]
        rtext = ["$64.9M", None, "$107.6M", "$79.3M"]
        fund = [100, 100, 100, 100]
        ftext = ["$100M", None, None, "$100M"]
        return chart("DualLineChart", "doc-ar1895-gold-crop",
                     {"chart": {
                         "series": [
                             {"name": "RESERVE", "points": [
                                 dict({"label": l, "value": v},
                                      **({"valueText": t} if t else {}))
                                 for l, v, t in zip(labels, reserve, rtext)]},
                             {"name": "FULL FUND", "points": [
                                 dict({"label": l, "value": v},
                                      **({"valueText": t} if t else {}))
                                 for l, v, t in zip(labels, fund, ftext)]}],
                         "reveal": _rev(dur), "out": dur}},
                     "THE RESERVE AGAINST ITS OWN FUND",
                     "Treasury Annual Report 1895; President "
                     "Cleveland's messages",
                     s, e)
    S["LAB_03"] = _s03

    # LAB_04 — TimelineChart: overlapping spans, two events starting
    # the same month, milestone on the axis's final month.
    def _s04(s, e):
        dur = round(e - s, 3)
        return chart("TimelineChart", "photo-treasury-bldg",
                     {"chart": {
                         "axis": {"from": "1894-07", "to": "1896-01"},
                         "events": [
                             {"label": "THE DRAIN", "from": "1894-07",
                              "to": "1895-02"},
                             {"label": "THE CONTRACT", "from": "1895-02",
                              "to": "1895-06"},
                             {"label": "THE ACCOUNT OPEN", "from": "1895-02",
                              "to": "1895-09"},
                             {"label": "THE RELAPSE", "from": "1895-07",
                              "to": "1895-12"}],
                         "milestones": [
                             {"at": "1894-07", "label": "RESERVE: $64.9M"},
                             {"at": "1895-02", "label": "CONTRACT SIGNED"},
                             {"at": "1895-06", "label": "LAST GOLD IN"},
                             {"at": "1896-01", "label": "PUBLIC ISSUE"}],
                         "reveal": _rev(dur), "out": dur}},
                     "EIGHTEEN MONTHS OF THE RESCUE",
                     "House Report 53-1824; Treasury Annual Report "
                     "1895; the syndicate's own book",
                     s, e)
    S["LAB_04"] = _s04

    # LAB_05 — ShareDonut: two equal adjacent segments (12/12),
    # highlight on one of them; smallest segment 6 of 45.
    def _s05(s, e):
        dur = round(e - s, 3)
        return chart("ShareDonut", "doc-plan-board",
                     {"chart": {
                         "segments": [
                             {"label": "EX OFFICIO", "value": 6,
                              "valueText": "6"},
                             {"label": "BRANCH-ELECTED", "value": 15,
                              "valueText": "15"},
                             {"label": "SHARE-WEIGHTED", "value": 12,
                              "valueText": "12"},
                             {"label": "CO-OPTED", "value": 12,
                              "valueText": "12"}],
                         "total": {"label": "THE FULL BOARD", "value": 45,
                                   "valueText": "45"},
                         "highlight": "SHARE-WEIGHTED",
                         "reveal": _rev(dur), "out": dur}},
                     "FORTY-FIVE SEATS, FOUR MASTERS",
                     "The Aldrich Plan, revised edition, §§14–17",
                     s, e)
    S["LAB_05"] = _s05

    # LAB_06 — UnitGrid: non-100 total (25), highlighted 5 = 20%.
    def _s06(s, e):
        dur = round(e - s, 3)
        return chart("UnitGrid", "doc-plan-capital",
                     {"chart": {"total": 25, "highlighted": 5,
                                "countText": "5 OF 25",
                                "reveal": _rev(dur), "out": dur},
                      "caption": {
                          "text": "FIVE OF EVERY TWENTY-FIVE SQUARES — "
                                  "ONE FIFTH OF ITS OWN CAPITAL",
                          "reveal": [round(0.24 * dur, 3),
                                     round(0.34 * dur, 3)],
                          "out": dur}},
                     "ONE FIFTH OF EVERY BANK",
                     "The Aldrich Plan, revised edition, §§1–3",
                     s, e)
    S["LAB_06"] = _s06

    # LAB_07 — SlopeChart over the Wilson portrait (a face behind
    # the chart). Endpoint-collision probes: P1 DIVIDEND and
    # SUBSCRIPTION end together at 6 near the axis minimum;
    # P2 SURPLUS CAP and GOLD RESERVE end together at 40 mid-range.
    def _s07(s, e):
        dur = round(e - s, 3)
        return chart("SlopeChart", "photo-wilson",
                     {"chart": {
                         "beforeLabel": "ALDRICH 1911",
                         "afterLabel": "ACT OF 1913",
                         "lines": [
                             {"label": "DIVIDEND", "before": 4,
                              "beforeText": "4%", "after": 6,
                              "afterText": "6%"},
                             {"label": "SUBSCRIPTION", "before": 20,
                              "beforeText": "20%", "after": 6,
                              "afterText": "6%"},
                             {"label": "SURPLUS CAP", "before": 20,
                              "beforeText": "20%", "after": 40,
                              "afterText": "40%"},
                             {"label": "GOLD RESERVE", "before": 50,
                              "beforeText": "50%", "after": 40,
                              "afterText": "40%"}],
                         "highlight": "SUBSCRIPTION",
                         "reveal": _rev(dur), "out": dur}},
                     "THE PLAN, THEN THE ACT",
                     "The Aldrich Plan (1911); the Federal Reserve "
                     "Act (1913)",
                     s, e)
    S["LAB_07"] = _s07

    # LAB_08 — TimeBreakdown: a segment that goes to zero
    # (BANK-ELECTED 27→0); side totals 45 vs 7.
    def _s08(s, e):
        dur = round(e - s, 3)
        return chart("TimeBreakdown", "doc-fedact-board",
                     {"chart": {
                         "beforeLabel": "1911", "afterLabel": "1913",
                         "beforeTotal": 45, "afterTotal": 7,
                         "segments": [
                             {"label": "GOVERNMENT", "before": 6,
                              "beforeText": "6", "after": 2,
                              "afterText": "2"},
                             {"label": "BANK-ELECTED", "before": 27,
                              "beforeText": "27", "after": 0,
                              "afterText": "0"},
                             {"label": "OUTSIDERS", "before": 12,
                              "beforeText": "12", "after": 5,
                              "afterText": "5"}],
                         "reveal": _rev(dur), "out": dur}},
                     "WHO HELD THE SEATS",
                     "The Aldrich Plan, §§14–17; the Federal Reserve "
                     "Act, §10",
                     s, e)
    S["LAB_08"] = _s08

    # LAB_09 — WaterfallChart: one-step bridge; the −2000 step is
    # larger than the 805.51 total; mixed $B/$M display scales.
    def _s09(s, e):
        dur = round(e - s, 3)
        return chart("WaterfallChart", "photo-gold-escort",
                     {"chart": {
                         "start": {"label": "THE WRITE-UP", "value": 2805.51,
                                   "valueText": "$2.81B"},
                         "steps": [
                             {"label": "TO THE FUND", "value": -2000,
                              "valueText": "-$2.00B"}],
                         "total": {"label": "GENERAL FUND", "value": 805.51,
                                   "valueText": "$805.5M"},
                         "reveal": _rev(dur), "out": dur}},
                     "THE PAPER PROFIT, SPLIT",
                     "FRBNY Twentieth Annual Report (1934); White "
                     "House statement on Proclamation 2072",
                     s, e)
    S["LAB_09"] = _s09

    # LAB_10 — EndCard (silent), the E13 sealed shape; the
    # next-episode line is the real E14 (design §3).
    S["LAB_10"] = lambda s, e: {
        "template": "EndCard", "asset": None,
        "props": {"card": {"kicker": "NEXT",
                           "title": "THE PANIC OF 1893",
                           "subline": "America's gold reserve "
                                      "runs dry.",
                           "reveal": [0.05, 0.16], "out": round(e - s, 3)}}}
    return S


# shot key -> [(cue, mode, split_word)]; each lab shot covers its
# paragraph's sentences in full (builder semantics, E13 pattern).
DESIGN = [
    ("LAB_01", [("LAB_001", None, None), ("LAB_002", None, None),
                ("LAB_003", None, None)]),
    ("LAB_02", [("LAB_004", None, None), ("LAB_005", None, None),
                ("LAB_006", None, None)]),
    ("LAB_03", [("LAB_007", None, None), ("LAB_008", None, None),
                ("LAB_009", None, None), ("LAB_010", None, None),
                ("LAB_011", None, None)]),
    ("LAB_04", [("LAB_012", None, None), ("LAB_013", None, None),
                ("LAB_014", None, None), ("LAB_015", None, None)]),
    ("LAB_05", [("LAB_016", None, None), ("LAB_017", None, None),
                ("LAB_018", None, None), ("LAB_019", None, None),
                ("LAB_020", None, None), ("LAB_021", None, None)]),
    ("LAB_06", [("LAB_022", None, None), ("LAB_023", None, None),
                ("LAB_024", None, None), ("LAB_025", None, None)]),
    ("LAB_07", [("LAB_026", None, None), ("LAB_027", None, None),
                ("LAB_028", None, None), ("LAB_029", None, None)]),
    ("LAB_08", [("LAB_030", None, None), ("LAB_031", None, None),
                ("LAB_032", None, None)]),
    ("LAB_09", [("LAB_033", None, None), ("LAB_034", None, None),
                ("LAB_035", None, None), ("LAB_036", None, None),
                ("LAB_037", None, None)]),
    ("LAB_10", []),
]
