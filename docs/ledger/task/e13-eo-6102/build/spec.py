#!/usr/bin/env python3
"""E13 shot spec — Executive Order 6102 (1933).

Design notes:
- Quotes: the quotes plan allows exactly ONE verbatim quotation —
  the White House statement sentence on Proclamation 2072, "the
  balance will be converted into the general fund of the Treasury"
  (E13_049). It is carried by the single QuoteCard at S31. The
  quote is an exact-case substring of the locked sentence, so no
  fidelity adjudication is needed. No other shot renders quotation
  marks around narration text.
- The QuoteCard is ASSET-LESS (E12 S42 ruling, 2026-12-01): the
  frozen QuoteCard plate is centred and cannot clear a full-frame
  photograph's face — a photographic face has no adjudication path
  in the face gate — so the bare card rides the banked black-gold
  backdrop (the designed path). Its first reveal starts at 0.45 s,
  inside the validator's 0.5 s cap for asset-less shots, and still
  completes 0.55 s before the quote's first spoken word.
- Heroes (D1): S1 (the order's own first page, banded §2), S25
  (the Campbell holding page), S48 (the Bullion Depository
  full-bleed).
- Highlight bands: exactly three DocPages carry a derived band —
  the EO pamphlet's §§2, 9 and 4 (S1, S4, S15), the pages whose
  line inventories the frozen measurer reads cleanly. The statute
  pages and the two-column reporter pages ship framed and
  unbanded with the measurer's verdicts recorded (bands-plan.md;
  BAND_NONE_MEASURER below).
- DocPage moves never repeat adjacently across the episode's 16
  DocPages, and are assigned per page geometry (E12 lessons):
  banded pages take push-in or pan-zoom only; pull-out is closed
  to portrait pages; pan moves run at the 1.3 framing.
- Chart beats: S29 (statutory gold price) and S40 (FRBNY gold
  stock) were declared as LineChart with the shot-level marker
  "pending_chart_template": true while the animated line-chart
  template was a separate track. CONVERTED 2026-12-03: the
  template was admitted to the frozen library on kit main
  (eba7319) as "AnimatedLineChart" and merged into episode/e13;
  both shots now declare that template with the admitted input
  shape (per-point x + claim id, chart unit, breakFromPrevious
  grammar on CHART B's 1934 point), mirroring the library goldens
  G-AnimatedLineChart / G-AnimatedLineChart-B. The frozen
  BarChart is BANNED for this episode (validator-enforced).
- Stills-sweep fix (2026-12-03): S34 (doc-perry) shipped as
  pan-zoom and is UNRENDERABLE — the Perry syllabus crop is a
  wide page (aspect 1.0132, displayed 44%W/77%H); a pan-zoom
  splits its focus along the LONGER screen axis (x here), the
  two halves share the height-bound fill, and both derived
  zooms clamp to 1.5 (delta 0 < 0.25 minimum, layout LimitError).
  Pull-out fails its end floors (44%W/77%H < 85%) and pan-h has
  nothing to pan across. S34 now takes push-in, and S32
  (doc-res-clause, portrait) takes the freed pan-zoom so no two
  adjacent DocPages share a move (S31-adjacent sequence:
  ... pan-v, pan-zoom, push-in, pan-v ...). Portrait pages split
  along y, halving the binding height — the mechanism that makes
  pan-zoom work there (cf. S25/E13_25). Lesson: assign pan-zoom
  only where the focus region's longer displayed axis is y, or
  where the band (not the height) binds both fills.
- Every asset is used exactly once (builder asserts).
"""

FOCAL = {
    # doc-postdispatch-19330405 focal moved at the Gate 4
    # cold-review fix round (2026-12-03): the original (0.30,
    # 0.14) with the seed-drift camera framed the page's top
    # strip full-width — the gold headline's left edge clipped
    # at the frame edge while the unrelated mayor headline and
    # portrait sat complete at equal weight. The new focal
    # anchors the cover window on the gold story block (headline
    # x 0.01–0.34, y 0.096–0.21; penalty subhead and the
    # "Text of President's Order" column below it); the S5
    # camera override below does the horizontal framing (a
    # width-bound cover crop cannot move x by focal alone).
    "doc-postdispatch-19330405": {"x": 0.17, "y": 0.085},
    # doc-frbny-imports focal set at the stills stage (2026-12-02
    # adjudication): the page's gold passage — 'The substantial
    # increase in the price of gold…' ($108,000,000 new gold,
    # ~$100,000,000 scrap) — sits at the page top (y ≈ 0.14–0.27);
    # the default page focal (0.50, 0.40) framed the Silver
    # Purchases section instead, under the $14.33 gold-difference
    # card. Asset KEPT; focal moved to the gold passage.
    "doc-frbny-imports": {"x": 0.50, "y": 0.19},
    # doc-res-preamble focal moved at the final cold-review fix
    # round (2026-12-03, finding A1): 48 Stat. 112 carries three
    # chapters — Ch. 46 (Menominee), Ch. 47 (Posheng Yen /
    # West Point, S.J.Res. 48) and Ch. 48, the gold-clause
    # abrogation Joint Resolution (H.J.Res. 192, "To assure
    # uniform value to the coins and currencies of the United
    # States", preamble "Whereas the holding of or dealing in
    # gold affect the public interest…") at page y ≈ 0.66–0.84.
    # The default page focal (0.50, 0.40) framed Ch. 47 under
    # S9b's "Could a president, in peacetime…" — an unrelated
    # document as texture. The new focal with the S9b camera
    # override below centres the cover window on Ch. 48: the
    # Ch. 48 heading, title and full preamble are the legible
    # subject; Ch. 47 is out of frame except its approval line
    # at the first frames' top edge. GEOMETRY CORRECTION (fix
    # round 1, 2026-12-03): the first-pass focal y 0.96 fails
    # the geometry check (E7_29 class) — under the recorded
    # camera it lands at (0.49, 1.07) at the opening scale
    # 1.24, outside the frame, and still_preflight wrote no
    # record. Standalone geometry_check.mjs runs put the
    # passing boundary at the closing scale 1.38: y 0.90 lands
    # at 1.05, 0.87 at 1.01, 0.863 at 1.00 — all FAIL; y 0.862
    # PASSES the full 62-shot check and is the closest passing
    # value to 0.96. Windows at 0.862: start ≈ [0.58, 0.88],
    # final ≈ [0.60, 0.86] (centre ≈ 0.73) — Ch. 48
    # (y ≈ 0.66–0.84) stays fully inside at both ends.
    "doc-res-preamble": {"x": 0.50, "y": 0.862},
    # doc-thomas focal moved at the same fix round (finding
    # A2): 48 Stat. 51 carries §41 farm-credit loans at page
    # y ≈ 0.38–0.49, then Part 8, then the Title III heading
    # ("…EXERCISING POWER CONFERRED BY SECTION 8 OF ARTICLE I
    # OF THE CONSTITUTION: TO COIN MONEY AND TO REGULATE THE
    # VALUE THEREOF") at y ≈ 0.58–0.61 and Sec. 43 (the Thomas
    # Amendment) from y ≈ 0.63. The default page focal framed
    # §41 under S20's "The Reserve Banks' gold now had one
    # owner…" with the Title III heading cut off at the bottom
    # edge. The new focal (0.50, 0.82) centres the window on
    # y ≈ 0.70 (start ≈ [0.54, 0.86], final ≈ [0.52, 0.88]):
    # Title III + Sec. 43 are the legible subject and §41
    # stays out of frame at every frame.
    "doc-thomas": {"x": 0.50, "y": 0.82},
    # photo-fdr-fireside focal y raised at the chart-conversion
    # stage (2026-12-03, face-overlap gate): at y 0.50 the lower
    # statement plate (zone lower, y 705–806) covered 20.9% of
    # FDR's derived face box at frame 0 (area rule). At y 0.57
    # the face rides ~114 px higher and clears the plate at
    # every frame (face layer PASS, prototyped on the manifest).
    "photo-fdr-fireside": {"x": 0.52, "y": 0.57},
    # photo-bank-run focal y raised at the same stage: at y 0.45
    # a crowd face derived into the PhotoCard's bottom-right
    # card plate (eye + 93.9% area at frame 6). At y 0.71 the
    # face clears the card at every frame (face layer PASS,
    # prototyped); see also the S6 camera override.
    "photo-bank-run": {"x": 0.50, "y": 0.71},
    "photo-fdr-morgenthau": {"x": 0.60, "y": 0.40},
    "photo-gold-unload": {"x": 0.234, "y": 0.217},
    "photo-gold-escort": {"x": 0.50, "y": 0.50},
    "photo-gold-train": {"x": 0.50, "y": 0.55},
    "photo-assay-truck": {"x": 0.50, "y": 0.55},
    "photo-assay-storage": {"x": 0.50, "y": 0.50},
    "photo-fort-knox": {"x": 0.50, "y": 0.45},
    "photo-supreme-court": {"x": 0.50, "y": 0.50},
    "photo-gold-cert-20": {"x": 0.50, "y": 0.45},
    "photo-gold-cert-10000": {"x": 0.52, "y": 0.50},
    "photo-double-eagle-1907": {"x": 0.49, "y": 0.20},
    "photo-double-eagle-1908": {"x": 0.25, "y": 0.24},
    "photo-double-eagle-1933": {"x": 0.53, "y": 0.27},
    "map-fed-sun": {"x": 0.50, "y": 0.50},
}
PAGE_FOCAL = {"x": 0.50, "y": 0.40}


def focal_for(asset):
    return FOCAL.get(asset, PAGE_FOCAL)


def docpage(asset, caption, start, end, band_none=None,
            zoom=1.7, camera_move="push-in", cap_reveal=None,
            focus_center=None, focus_size=None, passage=None):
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
    if passage:
        out["props_extra_passage"] = {"lines": [int(passage[0]),
                                                int(passage[1])]}
    return out


# The statute pages (48 Stat. 1, 48 Stat. 337, 48 Stat. 113) and
# the two-column reporter page (5 F. Supp. 175) ship as framed
# pages with this band_none reason: the frozen line measurer
# cannot ground a passage on them (bands-plan.md records the
# per-page verdicts — merged Title I block, exploded inventories
# on the govinfo scans, partial two-column inventory).
BAND_NONE_MEASURER = (
    "the spoken passage is carried by this framed page itself; "
    "the frozen line measurer cannot ground a derived band on "
    "this scan (bands-plan.md records the measurement verdict), "
    "so the page ships unbanded")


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

    def KSEG(slices, asset, zone="center"):
        def f(s, e):
            b = ks_words_seg(slices, asset, s, e, zone)
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def KSG(pairs, asset, zone="center"):
        # pairs: [(cue_id, group_text, first_word)] — groups mode:
        # the tail rule binds the last group's onset, so a shot
        # whose final word lands on the cue boundary still rests.
        def f(s, e):
            text = " ".join(p[1] for p in pairs)
            groups = [(p[1], p[0], p[2]) for p in pairs]
            b = H.ks_groups(text, groups, asset, s, e, zone)
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def NCF(fn):
        def f(s, e):
            b = fn(s, e)
            if "focal" not in b["props"]:
                # focal_for, not a flat PAGE_FOCAL: a NumberCard
                # backdrop with a recorded focal (doc-frbny-imports,
                # stills-stage adjudication 2026-12-02) must frame
                # its recorded region; assets without an entry keep
                # the page default.
                b["props"]["focal"] = focal_for(b["asset"])
            return b
        return f

    def PC(asset, title, subline):
        def f(s, e):
            b = H.pc(asset, title, subline, s, e)
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def DP(asset, caption, band_none=None, zoom=None, move="push-in",
           focus_center=None, focus_size=None, passage=None):
        if zoom is None:
            zoom = 1.3 if move in ("pan-v", "pan-zoom") else 1.7
        def f(s, e):
            return docpage(asset, caption, s, e, band_none=band_none,
                           zoom=zoom, camera_move=move,
                           focus_center=focus_center,
                           focus_size=focus_size, passage=passage)
        return f

    def PF(asset):
        def f(s, e):
            b = H.pf(asset)
            b["props"]["focal"] = focal_for(asset)
            return b
        return f

    def MS(asset):
        # NO props.path (2026-12-03, Gate 4 cold-review fix
        # round): the original 12-point polyline chained the
        # district seats in an order no viewer could read — a
        # zigzag scribble that ended in a coast-to-coast jump;
        # the muted-probe route question failed outright. The
        # MapShot contract makes the path optional end to end
        # (contracts.json required_props []; the validator's
        # check_path_points returns when path is absent; the
        # layout emits a path element only if props.path; the
        # renderer draws only when a path element exists), so
        # the path is dropped and the 1914 districts map itself
        # carries the shot on its camera drift while the two
        # cues speak the flow (transport paid by the Treasury;
        # member banks passed gold up to their Reserve Bank).
        def f(s, e):
            return {"template": "MapShot", "asset": asset,
                    "props": {"focal": focal_for(asset)}}
        return f

    S = {}
    # ---- Exhibit ----
    S["S1"] = DP("doc-eo6102-p1", None, move="push-in",
                 passage=(29, 33))
    S["S2"] = KSW(["E13_002"], "photo-indian-eagle")
    S["S3"] = KSW(["E13_003"], "photo-gold-cert-20")
    S["S4"] = DP("doc-eo6102-p3", None, move="pan-zoom",
                 passage=(10, 15))
    # S5/S5b — REVISED at the stills stage (owner decision
    # 2026-12-02, newspaper integration): cue 005's own words
    # introduce a document ("The document still exists, and it is
    # short enough to read whole") — the shot now shows one: the
    # St. Louis Post-Dispatch front page of April 5, 1933, which
    # printed the order's full text under the headline 'PRESIDENT
    # FORBIDS HOLDING GOLD... IN EXCESS OF $100'. A DocPage
    # cannot aim at the headline (the frozen grammar centres the
    # zoom target; the aiming data would have to travel via an
    # excerpt crop, which would hide the page), so the page
    # carries the line as a KineticStatement backing — the form
    # this episode already uses for full documents under spoken
    # lines (S10, S24) — focal on the masthead/headline band,
    # plate low so the headline stays visible. Cue 006 keeps the
    # coin reverse, as a single-cue groups shot (S9's form).
    # S5 camera override (2026-12-03, Gate 4 cold-review fix
    # round): frame-verified defect — the seed drift (scale
    # 1.20→1.04, tx +1.2→−1.2) put the visible window at
    # x [0.03, 0.99] of the page, clipping the gold headline's
    # first letters ("PRESIDENT", "DECREES") at the left edge
    # while the mayor headline ran complete. The override
    # pushes in along the line scale = 1 + 0.02·tx at both
    # ends (1.02/+1 → 1.18/+9), which pins the window's left
    # edge to the page's left edge (u0 = 0) at every instant
    # of the spring — no clip, no uncovered gap — while the
    # right edge tightens 0.98 → 0.85: the gold headline,
    # penalty subhead and the EO text column dominate the
    # frame, and the mayor headline is cut mid-line at the
    # right edge, its portrait cropped by the frame bottom.
    # Path 0.16 + 0.08 = 0.24 clears the photo-motion floor.
    def _s5(s, e):
        b = KSW(["E13_005"], "doc-postdispatch-19330405",
                zone="lower")(s, e)
        b["props"]["camera"] = {"scaleFrom": 1.02, "scaleTo": 1.18,
                                "txFrom": 1, "txTo": 9}
        return b
    S["S5"] = _s5
    S["S5b"] = KSG([
        ("E13_006", "This episode reads it the way an auditor "
                    "reads a ledger: what it ordered, what it "
                    "paid, and who kept the difference when the "
                    "price of gold changed.", "This")],
        "photo-double-eagle-1908-rev")
    # ---- Question ----
    # S6 camera override (2026-12-03, face-overlap gate): the
    # bank-run photo is small (587×477); at the default camera
    # the carrier magnification is 3.27 × 1.2 = 3.92, so a
    # floor-sized face is 9.78 px native — below the gate's
    # 11 px detectability floor, and with any occluder present
    # the shot can only ever be INCOMPLETE. A pure pan at cover
    # scale (max magnification 3.27, floor 11.74 px) certifies;
    # the pan keeps the design's original direction sense
    # (tx decreasing) and satisfies the photo-motion floor
    # (path 0.20). Prototyped: face layer PASS.
    def _s6(s, e):
        b = PC("photo-bank-run", "THE BANK RUNS",
               "DETROIT · FEBRUARY 1933")(s, e)
        b["props"]["camera"] = {"scaleFrom": 1.0, "scaleTo": 1.0,
                                 "txFrom": 10, "txTo": -10}
        return b
    S["S6"] = _s6
    S["S7"] = DP("doc-bulletin-review",
                 "FEDERAL RESERVE BULLETIN · APRIL 1933", move="pan-v")
    S["S8"] = NCF(lambda s, e: nc(
        "doc-bulletin-760", 760000000, 0,
        "STILL OUTSIDE THE TREASURY · MARCH 31, 1933",
        A("E13_009", "seven", "million", 0, 760000000, s), s, e,
        kicker="THE FEDERAL RESERVE'S OWN BULLETIN", prefix="$"))
    S["S9"] = KSG([
        ("E13_010", "So the question of April 1933 was double.",
         "So")], "photo-fdr-fireside", zone="lower")
    # S9b camera override (2026-12-03, cold-review fix round 1,
    # finding A1): the seed drift (1.04→1.20) leaves the cover
    # window ≈ 0.31–0.35 of the page tall — twice the Ch. 48
    # block (y ≈ 0.66–0.84) — so any focal either keeps half of
    # Ch. 47 (Posheng Yen) in frame or slides the window past
    # the resolution's end into ≈ 40% blank page. The tighter
    # push-in (1.24→1.38, the seed's own tx drift kept) halves
    # the excess: with the doc-res-preamble focal above, the
    # window runs ≈ [0.64, 0.94] → [0.66, 0.92] over the shot.
    # Photo-motion floor: path 0.14 + 0.024 = 0.164 ≥ 0.14,
    # scale travel 0.14 ≥ 0.10.
    def _s9b(s, e):
        b = KSW(["E13_011", "E13_012"], "doc-res-preamble")(s, e)
        b["props"]["camera"] = {"scaleFrom": 1.24, "scaleTo": 1.38,
                                "txFrom": -1.2, "txTo": 1.2}
        return b
    S["S9b"] = _s9b
    # ---- Rules ----
    S["S10"] = KSW(["E13_013", "E13_014"], "doc-eba-p2")
    S["S11"] = DP("doc-eba-p1", None, band_none=BAND_NONE_MEASURER,
                  move="push-in")
    S["S12"] = KSW(["E13_016"], "photo-gold-cert-20-rev")
    S["S12b"] = KSW(["E13_017", "E13_018"], "doc-eo6073")
    # S13 zone lowered at the chart-conversion stage
    # (2026-12-03, face-overlap gate): at zone center the
    # three-plate stack (y 367–627) sat exactly on a small
    # escort member's face (derived 56×80 at {1272, 380}) —
    # eye covered at frame 0, 100% covered once plate 2
    # appeared. Zone lower moves the stack to y ~606–906 and
    # the face clears at every frame (face layer PASS,
    # prototyped on the manifest).
    S["S13"] = KSW(["E13_019", "E13_020", "E13_021"],
                   "photo-gold-escort", zone="lower")
    S["S14"] = KSG([
        ("E13_022", "A person could keep up to one hundred "
                    "dollars in gold coin and certificates, and "
                    "coins with a recognized special value to "
                    "collectors.", "A"),
        ("E13_023", "Foreign governments and central banks kept "
                    "what was earmarked for them.", "Foreign")],
        "photo-double-eagle-1907")
    S["S15"] = DP("doc-eo6102-p2", None, move="pan-zoom",
                  passage=(9, 12))
    # ---- Machine ----
    S["S16"] = KSW(["E13_025", "E13_026", "E13_027"],
                   "photo-gold-unload", zone="lower")
    S["S17"] = MS("map-fed-sun")
    S["S18"] = KSW(["E13_030"], "photo-gold-train")
    S["S19"] = DP("doc-gra-vesting", "GOLD RESERVE ACT · JANUARY 1934",
                  band_none=BAND_NONE_MEASURER, move="push-in")
    S["S20"] = KSW(["E13_032"], "doc-thomas")
    # ---- Warning (Campbell) ----
    S["S21"] = KSW(["E13_033"], "doc-campbell-caption")
    S["S22"] = DP("doc-campbell-facts", None, move="pan-v")
    S["S23"] = DP("doc-campbell-letter", None, move="pan-zoom")
    S["S24"] = KSW(["E13_036", "E13_037", "E13_038", "E13_039"],
                   "doc-campbell-summary")
    S["S25"] = DP("doc-campbell-holding", None,
                  band_none=BAND_NONE_MEASURER, move="push-in")
    S["S26"] = KSW(["E13_042"], "doc-farber-opinion")
    S["S26b"] = KSW(["E13_043", "E13_044"], "doc-norman")
    S["S27"] = KSW(["E13_045"], "photo-fdr-morgenthau", zone="lower")
    # ---- Break ----
    S["S28"] = DP("doc-frbny-gold-moves",
                  "FEDERAL RESERVE BANK OF NEW YORK · 1934",
                  move="pan-v")
    def _s29(s, e):
        dur = round(e - s, 3)
        return chart("AnimatedLineChart", "photo-double-eagle-1908",
                     {"chart": {"points": [
                         {"x": 1792, "label": "1792", "value": 19.39,
                          "valueText": "$19.39", "claim": "C50"},
                         {"x": 1837, "label": "1837", "value": 20.67,
                          "claim": "C14"},
                         {"x": 1934, "label": "1934", "value": 35.00,
                          "valueText": "$35.00", "claim": "C28"},
                         {"x": 1971, "label": "1971", "value": 38.00,
                          "claim": "C51"},
                         {"x": 1973, "label": "1973", "value": 42.22,
                          "valueText": "$42.22", "claim": "C52"}],
                         "reveal": [0.4, round(dur * 0.7, 3)],
                         "out": dur, "unit": "$"}},
                     "THE PRICE OF GOLD, BY LAW",
                     "COINAGE ACT 1792 · GOLD RESERVE ACT 1934 · "
                     "PUB. L. 92-268 (1972) · PUB. L. 93-110 (1973)",
                     s, e)
    S["S29"] = _s29
    S["S30"] = NCF(lambda s, e: nc(
        "doc-frbny-goldstock", 2800, 0,
        "MILLION DOLLARS",
        A("E13_048", "to", "billion", 0, 2800, s,
          final_onset=True), s, e,
        kicker="THE TREASURY'S WRITE-UP · JANUARY 31, 1934",
        prefix="$"))
    # S31: the episode's only QuoteCard — asset-less (see header).
    def _s31(s, e):
        dur = round(e - s, 3)
        onset = W_at("E13_049", "balance", s)
        reveal_start = max(0.3, min(onset - 1.75, 0.45))
        return {"template": "QuoteCard",
                "asset": None,
                "props": {
                    "quote": {"text": "the balance will be converted "
                                      "into the general fund of the "
                                      "Treasury",
                              "reveal": [round(reveal_start, 3),
                                         round(onset - 0.55, 3)],
                              "out": dur},
                    "attribution": {"text": "THE WHITE HOUSE · "
                                            "STATEMENT ON "
                                            "PROCLAMATION 2072",
                                    "reveal": [round(onset + 0.85, 3),
                                               round(onset + 1.45, 3)],
                                    "out": dur}}}
    S["S31"] = _s31
    # S32 zoom revised at the stills stage (2026-12-02, preflight
    # round): at the pan-zoom default 1.3 the shot RENDERED in the
    # pilot but the toolchain still_preflight manifest failed the
    # landing containment check (the 0.769² focus vs the clamped
    # 1.5 landing window — the baraban class). At zoom 1.7 the
    # focus sits inside the landing window under both layouts.
    S["S32"] = DP("doc-res-clause", None,
                  band_none=BAND_NONE_MEASURER, move="pan-zoom",
                  zoom=1.7)
    S["S33"] = KSW(["E13_051", "E13_052"], "doc-norman-p241")
    S["S34"] = DP("doc-perry", None, move="push-in")
    S["S35"] = KSEG([("E13_053", 27, 54)], "doc-perry-p332")
    # ---- Ledger ----
    S["S36"] = KSEG([("E13_054", 0, 29)],
                    "photo-double-eagle-1933-rev")
    S["S36b"] = NCF(lambda s, e: nc(
        "doc-frbny-imports", 14.33, 2,
        "THE DIFFERENCE, PER OUNCE",
        A("E13_054", "a", "thirty-three", 0, 14.33, s),
        s, e, kicker="PAID · THE SURRENDER PRICE VS. THE NEW PRICE",
        prefix="$"))
    S["S37"] = KSW(["E13_055"], "doc-perry-syllabus2")
    S["S38"] = DP("doc-uebersee", None, move="pan-v")
    S["S39"] = NCF(lambda s, e: nc(
        "doc-gra-fund", 2000, 0,
        "MILLION DOLLARS · INTO THE STABILIZATION FUND",
        A("E13_058", "profit", "dollars", 0, 2000, s), s, e,
        kicker="PROFITTED · THE TREASURY", prefix="$"))
    def _s40(s, e):
        dur = round(e - s, 3)
        return chart("AnimatedLineChart", "doc-frbny-reserves",
                     {"chart": {"points": [
                         {"x": 1929, "label": "1929", "value": 4284,
                          "valueText": "$4,284M", "claim": "C47"},
                         {"x": 1930, "label": "1930", "value": 4593,
                          "claim": "C47"},
                         {"x": 1931, "label": "1931", "value": 4460,
                          "claim": "C47"},
                         {"x": 1932, "label": "1932", "value": 4513,
                          "claim": "C47"},
                         {"x": 1933, "label": "1933", "value": 4323,
                          "claim": "C47"},
                         {"x": 1934, "label": "1934", "value": 8238,
                          "valueText": "$8,238M", "claim": "C47",
                          "breakFromPrevious": {
                              "kind": "revaluation",
                              # Note shortened at the chart
                              # conversion (2026-12-03): the
                              # golden's full note ("Revalued at
                              # $35 an ounce — the price changed,
                              # not the pile") renders clear at
                              # 1080p but cannot be placed clear
                              # inside the plot at 540p, where
                              # label sizes floor at 22px while
                              # the geometry scales (bisected
                              # against the 540p manifest:
                              # "Revalued at $35 an ounce" and
                              # even "Revalued at $35/oz" fail;
                              # this 15-char form passes). The
                              # full caveat travels in cue 059b's
                              # narration, as designed.
                              "note": "Revalued to $35"}},
                         {"x": 1935, "label": "1935", "value": 10125,
                          "claim": "C47"},
                         {"x": 1936, "label": "1936", "value": 11258,
                          "claim": "C47"},
                         {"x": 1937, "label": "1937", "value": 12760,
                          "valueText": "$12,760M", "claim": "C47"}],
                         "reveal": [0.4, round(dur * 0.7, 3)],
                         "out": dur, "unit": "$M"}},
                     "THE GOLD STOCK, IN DOLLARS",
                     # Source shortened at the stills stage
                     # (2026-12-02, preflight round): the frozen
                     # layout renders a chart's credit FROM
                     # props.source, and the full declaration
                     # (year-end, millions of dollars, post-1934 at
                     # the $35 valuation, foreign inflow included)
                     # measured 1,951 px — wider than the frame.
                     # The credit names the source; the full
                     # declaration stays in design.md's CHART B
                     # entry and the caveat travels in cue 059b's
                     # narration, as designed.
                     "FEDERAL RESERVE BANK OF NEW YORK · 1934", s, e)
    S["S40"] = _s40
    S["S41"] = KSEG([("E13_059", 39, 57)], "doc-frbny-statement")
    S["S42"] = KSEG([("E13_060", 0, 31)], "photo-assay-truck")
    S["S43"] = DP("doc-farber", None, move="push-in")
    # S44 zoom revised at the stills stage (2026-12-02): at the
    # pan-zoom default zoom 1.3 the focus is sized 0.769², but the
    # layout clamps the landing zoom to the 1.5 floor, whose window
    # is smaller than the focus — the pan-zoom containment check
    # (the landing must hold the focus's last half) fails. At zoom
    # 1.7 the focus (0.588²) sits inside the landing window and the
    # move renders as designed (trialled in data.json, landing
    # frame viewed: the opinion's scrap-gold facts legible).
    S["S44"] = DP("doc-baraban", None, move="pan-zoom", zoom=1.7)
    S["S45"] = DP("doc-ruffino", None, move="push-in")
    S["S46"] = KSW(["E13_061", "E13_062"], "doc-frbny-liabilities")
    S["S47"] = KSW(["E13_063"], "photo-indian-eagle-rev")
    # ---- Echo ----
    S["S48"] = PF("photo-fort-knox")
    S["S49"] = KSW(["E13_065"], "photo-assay-storage")
    S["S50"] = KSW(["E13_066"], "photo-gold-cert-10000")
    S["S51"] = KSW(["E13_067", "E13_068"], "photo-double-eagle-1933")
    S["S52"] = KSW(["E13_069"], "photo-double-eagle-1907-rev")
    S["S53"] = KSW(["E13_070", "E13_071"],
                   "photo-gold-cert-10000-rev")
    S["S54"] = KSW(["E13_072"], "doc-nortz")
    S["S54b"] = KSW(["E13_073"], "photo-fort-knox-vault")
    S["S55"] = PC("photo-supreme-court", "THE ORDER: FIVE MONTHS",
                  "THE LAW: FORTY YEARS")
    S["S56"] = lambda s, e: {
        "template": "EndCard", "asset": None,
        "props": {"card": {"kicker": "NEXT",
                           "title": "THE PANIC OF 1893",
                           "subline": "America's gold reserve "
                                      "runs dry.",
                           "reveal": [0.05, 0.16], "out": round(e - s, 3)}}}
    return S


# shot key -> [(cue, mode, split_word)]; consecutive shots split a
# cue at the ASR onset of the boundary word, or at a locked-token
# index in "tok" mode (builder semantics, E12 pattern).
DESIGN = [
    ("S1", [("E13_001", None, None)]),
    ("S2", [("E13_002", None, None)]),
    ("S3", [("E13_003", None, None)]),
    ("S4", [("E13_004", None, None)]),
    ("S5", [("E13_005", None, None)]),
    ("S5b", [("E13_006", None, None)]),
    ("S6", [("E13_007", None, None)]),
    ("S7", [("E13_008", None, None)]),
    ("S8", [("E13_009", None, None)]),
    ("S9", [("E13_010", None, None)]),
    ("S9b", [("E13_011", None, None), ("E13_012", None, None)]),
    ("S10", [("E13_013", None, None), ("E13_014", None, None)]),
    ("S11", [("E13_015", None, None)]),
    ("S12", [("E13_016", None, None)]),
    ("S12b", [("E13_017", None, None), ("E13_018", None, None)]),
    ("S13", [("E13_019", None, None), ("E13_020", None, None),
             ("E13_021", None, None)]),
    ("S14", [("E13_022", None, None), ("E13_023", None, None)]),
    ("S15", [("E13_024", None, None)]),
    ("S16", [("E13_025", None, None), ("E13_026", None, None),
             ("E13_027", None, None)]),
    ("S17", [("E13_028", None, None), ("E13_029", None, None)]),
    ("S18", [("E13_030", None, None)]),
    ("S19", [("E13_031", None, None)]),
    ("S20", [("E13_032", None, None)]),
    ("S21", [("E13_033", None, None)]),
    ("S22", [("E13_034", None, None)]),
    ("S23", [("E13_035", None, None)]),
    ("S24", [("E13_036", None, None), ("E13_037", None, None),
             ("E13_038", None, None), ("E13_039", None, None)]),
    ("S25", [("E13_040", None, None), ("E13_041", None, None)]),
    ("S26", [("E13_042", None, None)]),
    ("S26b", [("E13_043", None, None), ("E13_044", None, None)]),
    ("S27", [("E13_045", None, None)]),
    ("S28", [("E13_046", None, None)]),
    ("S29", [("E13_047", None, None)]),
    ("S30", [("E13_048", None, None)]),
    ("S31", [("E13_049", None, None)]),
    ("S32", [("E13_050", None, None)]),
    ("S33", [("E13_051", None, None), ("E13_052", None, None)]),
    ("S34", [("E13_053", None, None)]),
    ("S35", [("E13_053", "tok", 27)]),
    ("S36", [("E13_054", None, None)]),
    ("S36b", [("E13_054", "tok", 29)]),
    ("S37", [("E13_055", None, None)]),
    ("S38", [("E13_056", None, None), ("E13_057", None, None)]),
    ("S39", [("E13_058", None, None)]),
    ("S40", [("E13_059", None, None)]),
    ("S41", [("E13_059", "tok", 39)]),
    ("S42", [("E13_060", None, None)]),
    ("S43", [("E13_060", "tok", 31)]),
    ("S44", [("E13_060", "tok", 44)]),
    ("S45", [("E13_060", "tok", 52)]),
    ("S46", [("E13_061", None, None), ("E13_062", None, None)]),
    ("S47", [("E13_063", None, None)]),
    ("S48", [("E13_064", None, None)]),
    ("S49", [("E13_065", None, None)]),
    ("S50", [("E13_066", None, None)]),
    ("S51", [("E13_067", None, None), ("E13_068", None, None)]),
    ("S52", [("E13_069", None, None)]),
    ("S53", [("E13_070", None, None), ("E13_071", None, None)]),
    ("S54", [("E13_072", None, None)]),
    ("S54b", [("E13_073", None, None)]),
    ("S55", [("E13_074", None, None), ("E13_075", None, None)]),
    ("S56", []),
]
