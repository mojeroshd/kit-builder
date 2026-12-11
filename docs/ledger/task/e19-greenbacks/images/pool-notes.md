# E19 Greenbacks — image pool notes (build prep, 2026-12-11)

Arkivism searched: **N** — no live browser in this subagent prep
(web fetch only); Arkivism discovery is the parent browser step
before pool lock (PRODUCTION-LINE station 5). Licence binds from
the ORIGINAL source page only (D4: PD / CC0 / CC BY / CC BY-SA),
never from Arkivism's label.

Pool: `../pool.json` (E18 `assets` shape, plus per-asset
`license_provenance`, `source_page_url`, `sha256`, `width`,
`height`, `bytes`, `risk_flag`, `description_on_source_page`;
top-level `arkivism_searched: N` + reason). Files in `files/`.
No commit made. Face measurement is PENDING scene stage for all
portraits (`face_measurement` field; no invented face boxes).

## Pooled: 39 assets

- Public domain: 38
- CC BY 2.0: 1 (`weaver` — Political Graveyard upload; credit
  required, see pool.json `credit`)
- CC0 / CC BY-SA: 0 pooled. NOTE licence correction vs scout:
  scout recorded the Godot13/NNC note files as "CC BY-SA"; the
  Commons file pages' own licence metadata
  (`LicenseShortName` / `UsageTerms`, checked 2026-12-11) say
  **Public domain**, attribution not required. Pool records what
  the original page says today; credit lines still carry
  Godot13 / National Numismatic Collection where the page gives
  them. Re-verify at pool lock.
- Total pool file size ~64 MB. Files are Commons thumbs / LOC
  service files resized to max 2560 px (JPEG q88) where larger;
  `sha256`/`width`/`height` are of the pooled file on disk,
  hash-verified after writing. Originals remain at
  `license_provenance` / `source_page_url`.
- Every pooled image was visually checked on contact sheets
  (identity matches title; notes show obverse+reverse pairs).

Coverage by narration beat:
- Exhibit / Question: `note-100-1863` (the hundred paper
  dollars), `gold-cert-100-1863` (coin-door opposite pole),
  `doc-revised-statutes-legal-tender` (lawful-money clause +
  duties/interest exceptions, as codified — NOT the 1862
  enrolled act).
- Rules: denomination ladder `note-1-1862`, `note-2-1862`,
  `note-5-1862`, `note-10-1863`, `note-20-1863`,
  `note-50-1862`, `note-100-1863`, `note-1000-1863`;
  predecessors `demand-5-1861`, `demand-20-1861`;
  `chase-brady`, `lincoln-1863`, `lincoln-secretaries`,
  `seward-portrait` (engraving, young likeness — see flag),
  `treasury-ca1860`, `national-50-1875` (ordinary national bank
  note, Series 1875 — caption the series, bank-issued, not a
  greenback), `national-gold-5-1870` (National GOLD Bank Note,
  redeemable in gold coin — distinct instrument, flagged).
- Machine (four hands): `federal-soldiers` (generic, 640×362
  only — small/background use), `note-20-1863`,
  `fractional-25-1863`, `i-feed-you-all-1875` (Grange),
  `treasury-cash-room`, `wall-street-1867` (engraving).
- Warning: `interest-10-1864`, `compound-20-1864` (distinct
  instruments, flagged not legal tender), `wall-street-1867`.
- Break: `doc-hepburn-1870` (govinfo first page),
  `chase-chief-justice`, `strong-justice`, `grant-brady`,
  `note-1-1869`, `weaver` (1896 printed portrait, CC BY 2.0,
  crop caption text), `peter-cooper`,
  `greenback-factors-1880` (1880 cartoon — label date).
- Ledger / resumption: `note-1-1878`, `refunding-10-1879`
  (refunding certificate, NOT a greenback — flagged),
  `hayes-brady` (restored version — flagged), `sherman-brady`
  (c.1860–75, younger than his 1877–81 role — caption honestly),
  `i-feed-you-all-1875` (deflation/farmer).
- Counterfeit: `counterfeit-1000-1865-FLAGGED` pooled ONLY as a
  flagged counterfeit example; never present as genuine, label
  COUNTERFEIT on screen if used. No specimen/proof notes pooled.

## Skipped scout candidates + reason (never guessed)

Smithsonian (licence/file could not both verify by fetch):
- `national-5-1863` (Stamford 1863), `demand-10-1861-smithsonian`,
  `note-1-1862-smithsonian`, `fractional-25-specimen`
  (SPECIMEN — also caption risk), `fractional-25-fessenden`,
  `national-5-act1863-smithsonian`: NMAH/si.edu object pages
  fetched show object text but no licence statement in the
  fetched text, and Smithsonian IDS image download rejected
  script requests (403/404). Substitutes pooled instead
  (Commons NNC national/fractional/demand notes). Parent browser
  step may retry Smithsonian with live browser if the exact
  1863 Stamford note is wanted.
- `seward-npg`, `sherman-npg`, `hayes-inauguration`: scout
  recorded CC0; Seward NPG page fetched does state
  "Restrictions & Rights: CC0", but IDS file download was
  rejected, so no file could be pooled honestly. Substitutes:
  `seward-portrait` (PD engraving), `sherman-brady` (PD).
  Hayes inauguration stereograph not substituted.

Mirrors / not original page:
- `chase-cj` archive.org mirror — pooled instead from NARA via
  Commons as `chase-chief-justice`.
- `butler` archive.org mirror; not resolved to LOC original in
  this pass. Butler is not named in narration — low priority.
- `treasury-ca1860` / `treasury-cash-room` scout archive.org
  mirrors — pooled from LOC originals instead (rights:
  "No known restrictions on publication" on LOC item pages).

Collection / whole-issue / text-only leads (no single
licence-clear image pinpointed):
- `treasury-collection-page`, `loc-civil-war-collection`
  (collection pages, rights per item).
- `spaulding-speech-1862` (Huntington record, no image there).
- `heath-counterfeit-detector`, `heath-1870-edition`,
  `jay-cooke-biography-1907` (full-text books; plates not
  pinpointed/extracted).
- `puck-1880-issue`, `harpers-1864-11-12` (whole-issue PDFs;
  no plate pinpointed).
- `chase-annual-report-1862-fraser` (FRASER report; no page
  pinpointed for a scene).
- `legal-tender-statute-govinfo` — pooled as
  `doc-hepburn-1870`; `revised-statutes-legal-tender` pooled as
  `doc-revised-statutes-legal-tender`.
- `note-10-refunding-1879` pooled as `refunding-10-1879`.

Licence unverified on original page:
- `greenback-machine-1864` (Huntington): underlying 1864 print
  is PD but Huntington image licence not verified by fetch —
  skipped, not guessed. This is the best "greenback mill"
  cartoon; parent browser step should verify Huntington terms.
- `nast-resumption-1878` (thomasnast.com, secondary site) and
  `nast-stranger-1879` (HarpWeek summary): original Harper's
  Weekly scan not pinpointed — skipped.
- `chase-court-1867`: Supreme Court exhibit page describes a
  modern synthesis print; Commons Gardner file not resolved —
  skipped rather than pool a synthesis as an 1867 photograph.

Low resolution:
- `treasury-smillie` (Commons, 760×387): downloaded, then
  removed; replaced by LOC Brady-Handy Treasury views.

## Coverage gaps vs narration beats

- Legal Tender Act 25 Feb 1862 enrolled-act / statute page:
  still no licence-clear scan of the 1862 act itself. Pooled
  substitutes are the Revised Statutes codification (1873–74)
  and Hepburn v. Griswold first page. Highlighting the exact
  "lawful money…" clause needs a page-level check before scene
  build (the pooled Revised Statutes page is Title XXXIX
  opening; verify §3588 text is on the pooled page or re-render
  the correct govinfo page).
- Elbridge Spaulding portrait: none licence-clear (scout gap
  stands); narration names him.
- Jay Cooke 5-20 bond poster / bondholder hand: no original
  poster pooled; bondholder beat currently covered by notes +
  Treasury cash room only.
- Wage-earner / farmer hands: no period wage, shop, farm or
  mortgage image pooled; Grange lithograph + fractional
  currency carry this. Farm mortgage/foreclosure print still a
  scout gap.
- Customs house / coin-in door: no customs-house image pooled.
- Gold Room / Black Friday 1869 engraving: not pinpointed.
- Resumption day 1 Jan 1879 queue/Treasury scene: none found
  (likely no famous image); Hayes + Sherman + 1878/1879 notes
  carry it.
- Greenback Party campaign poster/ribbon (Weaver 1880 /
  Butler 1884): none licence-clear; portraits + 1880 cartoon
  carry it.
- Soldier hand image is only 640×362 — a larger LOC Civil War
  pay/camp image would strengthen the Machine section.
- Arkivism discovery still owed (parent browser step) before
  pool lock; it may fill Spaulding / customs / wage / farm gaps.
