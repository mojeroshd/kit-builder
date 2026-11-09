# Frozen Studio v3/EP2 path — historical rules

These are the exact former rule lines for the frozen old path, preserved under S50. Mixed lines are historical quotations; their still-active portions remain in `docs/RULES.md`. Do not edit, extend or connect the old path to the lean path.

> - [C03] Fix root causes; never loosen checks except for the owner-approved document-text legibility decision in S45 (old path only; see S50); never hard-code exceptions, add per-item cases, blindly delete or destructively oversimplify.

> - [S02] Derive plan, fps and frame count from the selected handoff through one resolver for every reader, staging step, gate, diagnostic and render (old path only; see S50); give each handoff its own plan and preserve the EP2 plan.

> - [S03] Put each new shot type in every visual-type switch in the same task (old path only; see S50); never use episode-specific values in code or configuration.

- [S05] Classify and prove every Studio-authored on-screen text: use exact page quotations for content claims, `ASSETS.json` and stored metadata for citations, and the holding institution's English record for photo labels; replace unsuitable assets rather than translate or trust an aggregator copy. (old path only; see S50)

- [S09] Review every render and its real frames against truth and evidence, explanation, cartography and data honesty, composition, typography and colour, motion, continuity and pacing, and audio; report measured findings and fixes. (old path only; see S50)

- [S10] Use concurrency 1 on 2 CPU / 4 GB; treat any OOM as failure; use 960x540 test video and 1080p stills; block rendering when evidence or rendered-frame gates fail (old path only; see S50).

> - [S14] After each completed Studio step, pass relevant tests and evidence and frame gates (old path only; see S50) before pushing; merge only when the task is done.

- [S18] Follow the channel profile for chapter-start titles, fixed label zone and minimum two-second labels; use at most three text groups, fades of at most 0.5 seconds and check contrast on settled frames (old path only; see S50). For document shots, S46 defines text-group classification.

- [S19] Inventory per-handoff assumptions before a new handoff, keep each handoff's plan isolated and verify that a visual recipe explains each visual intent rather than relying on camera variety (old path only; see S50).

- [S20] Inspect contact sheets and moving frames at every review stage and turn visible defects into automatic rendered-frame checks where feasible (old path only; see S50).

- [S31] For every new handoff's document shots, show what the document is, including the court or agency, case or report title, and year, for exactly 1.5 seconds before any push-in, as fixed by S44. (old path only; see S50)

- [S32] Use one gentle ease-in-out push on a document shot; target a total scale of 2.0 times the establishing view and a scale speed of 0.25 times per second, with adjustments only within S44. (old path only; see S50)

- [S33] The highlight is one complete grammatical clause that carries the narrated claim, never cut mid-word or mid-phrase and never a 2-3 word fragment, sized so the reading-time gate passes within the shot, and fully inside the frame. The rest of that sentence and at least one line above and below stay visible and legible, unhighlighted, as page context classified as document background; context lines may be cropped at the left and right frame edges (prefer word boundaries). The reading-time rule applies to the highlighted clause only. Highlight in place on the page, never in a floating cut-out box. See S44 for composition bounds and S45–S46 for legibility and classification. (old path only; see S50)

- [S34] Show at most two Studio-authored text groups on a document shot: a bottom narration caption at a readable size and one small corner source label with court or agency, title, year, page and licence; page-context lines are document background, not text groups, as specified in S46. This limit is fixed under S44. (old path only; see S50)

- [S35] Enforce document-shot rules S31–S34 and S44–S46 with automatic checks for every new handoff; do not rely on prose alone. (old path only; see S50)

- [S39] Keep subjects and text inside the safe frame; document-background context lines may be edge-cropped only as specified in S33 and S44. (old path only; see S50)

- [S42] After every render, inspect named frames and probe and decode the output file. (old path only; see S50)

- [S44] Gate thresholds remain unchanged except for the owner-approved document-text legibility decision in S45; reading time, contrast, dark fraction, evidence and Studio-authored text thresholds remain unchanged. The document-shot composition numbers may be adjusted on a specific page only within these bounds, using the smallest adjustment that keeps every gate passing: establish 1.5 s fixed; total scale up to 2.5x (target 2.0x); scale speed up to 0.3x per second (target 0.25x); context lines may be edge-cropped. Highlight completeness, in-place highlight and at most two Studio-authored text groups never change; see S46 for classification. Record every adjustment with measured values in the ledger and release notes. Stop only if the intent (document identifiable, complete highlighted clause, visible context, calm motion, at most two text groups) cannot be met within these bounds. (old path only; see S50)

- [S45] In document shots, the highlighted clause must have a minimum glyph height of 32 px at 1080p, replacing the previous 40 px sharpness threshold for this text class only. All Studio-authored text, including captions, labels and credits, retains its current thresholds. Document-background page context has no minimum glyph height and must meet the existing contrast rule; S33 still requires visible, legible context. (old path only; see S50)

- [S46] Automatically check that overlays, including the caption and source label, do not cover the highlighted clause, page-context lines or the document identifying header (court, case title and page number). The geometry gate classifies page-context lines as document background, not as text groups under S33; the two-text-group limit applies only to Studio-authored text. (old path only; see S50)

- [S48] In v3 document shots the highlight is the channel's muted gold RGB (201,170,115) at strength 0.65 with multiply blending, chosen by the owner on 2026-11-06 from diagnostic stills (diag-rehearsal-01-highlight-strength, level C). Each highlighted line is covered by exactly one band and adjacent bands never overlap, so the highlight has one uniform tone. Automatic checks: band overlap area is zero; rendered salience is at least 12 CIEDE2000 against the adjacent paper (between the rejected level B at 9.5 and the chosen level C at 15.0); highlighted-ink contrast is measured against the band under that ink, with the unchanged 4.5:1 threshold. If a page cannot meet these checks, stop and decide with S47 diagnostic stills; never change the colour or strength silently. (old path only; see S50)
