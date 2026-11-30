# E12 Gate 4 — scene design (2026-11-30)

Foundation: cues.json (89 cues, tile 0.00–591.12 s), asr-corrected.json
(1,690 tokens). NOTE: the locked narration has **89 true sentences**,
not 91 — the voice spec's count came from a punctuation regex that
also fires on the periods in "J.P." and "B.C." (documented in
build/make_cues.py). The sealed text and audio are unaffected.

Design rules carried in: D1 heroes = S1 (the plan document itself),
S28 (the 45-director board chart), S43–S48 (the series Ledger card).
D2 motif = the period map lights up coastal Georgia (S2b/S9/S19/S50)
+ the ledger card in series style. D9 plant = EndCard to E13 (the
1933 gold order), locked by the topic شورا. Exactly ONE QuoteCard
(S31, Vanderlip, per quotes-plan.json). DocPage camera moves never
repeat adjacently (assigned at spec encoding). Flat-backing kept
low by design: nearly every shot rides a real document, photo, map
or chart — no text-only mattes.

Shot map (cue spans are E12_xxx; splits marked by phrase):

EXHIBIT
- S1  001 — DocPage doc-plan-title (HERO, push-in, no caption)
- S2a 002a (…theorist) — PhotoFull photo-railcar, slow push
- S2b 002b (…secretary; duck-hunting party) — PhotoFull photo-jekyll-club
- S3  003+004 — DocPage doc-plan-outline, pull-out

QUESTION
- S4  005 — PhotoFull photo-ny-1907 (bank run), KSW
- S5  006 — PhotoFull photo-first-bank, push-in
- S6  007+008+009 — ks_groups (the two questions) over photo-jekyll-night

RULES
- S7  010 — KSW photo-natbank-note
- S8  011 — KSW photo-treasury-bldg
- S9  012 — MapFlow map-reserve-pyramid (scattered → New York; harvest drain)
- S10 013 — PhotoFull photo-subtreasury (1895 callback)
- S11 014+015 — DocPage doc-av-act (Aldrich-Vreeland Act, first page)
- S12 016 — DocPage doc-av-sum (framed region: "a sum sufficient")
- S13 017+018 — PhotoFull photo-capitol + plate "THE COMMISSION'S TOTAL — UNKNOWN"

MACHINE
- S14 019 — DocPage doc-plan-outline2 (Jan outline / Oct revision), pan-zoom
- S15 020 — NumberCard ≈$300,000,000 over doc-plan-capital crop
- S16 021 — DocPage doc-plan-deposits, pan-v
- S17a 022a (subscription 20%) — NumberCard 20% over photo-bank-bldg
- S17b 022b (paid-in/callable; state banks) — DocPage doc-plan-membership
- S18 023 — DocPage doc-plan-shares, push-in
- S19 024 — MapFlow map-districts (15 branches)
- S20 025 — DocPage doc-plan-rediscount, pan
- S21 026 — KSW doc-plan-rate (§41 uniform rate)
- S22 027 — DocPage doc-plan-notes (§66 bond purchase), pull-out
- S23 028+029 — KSW doc-plan-cover (one-third cover)
- S24 030 — NumberCard 50% over doc-plan-reserve
- S25 031+032 — BarChart tax thresholds ($900M→1½%, $1.2B→5%)
- S26 033 — PhotoFull photo-jekyll-day, slow pull-out

WARNING
- S27 034+035 — NumberCard 45 over dark ledger texture (photo-ledger-page)
- S28 036+037+038+039 — BarChart board 6/15/12/12, counted build (HERO)
- S29 040 — DocPage doc-plan-governor, pan-zoom
- S30 041 — PhotoCard photo-vanderlip
- S31 042 — QuoteCard (Vanderlip; backing photo-vanderlip-crop)
- S32 043+044 — PhotoFull photo-jekyll-ferry, slow push

BREAK
- S33 045 — DocPage doc-plan-jan (the published outline), push-in
- S34 046 — PhotoCard photo-aldrich
- S35 047+048+049 — KSW photo-senate
- S36 050 — PhotoFull photo-puck-cartoon (period anti-central-bank cartoon)
- S37 051 — DocPage doc-platform-1912 (caption only, no band — paraphrase)
- S38 052 — PhotoFull photo-wilson, KSW
- S39 053+054 — ks_groups (two fragments) over photo-capitol-night
- S40 055 — PhotoCard photo-warburg
- S41a 056a (Owen and Glass build) — PhotoCard photo-owen
- S41b 056b (expert consulted) — PhotoCard photo-glass
- S42 057 — KSW photo-capitol-1913

LEDGER
- S43 058+059+060 — LedgerCard col. PAID (HERO), over doc-plan-ledger
- S44 061+062 — LedgerCard col. PROFITED (dividend 4%, cap 5%)
- S45 063 — LedgerCard completes (defenders/critics line)
- S46 064+065 — LedgerCard col. BORE THE COST (loss-sharing)
- S47 066 — DocPage doc-plan-notes2 (note-holder rights), pan
- S48 067+068+069 — LedgerCard UNKNOWN row (Commission's total)
- S49 070+071 — PhotoFull photo-fed-signing, KSW (transition)
- S50 072+073 — NumberCard 12 over MapFlow map-fed-districts
- S51 074 — BarChart 20% (plan) vs 6% (Act) subscription
- S52 075 — NumberCard 6% over doc-fedact-dividend
- S53 076 — DocPage doc-fedact-board, pan-zoom
- S54 077 — BarChart reserves: plan 50% vs Act 35%/40%
- S55 078 — DocPage doc-fedact-notes (obligations of the United States)
- S56 079+080 — PhotoFull photo-books + plate "NO DOCUMENT SUPPORTS THAT FIGURE"
- S57 081 — KSW doc-plan-final, pull-out

ECHO
- S58 082 — DocPage doc-forbes-1916, push-in
- S59 083 — DocPage doc-stephenson (framed region; caption, no band)
- S60a 084a (six became seven) — PhotoFull photo-jekyll-porch
- S60b 084b (the telling grows) — KSW photo-newspapers
- S61 085 — DocPage doc-plan-archive, slow push
- S62 086 — PhotoFull photo-eccles (Federal Reserve building), push-in
- S63 087+088 — KSW photo-double-eagle (the gold; E13 plant)
- S64 089 — PhotoFull photo-gold-vault, slow push
- S65 — EndCard (silent): NEXT / THE GOLD ORDER / "The government
  takes America's gold — at a price it set itself."

Asset count ≈ 48 distinct, each used once (crops count as distinct
pool assets per the E11 precedent). Sourcing rules: PD/CC only,
period-accurate ±10 years where the shot claims the period; every
document page's pool description written only after viewing the
page image; any asset that cannot be fetched goes to the owner as
a direct link, never silently substituted.
