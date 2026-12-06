# E15 — Gate 4 design (The Bank Holiday, 1933)

Status: design for the scene/sample stage, written 2026-12-05 from
the locked narration (sha 91e27172…), the sealed voice (take r2,
586.88 s, master sha 0df223a0…) and the sealed alignment
(asr_sha256 6cffec0a…). Item-9 cross-check before any cue work:
sha256 of the runtime voice stream (runtime/e15/voice/
asr-words.json) = 6cffec0a… == the sealed alignment's asr_sha256
— PASS (build_cues.py and build_corrected_asr.py both assert it;
115 cues / 1,597 words recovered exactly as the voice record
states).

Grammar (frozen validator + current library contracts):
KineticStatement, NumberCard2 and the chart templates REQUIRE a
real visual backing — asset-less typography shots cannot
validate. Every shot below carries a distinct pool asset; no
image repeats (distinct pages of one volume and distinct
photographs of one subject are distinct pool assets, E11–E14
precedent). The single QuoteCard is asset-less (quotes-plan
binds exactly one quotation, C17; the frozen QuoteCard plate is
centred and cannot clear a full-frame photograph's face — the
E12 S42 / E13 S31 / E14 S16 ruling: the bare card on the series'
banked black-gold backdrop is the designed path). The EndCard
is asset-less (series precedent).

Library: the episode pins lib-2.22 (episode-state record). Only
the successor chart templates (TimelineChart2, ShareDonut2,
DualLineChart2 and siblings) may carry chart beats; the old
chart names are refused from episode 14 on.

NumberCards carry NO kicker in this episode (authoring decision
recorded in the task brief; the kicker layout question is a
separate open design item — the field is not used).

Claim binding (from episode 15): every plotted/displayed figure
carries its claim id. Qualified values (a bound in the ledger:
more than / nearly / about / just over) carry the qualifier's
screen form in the card's label at full strictness (OVER /
MORE THAN for a more-than bound; NEARLY for nearly; the spoken
form's own qualifier where the ledger states the value as an
approximation). The claim ledger itself is sealed at text lock
(sha 4bda5f18…) and is NOT edited by this stage.

Heroes (D1): S8 TimelineChart2 (the states close the banks —
the Question's spine in three dated counts); S47 TimelineChart2
(the collapse years 1930–1932 in the Comptroller/FDIC counts);
S70 ShareDonut2 (the reopened split by charter — the Ledger's
key figure 12,737 as the whole). Series motif (D2): the period
map returns twice — the United States of the state holidays
(S7) and the twelve Federal Reserve districts (S39). Documents
as evidence (D3): the two proclamations, the 1917 Act's pages,
the bill, the enrolled Act, Executive Order 6073, the licence
lists and Hoover's letter are shown as themselves wherever the
narration names or reads them.

## Chart declarations (successors only)

- CHART A (S8 → cue 012) — TimelineChart2 over
  doc-newspaper-mar4. Axis 1933-02 → 1933-04. Event: THE STATE
  HOLIDAYS (1933-03 → 1933-04, no figure). Milestones, each
  bound to C06 with its spoken anchor in cue 012: 25 STATES ·
  MAR 3 (at 1933-03) · 37 STATES · MAR 4 (at 1933-03) · 48
  STATES · BY THE OATH (at 1933-03). Three real counts, one
  source (C06: Yale JFC 2025 / Federal Reserve History / FDIC
  timeline). Title "THE STATES CLOSE THE BANKS"; source
  "FEDERAL RESERVE HISTORY · FDIC". Render watch item: the
  three milestones share one month position — the layout's
  stacking of same-position milestones is a Gate 4 part-2
  (stills) check, recorded here, not hidden.
- CHART B (S47 → cues 063–065) — TimelineChart2 over
  doc-occ-table. Axis 1930-01 → 1933-01. Event: THE COLLAPSE
  YEARS (1930-01 → 1933-01, no figure). Milestones, each bound
  to C02 with its spoken anchor in its own cue: 1,350
  SUSPENDED · 1930 · 2,293 SUSPENDED · 1931 · 1,453 SUSPENDED
  · 1932. Three real counts, one source (C02: FDIC, A Brief
  History of Deposit Insurance, Table 5). Title "THREE YEARS
  OF SUSPENSIONS"; source "FDIC · A BRIEF HISTORY OF DEPOSIT
  INSURANCE".
- CHART C (S70 → cue 092) — ShareDonut2 over
  doc-frb-bulletin. Segments, each bound to C22 with its
  spoken anchor in cue 092: MEMBER BANKS 5,387 · STATE BANKS
  7,350. Total: BANKS REOPENED 12,737 (bound to C22, anchored
  to cue 091's key-figure sentence). 5,387 + 7,350 = 12,737 —
  the bridge closes exactly. Title "WHO OPENED AGAIN"; source
  "U.S. TREASURY · MARCH 1933".

## The downgrade list (no silent downgrades — every fallback
## from a triggered visual, with its written reason)

1. Cue 079's first sentence (the mattress quotation) → the
   asset-less QuoteCard, not a photograph of the fireside
   chat. Reason: the quotes-plan binds exactly this sentence
   to the QuoteCard (C17), and the standing E12 S42 ruling
   makes the bare card the designed path. The chat itself is
   pictured at S58 (cue 078) and the sentence's second half —
   the Monday opening — is carried by S59b over the reopening
   queue photograph, the cue split at the sentence boundary.
2. Cue 038 (the Senate's 73–7) → NumberCard2 over the Senate
   photograph, not a share chart. Reason: the beat is ONE
   recorded count — a vote split stated as a single datum
   (spoken-figures carries it as one exact form, "73-7",
   C15) — correcting the false 435–0 / 96–0 pair of the
   preceding beat; it is not two independent quantities in
   comparison. The episode's true share-of-a-whole (the
   5,387 / 7,350 split of the 12,737) takes the ShareDonut2
   at S70. The card's value text is "73–7": the pair as the
   record states it.
3. Cue 012's three state counts → TimelineChart2 milestones,
   not a line chart. Reason: the counts are dated events in a
   two-day cascade, not a continuous series; a drawn line
   would invent the path between them (the standing
   no-invented-path rule). The milestones are the honest
   form.
4. Cues 051–053 (Class A / B / C) → KineticStatement in
   groups mode over the examiner photograph, not a chart.
   Reason: the classes carry no quantities — there is
   nothing to plot; the triggered treatment for a three-part
   verbal classification is the grouped statement, one group
   per class, each group landing on its spoken onset.
5. Cue 103 (just over 14,000 still standing) → Kinetic
   Statement over the bank-street photograph, no card.
   Reason: the Ledger's card run (S68, S69, S70, S71, S72,
   S75, S77) already cards the section's counted beats; this
   figure is the section's closing comparison against the
   18,000 of the Exhibit and rides as statement text so the
   run of cards does not flatten it. The figure remains the
   locked narration's own words on screen.
6. Cue 005 (one paragraph of a 1917 wartime law) →
   KineticStatement over the 1917 Liberty Loan parade
   photograph, not the statute page. Reason: the paragraph
   itself is read at cue 020, where it takes its DocPage
   (S15); cue 005 names the law's origin, not its text, and
   the same page may not repeat.
7. DocPage highlight bands: the two statute passages the
   narration reads in substance (the §5(b) power at S15, the
   §11(n) power at S82) are authored as passage shots and the
   frozen line measurer derives their bands at build time. A
   passage the measurer cannot ground ships framed and
   unbanded with the measurer's verdict recorded in
   bands-plan.md (the E14 discipline) — never an authored
   band. All other DocPages ship framed with the standard
   band_none declaration (texture under the episode's
   typography; no specific printed line is spoken).

## Amendments at pool build (2026-12-06 — every substitution
## with its written reason; no silent downgrades)

The sourcing round (13 worker batches + coordinator recovery
fetches) could not land a number of first-choice assets. Each
affected shot was re-mapped as follows; the failed originals
are named in the batch failure records archived in build/.

- A1 · S5: photo-examiners (the corps at work — no open-licensed
  original exists; LOC FSA/OWI, NARA, FDIC and FRASER were all
  searched) → photo-examiner, Gibbs Lyons, Chief National Bank
  Examiner, at his desk over a stack of papers: the examination
  beat carried by the chief examiner himself.
- A2 · S17: photo-closed-sign (no open-licensed original; the
  posted-notice photography is Getty/Bettmann editorial) →
  DocPage doc-frb-bulletin-2 (Bulletin p.210, the withdrawals
  narrative), caption "THE WITHDRAWALS · THE STATES ACT FIRST".
- A3 · S20: photo-bank-exterior → photo-closed-bank (Rothstein
  FSA, the derelict bank at Haverhill, Iowa) — the exterior
  slot takes the closed bank itself; the Reno exterior moves
  to S46 (A6).
- A4 · S22: photo-fed-board (no 1933 Board/Treasury group
  photograph exists in digitised open sources — only 1914 and
  May 1923 boards) → photo-treasury-3, the 1917 low-aerial of
  the Treasury/Federal Reserve quarter at 15th & G.
- A5 · S26: doc-bill-hr1491 → doc-record-bill. No digitised
  bill print of H.R. 1491 exists (the govinfo BILLS package
  for it does not exist; the bill was famously not yet in
  print when offered). The substitute is the Congressional
  Record bound edition, p.77 (March 9, 1933): the Clerk's
  reading of the bill text itself. Caption unchanged.
- A6 · S45/S46: doc-nevada-statutes could not be sourced
  (Statutes of Nevada 1933, pp.370–371: HathiTrust's only
  copy is bot-walled on every endpoint; no copy on
  archive.org, Google Books, CRL or UNLV). S45 (the
  resolution beat) → KineticStatement over photo-nevada-bank
  (the Reno National Bank façade — Wingfield's bank, the
  resolution's subject); S46 → photo-bank-exterior (the same
  bank's corner view on Virginia Street, a distinct
  photograph). The Las Vegas Age front page of Nov 1, 1932
  (UNLV Special Collections, node 639233) remains an open
  lead for a future route; it needs a live browser.
- A7 · S48: photo-detroit → doc-newspaper-mar21 (the Evening
  Star of March 21: "WOODIN APPROVES NEW DETROIT BANK") —
  Detroit's own headline for the new-bank beat; the skyline
  moves to S49.
- A8 · S49: photo-guardian-bldg → photo-detroit (the 1929
  skyline, Guardian and Penobscot towers in frame).
- A9 · S51: photo-ford (no public-domain 1932–33 Ford portrait
  exists — The Henry Ford's 1933 portrait carries no reuse
  licence, LOC's 1932 portrait is access-restricted, and a
  1919 portrait was rejected as the wrong age for a 1933
  beat) → photo-guardian-bldg, the building where Ford's
  deposit sat.
- A10 · S56: doc-hoover-letter (no image of Hoover's Feb. 18,
  1933 handwritten letter exists in any archive searched —
  Yale, Pepperdine, the Hoover Library, the FDR Library, the
  Hoover Institution and Commons hold transcripts only) →
  doc-newspaper-mar5, the Sunday Star of March 5, whose page
  carries both presidents in the inaugural-parade photograph;
  caption changed to "SUNDAY, MARCH 5, 1933 · THE TWO
  PRESIDENTS" so the caption describes the page actually
  shown.
- A11 · S59b: photo-reopen-queue → doc-newspaper-mar13. The
  one digitised open crowd-at-a-bank photograph (FDR Library
  NAID 195559) is catalogued as a bank RUN, not a reopening;
  using it for the Monday-opening beat would misrepresent
  it, so it is excluded from the pool (kept in src-raw as
  evidence). Monday's own newspaper — "MONEY FLOWING BACK
  TO BANKS AS MANY IN U.S. CENTERS OPEN" — carries the beat.
- A12 · S62: photo-deposit-lobby (the March 1933
  reopening-interior photography is locked in Bettmann/Getty
  editorial licensing; the Minnesota Historical Society's
  open leads are under its own paid use licence, which the
  channel cannot take) → doc-newspaper-mar15 (the reopening
  numbers in print; a NumberCard over a document, as at S36).
- A13 · S63: photo-queue-return → doc-newspaper-mar16
  (Philadelphia banks redeeming scrip in cash).
- A14 · S68: photo-reopened-interior → doc-newspaper-mar17
  ("GOLD HOARDERS TO FACE ACTION BY U.S. TREASURY AFTER
  TODAY").
- A15 · S69: photo-treasury-2 → photo-cash-deposit (customers
  at teller counters — the reopened banks at work, under the
  Treasury's count); photo-treasury-2 moves to S83.
- A16 · S71: photo-cash-deposit → doc-newspaper-mar25
  ("$12,000,000 Deposited in Institution on Opening Day", as
  printed); S74: photo-receiver-notice (no open-licensed
  original) → doc-newspaper-mar23 (the closed bank paying
  depositors); S75: photo-closed-bank → photo-suspended-bank
  (Russell Lee's empty Merchants & Miners State Bank); S77:
  photo-suspended-bank → doc-newspaper-mar24 (Mitchell
  indicted / the Harriman report); S86: photo-gold-delivery
  (no open original; the delivery photography is editorial)
  → doc-frb-bulletin-4 (Bulletin p.213 — the $630M gold
  return in the Fed's own print).
- A17 · S76: doc-treasury-statement (The Wateree Messenger,
  Apr. 12, 1933, via LOC Chronicling America) → doc-frb-
  bulletin-5 (Bulletin p.216). Reason: the page's rights
  position is the renewal-era newspaper class — the LOC
  title record states no restriction and documents no
  clearance, which the pool's licence grammar cannot carry
  (the one enumerated owner-decision string covers a
  different, Internet-Archive-sourced paper). The Bulletin
  page is the stronger evidence in any case: its table
  "MEMBER BANKS LICENSED AND NOT LICENSED — MARCH 29, 1933"
  (6,694 member banks; 5,387 licensed; 1,307 not) IS the
  examination count cue 101 names, in a federal publication.
  The Wateree page stays in src-raw as a sourcing record.
- A18 · S41: photo-examiner → doc-frb-bulletin-3 (Bulletin
  p.211); the statement groups ride over the document (the
  builder's band_none declaration covers a document shown
  without a band). S83: photo-treasury-3 → photo-treasury-2
  (keeps every image used exactly once after A4/A15).
- A19 · Chart B's 1931 milestone (S47) binds to the sealed
  alignment's figure token, not the corrected ASR: cue
  E15_064 is the one cue the corrected-ASR derivation cannot
  carry (all its tokens are logged interpolated and stamped
  on the next cue's boundary — its digit atoms' expansions
  cannot be aligned once the next sentence's stray "In" atom,
  starting 0.08 ms inside the cue's span, steals the opening
  match). The milestone's onset is the sealed alignment's
  num<2300> onset — the voice stage's primary record of the
  same spoken figure. Anchor text, claim (C02) and label are
  unchanged. The derivation defect is recorded here for the
  toolchain's next programme round; the sealed streams were
  not edited.
- A20 · The two passage shots (S15 §5(b), S82 §11(n)) ship
  framed and unbanded: both pages refused the frozen
  measurer's grounding (bands-plan.md records the verdicts —
  the E14 discipline, completing downgrade 7).
- A21 · photo-capitol-dawn is the brief's stated fallback:
  no true dawn Capitol photograph exists in open sources;
  the pool carries the Capitol's east front in daylight
  (LOC, 1923), and its identity record says plainly that it
  is not dawn.
- A22 · Pool licence strings are recorded in the validator's
  canonical D4 forms (e.g. "No known restrictions (Library
  of Congress)"); the verbatim rights statements as read on
  the source pages are preserved in the batch sourcing
  records archived in build/. photo-union-guardian's licence
  was verified on its Commons file page's attribution record
  (CC BY-SA 2.0, w_lemay) after the sourcing batch could not
  see the licence line.
- A23 · Five statement shots ship in groups mode (KSG), not
  words mode (KSW): S9 (cues 013–014), S10 (015), S11 (016),
  S57 (076–077), S58 (078). The sealed take runs these
  sentences on with almost no rest before the next cue
  (raw-ASR rests 0.01–0.29 s), so words mode's tail rule —
  the sentence must COMPLETE 0.3 s before the shot ends —
  cannot be met: the shots tile exactly, and no time can be
  borrowed from a neighbour. Groups mode keys its tail rule
  on the last group's onset; single-group statements are
  established practice (E14 shipped five). The spoken text
  and its timing are untouched.
- A24 · The three charts' bound elements (chart A's three
  milestones, chart B's three milestones, chart C's two
  segments) bind by claim id + displayed value/valueText
  against the ledger row's stated numbers — the form the
  claim-shape check verifies. No mechanism anchors (cue /
  anchor / anchor_onset_s / reveal) are authored on them:
  the narration speaks these figures ROUNDED ("thirteen
  hundred" for 1,350; "more than five thousand" for 5,387),
  and the scale-exact anchor matcher binds only at the
  display's own precision, so a spoken-anchor binding is
  impossible by the matcher's design. The chart-level reveal
  governs their appearance. (E14's donut segments could
  carry anchors because their spoken figures were exact;
  E15's are not.)
- A25 · S14 ships as PhotoFull, not DocPage: the shot is
  2.66 s, below the DocPage land-and-hold floor (3.2 s even
  with no caption), and the Trading with the Enemy Act's
  title page is set in large type that reads full-frame
  while the narration names the Act.
- A26 · S69 (cue 091, the Treasury's 12,737 count) ships as
  a kinetic statement over photo-cash-deposit, NOT as the
  NumberCard first designed. The card's count would
  complete at the end of the spoken figure
  ("…thirty-seven"), 1.78 s before the cue ends — under
  the 2.4 s final-value hold — and the window cannot be
  extended: the builder's narration rule refuses a shot
  spanning one full cue plus part of the next. The figure
  itself is not lost to the binding: it is the donut's
  total in the next shot (S70), bound to claim C22 there,
  and it stands in S69's on-screen sentence text. A written
  downgrade, per the standing rule.

## Amendments at Gate 4 part 2 (2026-12-06)

- A27 · The Las Vegas Age front page of Nov 1, 1932 does NOT
  enter the pool, and S45 keeps its A6 treatment
  (KineticStatement over photo-nevada-bank). The owner fetched
  the page himself (UNLV Special Collections, node 639233;
  the file is kept at runtime/e15/assets-raw/ as a sourcing
  record, beside the Wateree page's precedent in src-raw).
  The licence was read from the UNLV item page itself, as the
  standing rule requires: the item node carries no rights
  field, its issue's standardised-rights field is empty, and
  the only rights statement the item page carries is the
  portal's standard block — "This material is made available
  to facilitate private study, scholarship, or research. It
  may be protected by copyright, trademark, privacy,
  publicity rights, or other interests not owned by UNLV.
  Users are responsible for determining whether permissions
  are necessary from rights owners for any intended use and
  for obtaining all required permissions. Acknowledgement of
  the UNLV University Libraries is requested." That statement
  documents no clearance, so no licence string in the pool's
  D4 grammar can honestly carry the page — the A17 precedent
  governs (the Wateree Messenger page was excluded for the
  same rights posture, and the one enumerated owner-decision
  string covers a different, Internet-Archive-sourced paper).
  Binding "Public domain" from any other label would be
  inventing a licence the source page does not state.
- A28 · The two MapShots (S7 map-usa-1933, S39
  map-fed-districts) no longer declare a props.focal. The
  declared values ({0.736, 0.3162} from a measured face
  position on the period map; {0.5, 0.4}, the page default)
  were dead data — the map template centre-crops and applies
  no focal — and gate fix round 8 refuses a non-centre map
  focal. Absent = centre crop, which is what has always
  rendered; nothing on screen changes.
- A30 · CHART A (S8) is NOT built as designed. The design
  assumed the frozen layout stacks same-position milestones;
  it refuses them — TimelineChart2's axis is month-resolution,
  all three milestones fall in 1933-03, and their labels
  collide at one x (the part-2 stills render threw the
  layout's LimitError on E15_08). No honest spread exists:
  the counts are real (25 by Mar 3, 37 by inauguration
  morning, 48 by the oath — C06) and all belong to the same
  days. The beat is a three-part verbal cascade, so it takes
  the library's triggered form for that shape (downgrade 4's
  precedent): a grouped KineticStatement over
  doc-newspaper-mar4, one group per clause of cue 012, each
  landing on its spoken onset. The three counts stay on
  screen as the narration's own words; the episode's chart
  heroes are S47 and S70. The CHART A declaration above is
  superseded by this amendment.
- A32 · CHART B (S47) carries its three years as three event
  rows, not the single THE COLLAPSE YEARS bar of the CHART B
  declaration. A one-event timeline's payload is a single
  centred bar; the plate-fit machinery refits the plate to
  that short extent and the refitted plot falls under the
  layout's minimum height (the part-2 stills render threw
  the LimitError on E15_47: plot 1769×158 against the 180 px
  floor). The narration is three year-sentences (cues
  063–065); three year rows mirror it exactly — each bar
  spans its own year, the C02 counts ride as milestones
  above the axis, and the collapse-years idea survives as
  the chart's title. No figure, date or label count changes.
- A31 · The full-mix build's loudnorm runs with an internal
  true-peak parameter of −1.2 dBTP, not the −1.8 the E14
  sample build used. Root cause, measured: E15's sealed
  master peaks at −0.85 dBTP (LUFS −20.28), so at −1.8 the
  limiter pinned the mastered mix at −15.04 LUFS — 0.54 dB
  under the loudness target — while the bed ratio already
  measured exact (−13.82 against the −13.83 target) over six
  gain-solve iterations. −1.2 keeps 0.2 dB of margin under
  the recipe's own acceptance ceiling (TP ≤ −1.0); every
  target is unchanged (REL −13.83 dB, loudnorm −14.5 LUFS,
  TP ≤ −1.0 dBTP). Gate 5's audio build inherits this
  headroom for the same reason.
- A29 · The corrected ASR was rebuilt with the current
  build_corrected_asr (round 8's text-first partition): 86
  of 1,579 entries re-stamped to their own atoms against the
  pre-fix derivation, item-9 cross-check PASS. Amendment
  A19's workaround is retired by the same fix — cue
  E15_064 now carries its own tokens in the corrected
  stream; the chart B milestone binding itself (claim C02,
  label, sealed-alignment onset) is unchanged.
- A33 · The pool's on-screen credit lines are re-authored
  to the channel's short credit form. The Gate 4 part-2
  preflight's layout layer refused the packet: E15_02's
  credit bbox measured 2,960 px wide against the 1,920 px
  frame — the pool build had carried full archival
  citations in the `credit` field (37 entries over 100
  characters, the longest 367), where every prior
  episode's pool carries the short form (subject ·
  holder/collection, call number where it fits; E14's
  longest is 72 characters). The 37 credits are rewritten
  in that form (longest now 78 characters); the full
  citations remain in each entry's identity and licence
  records and in the packet's sources. The shots' baked
  `credit` fields are re-derived from the pool (36 shots)
  — the shotlist builder's own invariant, verified exact
  against the pre-amendment pool. No image, licence
  verdict or identity record changes.

## Per-section plan (89 content shots + EndCard)

### Exhibit (cues 001–009)
- S1 (001) DocPage doc-proc-2039 — Proclamation 2039 itself,
  push-in. The document the cue names.
- S2 (002–004) KS photo-bank-closed — a bank shut for the
  holiday, doors closed.
- S3 (005) KS photo-liberty-parade — 1917 wartime street.
- S4 (006) KS photo-fdr-portrait — Roosevelt portrait, 1933.
- S5 (007–009) NumberCard2 photo-examiners — MORE THAN 18,000
  (value 18,000, claim C28), the examination's charge; count
  anchored on cue 008's figure.

### Question (cues 010–018)
- S6 (010) KS photo-bank-run — depositors at a closed bank.
- S7 (011) MapShot map-usa-1933 — the United States, period
  map. "The states had done it themselves."
- S8 (012) CHART A (above).
- S9 (013–014) KS photo-capitol — the Capitol.
- S10 (015) KS photo-bank-run-2 — a run beginning, second
  photograph.
- S11 (016) KS photo-failed-bank — a bank that failed after
  reopening / receiver's notice.
- S12 (017) KS photo-ledgers — examiners' ledgers and books.
- S13 (018) KS photo-crowd-street — a street crowd, 1933.

### Rules (cues 019–030)
- S14 (019) DocPage doc-twea-title — the 1917 Act's opening
  page (40 Stat. 411), pan-v.
- S15 (020) DocPage doc-twea-5b — the §5(b) page (40 Stat.
  415) with the passage band, push-in.
- S16 (021) KS photo-bank-interior — a bank banking room.
- S17 (022) KS photo-closed-sign — a bank door with the
  closure notice.
- S18 (023) DocPage doc-newspaper-mar6 — a March 6, 1933
  front page: the holiday proclaimed.
- S19 (024) DocPage doc-proc-2040 — Proclamation 2040,
  push-in.
- S20 (025–026) KS photo-bank-exterior — a bank building,
  doors shut.
- S21 (027) KS photo-hoover — Hoover portrait.
- S22 (028) KS photo-fed-board — the Federal Reserve Board /
  Treasury officials who drafted it.
- S23 (029–030) KS photo-fdr-desk — Roosevelt at his desk.

### Machine (cues 031–056)
- S24 (031) DocPage doc-proc-2038 — the proclamation calling
  Congress into extraordinary session, March 5.
- S25 (032) KS photo-house-chamber — the House in session.
- S26 (033) DocPage doc-bill-hr1491 — the bill as printed,
  read aloud from the single copy.
- S27 (034) NumberCard2 photo-house-chamber-2 — 38 MINUTES
  (claim C15), static value.
- S28 (035–037) KS doc-congressional-record — the Record's
  March 9 pages: no roll call exists in them.
- S29 (038) NumberCard2 photo-senate — 73–7 (claim C15; see
  downgrade 2), static value.
- S30 (039) DocPage doc-stat-48-1 — the Act in the Statutes
  at Large, 48 Stat. 1.
- S31 (040) KS photo-white-house — the White House.
- S32 (041) KS photo-treasury — the Treasury building.
- S33 (042) KS photo-bank-vault — a bank vault.
- S34 (043) KS photo-jesse-jones — Jesse Jones of the RFC.
- S35 (044) KS photo-currency-press — currency printing, the
  Bureau of Engraving and Printing.
- S36 (045) NumberCard2 doc-scrip — $10,000,000 of emergency
  scrip (claim C29), over the scrip itself.
- S37 (046–047) KS photo-woodin — Secretary Woodin.
- S38 (048) DocPage doc-eo-6073 — Executive Order 6073, the
  reopening procedure.
- S39 (049) MapShot map-fed-districts — the twelve Reserve
  districts.
- S40 (050) KS photo-ledger-books — the lists: ledgers on a
  Treasury desk.
- S41 (051–053) KS groups photo-examiner — the three classes,
  one group per class (downgrade 4).
- S42 (054–056) DocPage doc-license-list — a Reserve Bank
  circular's list of licensed banks: the pass mark, in print.

### Warning (cues 057–077)
- S43 (057–059) KS photo-reno — Reno, Nevada, 1932.
- S44 (060) KS photo-wingfield — George Wingfield.
- S45 (061) DocPage doc-nevada-statutes — the 1933 Statutes
  of Nevada page reciting Griswold's proclamation.
- S46 (062) KS photo-nevada-bank — a Wingfield-chain bank
  building.
- S47 (063–065) CHART B (above).
- S48 (066) KS photo-detroit — Detroit, the Guardian skyline.
- S49 (067) KS photo-guardian-bldg — the Union Guardian
  Trust building.
- S50 (068) KS photo-union-guardian — the trust company's
  banking room / doors.
- S51 (069) NumberCard2 photo-ford — $7,500,000 (claim C03),
  Ford's deposit, over Ford's portrait.
- S52 (070–071) KS groups photo-gm-bldg — General Motors had
  agreed; Chrysler had agreed: two groups.
- S53 (072) DocPage doc-newspaper-feb14 — a February 14,
  1933 Detroit front page: Michigan closes.
- S54 (073) NumberCard2 photo-gold-hoard — $1.8 BILLION
  (claim C04) pulled out in gold and currency.
- S55 (074) NumberCard2 photo-frbny — 40% (claim C05), the
  legal floor the New York Reserve Bank broke on March 1.
- S56 (075) DocPage doc-hoover-letter — Hoover's handwritten
  letter of February 18, 1933.
- S57 (076–077) KS photo-inauguration — the inauguration,
  March 4.

### Break (cues 078–088)
- S58 (078) KS photo-fdr-radio — Roosevelt at the microphone,
  the fireside chat.
- S59a (079, sentence 1) QuoteCard — the mattress sentence
  (C17), asset-less (downgrade 1).
- S59b (079, sentence 2) KS photo-reopen-queue — the Monday
  opening: a licensed bank's doors, the queue to deposit.
- S60 (080) KS photo-clearing-city — a clearing-house city's
  banks, Tuesday.
- S61 (081) KS photo-smalltown-bank — a small-town bank,
  Wednesday.
- S62 (082) NumberCard2 photo-deposit-lobby — ABOUT 90%
  (claim C20) of member-bank deposits behind the licensed
  banks, over the deposit crowd.
- S63 (083–084) KS photo-queue-return — the queue running
  the wrong way: cash coming back in.
- S64 (085) NumberCard2 photo-nyse — +15.34% (claim C25),
  the Dow's reopening rise, over the Exchange floor.
- S65 (086) KS photo-ticker — the ticker and its tape,
  March 15.
- S66 (087–088) KS photo-main-street — a calm main street,
  banks open.

### Ledger (cues 089–106)
- S67 (089) KS photo-ledger-close — the examiner's ledger,
  close.
- S68 (090) NumberCard2 photo-reopened-interior — NEARLY
  11,000 (claim C21) reopened within five days.
- S69 (091) NumberCard2 photo-treasury-2 — 12,737 (claim
  C22), the key figure, read in full in the narration and
  counted on screen.
- S70 (092) CHART C (above).
- S71 (093) NumberCard2 photo-cash-deposit — $1.2 BILLION
  (claim C23) of deposits returned by March 31.
- S72 (094) NumberCard2 photo-gold-vault — $630,000,000
  (claim C24) in coin and certificates carried back.
- S73 (095–096) KS photo-gold-coins — gold coin, close.
- S74 (097) KS photo-receiver-notice — the other side: a
  closed bank's posted notice.
- S75 (098) NumberCard2 photo-closed-bank — NEARLY 4,000
  (claim C21) never reopened.
- S76 (099–101) KS groups doc-treasury-statement — the two
  counts separated, over the Treasury's statement as printed
  in the press.
- S77 (102) NumberCard2 photo-suspended-bank — ABOUT 4,000
  (claim C26) suspensions across 1933: a different ledger
  from S75, a different photograph, a different label.
- S78 (103) KS photo-banks-street — JUST OVER 14,000 still
  standing, as statement text (downgrade 5).
- S79 (104) KS photo-conservator — a bank in a conservator's
  hands, its depositors waiting.
- S80 (105) KS photo-vault-empty — the empty vault: no
  insurance stood behind the doors.
- S81 (106) DocPage doc-license-cert — one bank's licence to
  reopen: an examiner had read the books, and the books had
  passed.

### Echo (cues 107–115)
- S82 (107) DocPage doc-stat-48-11n — the Act's page carrying
  the §11(n) amendment, with the passage band.
- S83 (108) KS photo-treasury-3 — the Treasury, seat of the
  Secretary the clause empowers.
- S84 (109) KS doc-gold-certificate — a gold certificate of
  the era: coin, bullion and certificates named in the
  clause.
- S85 (110–111) KS photo-capitol-dawn — the Capitol at dawn:
  the power slept.
- S86 (112) KS photo-gold-delivery — gold carried back
  across the counters.
- S87 (113) KS photo-law-book — the statute book: a power
  written into law.
- S88 (114–115) KS photo-gold-vault-door — the vault door:
  the gold had not been examined yet.
- S89 (—) EndCard — NEXT / THE BLACK FRIDAY / subline "The
  gold corner that broke Wall Street." The catalogue's queue
  head (Black Friday, 1869), checked against
  docs/series-catalogue.json: in_production is this episode;
  the head's card_title is THE BLACK FRIDAY.

## A34 — timing corrected to the atom grid + acoustic onsets (Gate 4 part 2, preflight runs 3–4)

The full preflight reached the lib-2.16 word-sync layer for the first time on a real packet and stopped twice, both times at a root outside the episode's design: (i) the master locator keyed on the sealed alignment's narration_sha256 — the locked TEXT's hash, which no WAV can match (toolchain fix on main, 83f8594: the master is located by the TTS journal's accepted-take hash, verified against both real journals, E14 r12 and E15 r2); (ii) with the master located, the audit measured 34 reveals ahead of their acoustic onsets, and the narration assembly refused 28 shots — the shotlist's statement timings had been assembled from the ASR stamps, and its boundaries were the corrected ASR's atom boundaries rounded to 3 decimals (every x.xxx9 boundary rounded UP, so the next shot's first atom starts 0.0001 s inside the previous shot; measured uniformly 0.0001 s at all 28 assembly refusals — E14's grid carries shot end == next atom start exactly). Fix, executed by build/fix_timing_acoustic.py: every shared boundary sitting <1 ms above an atom start snapped DOWN to that atom start (47 shot boundaries, 126 cue span edges, shotlist + cues together, contiguity asserted), then every statement's words/groups re-assembled with the master WAV's measured silences (297 silences; the same inputs the preflight's assembly layer uses) — exactly the 34 flagged reveals moved to their acoustic onsets, every text unchanged. Stills re-rendered after the re-time (whole set deleted first, per the standing rule) and the front project re-prepped.

A34 follow-up (same amendment): four "run to the shot's end" windows (E15_27 value/label, E15_31 statement, E15_34 statement) were authored at the pre-snap durations and stood 0.0001 s past the snapped durations — the render's limit check refused E15_27's still. Each window's out is now its shot's exact duration_s; the authoring intent (run to the end) is unchanged.

## A35 — credits tightened to the E14 form (Gate 4 part 2, preflight run 5)

The window-gates layer (D6 reading time, credits included) refused 21 shots: the A33 short-form credits still carried full dates and catalogue details (7–14 counted words) on shots as short as 1.5 s. E14's credits pass because they carry the shortest identifying form — subject · source, nothing else. The 21 credits are re-authored to that form (e.g. "Evening Star front page, March 21, 1933 · Library of Congress, Chronicling America" → "Evening Star · LOC" on the 1.5 s E15_48; "Franklin D. Roosevelt, 1933 (Elias Goldensky) · Library of Congress" → "Roosevelt · Library of Congress"). Every new form was verified against the gate's own word count and the layout manifest's measured on-screen span before committing; the full citations remain in the pool identity/licence records, as A33 established. Pool and shot credits moved together (the A33 invariant).

## A36 — statement plate zones moved off faces (Gate 4 part 2, preflight run 6)

The face-overlap layer (plates must not cover a photographed face's eyes, nor ≥15% of any face) refused 19 shots as designed (all plates at the centre zone). Ten shots clear the layer at another zone, each verified against the gate's own geometry before committing: E15_04, E15_13, E15_20, E15_35, E15_37, E15_40, E15_80, E15_89 → lower; E15_10 → right; E15_66 → left. The remaining shots (E15_02, E15_06, E15_23, E15_44, E15_55, E15_57, E15_65, E15_70) do not clear on zone alone — see the Gate 4 part-2 report: E15_44's face also fails the zoom layer's fill cap at any camera (the portrait is head-only in frame), and the zoom-framing layer itself is evidenced mis-calibrated against real packets (it fails the shipped, owner-approved E14 shotlist on 30 counts, 13 of them its eye-target prong, which is algebraically unsatisfiable for a face whose eyes sit above the cover chain's reachable centre interval). Those shots await the calibration round and, for E15_04/E15_44, an asset decision; they are NOT waived.
