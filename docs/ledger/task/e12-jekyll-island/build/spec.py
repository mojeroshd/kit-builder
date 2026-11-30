#!/usr/bin/env python3
"""E12 shot spec — Jekyll Island 1910 and the Aldrich Plan.

Design notes:
- Quotes: the X7 plan allows exactly ONE verbatim quotation in the
  episode — Vanderlip's "that bill would have no chance whatever of
  passage by Congress" (E12_042). It is carried by the single
  QuoteCard at S42 over the second Bain portrait; the card lands
  as the narrator introduces it (see the S42 note for the D6
  hold arithmetic). The quote is an exact-case
  substring of the locked sentence, so no fidelity adjudication
  is needed. No other shot renders quotation marks around
  narration text.
- Heroes (D1): S3 (the plan's own title page), S35 (the
  45-director count over the plan's organization page), the
  Ledger section's comparison pages and cards (S55–S61).
- DocPage moves never repeat adjacently across the episode's 31
  DocPages: push-in, pan-v, pull-out, pan-zoom, then the cycle
  push-in, pull-out, pan-v, pan-zoom repeated (assigned in shot
  order in build_spec below).
- Three letterpress passage pages (the 1912 platform, Forbes
  1916, Stephenson 1930) ship as framed page regions with
  BAND_NONE_PASSAGE: the frozen line measurer merges their rows,
  so no derived band can be grounded (lab F-MEASURE-1 precedent,
  same as E11's two passage pages).
- photo-fed-signing (S63) is Wilson signing the San Diego
  Exposition bill — no photograph of the Federal Reserve Act
  signing exists. It carries NO caption, so nothing on screen
  claims it is the Act signing (Gate 1 fallback, recorded in the
  pool record).
- photo-newspapers (S17) is the archive the Commission's total
  spend is absent from; photo-subtreasury-crop (S8) is a tighter
  crop of S7's photograph — distinct pool assets, each used once
  (the E11 crop precedent).
- Every asset is used exactly once (builder asserts).
"""

FOCAL = {
    "photo-aldrich": {"x": 0.52, "y": 0.30},
    "photo-vanderlip": {"x": 0.50, "y": 0.32},
    "photo-vanderlip-crop": {"x": 0.50, "y": 0.35},
    "photo-warburg": {"x": 0.50, "y": 0.30},
    "photo-owen": {"x": 0.42, "y": 0.30},
    "photo-glass-trim": {"x": 0.45, "y": 0.42},
    "photo-wilson": {"x": 0.50, "y": 0.32},
    "photo-railcar": {"x": 0.50, "y": 0.55},
    "photo-ny-1907": {"x": 0.55, "y": 0.45},
    "photo-first-bank-portico": {"x": 0.42, "y": 0.45},
    "photo-subtreasury": {"x": 0.47, "y": 0.55},
    "photo-subtreasury-crop": {"x": 0.45, "y": 0.45},
    "photo-treasury-bldg": {"x": 0.55, "y": 0.50},
    "photo-jekyll-club": {"x": 0.30, "y": 0.55},
    "photo-jekyll-night": {"x": 0.35, "y": 0.35},
    "photo-jekyll-day": {"x": 0.50, "y": 0.45},
    "photo-jekyll-porch": {"x": 0.50, "y": 0.45},
    "photo-jekyll-ferry": {"x": 0.50, "y": 0.35},
    "photo-bank-bldg": {"x": 0.50, "y": 0.50},
    "photo-natbank-note": {"x": 0.20, "y": 0.21},
    "photo-gold-vault": {"x": 0.45, "y": 0.45},
    "photo-senate": {"x": 0.35, "y": 0.45},
    "photo-capitol-band": {"x": 0.49, "y": 0.42},
    "photo-capitol-night": {"x": 0.53, "y": 0.38},
    "photo-capitol-1913": {"x": 0.50, "y": 0.35},
    "photo-capitol-1913-crop": {"x": 0.50, "y": 0.45},
    "photo-eccles": {"x": 0.48, "y": 0.35},
    "photo-fed-signing": {"x": 0.62, "y": 0.43},
    "photo-double-eagle": {"x": 0.25, "y": 0.50},
    "photo-newspapers": {"x": 0.50, "y": 0.50},
    "photo-books": {"x": 0.30, "y": 0.50},
    "photo-ledger-page": {"x": 0.30, "y": 0.45},
    "photo-puck-cartoon": {"x": 0.42, "y": 0.40},
    "map-reserve-pyramid": {"x": 0.50, "y": 0.45},
    "map-districts": {"x": 0.50, "y": 0.45},
    "map-fed-districts": {"x": 0.50, "y": 0.45},
}
PAGE_FOCAL = {"x": 0.50, "y": 0.40}


def focal_for(asset):
    return FOCAL.get(asset, PAGE_FOCAL)


def docpage(asset, caption, start, end, band_none=None,
            zoom=1.7, camera_move="push-in", cap_reveal=None,
            focus_center=None, focus_size=None):
    dur = round(end - start, 3)
    props = {"camera_move": camera_move}
    if caption:
        cap_words = len(caption.split())
        need = max(1.2, cap_words / 2.5)
        cap_end = round(dur - need - 0.15, 3)
        if cap_reveal is None:
            cap_reveal = [round(cap_end - 0.8, 3), cap_end]
        props["caption"] = {"text": caption, "reveal": cap_reveal, "out": dur}
    w = round(focus_size if focus_size is not None else 1.0 / zoom, 4)
    cx, cy = focus_center if focus_center is not None else (0.5, 0.5)
    props["focus"] = {"x0": round(cx - w / 2, 4), "y0": round(cy - w / 2, 4),
                      "x1": round(cx + w / 2, 4), "y1": round(cy + w / 2, 4)}
    out = {"template": "DocPage", "asset": asset, "props": props}
    if band_none:
        out["props_extra_band_none"] = band_none
    return out


# The spoken passages on the three letterpress pages (the 1912
# platform plank, Forbes's narrative, Stephenson's chapter
# opening) are carried by FRAMED PAGE REGIONS, not derived bands:
# the frozen line measurer merges these scans' rows into
# multi-line blocks, so no passage naming can be grounded and any
# band record would fail the validator's re-derivation. The lab
# hit the same wall (F-MEASURE-1) and shipped the page unbanded
# with the reason recorded (E11's two passage pages likewise).
BAND_NONE_PASSAGE = (
    "the spoken passage is carried by this framed page region "
    "itself; the frozen line measurer merges this letterpress "
    "scan's rows, so no derived band can be grounded "
    "(lab F-MEASURE-1 precedent)")


def build_spec(H):
    ks_words, ks_words2, ks_groups = H.ks_words, H.ks_words2, H.ks_groups
    ks_words_seg = H.ks_words_seg
    nc, qc, chart = H.nc, H.qc, H.chart
    A, W_at, W_end = H.anchors_for, H.W_at, H.W_end

    def KSW(cues, asset, zone="center"):
        def f(s, e):
            b = (ks_words(cues[0], asset, s, e, zone) if len(cues) == 1
                 else ks_words2(cues, asset, s, e, zone))
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def NCF(fn):
        def f(s, e):
            b = fn(s, e)
            if "focal" not in b["props"]:
                b["props"]["focal"] = PAGE_FOCAL
            return b
        return f

    def PC(asset, title, subline):
        def f(s, e):
            b = H.pc(asset, title, subline, s, e)
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def DP(asset, caption, band_none=None, zoom=None, move="push-in",
           focus_center=None, focus_size=None):
        # Pan moves travel across the focus region at a zoom the
        # frozen layout caps at 2.0; at the default 1.7 framing the
        # region is not larger than the framed window on the pan
        # axis and the layout refuses the shot (E12_14, first stills
        # run). The wider 1.3 framing is the E11-proven pan recipe
        # (its pan-v pages ran focus_h 0.8).
        if zoom is None:
            zoom = 1.3 if move in ("pan-v", "pan-zoom") else 1.7
        def f(s, e):
            return docpage(asset, caption, s, e, band_none=band_none,
                           zoom=zoom, camera_move=move,
                           focus_center=focus_center,
                           focus_size=focus_size)
        return f

    def PF(asset):
        def f(s, e):
            b = H.pf(asset)
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def MS(asset):
        def f(s, e):
            return {"template": "MapShot", "asset": asset,
                    "props": {"focal": focal_for(asset)}}
        return f

    S = {}
    # ---- Exhibit ----
    S["S1"] = PF("photo-railcar")
    S["S2"] = PF("photo-jekyll-club")
    # S3: the plan document itself, no caption, push-in (DocPage
    # move 1 of 31).
    S["S3"] = DP("doc-plan-title", None, move="push-in")
    S["S4"] = KSW(["E12_004"], "photo-ledger-page")
    # ---- Question ----
    S["S5"] = PF("photo-ny-1907")
    S["S6"] = PF("photo-first-bank-portico")
    S["S7"] = PF("photo-subtreasury")
    S["S8"] = PF("photo-subtreasury-crop")
    S["S9"] = PF("photo-jekyll-night")
    # ---- Rules ----
    S["S10"] = PF("photo-bank-bldg")
    S["S11"] = KSW(["E12_011"], "photo-natbank-note")
    S["S12"] = MS("map-reserve-pyramid")
    S["S13"] = PF("photo-gold-vault")
    S["S14"] = DP("doc-av-act", "ALDRICH-VREELAND ACT · 1908",
                  move="pan-v")
    S["S15"] = PC("photo-aldrich", "NELSON W. ALDRICH",
                  "CHAIRMAN · NATIONAL MONETARY COMMISSION")
    S["S16"] = DP("doc-av-sum", "A SUM SUFFICIENT · §16",
                  move="pull-out")
    S["S17"] = PF("photo-newspapers")
    # ---- Machine ----
    S["S18"] = DP("doc-plan-jan", "THE OUTLINE · JANUARY 1911",
                  move="pan-zoom")
    S["S19"] = DP("doc-plan-outline2", "THE REVISION · OCTOBER 1911",
                  move="push-in")
    S["S20"] = DP("doc-plan-outline", "RESERVE ASSOCIATION OF AMERICA",
                  move="pull-out")
    S["S21"] = DP("doc-plan-deposits", None, move="pan-v")
    S["S22"] = DP("doc-plan-capital", "CAPITAL AND MEMBERSHIP",
                  move="pan-zoom")
    S["S23"] = DP("doc-plan-membership", None, move="push-in")
    S["S24"] = DP("doc-plan-shares", None, move="pull-out")
    S["S25"] = MS("map-districts")
    S["S26"] = DP("doc-plan-rediscount", None, move="pan-v")
    S["S27"] = DP("doc-plan-rate", None, move="pan-zoom")
    S["S28"] = DP("doc-plan-notes", None, move="push-in")
    S["S29"] = DP("doc-plan-cover", None, move="pull-out")
    S["S30"] = DP("doc-plan-reserve", None, move="pan-v")
    S["S31"] = DP("doc-plan-reserve-tax", None, move="pan-zoom")

    def _s32(s, e):
        dur = round(e - s, 3)
        return chart("BarChart", "doc-plan-cover-tax",
                     {"chart": {"bars": [
                         {"label": "UP TO $900M", "value": 0,
                          "valueText": "0%"},
                         {"label": "$900M – $1.2B", "value": 1.5,
                          "valueText": "1.5%"},
                         {"label": "BEYOND $1.2B", "value": 5,
                          "valueText": "5%"}],
                         "reveal": [0.4, round(dur * 0.7, 3)], "out": dur}},
                     "THE NOTE TAX", "THE ALDRICH PLAN · §69", s, e)
    S["S32"] = _s32
    S["S33"] = PF("photo-jekyll-day")
    S["S34"] = PF("photo-capitol-night")
    # S35: hero count — the board's 45 directors over the plan's
    # organization page. The count lands ON the spoken number
    # (final_onset): the sentence's only trailing word is
    # "directors", so an end-anchored count would hold the final
    # value 1.30 s < the 1.60 s floor.
    S["S35"] = NCF(lambda s, e: nc(
        "doc-plan-board", 45, 0, "DIRECTORS OF THE ASSOCIATION",
        A("E12_035", "Count", "forty-five", 0, 45, s,
          final_onset=True), s, e,
        kicker="THE BOARD"))
    S["S36"] = KSW(["E12_036"], "doc-plan-governor")
    S["S37"] = DP("doc-plan-archive-branch", "BRANCH BOARDS",
                  move="push-in")
    S["S38"] = DP("doc-plan-archive-vote", None, move="pull-out")
    # S39: the sentence runs to the cue's last instant (its final
    # word's onset is 0.14 s before the span end), so word-by-word
    # reveal cannot satisfy the static-first tail rule; the
    # statement is carried as three timed clause groups instead
    # (the E11 S7 groups pattern).
    def _s39(s, e):
        text = ("Twelve more were chosen by those twenty-seven, "
                "to speak for industry, commerce, and agriculture; "
                "they could not be bank officers, but the bankers' "
                "directors picked them.")
        groups = [("Twelve more were chosen by those twenty-seven,",
                   "E12_039", "Twelve"),
                  ("to speak for industry, commerce, and agriculture;",
                   "E12_039", "to"),
                  ("they could not be bank officers, but the bankers' "
                   "directors picked them.", "E12_039", "they")]
        b = ks_groups(text, groups, "doc-plan-archive", s, e)
        b["props"]["focal"] = focal_for("doc-plan-archive")
        return b
    S["S39"] = _s39
    S["S40"] = DP("doc-plan-governor-exec", None, move="pan-v")
    # ---- Warning ----
    S["S41"] = PC("photo-vanderlip", "FRANK A. VANDERLIP",
                  "PRESIDENT · NATIONAL CITY BANK")
    # S42: the episode's only QuoteCard — Vanderlip's sentence
    # over the second Bain portrait. The D6 holds (quote >= 4.40 s,
    # attribution >= 2.40 s) cannot fit a reveal that completes
    # after the spoken word inside this 6.64 s shot, so the card
    # lands as the narrator says "he wrote:" — the quote completes
    # 0.55 s before its first spoken word and holds while the
    # voice reads it; the attribution follows during the reading.
    def _s42(s, e):
        dur = round(e - s, 3)
        onset = W_at("E12_042", "that", s)
        return {"template": "QuoteCard",
                "asset": "photo-vanderlip-crop",
                "props": {
                    "quote": {"text": "that bill would have no chance "
                                      "whatever of passage by Congress",
                              "reveal": [round(onset - 1.75, 3),
                                         round(onset - 0.55, 3)],
                              "out": dur},
                    "attribution": {"text": "FRANK A. VANDERLIP · "
                                            "WRITING IN 1935",
                                    "reveal": [round(onset + 0.85, 3),
                                               round(onset + 1.45, 3)],
                                    "out": dur},
                    "focal": focal_for("photo-vanderlip-crop")}}
    S["S42"] = _s42
    S["S43"] = PF("photo-jekyll-ferry")
    # ---- Break ----
    S["S44"] = PF("photo-capitol-band")
    S["S45"] = DP("doc-plan-jan2", "NATIONAL MONETARY COMMISSION",
                  move="pan-zoom")
    S["S46"] = PF("photo-senate")
    S["S47"] = DP("doc-plan-capital-head",
                  "THE NATIONAL RESERVE ASSOCIATION", move="push-in")
    S["S48"] = DP("doc-platform-1912", "DEMOCRATIC PLATFORM · 1912",
                  band_none=BAND_NONE_PASSAGE, move="pull-out")
    S["S49"] = PC("photo-wilson", "WOODROW WILSON",
                  "PRESIDENT OF THE UNITED STATES")
    S["S50"] = DP("doc-plan-final", None, move="pan-v")
    S["S51"] = PF("photo-jekyll-porch")
    S["S52"] = PC("photo-owen", "ROBERT L. OWEN",
                  "SENATOR FROM OKLAHOMA")
    S["S53"] = PC("photo-warburg", "PAUL M. WARBURG",
                  "THE THEORIST FROM THE ISLAND")
    S["S54"] = PC("photo-glass-trim", "CARTER GLASS",
                  "CONGRESSMAN FROM VIRGINIA")
    # ---- Ledger ----
    S["S55"] = KSW(["E12_058", "E12_059"], "doc-plan-ledger")
    S["S56"] = KSW(["E12_060"], "doc-plan-ledger-crop")
    S["S57"] = NCF(lambda s, e: nc(
        "doc-plan-dividend", 5, 0, "THE DIVIDEND CAP",
        A("E12_061", "four", "five", 4, 5, s), s, e,
        kicker="AFTER THE CAP — EVERY DOLLAR TO THE GOVERNMENT",
        unit="%"))
    S["S58"] = PF("photo-capitol-1913-crop")
    S["S59"] = KSW(["E12_064", "E12_065"], "doc-plan-ledger-crop2")
    S["S60"] = DP("doc-plan-notes2", None, move="pan-zoom")
    S["S61"] = KSW(["E12_067", "E12_068", "E12_069", "E12_070"],
                   "doc-plan-ledger-crop3")
    # ---- Ledger (the law's) ----
    S["S62"] = PF("photo-eccles")
    # S63: NO caption — the signing-era fallback photograph must
    # not be captioned as the Act signing (see header note).
    S["S63"] = PF("photo-fed-signing")
    S["S64"] = MS("map-fed-districts")

    def _s65(s, e):
        dur = round(e - s, 3)
        return chart("BarChart", "doc-fedact-shares",
                     {"chart": {"bars": [
                         {"label": "THE PLAN", "value": 20,
                          "valueText": "20%"},
                         {"label": "THE ACT",
                          "value": 6, "valueText": "6%"}],
                         "reveal": [0.4, round(dur * 0.7, 3)], "out": dur}},
                     "THE SUBSCRIPTION",
                     "ALDRICH PLAN §2 · FEDERAL RESERVE ACT §5", s, e)
    S["S65"] = _s65
    S["S66"] = DP("doc-fedact-dividend", None, move="push-in")
    S["S67"] = DP("doc-fedact-board", None, move="pull-out")

    def _s68(s, e):
        dur = round(e - s, 3)
        return chart("BarChart", "doc-plan-reserve-crop",
                     {"chart": {"bars": [
                         {"label": "PLAN · ALL",
                          "value": 50, "valueText": "50%"},
                         {"label": "ACT · DEPOSITS",
                          "value": 35, "valueText": "35%"},
                         {"label": "ACT · NOTES",
                          "value": 40, "valueText": "40%"}],
                         "reveal": [0.4, round(dur * 0.7, 3)], "out": dur}},
                     "THE RESERVES",
                     "ALDRICH PLAN §55 · FEDERAL RESERVE ACT", s, e)
    S["S68"] = _s68
    S["S69"] = DP("doc-fedact-notes", None, move="pan-v")
    # ---- Echo ----
    S["S70"] = KSW(["E12_079", "E12_080"], "photo-books")
    S["S71"] = DP("doc-plan-functions", "THE PLAN · ORGANIZATION",
                  move="pan-zoom")
    S["S72"] = DP("doc-forbes-1916", "LESLIE'S WEEKLY · 1916",
                  band_none=BAND_NONE_PASSAGE, move="push-in")
    S["S73"] = DP("doc-stephenson", "THE AUTHORIZED BIOGRAPHY · 1930",
                  band_none=BAND_NONE_PASSAGE, move="pull-out")
    S["S74"] = PF("photo-puck-cartoon")
    S["S75"] = DP("doc-forbes-head", None, move="push-in")  # pan-v is
    # geometrically impossible on this wide, short headline crop:
    # region height x the width-capped pan zoom is ~707px < the
    # 1080 frame at any focus (layout check, 2026-11-30 probe).
    S["S76"] = PF("photo-capitol-1913")
    S["S77"] = PF("photo-double-eagle")
    S["S78"] = PF("photo-treasury-bldg")
    S["S79"] = lambda s, e: {
        "template": "EndCard", "asset": None,
        "props": {"card": {"kicker": "NEXT",
                           "title": "THE GOLD ORDER",
                           "subline": "The government takes America's "
                                      "gold — at a price it set itself.",
                           "reveal": [0.05, 0.16], "out": round(e - s, 3)}}}
    return S


# shot key -> [(cue, mode, split_word)]; consecutive shots split a
# cue at the ASR onset of the boundary word (builder semantics).
DESIGN = [
    ("S1", [("E12_001", None, None)]),
    ("S2", [("E12_002", None, None)]),
    ("S3", [("E12_003", None, None)]),
    ("S4", [("E12_004", None, None)]),
    ("S5", [("E12_005", None, None)]),
    ("S6", [("E12_006", None, None)]),
    ("S7", [("E12_007", None, None)]),
    ("S8", [("E12_008", None, None)]),
    ("S9", [("E12_009", None, None)]),
    ("S10", [("E12_010", None, None)]),
    ("S11", [("E12_011", None, None)]),
    ("S12", [("E12_012", None, None)]),
    ("S13", [("E12_013", None, None)]),
    ("S14", [("E12_014", None, None)]),
    ("S15", [("E12_015", None, None)]),
    ("S16", [("E12_016", None, None)]),
    ("S17", [("E12_017", None, None), ("E12_018", None, None)]),
    ("S18", [("E12_019", None, None)]),
    ("S19", [("E12_019", None, "revised")]),
    ("S20", [("E12_020", None, None)]),
    ("S21", [("E12_021", None, None)]),
    ("S22", [("E12_022", None, None)]),
    ("S23", [("E12_022", None, "revision")]),
    ("S24", [("E12_023", None, None)]),
    ("S25", [("E12_024", None, None)]),
    ("S26", [("E12_025", None, None)]),
    ("S27", [("E12_026", None, None)]),
    ("S28", [("E12_027", None, None)]),
    ("S29", [("E12_028", None, None), ("E12_029", None, None)]),
    ("S30", [("E12_030", None, None)]),
    ("S31", [("E12_031", None, None)]),
    ("S32", [("E12_032", None, None)]),
    ("S33", [("E12_033", None, None)]),
    ("S34", [("E12_034", None, None)]),
    ("S35", [("E12_035", None, None)]),
    ("S36", [("E12_036", None, None)]),
    ("S37", [("E12_037", None, None)]),
    ("S38", [("E12_038", None, None)]),
    ("S39", [("E12_039", None, None)]),
    ("S40", [("E12_040", None, None)]),
    ("S41", [("E12_041", None, None)]),
    ("S42", [("E12_042", None, None)]),
    ("S43", [("E12_043", None, None), ("E12_044", None, None)]),
    ("S44", [("E12_045", None, None)]),
    ("S45", [("E12_046", None, None)]),
    ("S46", [("E12_047", None, None), ("E12_048", None, None),
            ("E12_049", None, None)]),
    ("S47", [("E12_050", None, None)]),
    ("S48", [("E12_051", None, None)]),
    ("S49", [("E12_052", None, None)]),
    ("S50", [("E12_053", None, None), ("E12_054", None, None)]),
    ("S51", [("E12_055", None, None)]),
    ("S52", [("E12_056", None, None)]),
    ("S53", [("E12_056", None, "expert")]),
    ("S54", [("E12_057", None, None)]),
    ("S55", [("E12_058", None, None), ("E12_059", None, None)]),
    ("S56", [("E12_060", None, None)]),
    ("S57", [("E12_061", None, None), ("E12_062", None, None)]),
    ("S58", [("E12_063", None, None)]),
    ("S59", [("E12_064", None, None), ("E12_065", None, None)]),
    ("S60", [("E12_066", None, None)]),
    ("S61", [("E12_067", None, None), ("E12_068", None, None),
            ("E12_069", None, None), ("E12_070", None, None)]),
    ("S62", [("E12_071", None, None)]),
    ("S63", [("E12_072", None, None)]),
    ("S64", [("E12_073", None, None)]),
    ("S65", [("E12_074", None, None)]),
    ("S66", [("E12_075", None, None)]),
    ("S67", [("E12_076", None, None)]),
    ("S68", [("E12_077", None, None)]),
    ("S69", [("E12_078", None, None)]),
    ("S70", [("E12_079", None, None), ("E12_080", None, None)]),
    ("S71", [("E12_081", None, None)]),
    ("S72", [("E12_082", None, None)]),
    ("S73", [("E12_083", None, None)]),
    ("S74", [("E12_084", None, None)]),
    ("S75", [("E12_085", None, None)]),
    ("S76", [("E12_086", None, None), ("E12_087", None, None)]),
    ("S77", [("E12_088", None, None)]),
    ("S78", [("E12_089", None, None)]),
    ("S79", []),
]
