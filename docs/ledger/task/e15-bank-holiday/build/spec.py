#!/usr/bin/env python3
"""E15 shot spec — The Bank Holiday, 1933.

Design authority: scenes/design.md (the design record; its
chart declarations and downgrade list govern).

- Quotes: exactly ONE verbatim quotation in the episode — the
  fireside-chat sentence (quotes-plan, C17), carried by the
  single asset-less QuoteCard inside cue 079's split (the E12
  S42 / E13 S31 / E14 S16 ruling: the QuoteCard plate cannot
  clear a photographic face, so the bare card rides the
  designed backdrop). The card's text is the plan's text
  verbatim, quotation marks included.
- Successors only: TimelineChart2 (S8, S47), ShareDonut2
  (S70) — the old chart names are refused from episode 14.
- Claim binding (from episode 15): every plotted/displayed
  figure carries its claim id. Qualified values carry the
  bound's screen form in the card label (S5 MORE THAN for
  C28's more-than 18,000; S68/S75 NEARLY for C21's nearly
  counts — the qualifier vocabulary parsed from the ledger's
  own claim texts).
- NumberCards carry NO kicker in this episode (authoring
  decision in the task brief; the kicker layout question is
  a separate open design item).
- Bands: the two read passages (S15 §5(b), S82 §11(n)) were
  put to the frozen measurer before the spec was written;
  both pages refused grounding (bands-plan.md records the
  verdicts — the E14 discipline), so both ship framed and
  unbanded with BAND_NONE_MEASURER. All other document-class
  assets take the standard band_none texture declaration
  from the builder.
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


BAND_NONE_MEASURER = (
    "the spoken passage is carried by this framed page itself; "
    "the frozen line measurer cannot ground a derived band on "
    "this scan (bands-plan.md records the measurement verdict), "
    "so the page ships unbanded")


def build_spec(H):
    ks_words, ks_words2 = H.ks_words, H.ks_words2
    nc, qc, chart = H.nc, H.qc, H.chart
    A, W_at, W_end = H.anchors_for, H.W_at, H.W_end

    def KSW(cues, asset, zone="center"):
        def f(s, e):
            b = (ks_words(cues[0], asset, s, e, zone) if len(cues) == 1
                 else ks_words2(cues, asset, s, e, zone))
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def KSG(cue_list, asset, zone="center"):
        # Groups mode (one group per cue): for the class list
        # and the paired agreements, where each sentence is
        # its own visual beat.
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
                # The displayed text ("38 MINUTES", "73–7")
                # does not parse as a bare figure, so the bound
                # value is declared beside it.
                b["props"]["value"]["value"] = vbind[0]
                b["props"]["value"]["valueText"] = vbind[1]
            return b
        return f

    def docpage(asset, caption, start, end, band_none=None,
                zoom=1.7, camera_move="push-in", passage=None):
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
        out = {"template": "DocPage", "asset": asset,
               "props": props}
        if band_none:
            out["props_extra_band_none"] = band_none
        if passage:
            out["props_extra_passage"] = {
                "lines": [int(passage[0]), int(passage[1])]}
        return out

    def DP(asset, caption, band_none=None, zoom=None,
           move="push-in", passage=None):
        if zoom is None:
            zoom = 1.3 if move in ("pan-v", "pan-zoom") else 1.7
        def f(s, e):
            return docpage(asset, caption, s, e,
                           band_none=band_none, zoom=zoom,
                           camera_move=move, passage=passage)
        return f

    def MS(asset):
        # No props.path (E13 S17 precedent): the period map
        # itself carries the shot on its camera drift.
        # No props.focal either (Gate 4 part 2, 2026-12-06):
        # the map template centre-crops and applies no focal
        # (gate fix round 8 refuses a declared non-centre map
        # focal as dead data); the focals.json entries for the
        # two maps were measured face positions on a map —
        # meaningless — and are no longer emitted. Absent =
        # centre crop, which is what has always rendered.
        def f(s, e):
            return {"template": "MapShot", "asset": asset,
                    "props": {}}
        return f

    def bound(cue, anchor_text, s):
        """The four binding fields for one spoken chart element."""
        onset = W_at(cue, anchor_text.split()[0], s)
        return {"cue": cue, "anchor": anchor_text,
                "anchor_onset_s": onset,
                "reveal": [round(max(0.0, onset - 0.05), 3),
                           round(onset + 1.35, 3)]}

    S = {}
    # ---- Exhibit ----
    S["S1"] = DP("doc-proc-2039",
                 "PROCLAMATION 2039 · MARCH 6, 1933")
    def _s2(s, e):
        b = KSW(["E15_002", "E15_003", "E15_004"],
                "photo-bank-closed", "lower")(s, e)
        # A37: the statement rides the lower zone, over the
        # crowd's emptiest band, and the camera stays gentle
        # on the small 600x474 scan.
        b["props"]["camera"] = {"scaleFrom": 1.0,
                                "scaleTo": 1.08,
                                "txFrom": -3.5, "txTo": 3.5}
        return b
    S["S2"] = _s2
    S["S3"] = KSW(["E15_005"], "photo-liberty-parade")
    S["S4"] = KSW(["E15_006"], "photo-fdr-profile")
    # S5's anchors are built inside the shot function
    # (anchors_for needs the shot start).
    def _s5(s, e):
        b = nc("photo-examiner", 18000, 0,
               "MORE THAN · THE BANKS TO EXAMINE",
               A("E15_008", "more", "banks", 0, 18000, s),
               s, e, template="NumberCard2")
        b["props"]["focal"] = focal_for("photo-examiner")
        b["props"]["value"]["claim"] = "C28"
        return b
    S["S5"] = _s5
    # ---- Question ----
    # A52 (Gate 5 cold-review fix, owner-approved): S6
    # re-backed with photo-fdr-first-chat — design.md A52.
    S["S6"] = KSW(["E15_010"], "photo-fdr-first-chat", "lower")
    S["S7"] = MS("map-usa-1933")
    def _s8(s, e):
        # Gate 4 part 2 (amendment A30): NOT the TimelineChart2
        # of the design's CHART A declaration. The frozen
        # layout's axis is month-resolution and refuses the
        # chart's three milestones — all fall in 1933-03, so
        # their labels collide at one x (the design's stacking
        # assumption was wrong; the stills render threw the
        # LimitError). The beat is a three-part verbal cascade,
        # so it takes the library's triggered form for that
        # shape — the grouped statement (downgrade 4's
        # precedent), one group per clause, each landing on
        # its spoken onset, over the cascade's own front page.
        c = "E15_012"
        g1 = ("Twenty-five states had shut their banks, or "
              "restricted withdrawals, by March 3;")
        g2 = "thirty-seven by inauguration morning;"
        g3 = "by the oath, all forty-eight had."
        text = f"{g1} {g2} {g3}"
        groups = [(g1, c, "Twenty-five"),
                  (g2, c, "thirty-seven"),
                  (g3, c, "by", "morning")]
        b = H.ks_groups(text, groups, "doc-newspaper-mar4",
                        s, e, "center")
        b["props"]["focal"] = focal_for("doc-newspaper-mar4")
        return b
    S["S8"] = _s8
    S["S9"] = KSG(["E15_013", "E15_014"], "photo-capitol")
    S["S10"] = KSG(["E15_015"], "photo-bank-run-2")
    S["S11"] = KSG(["E15_016"], "photo-failed-bank")
    S["S12"] = KSW(["E15_017"], "photo-ledgers")
    S["S13"] = KSW(["E15_018"], "doc-newspaper-mar3")
    # ---- Rules ----
    def _s14(s, e):
        # PhotoFull, not DocPage: the shot is 2.66 s, below the
        # DocPage land-and-hold floor (3.2 s), and the Act's
        # title page is set in large type that reads full-frame
        # while the narration names it (design amendment A25).
        b = H.pf("doc-twea-title")
        b["props"]["focal"] = focal_for("doc-twea-title")
        return b
    S["S14"] = _s14
    S["S15"] = DP("doc-twea-5b",
                  "SECTION 5(B) · THE PRESIDENT'S POWER",
                  band_none=BAND_NONE_MEASURER)
    S["S16"] = KSW(["E15_021"], "photo-bank-interior")
    S["S17"] = DP("doc-frb-bulletin-2",
                  "THE WITHDRAWALS · THE STATES ACT FIRST")
    S["S18"] = DP("doc-newspaper-mar6",
                  "MONDAY, MARCH 6, 1933 · THE HOLIDAY",
                  move="pan-v")
    S["S19"] = DP("doc-proc-2040",
                  "PROCLAMATION 2040 · MARCH 9, 1933")
    S["S20"] = KSW(["E15_025", "E15_026"], "photo-closed-bank")
    S["S21"] = KSW(["E15_027"], "photo-hoover")
    S["S22"] = KSW(["E15_028"], "photo-treasury-3")
    S["S23"] = KSW(["E15_029", "E15_030"], "photo-fdr-desk")
    # ---- Machine ----
    S["S24"] = DP("doc-proc-2038",
                  "THE SPECIAL SESSION CALLED · MARCH 5, 1933")
    S["S25"] = KSW(["E15_032"], "photo-house-chamber")
    S["S26"] = DP("doc-record-bill",
                  "H.R. 1491 · THE BILL, AS READ ALOUD")
    S["S27"] = NC("photo-house-chamber-2", 38, 0,
                  "OF DEBATE · THE HOUSE VOTE", None, "C15",
                  unit=" MINUTES", vbind=(38, "38"))
    S["S28"] = KSW(["E15_035", "E15_036", "E15_037"],
                   "doc-congressional-record")
    S["S29"] = NC("photo-senate", 73, 0,
                  "THE SENATE'S RECORDED VOTE · MARCH 9", None,
                  "C15", unit="–7", vbind=(73, "73"))
    S["S30"] = DP("doc-stat-48-1",
                  "THE EMERGENCY BANKING ACT · 48 STAT. 1")
    S["S31"] = KSW(["E15_040"], "photo-white-house")
    S["S32"] = KSW(["E15_041"], "photo-treasury")
    S["S33"] = KSW(["E15_042"], "photo-bank-vault")
    S["S34"] = KSW(["E15_043"], "photo-jesse-jones")
    S["S35"] = KSW(["E15_044"], "photo-currency-press")
    def _s36(s, e):
        b = nc("doc-scrip", 10000000, 0,
               "OF EMERGENCY SCRIP · PRINTED AND READY",
               A("E15_045", "ten", "worth", 0, 10000000, s),
               s, e, prefix="$", template="NumberCard2")
        b["props"]["focal"] = focal_for("doc-scrip")
        # The scrip's engraved portrait vignette sits at the
        # sheet's right edge (face box x 0.946-0.966): the
        # seeded backdrop zoom would push it out of frame, so
        # the camera is authored gentle and drifting left.
        b["props"]["camera"] = {"scaleFrom": 1.0, "scaleTo": 1.06,
                                "txFrom": 0, "txTo": -1.0}
        b["props"]["value"]["claim"] = "C29"
        return b
    S["S36"] = _s36
    S["S37"] = KSW(["E15_046", "E15_047"], "photo-woodin")
    S["S38"] = DP("doc-eo-6073",
                  "EXECUTIVE ORDER 6073 · THE REOPENING PROCEDURE")
    S["S39"] = MS("map-fed-districts")
    S["S40"] = KSW(["E15_050"], "photo-ledger-books")
    S["S41"] = KSG(["E15_051", "E15_052", "E15_053"],
                   "doc-frb-bulletin-3")
    S["S42"] = DP("doc-license-list",
                  "LICENSED TO REOPEN · THE RESERVE BANKS' LISTS")
    # ---- Warning ----
    S["S43"] = KSW(["E15_057", "E15_058", "E15_059"], "photo-reno")
    def _s44(s, e):
        b = KSW(["E15_060"], "photo-wingfield", "lower")(s, e)
        # A38: the Bain portrait is the only licensed image of
        # Wingfield; it is shown at its natural framing with a
        # gentle drift (no push toward the eyes the asset
        # cannot support) and the statement rides the lower
        # zone, off the eye line.
        b["props"]["camera"] = {"scaleFrom": 1.02,
                                "scaleTo": 1.08,
                                "txFrom": -1.2, "txTo": 1.2}
        return b
    S["S44"] = _s44
    S["S45"] = KSW(["E15_061"], "photo-nevada-bank")
    S["S46"] = KSW(["E15_062"], "photo-bank-exterior")
    def _s47(s, e):
        dur = round(e - s, 3)
        ms = [
            {"at": "1930", "label": "1,350 SUSPENDED · 1930",
             "claim": "C02", "value": 1350,
             "valueText": "1,350"},
            {"at": "1931", "label": "2,293 SUSPENDED · 1931",
             "claim": "C02", "value": 2293,
             "valueText": "2,293"},
            {"at": "1932", "label": "1,453 SUSPENDED · 1932",
             "claim": "C02", "value": 1453,
             "valueText": "1,453"}]
        # The 1931 milestone's spoken figure lives in cue
        # E15_064, the one cue the corrected-ASR derivation
        # cannot carry (design amendment A19 records the
        # defect in full). Like the donut segments, the
        # milestones bind by claim + displayed value against
        # the ledger row (A24) — no mechanism anchor is
        # authored for a figure the derivation cannot time.
        # Gate 4 part 2 (amendment A32): the events are the
        # three years themselves, one row each — not the
        # single THE COLLAPSE YEARS bar of the design's
        # CHART B declaration. A one-event timeline's payload
        # is a single centred bar: the A13 plate fit refits
        # its plate to that short extent and the refitted
        # plot falls under the layout's 180 px floor (the
        # stills render threw the LimitError on E15_47). The
        # narration is three year-sentences; three year rows
        # mirror it exactly, each bar spanning its own year,
        # the counts riding as milestones above the axis.
        return chart("TimelineChart2", "doc-occ-table",
                     {"chart": {
                         "axis": {"from": "1930-01", "to": "1933-01"},
                         "events": [
                             {"label": "1930",
                              "from": "1930-01", "to": "1931-01"},
                             {"label": "1931",
                              "from": "1931-01", "to": "1932-01"},
                             {"label": "1932",
                              "from": "1932-01", "to": "1933-01"}],
                         "milestones": ms,
                         "reveal": [0.4, round(dur * 0.8, 3)],
                         "out": dur}},
                     "THREE YEARS OF SUSPENSIONS",
                     "FDIC · A BRIEF HISTORY OF DEPOSIT INSURANCE",
                     s, e)
    S["S47"] = _s47
    S["S48"] = KSW(["E15_066"], "doc-newspaper-mar21")
    S["S49"] = KSW(["E15_067"], "photo-detroit")
    S["S50"] = KSW(["E15_068"], "photo-union-guardian")
    def _s51(s, e):
        b = nc("photo-guardian-bldg", 7500000, 0,
               "FORD'S DEPOSIT · LEFT BEHIND THE CREDITORS",
               A("E15_069", "some", "million", 0, 7500000, s),
               s, e, prefix="$", template="NumberCard2")
        b["props"]["focal"] = focal_for("photo-guardian-bldg")
        b["props"]["value"]["claim"] = "C03"
        return b
    S["S51"] = _s51
    S["S52"] = KSG(["E15_070", "E15_071"], "photo-gm-bldg")
    S["S53"] = DP("doc-newspaper-feb14",
                  "MICHIGAN CLOSES · FEBRUARY 14, 1933")
    def _s54(s, e):
        b = nc("photo-gold-hoard", 1.8, 1,
               "IN GOLD AND CURRENCY · PULLED OUT",
               A("E15_073", "one", "gold", 0, 1.8, s),
               s, e, prefix="$", unit="B", template="NumberCard2")
        b["props"]["focal"] = focal_for("photo-gold-hoard")
        b["props"]["value"]["claim"] = "C04"
        return b
    S["S54"] = _s54
    def _s55(s, e):
        b = nc("photo-frbny", 40, 0,
               "THE LEGAL FLOOR · BROKEN ON MARCH 1",
               A("E15_074", "forty", "required", 0, 40, s),
               s, e, unit="%", template="NumberCard2")
        b["props"]["focal"] = focal_for("photo-frbny")
        # The recorded face (a figure at the building's base,
        # box y 0.958-0.974) leaves the frame under the seeded
        # zoom; the camera is authored near-static.
        b["props"]["camera"] = {"scaleFrom": 1.0, "scaleTo": 1.04,
                                "txFrom": 0, "txTo": 0}
        b["props"]["value"]["claim"] = "C05"
        return b
    S["S55"] = _s55
    S["S56"] = DP("doc-newspaper-mar5",
                  "SUNDAY, MARCH 5, 1933 · THE TWO PRESIDENTS")
    S["S57"] = KSG(["E15_076", "E15_077"], "photo-inauguration",
                   "lower")
    # ---- Break ----
    S["S58"] = KSG(["E15_078"], "photo-fdr-radio")
    # S59a: the episode's only QuoteCard — asset-less (design
    # downgrade 1). Its window is cue 079's first sentence;
    # S59b takes the second sentence from its first token.
    def _s59a(s, e):
        dur = round(e - s, 3)
        onset = W_at("E15_079", "assure", s)
        reveal_start = max(0.3, min(onset - 1.75, 0.45))
        return {"template": "QuoteCard", "asset": None,
                "props": {
                    "quote": {
                        "text": "\"I can assure you that it is "
                                "safer to keep your money in a "
                                "reopened bank than under the "
                                "mattress.\"",
                        "reveal": [round(reveal_start, 3),
                                   round(onset - 1.15, 3)],
                        "out": dur},
                    "attribution": {
                        "text": "ROOSEVELT · FIRESIDE "
                                "CHAT, MARCH 12, 1933",
                        "reveal": [round(onset + 0.85, 3),
                                   round(onset + 1.45, 3)],
                        "out": dur}}}
    S["S59a"] = _s59a
    def _s59b(s, e):
        toks = H.cue_text("E15_079").split()
        b = H.ks_words_seg([("E15_079", _SPLIT, len(toks))],
                           "photo-smalltown-bank", s, e, "center")
        b["props"]["focal"] = focal_for("photo-smalltown-bank")
        return b
    S["S59b"] = _s59b
    S["S60"] = KSW(["E15_080"], "photo-clearing-city")
    S["S61"] = KSW(["E15_081"], "photo-crowd-street")
    def _s62(s, e):
        b = nc("doc-newspaper-mar13", 90, 0,
               "OF MEMBER-BANK DEPOSITS · BEHIND LICENSED BANKS",
               A("E15_082", "alone", "percent", 0, 90, s),
               s, e, unit="%", template="NumberCard2")
        b["props"]["focal"] = focal_for("doc-newspaper-mar13")
        b["props"]["value"]["claim"] = "C20"
        return b
    S["S62"] = _s62
    S["S63"] = KSW(["E15_083", "E15_084"], "doc-newspaper-mar15")
    def _s64(s, e):
        b = nc("photo-banks-street", 15.34, 2,
               "THE DOW'S ONE-DAY RISE · MARCH 15",
               A("E15_085", "rose", "percent", 0, 15.34, s),
               s, e, prefix="+", unit="%", template="NumberCard2")
        b["props"]["focal"] = focal_for("photo-banks-street")
        b["props"]["value"]["claim"] = "C25"
        b["props"]["value"]["value"] = 15.34
        b["props"]["value"]["valueText"] = "15.34%"
        return b
    S["S64"] = _s64
    S["S65"] = KSW(["E15_086"], "photo-ticker")
    S["S66"] = KSW(["E15_087", "E15_088"], "photo-main-street")
    # ---- Ledger ----
    S["S67"] = KSW(["E15_089"], "photo-ledger-close")
    def _s68(s, e):
        b = nc("doc-newspaper-mar17", 11000, 0,
               "NEARLY · BANKS OPEN AGAIN IN FIVE DAYS",
               A("E15_090", "nearly", "of", 0, 11000, s),
               s, e, template="NumberCard2")
        b["props"]["focal"] = focal_for("doc-newspaper-mar17")
        b["props"]["value"]["claim"] = "C21"
        return b
    S["S68"] = _s68
    S["S69"] = KSW(["E15_091"], "photo-cash-deposit")
    def _s70(s, e):
        dur = round(e - s, 3)
        # The total carries its claim id but no spoken anchor:
        # its sentence is cue 091, inside S69's window — the
        # E14 amendment-14 pattern (a bound total whose anchor
        # sits in another shot leaves a freeze gap; the claim
        # id still binds the figure to the ledger row).
        total = {"label": "BANKS REOPENED", "value": 12737,
                 "valueText": "12,737", "claim": "C22"}
        segs = [
            {"label": "MEMBER BANKS", "value": 5387,
             "valueText": "5,387", "claim": "C22"},
            {"label": "STATE BANKS", "value": 7350,
             "valueText": "7,350", "claim": "C22"}]
        return chart("ShareDonut2", "doc-frb-bulletin",
                     {"chart": {"segments": segs, "total": total,
                                "reveal": [0.4, round(dur * 0.8, 3)],
                                "out": dur}},
                     "WHO OPENED AGAIN",
                     "U.S. TREASURY · MARCH 1933", s, e)
    S["S70"] = _s70
    def _s71(s, e):
        b = nc("doc-newspaper-mar25", 1.2, 1,
               "OF DEPOSITS RETURNED BY MARCH 31",
               A("E15_093", "one", "billion", 0, 1.2, s),
               s, e, prefix="$", unit="B", template="NumberCard2")
        b["props"]["focal"] = focal_for("doc-newspaper-mar25")
        b["props"]["value"]["claim"] = "C23"
        return b
    S["S71"] = _s71
    def _s72(s, e):
        b = nc("photo-gold-vault", 630000000, 0,
               "IN COIN AND CERTIFICATES · CARRIED BACK",
               A("E15_094", "six", "million", 0, 630000000, s),
               s, e, prefix="$", template="NumberCard2")
        b["props"]["focal"] = focal_for("photo-gold-vault")
        b["props"]["value"]["claim"] = "C24"
        return b
    S["S72"] = _s72
    S["S73"] = KSW(["E15_095", "E15_096"], "photo-gold-coins")
    S["S74"] = KSW(["E15_097"], "doc-newspaper-mar23")
    def _s75(s, e):
        b = nc("doc-newspaper-mar24", 4000, 0,
               "NEARLY · BANKS THAT NEVER REOPENED",
               A("E15_098", "Nearly", "banks", 0, 4000, s),
               s, e, template="NumberCard2")
        b["props"]["focal"] = focal_for("doc-newspaper-mar24")
        b["props"]["value"]["claim"] = "C21"
        return b
    S["S75"] = _s75
    S["S76"] = KSG(["E15_099", "E15_100", "E15_101"],
                   "doc-frb-bulletin-5")
    def _s77(s, e):
        b = nc("photo-suspended-bank", 4000, 0,
               "SUSPENSIONS ACROSS ALL OF 1933",
               A("E15_102", "about", "thousand", 0, 4000, s),
               s, e, template="NumberCard2")
        b["props"]["focal"] = focal_for("photo-suspended-bank")
        b["props"]["value"]["claim"] = "C26"
        return b
    S["S77"] = _s77
    S["S78"] = KSW(["E15_103"], "doc-newspaper-mar16")
    S["S79"] = KSW(["E15_104"], "photo-conservator")
    S["S80"] = KSW(["E15_105"], "photo-vault-empty")
    S["S81"] = DP("doc-license-cert",
                  "LICENSED TO REOPEN · THE PASS MARK")
    # ---- Echo ----
    S["S82"] = DP("doc-stat-48-11n",
                  "SECTION 11(N) · THE GOLD POWER",
                  band_none=BAND_NONE_MEASURER, move="pan-v")
    S["S83"] = KSW(["E15_108"], "photo-treasury-2")
    S["S84"] = KSW(["E15_109"], "doc-gold-certificate")
    S["S85"] = KSW(["E15_110", "E15_111"], "photo-capitol-dawn")
    S["S86"] = KSW(["E15_112"], "doc-frb-bulletin-4")
    S["S87"] = KSW(["E15_113"], "photo-law-book")
    S["S88"] = KSW(["E15_114", "E15_115"], "photo-gold-vault-door")
    S["S89"] = lambda s, e: {
        "template": "EndCard", "asset": None,
        "props": {"card": {
            "kicker": "NEXT",
            "title": "THE BLACK FRIDAY",
            "subline": "The gold corner that broke Wall Street.",
            "reveal": [0.05, 0.16], "out": round(e - s, 3)}}}
    return S


def _seg(cue):
    return (cue, None, None)


# Cue 079 is split at its second sentence's first token (the
# mattress quotation takes the QuoteCard; the Monday opening
# takes the statement over the reopening queue). The split
# index is computed from the locked cue text at build time by
# the builder's token mode.
_CUES = {
    "S1": ["E15_001"], "S2": ["E15_002", "E15_003", "E15_004"],
    "S3": ["E15_005"], "S4": ["E15_006"],
    "S5": ["E15_007", "E15_008", "E15_009"],
    "S6": ["E15_010"], "S7": ["E15_011"], "S8": ["E15_012"],
    "S9": ["E15_013", "E15_014"], "S10": ["E15_015"],
    "S11": ["E15_016"], "S12": ["E15_017"], "S13": ["E15_018"],
    "S14": ["E15_019"], "S15": ["E15_020"], "S16": ["E15_021"],
    "S17": ["E15_022"], "S18": ["E15_023"], "S19": ["E15_024"],
    "S20": ["E15_025", "E15_026"], "S21": ["E15_027"],
    "S22": ["E15_028"], "S23": ["E15_029", "E15_030"],
    "S24": ["E15_031"], "S25": ["E15_032"], "S26": ["E15_033"],
    "S27": ["E15_034"], "S28": ["E15_035", "E15_036", "E15_037"],
    "S29": ["E15_038"], "S30": ["E15_039"], "S31": ["E15_040"],
    "S32": ["E15_041"], "S33": ["E15_042"], "S34": ["E15_043"],
    "S35": ["E15_044"], "S36": ["E15_045"],
    "S37": ["E15_046", "E15_047"], "S38": ["E15_048"],
    "S39": ["E15_049"], "S40": ["E15_050"],
    "S41": ["E15_051", "E15_052", "E15_053"],
    "S42": ["E15_054", "E15_055", "E15_056"],
    "S43": ["E15_057", "E15_058", "E15_059"],
    "S44": ["E15_060"], "S45": ["E15_061"], "S46": ["E15_062"],
    "S47": ["E15_063", "E15_064", "E15_065"],
    "S48": ["E15_066"], "S49": ["E15_067"], "S50": ["E15_068"],
    "S51": ["E15_069"], "S52": ["E15_070", "E15_071"],
    "S53": ["E15_072"], "S54": ["E15_073"], "S55": ["E15_074"],
    "S56": ["E15_075"], "S57": ["E15_076", "E15_077"],
    "S58": ["E15_078"],
    "S60": ["E15_080"], "S61": ["E15_081"], "S62": ["E15_082"],
    "S63": ["E15_083", "E15_084"], "S64": ["E15_085"],
    "S65": ["E15_086"], "S66": ["E15_087", "E15_088"],
    "S67": ["E15_089"], "S68": ["E15_090"], "S69": ["E15_091"],
    "S70": ["E15_092"], "S71": ["E15_093"], "S72": ["E15_094"],
    "S73": ["E15_095", "E15_096"], "S74": ["E15_097"],
    "S75": ["E15_098"],
    "S76": ["E15_099", "E15_100", "E15_101"],
    "S77": ["E15_102"], "S78": ["E15_103"], "S79": ["E15_104"],
    "S80": ["E15_105"], "S81": ["E15_106"], "S82": ["E15_107"],
    "S83": ["E15_108"], "S84": ["E15_109"],
    "S85": ["E15_110", "E15_111"], "S86": ["E15_112"],
    "S87": ["E15_113"], "S88": ["E15_114", "E15_115"],
}

DESIGN = [(sid, [_seg(c) for c in cues])
          for sid, cues in _CUES.items()]
# The cue-079 split, inserted at its place in the order: S59a
# takes the cue from its span start; S59b starts at the token
# after "mattress." — the index is read from the sealed cues
# here so the DESIGN segment and _s59b's slice can never
# disagree.
_cues_doc = json.loads(
    Path(__file__).with_name("cues.json").read_text())

# The sealed voice-stage alignment (packet root; in the runtime
# tree it sits under voice/). Its token stream carries the
# acoustic onset of every spoken figure (num<N> tokens) — the
# fallback onset source for the one cue whose corrected-ASR
# derivation collapses (E15_064, see _s47's note).
_AL_PATHS = [Path(__file__).resolve().parent.parent
             / "narration-alignment.json",
             Path(__file__).resolve().parents[2]
             / "voice" / "narration-alignment.json"]
ALIGNMENT = json.loads(next(p for p in _AL_PATHS
                            if p.exists()).read_text())


def figure_onset(token_form, cue_id):
    """Sealed-alignment onset (absolute seconds) of the spoken
    figure token `token_form` (e.g. 'num<2300>') inside a cue."""
    cue = next(c for c in _cues_doc["spans"] if c["id"] == cue_id)
    hits = [t for t in ALIGNMENT["tokens"]
            if t["token"] == token_form and t["onset"] is not None
            and cue["span_start"] - 0.02 <= t["onset"]
            < cue["span_end"] + 0.02]
    assert len(hits) == 1, (token_form, cue_id, hits)
    return hits[0]["onset"]
_cue79 = next(s for s in _cues_doc["spans"] if s["id"] == "E15_079")
_toks79 = _cue79["text"].split()
_SPLIT = next(i for i, t in enumerate(_toks79)
              if t.startswith("mattress")) + 1
_idx = [i for i, (sid, _s) in enumerate(DESIGN) if sid == "S58"][0]
DESIGN.insert(_idx + 1, ("S59a", [("E15_079", None, None)]))
DESIGN.insert(_idx + 2, ("S59b", [("E15_079", "tok", _SPLIT)]))
DESIGN.append(("S89", []))

