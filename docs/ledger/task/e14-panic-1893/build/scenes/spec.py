#!/usr/bin/env python3
"""E14 shot spec — The Panic of 1893.

Design authority: packet build/scenes/design.md (with its sourcing
amendments 1-12, which govern where they conflict).

- Quotes: exactly ONE verbatim quotation in the episode — Cleveland's
  "$100,000,000 has been regarded as an adequate amount to
  accomplish its object." (quotes-plan C13, cue E14_019), carried by
  the single asset-less QuoteCard at S16 (E12 S42 / E13 S31 ruling:
  the QuoteCard plate cannot clear a photographic face, so the bare
  card rides the designed backdrop). The card's text is the plan's
  text verbatim, quotation marks included — the exact substring of
  the locked sentence.
- Successors only: DualLineChart2 (S34), ShareDonut2 (S48),
  TimelineChart2 (S60) — first production use of lib-2.12. The old
  chart names are refused by the validator from episode 14.
- CHART A binds no points (the screened-clean LAB_03 pattern: the
  chart's reveal carries the fall; A12 binds densely or not at all).
  Its two unlabelled mid points (AUG/SEP 1893, ~96/~93) are the
  Annual Reports' monthly readings as recorded at Gate 1 — drawn,
  not labelled with figures. CHART B binds its total and all three
  segments (LAB_05 pattern — its beats are dense). CHART C binds
  NOTHING (amendment 13): its spoken beats sit 3.6–8.1 s apart, so
  A12's dense-or-nothing rule forbids the sparse binding the first
  build attempted; it ships on the LAB_04 unbound pattern.
- Bands: none. The frozen measurer refused or failed all four
  DocPage scans (bands-plan.md records the verdicts); the four
  DocPages ship framed with BAND_NONE_MEASURER. DocPage moves never
  repeat adjacently: push-in, pan-v, pan-v, push-in (amendment 17:
  the pan-zoom is unrepresentable on an unbanded page).
- Heroes (D1): S34 (the reserve chart), S60 (the timeline chart),
  S5 (the Treasury building). Motif: the period map once, S55.
- No split cues: every shot takes whole cues; S30's NumberCard
  declares cues 037+038 and anchors on 038's figure; S53's
  NumberCard takes cue 078 whole (the peak rides as narration —
  design amendment 12).
- Statement text is always the locked tokens (words mode), so no
  authored group text can drift from the lock.
"""

FOCAL = {
    # Owner fix round (2026-12-04, build/scenes/owner-fix-round.md):
    # focal Y re-aimed so each dominant-face shot's zoom point sits
    # in the eye band, measured through the face gate's own chain
    # (photo_chain at the final probe frame), subject to the frozen
    # face gate (no plate may cover an eye) and the authoring
    # bounds (validator proximity floor; geometry floor: the focal
    # point itself must stay in frame at scale 1.2, focal y >=
    # 0.0833). Carlisle takes the exact solved value (delta 0.00).
    # Cleveland takes 0.185 (band solve 0.2275 pulled down until a
    # member sub-detection's landmark clears plate-2). Sherman,
    # Cleveland-2, Morgan-2 and Bryan take their binding floor
    # (geometry 0.086 for Sherman/Morgan-2; proximity 0.095 /
    # 0.1685 for Cleveland-2/Bryan) with a measured residual. The
    # gold eagle takes 0.28 with its statement moved to the lower
    # zone (the centre plate crossed the head's eye line at every
    # legal focal). Morgan (E14_61) was the documented exception
    # at the sealed centre crop (band solve 0.1752; NO focal/
    # camera/zone in the authoring space satisfied the face gate
    # with the eyes off the frame edge — proof in
    # owner-fix-round.md) and is CURED by the pool-layer re-crop
    # recorded there (wider crop of the LOC original, face
    # left-of-centre, process_assets.py CROP table): at the new
    # crop the exact eye-line solve is y 0.4908 (delta 0.000,
    # eyes at screen y 0.500, gate PASS, camera unchanged).
    # In every cured shot the eyes leave the frame edge for the
    # upper-middle. X values unchanged (the defect was vertical).
    # SUPERSEDED IN PART by the natural-framing round (the CAMERA
    # table below): the owner ruled that curing the eye line by
    # centring the face was itself the wrong framing — five of
    # these focal Y values were re-anchored on the photos'
    # natural compositions and all eight shots took explicit
    # cameras; Cleveland's focal Y stands (its window is pinned
    # by the plates, see the CAMERA note) and its cure now comes
    # from the wider start and gentler push.
    "photo-cleveland": {"x": 0.38, "y": 0.22},
    "photo-cleveland-2": {"x": 0.48, "y": 0.095},
    "photo-sherman": {"x": 0.53, "y": 0.07},
    "photo-carlisle": {"x": 0.47, "y": 0.3872},
    "photo-morgan": {"x": 0.3515, "y": 0.32},
    "photo-morgan-2": {"x": 0.45, "y": 0.086},
    "photo-bryan": {"x": 0.41, "y": 0.1684},
    "photo-gold-eagle": {"x": 0.44, "y": 0.206},
    "photo-cash-room": {"x": 0.62, "y": 0.47},
    # validator round 1: focals set on the pool's recorded face
    # boxes (focal/face audit) — the engraved note portraits, the
    # Somerville clerk, the bank-run crowd's principal face, the
    # Coxey line's nearest man, Hamilton on the 1880 $20.
    "photo-note-1890-1": {"x": 0.32, "y": 0.36},
    "photo-greenback": {"x": 0.20, "y": 0.56},
    "photo-note-1890-20": {"x": 0.25, "y": 0.38},
    "photo-note-1890-100": {"x": 0.77, "y": 0.40},
    "photo-teller": {"x": 0.82, "y": 0.41},
    "photo-bank-run": {"x": 0.49, "y": 0.67},
    "photo-unemployed": {"x": 0.86, "y": 0.57},
    "photo-greenback-2": {"x": 0.20, "y": 0.42},
}
PAGE_FOCAL = {"x": 0.50, "y": 0.40}


def focal_for(asset):
    return FOCAL.get(asset, PAGE_FOCAL)


# Natural-framing round (owner correction, 2026-12-04, after the
# fix round above): the fix round solved the eye line by moving
# the cover WINDOW onto the face — the face sat centred and
# filled the frame, the torso never appeared, and the zoom ran
# to the frame centre. The owner rejected that: a shot starts
# from the photo's NATURAL composition (head + torso, as much as
# the asset holds) and the camera travels TOWARD THE EYES,
# ending head-and-shoulders with the eyes on the eye band and
# the face not filling the frame. CAMERA below re-derives the
# eight dominant-face shots' paths on that rule (start scale
# 1.00 = the widest cover framing; a gentle push; tx keeps each
# shot's established drift direction), with the FOCAL values
# above re-anchoring the window on the natural composition.
# Every (focal, camera) pair was proven against the frozen face
# gate (run_face_layer oracle) before landing, and the end
# framings were frame-verified on the re-rendered stills
# (build/scenes/natural-framing-round.md). Asset limits,
# recorded not hidden: photo-cleveland's head is 0.357 of its
# photo height and the 16:9 cover slice is 0.387 — no cover
# framing of it shows the torso, and its window is further
# pinned by the right-zone plates (a weak sub-detection's
# phantom eye at source (1294, 1177) must stay below plate-3);
# it takes the widest start and the gentlest legal push.
# photo-morgan's cured crop is itself a close head-and-
# shoulders portrait (head 0.86 of crop height); it keeps that
# crop and takes the widest start with the drift carrying the
# face further left, off the plates.
# GATE-MEASURED PASS (same day, after the zoom-framing gate
# landed on main): every pair above was also measured with the
# gate's own assessor (zoom_framing_check: (a) end centre vs
# eye height <= 0.25 face heights; (b1) end face height
# <= 0.75; (b2) start window reaches past the face box where
# the asset holds more; (b3) recorded face < 0.60 of the asset
# height). Two values moved for the gate: the gold eagle's
# focal Y 0.2327 -> 0.206 (dy +0.340 -> +0.243, PASS) and
# photo-morgan's wider pools (the uncropped portrait and a
# full-height crop, tried for (b3)) were both proven
# impossible under the frozen face gate — the pincer and the
# cravat-phantom proofs are in the round record — so the
# 822x590 cure crop and its proven pair (focal (0.3515, 0.32),
# camera 1.00 -> 1.12, tx -8 -> -10) stand, with the zoom
# gate's (b1) 1.154 / (b3) 0.808 recorded as this asset's
# residuals: the two gates conflict on this source and the
# frozen preflight is the binding one for E14. The residuals that no
# legal authoring value can clear are recorded per shot in
# build/scenes/natural-framing-round.md: Cleveland (b1) 1.07
# (its head alone is 0.92 of the frame at minimum cover) and
# Morgan (b1) 0.865 (a width-bound asset: cover scale 1.879
# amplifies the face; 0.786 is its floor at scale 1.00 before
# the mandatory 0.10 scale travel), and the (a) residuals of
# Sherman / Cleveland-2 / Morgan-2 / Bryan, whose focals sit
# at the validator's proximity floor — the exact floor-bound
# class the gate's DECISIONS entry records as sealed history.
# BELL CABINET-ORIGINAL SWAP (fix round, same day): the owner,
# viewing the sample, ordered the first character shot to start
# from the full picture with the torso visible. photo-cleveland
# is now the Bell cabinet-card original itself (LCCN
# 2001696910, 2759x4096, the full card: head, shoulders, chest
# and torso), replacing the restored tight crop. On this asset
# the assessor passes every natural-framing prong (start fill
# 0.702, share 0.266, start shows top+bottom, dy -0.045) — but
# the frozen motion floor (scale travel >= 0.10) forces an end
# fill of 0.772 on the gate's enumeration (0.806 on the
# recorded face box) against the 0.75 cap: the two frozen
# constants collide and no legal authoring value closes the
# gap. Per the coordinator's recorded ruling (the owner's order
# resolves the collision for this shot; a continuous push to
# the largest scaleTo keeping end fill <= 0.75 is not a static
# shot), E14_01 takes scaleTo 1.022 — end fill 0.717 (gate
# enumeration) / 0.749 (recorded box) — under a ONE-SHOT
# exception to check_render's photo-motion floor, named in
# build/scenes/fix-round-record.md. Not a spec change.
CAMERA = {
    "photo-cleveland": {"scaleFrom": 1.00, "scaleTo": 1.022,
                        "txFrom": -10.0, "txTo": -8.0},
    "photo-sherman": {"scaleFrom": 1.00, "scaleTo": 1.14,
                      "txFrom": -1.2, "txTo": 1.2},
    "photo-cleveland-2": {"scaleFrom": 1.00, "scaleTo": 1.14,
                          "txFrom": -1.2, "txTo": 1.2},
    "photo-carlisle": {"scaleFrom": 1.00, "scaleTo": 1.10,
                       "txFrom": -1.2, "txTo": 1.2},
    "photo-gold-eagle": {"scaleFrom": 1.00, "scaleTo": 1.14,
                         "txFrom": -1.2, "txTo": 1.2},
    "photo-morgan": {"scaleFrom": 1.00, "scaleTo": 1.12,
                     "txFrom": -8.0, "txTo": -10.0},
    "photo-morgan-2": {"scaleFrom": 1.00, "scaleTo": 1.14,
                       "txFrom": 1.2, "txTo": -1.2},
    "photo-bryan": {"scaleFrom": 1.00, "scaleTo": 1.30,
                    "txFrom": 1.2, "txTo": -1.2},
}


def camera_for(asset):
    cam = CAMERA.get(asset)
    return dict(cam) if cam else None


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
        props["caption"] = {"text": caption, "reveal": cap_reveal,
                            "out": dur}
    w = round(focus_size if focus_size is not None else 1.0 / zoom, 4)
    cx, cy = focus_center if focus_center is not None else (0.5, 0.5)
    props["focus"] = {"x0": round(cx - w / 2, 4),
                      "y0": round(cy - w / 2, 4),
                      "x1": round(cx + w / 2, 4),
                      "y1": round(cy + w / 2, 4)}
    out = {"template": "DocPage", "asset": asset, "props": props}
    if band_none:
        out["props_extra_band_none"] = band_none
    if passage:
        out["props_extra_passage"] = {"lines": [int(passage[0]),
                                                int(passage[1])]}
    return out


# The four DocPages ship framed and unbanded: the frozen line
# measurer refused both Statutes pages outright, declared the
# Richardson page's block PARTIAL, and returned a title-block-only
# inventory for the repeal page (bands-plan.md records the
# verdicts).
BAND_NONE_MEASURER = (
    "the spoken passage is carried by this framed page itself; "
    "the frozen line measurer cannot ground a derived band on "
    "this scan (bands-plan.md records the measurement verdict), "
    "so the page ships unbanded")


def build_spec(H):
    ks_words, ks_words2 = H.ks_words, H.ks_words2
    nc, qc, chart = H.nc, H.qc, H.chart
    A, W_at = H.anchors_for, H.W_at

    def KSW(cues, asset, zone="center"):
        def f(s, e):
            b = (ks_words(cues[0], asset, s, e, zone) if len(cues) == 1
                 else ks_words2(cues, asset, s, e, zone))
            b["props"]["focal"] = focal_for(asset)
            cam = camera_for(asset)
            if cam:
                b["props"]["camera"] = cam
            return b
        return f

    def KSG(cue_list, asset, zone="center"):
        # Groups mode (one group per cue): for shots whose last
        # word lands <0.55 s before the window end, words mode
        # cannot satisfy the tail rule — the group onset carries
        # the completion instead (E13's S9/S14 pattern).
        def f(s, e):
            groups = []
            for c in cue_list:
                t = H.cue_text(c)
                groups.append((t, c, t.split()[0]))
            text = " ".join(g[0] for g in groups)
            b = H.ks_groups(text, groups, asset, s, e, zone)
            b["props"]["focal"] = focal_for(asset)
            cam = camera_for(asset)
            if cam:
                b["props"]["camera"] = cam
            return b
        return f

    def NCF(fn):
        def f(s, e):
            b = fn(s, e)
            if "focal" not in b["props"]:
                b["props"]["focal"] = focal_for(b["asset"])
            return b
        return f

    def DP(asset, caption, band_none=None, zoom=None, move="push-in"):
        if zoom is None:
            zoom = 1.3 if move in ("pan-v", "pan-zoom") else 1.7
        def f(s, e):
            return docpage(asset, caption, s, e, band_none=band_none,
                           zoom=zoom, camera_move=move)
        return f

    def MS(asset):
        # No props.path (E13 S17 precedent, cold-review ruling): the
        # period map itself carries the shot on its camera drift.
        def f(s, e):
            return {"template": "MapShot", "asset": asset,
                    "props": {"focal": focal_for(asset)}}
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
    # S1/S61 camera: the CAMERA table's leftward drift carries
    # the portrait left, off the right-zone statement plates —
    # the face layer's eye/area rules measured the seed path's
    # plates over both faces (preflight rounds 1-3). The drift
    # is the shot's camera move, recorded in props like every
    # other camera.
    S["S1"] = KSW(["E14_001"], "photo-cleveland", zone="right")
    S["S2"] = NCF(lambda s, e: nc(
        "doc-ar1895-contract", 62315400, 0,
        "IN BONDS, SOLD TO THE SYNDICATE",
        A("E14_002", "The", "$62,315,400", 0, 62315400, s,
          final_onset=True),  # count restored under NumberCard2
        # (lib-2.14): amendment 15's static value superseded by
        # the R8-F4 root fix — see the fix-round addendum
        s, e, kicker="THE CONTRACT · FEBRUARY 8, 1895", prefix="$",
        template="NumberCard2"))
    S["S3"] = KSW(["E14_003"], "photo-double-eagle")
    S["S4"] = NCF(lambda s, e: nc(
        "doc-ar1895-reserve", 41340181, 0,
        "THE GOLD RESERVE · FEBRUARY 8, 1895",
        A("E14_004", "The", "$41,340,181", 0, 41340181, s,
          final_onset=True),  # count restored under NumberCard2
        # (lib-2.14) — see the fix-round addendum
        s, e, kicker="AT THE SIGNING", prefix="$",
        template="NumberCard2"))
    S["S5"] = KSW(["E14_005"], "photo-treasury-bldg")
    # ---- Question ----
    S["S6"] = KSW(["E14_006", "E14_007"], "photo-capitol")
    S["S7"] = KSW(["E14_008"], "photo-main-street")
    S["S8"] = KSW(["E14_009", "E14_010"], "photo-gold-vault")
    S["S9"] = KSG(["E14_011"], "photo-note-1890-1")
    S["S10"] = KSG(["E14_012"], "photo-gold-bars")
    S["S11"] = KSW(["E14_013"], "photo-congress")
    S["S12"] = KSG(["E14_014"], "photo-sherman", zone="lower")
    # ---- Rules ----
    S["S13"] = KSW(["E14_015"], "photo-treasury-bldg-2")
    S["S14"] = KSW(["E14_016"], "photo-greenback")
    S["S14b"] = KSW(["E14_017"], "photo-double-eagle-rev")
    S["S15"] = KSW(["E14_018"], "doc-ar1893-reserve-table")
    # S16: the episode's only QuoteCard — asset-less (see header).
    def _s16(s, e):
        dur = round(e - s, 3)
        onset = W_at("E14_019", "$100,000,000", s)
        reveal_start = max(0.3, min(onset - 1.75, 0.45))
        return {"template": "QuoteCard", "asset": None,
                "props": {
                    "quote": {"text": "\"$100,000,000 has been "
                                      "regarded as an adequate "
                                      "amount to accomplish its "
                                      "object.\"",
                              "reveal": [round(reveal_start, 3),
                                         round(onset - 0.55, 3)],
                              "out": dur},
                    "attribution": {
                        "text": "PRESIDENT CLEVELAND · DECEMBER 1894",
                        "reveal": [round(onset + 0.85, 3),
                                   round(onset + 1.45, 3)],
                        "out": dur}}}
    S["S16"] = _s16
    S["S17"] = KSW(["E14_020", "E14_021"], "photo-cleveland-2",
                   zone="lower")
    S["S18"] = KSW(["E14_022"], "photo-senate")
    S["S19"] = DP("doc-sherman-act",
                  "THE SHERMAN SILVER PURCHASE ACT · 1890",
                  band_none=BAND_NONE_MEASURER, move="push-in")
    S["S20"] = KSG(["E14_024", "E14_025"], "photo-carlisle",
                   zone="lower")
    # ---- Machine ----
    S["S21"] = KSW(["E14_026"], "photo-mint", zone="right")
    S["S22"] = KSG(["E14_027"], "photo-silver-vault")
    S["S23"] = KSW(["E14_028"], "photo-note-1890-20")
    S["S24"] = KSW(["E14_029"], "photo-subtreasury")
    S["S25"] = KSW(["E14_030"], "photo-gold-coins")
    S["S26"] = KSW(["E14_031", "E14_032"], "photo-gold-eagle",
                   zone="lower")
    S["S27"] = KSW(["E14_033"], "photo-note-1890-20-rev")
    S["S28"] = DP("doc-cleveland-message-1893",
                  "THE PRESIDENT'S MESSAGE · AUGUST 1893",
                  band_none=BAND_NONE_MEASURER, move="pan-v")
    S["S29"] = KSW(["E14_035", "E14_036"], "photo-mint-press")
    S["S30"] = NCF(lambda s, e: nc(
        "doc-ar1894-silver", 155931002, 0,
        "PAID IN TREASURY NOTES FOR SILVER",
        A("E14_038", "In", "$155,931,002", 0, 155931002, s,
          final_onset=True),  # count restored under NumberCard2
        # (lib-2.14) — see the fix-round addendum
        s, e, kicker="THE SILVER ACCOUNT · 1890–1893", prefix="$",
        template="NumberCard2"))
    S["S31"] = KSW(["E14_039"], "doc-ar1893-notes")
    S["S32"] = NCF(lambda s, e: nc(
        "photo-note-1890-100", 147000000, 0,
        "OR MORE BY JULY 15, 1893",
        A("E14_040", "By", "$147,000,000", 0, 147000000, s,
          final_onset=True),
        s, e, kicker="TREASURY NOTES OF 1890", prefix="$"))
    S["S33"] = KSW(["E14_041", "E14_042"], "photo-silver-dollar")
    # S34 — CHART A (DualLineChart2): the reserve against the custom.
    def _s34(s, e):
        dur = round(e - s, 3)
        pts = [("MAR 1893", 100.98, "~$101M"),
               ("APR 1893", 97.01, "$97.0M"),
               ("AUG 1893", 96.0, None),
               ("SEP 1893", 93.0, "~$93M")]
        mk = lambda rows: [{"label": l, "value": v,
                            **({"valueText": t} if t else {})}
                           for l, v, t in rows]
        return chart("DualLineChart2", "doc-ar1894-reserve",
                     {"chart": {
                         "series": [
                             {"name": "RESERVE", "points": mk(pts)},
                             {"name": "THE CUSTOM",
                              "points": mk([(l, 100.0,
                                             "$100M" if i in (0, 3)
                                             else None)
                                            for i, (l, v, t)
                                            in enumerate(pts)])}],
                         "reveal": [0.4, round(dur * 0.75, 3)],
                         "out": dur}},
                     "THE RESERVE, MONTH BY MONTH",
                     "FORD · CLEVELAND'S MESSAGE · CARLISLE'S LETTER", s, e)
    S["S34"] = _s34
    S["S35"] = KSW(["E14_047"], "doc-cleveland-message-1894")
    # S36/S37 un-merged (amendment 13): the merged four-cue
    # statement broke the 40-word cap in every mode; S36 takes the
    # restored coin-bags vault photograph (LOC 2016852671).
    S["S36"] = KSW(["E14_048", "E14_049"], "photo-gold-vault-bags")
    S["S37"] = KSW(["E14_050", "E14_051"], "photo-gold-vault-crop")
    # ---- Warning ----
    S["S38"] = KSW(["E14_052", "E14_053", "E14_054"], "photo-london")
    S["S39"] = KSW(["E14_055"], "photo-bank-of-england")
    S["S40"] = KSW(["E14_056"], "photo-reading-rr")
    S["S41"] = KSW(["E14_057", "E14_058"], "doc-reading-news")
    S["S42"] = KSW(["E14_059"], "photo-country-bank")
    S["S43"] = KSW(["E14_060", "E14_061"], "photo-teller",
                   zone="lower")
    # ---- Break ----
    S["S44"] = KSW(["E14_062"], "photo-nyse")
    S["S45"] = KSW(["E14_063"], "doc-newspaper-crash")
    S["S46"] = KSW(["E14_064", "E14_065"], "photo-wall-street")
    S["S47"] = KSW(["E14_066"], "photo-bank-run")
    # S48 — CHART B (ShareDonut2): the Comptroller's count.
    def _s48(s, e):
        dur = round(e - s, 3)
        # The total ships UNBOUND (amendment 14): its anchor sits
        # at 6.55 s, the first segment's at 14.97 s — binding it
        # leaves a 7.07 s A12 freeze-gap across cue 067's
        # liabilities clause, and no donut element corresponds to
        # that clause. The three segments stay bound (dense).
        # Its label is capped at 16 chars by the layout (the
        # narration and the chart's source line carry "national").
        total = {"label": "BANKS SUSPENDED", "value": 158,
                 "valueText": "158"}
        segs = [
            {"label": "RESUMED", "value": 86, "valueText": "86",
             **bound("E14_068", "86 of them resumed business", s)},
            {"label": "RECEIVERS", "value": 65, "valueText": "65",
             **bound("E14_069", "65 were insolvent", s)},
            {"label": "EXAMINERS", "value": 7, "valueText": "7",
             **bound("E14_070", "7 were still in examiners' hands",
                     s)}]
        return chart("ShareDonut2", "doc-occ-1893-p3",
                     {"chart": {"segments": segs, "total": total,
                                "highlight": "RECEIVERS",
                                "reveal": [0.4, round(dur * 0.8, 3)],
                                "out": dur}},
                     "THE COMPTROLLER'S COUNT",
                     "REPORT OF THE COMPTROLLER OF THE CURRENCY · 1893",
                     s, e)
    S["S48"] = _s48
    S["S49"] = KSW(["E14_071", "E14_072"], "doc-occ-1893")
    S["S50"] = KSW(["E14_073"], "doc-occ-1893-p2")
    S["S51"] = KSW(["E14_074", "E14_075"], "photo-frozen")
    S["S52"] = KSW(["E14_076", "E14_077"], "photo-clearinghouse")
    S["S53"] = NCF(lambda s, e: nc(
        "doc-newspaper-banks", 41500000, 0,
        "OF CLEARING-HOUSE CERTIFICATES ISSUED",
        A("E14_078", "$41,500,000", "all;", 0, 41500000, s),
        s, e, kicker="NEW YORK · SUMMER 1893", prefix="$"))
    S["S55"] = MS("map-us-1893")
    # ---- Ledger ----
    S["S56"] = KSW(["E14_081"], "photo-ledger-book")
    S["S57"] = DP("doc-repeal", "THE REPEAL · NOVEMBER 1, 1893",
                  band_none=BAND_NONE_MEASURER, move="pan-v")
    S["S58"] = KSW(["E14_084", "E14_085"], "photo-depression")
    S["S59"] = KSW(["E14_086"], "photo-note-1890-1000-rev")
    # S60 — CHART C (TimelineChart2): the fund after the repeal.
    def _s60(s, e):
        dur = round(e - s, 3)
        # Unbound (amendment 13, the LAB_04 pattern): the spoken
        # beats are 3.6–8.1 s apart, so binding them trips A12's
        # freeze-gap rule — bind densely or not at all.
        # Amendment 16: the layout caps TimelineChart milestones
        # at FOUR (the base template's limits, inherited by the
        # successor) and milestone labels at 24 chars — the eight
        # designed milestones were unrepresentable. The four that
        # carry the spine: the three dated reserve levels (in the
        # LAB_04 specimen's own $M label form; the exact figures
        # are spoken and stand on S4's card and the AR pages) and
        # the second bond issue. The first issue and the two
        # withdrawals remain in the event bars and the narration.
        ms = [
            {"at": "1894-01", "label": "$74.1M · JAN 1894"},
            {"at": "1894-07", "label": "$64.9M · JUL 1894"},
            {"at": "1894-11", "label": "SECOND ISSUE · NOV 1894"},
            {"at": "1895-02", "label": "$41.3M · FEB 1895"}]
        return chart("TimelineChart2", "doc-ar1895-table",
                     {"chart": {
                         "axis": {"from": "1894-01", "to": "1895-07"},
                         "events": [
                             {"label": "BONDS SOLD — FEBRUARY",
                              "from": "1894-02", "to": "1894-03"},
                             {"label": "BONDS SOLD — NOVEMBER",
                              "from": "1894-11", "to": "1894-12"},
                             {"label": "THE CONTRACT",
                              "from": "1895-02", "to": "1895-06"}],
                         "milestones": ms,
                         "reveal": [0.4, round(dur * 0.8, 3)],
                         "out": dur}},
                     "THE FUND, AFTER THE REPEAL",
                     "CARLISLE'S LETTER · TREASURY ANNUAL REPORT 1895", s, e)
    S["S60"] = _s60
    S["S61"] = KSW(["E14_093", "E14_094", "E14_095"],
                   "photo-morgan", zone="right")
    S["S62"] = KSW(["E14_096"], "doc-ar1895-syndicate")
    S["S63"] = KSG(["E14_097"], "doc-book-f21")
    S["S64"] = KSW(["E14_098", "E14_099"], "doc-book-088")
    S["S65"] = KSW(["E14_100", "E14_101"], "photo-steamer")
    S["S66"] = KSW(["E14_102", "E14_103", "E14_104"],
                   "photo-unemployed", zone="lower")
    S["S67"] = KSG(["E14_105"], "photo-main-street-bank")
    S["S68"] = KSW(["E14_106", "E14_107", "E14_108"], "photo-morgan-2",
                   zone="lower")
    # ---- Echo ----
    S["S69"] = KSW(["E14_109"], "doc-ar1895-text3")
    S["S70"] = NCF(lambda s, e: nc(
        "photo-gold-delivery", 107571230, 0,
        "THE GOLD RESERVE · JULY 8, 1895",
        A("E14_110", "By", "$107,571,230", 0, 107571230, s,
          final_onset=True),  # count restored under NumberCard2
        # (lib-2.14) — see the fix-round addendum
        s, e, kicker="ABOVE THE OLD LINE AGAIN", prefix="$",
        template="NumberCard2"))
    S["S71"] = KSW(["E14_111", "E14_112"], "photo-bryan",
                   zone="lower")
    S["S72"] = KSW(["E14_113"], "photo-note-1890-5")
    S["S73"] = DP("doc-gold-standard-act",
                  "THE GOLD STANDARD ACT · 1900",
                  band_none=BAND_NONE_MEASURER, move="push-in")
    S["S74"] = KSG(["E14_116", "E14_117"], "photo-greenback-2")
    def _s75(s, e):
        b = H.pc("photo-cash-room", "A PROMISE WITH A NUMBER ON IT",
                 "THE PANIC OF 1893", s, e)
        b["props"]["focal"] = focal_for("photo-cash-room")
        # Top-anchored card: the bottom-anchored card's plate
        # crosses the vault's lower frame (a detector false
        # positive on the coin-bag folds stands there in the face
        # layer; the card also reads better over the shelf line).
        b["props"]["card"]["anchor"] = "top"
        return b
    S["S75"] = _s75
    S["S76"] = lambda s, e: {
        "template": "EndCard", "asset": None,
        "props": {"card": {"kicker": "NEXT",
                           "title": "THE BANK HOLIDAY",
                           "subline": "The week America closed every bank.",
                           "reveal": [0.05, 0.16],
                           "out": round(e - s, 3)}}}
    return S


# shot key -> [(cue, mode, split_word)]; E14 splits no cue — every
# shot takes whole cues (builder semantics, E13 pattern).
DESIGN = [
    ("S1", [("E14_001", None, None)]),
    ("S2", [("E14_002", None, None)]),
    ("S3", [("E14_003", None, None)]),
    ("S4", [("E14_004", None, None)]),
    ("S5", [("E14_005", None, None)]),
    ("S6", [("E14_006", None, None), ("E14_007", None, None)]),
    ("S7", [("E14_008", None, None)]),
    ("S8", [("E14_009", None, None), ("E14_010", None, None)]),
    ("S9", [("E14_011", None, None)]),
    ("S10", [("E14_012", None, None)]),
    ("S11", [("E14_013", None, None)]),
    ("S12", [("E14_014", None, None)]),
    ("S13", [("E14_015", None, None)]),
    ("S14", [("E14_016", None, None)]),
    ("S14b", [("E14_017", None, None)]),
    ("S15", [("E14_018", None, None)]),
    ("S16", [("E14_019", None, None)]),
    ("S17", [("E14_020", None, None), ("E14_021", None, None)]),
    ("S18", [("E14_022", None, None)]),
    ("S19", [("E14_023", None, None)]),
    ("S20", [("E14_024", None, None), ("E14_025", None, None)]),
    ("S21", [("E14_026", None, None)]),
    ("S22", [("E14_027", None, None)]),
    ("S23", [("E14_028", None, None)]),
    ("S24", [("E14_029", None, None)]),
    ("S25", [("E14_030", None, None)]),
    ("S26", [("E14_031", None, None), ("E14_032", None, None)]),
    ("S27", [("E14_033", None, None)]),
    ("S28", [("E14_034", None, None)]),
    ("S29", [("E14_035", None, None), ("E14_036", None, None)]),
    ("S30", [("E14_037", None, None), ("E14_038", None, None)]),
    ("S31", [("E14_039", None, None)]),
    ("S32", [("E14_040", None, None)]),
    ("S33", [("E14_041", None, None), ("E14_042", None, None)]),
    ("S34", [("E14_043", None, None), ("E14_044", None, None),
             ("E14_045", None, None), ("E14_046", None, None)]),
    ("S35", [("E14_047", None, None)]),
    ("S36", [("E14_048", None, None), ("E14_049", None, None)]),
    ("S37", [("E14_050", None, None), ("E14_051", None, None)]),
    ("S38", [("E14_052", None, None), ("E14_053", None, None),
             ("E14_054", None, None)]),
    ("S39", [("E14_055", None, None)]),
    ("S40", [("E14_056", None, None)]),
    ("S41", [("E14_057", None, None), ("E14_058", None, None)]),
    ("S42", [("E14_059", None, None)]),
    ("S43", [("E14_060", None, None), ("E14_061", None, None)]),
    ("S44", [("E14_062", None, None)]),
    ("S45", [("E14_063", None, None)]),
    ("S46", [("E14_064", None, None), ("E14_065", None, None)]),
    ("S47", [("E14_066", None, None)]),
    ("S48", [("E14_067", None, None), ("E14_068", None, None),
             ("E14_069", None, None), ("E14_070", None, None)]),
    ("S49", [("E14_071", None, None), ("E14_072", None, None)]),
    ("S50", [("E14_073", None, None)]),
    ("S51", [("E14_074", None, None), ("E14_075", None, None)]),
    ("S52", [("E14_076", None, None), ("E14_077", None, None)]),
    ("S53", [("E14_078", None, None)]),
    ("S55", [("E14_079", None, None), ("E14_080", None, None)]),
    ("S56", [("E14_081", None, None)]),
    ("S57", [("E14_082", None, None), ("E14_083", None, None)]),
    ("S58", [("E14_084", None, None), ("E14_085", None, None)]),
    ("S59", [("E14_086", None, None)]),
    ("S60", [("E14_087", None, None), ("E14_088", None, None),
             ("E14_089", None, None), ("E14_090", None, None),
             ("E14_091", None, None), ("E14_092", None, None)]),
    ("S61", [("E14_093", None, None), ("E14_094", None, None),
             ("E14_095", None, None)]),
    ("S62", [("E14_096", None, None)]),
    ("S63", [("E14_097", None, None)]),
    ("S64", [("E14_098", None, None), ("E14_099", None, None)]),
    ("S65", [("E14_100", None, None), ("E14_101", None, None)]),
    ("S66", [("E14_102", None, None), ("E14_103", None, None),
             ("E14_104", None, None)]),
    ("S67", [("E14_105", None, None)]),
    ("S68", [("E14_106", None, None), ("E14_107", None, None),
             ("E14_108", None, None)]),
    ("S69", [("E14_109", None, None)]),
    ("S70", [("E14_110", None, None)]),
    ("S71", [("E14_111", None, None), ("E14_112", None, None)]),
    ("S72", [("E14_113", None, None)]),
    ("S73", [("E14_114", None, None), ("E14_115", None, None)]),
    ("S74", [("E14_116", None, None), ("E14_117", None, None)]),
    ("S75", [("E14_118", None, None)]),
    ("S76", []),
]
