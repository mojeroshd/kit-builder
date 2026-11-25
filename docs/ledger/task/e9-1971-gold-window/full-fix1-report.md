# E9 fix batch 1 — post-full-render cold-review corrections

Date: 2026-11-25. Worktree `kit-wt-e9topic`, branch `task/e9-topic`.
Trigger: the full-video cold review (Gemini web) returned three
defects the coordinator frame/data-verified as CONFIRMED (evidence:
`runtime/e9/full/cold-verify/VERIFY.md`). This batch fixes all three
at the root, re-renders only the affected segments, rejoins, and
re-verifies. **Nothing is sealed by this batch** (see the post-seal
correction disclosure at the end).

## Defect 1 — the EndCard played over the closing narration

### Diagnosis

The sealed shotlist bound cues E9_105–E9_108 (the last four
sentences, 552.161–565.92) to the single EndCard shot E9_51, which
therefore appeared at 552.167 s while narration ran to 565.461 s:
13.29 s of closing narration over the static "NEXT" card. The root
cause is in the episode design data (`spec.py`): the design note
rationalised the binding ("105-108 ride the EndCard (the closing
lines are the sign-off)").

One correction to the fix brief's premise, from E8's sealed packet:
E8 did **not** use a "narration first, silent EndCard after"
construction. E8's EndCard (E8_66, 611.567–616.767, 5.2 s) binds its
final cue, and E8's ASR shows that sentence spoken across the card.
E9's construction was the same shape at a worse scale (four
sentences, not one). The format doc does not declare the EndCard
silent or narrated; the defect is the scale, and the fix below
adopts the silent-hold form on its own merits.

A silent EndCard was, however, **unrepresentable** in the v2.6
validator: its narration-coverage block required every shot to
declare at least one known cue, a single-cue shot to lie inside its
cue's span, and merged shots to span their cues exactly — so the
timeline was hard-capped at the last cue's span end and no shot
could exist after it. (The remaining alternative, splitting the
final cue so the card carries its tail, yields a 0.42 s card that
fails the EndCard's own D6 window rule: the 8-word title needs a
≥3.2 s hold.)

### Fix

1. **Validator amendment (disclosed, minimal).** The worktree
   toolchain copy of `validate_shotlist.py` now exempts a shot from
   the unknown-cue violation only when it is the **last** shot, its
   template is **EndCard**, and it declares **no cues**. Every other
   check still binds it (timeline contiguity, duration, ≤1 EndCard,
   last position, D6 window/hold, static-first), and every cue must
   still be covered by the narrated shots. The amendment lives only
   on `task/e9-topic` (which already carries the disclosed D6 reader
   cherry-pick `aa4adbd`); it is flagged here for the coordinator /
   v2.7 to adopt or revert on main. Regression evidence: the
   toolchain's negative suites (`negative_tests.py`,
   `contracts_negative_tests.py`, `validator_fuzz_negative_tests.py`,
   `gate_negative_tests.py`) all PASS with the amendment, and two
   targeted mutations of the new shotlist still FAIL — a cue-less
   mid-timeline shot, and a cue-less EndCard moved out of last
   position.
2. **Tail restructure.** The closing passage is now two words-mode
   KineticStatements, split at the cue 107/108 boundary because the
   format's statement limits (40 words / 220 chars) cannot carry
   all four sentences in one shot (42 words):
   - **E9_51** (cues 105–107, 37 words) over the Public Papers
     printing of the August 15, 1971 address itself (new pool asset
     `nixon-address-ppp`, see defect 3's audit table) — the record
     the lines invoke; the page legibly prints "I have directed
     Secretary Connally to suspend temporarily the convertibility
     of the dollar into gold".
   - **E9_52** (cue 108) over the Fort Knox depository photograph
     (new pool asset `fort-knox-depository`) — "The window is
     still closed."
   - **E9_53** — the EndCard, unchanged card data, now silent:
     `narration: {"cue_ids": []}` (the field present per the
     template contract), starting at 565.9333 s — after the final
     spoken word (565.461) — with a 5.2 s hold mirroring E8's
     EndCard duration. New totals: **54 shots, 17,134 frames,
     571.1333 s**.
   Both statements' texts are pinned to the locked narration
   exactly (the builder's KSWT wrapper asserts the ASR derivation
   matches the pin token-for-token modulo the leading word each
   shot window cannot derive — see the ASR note).
3. **ASR source correction (same class as the word-order fix).**
   Six atoms in the closing passage carried the proven early-start
   defect (correct ends, starts up to ~1.3 s early); they had been
   harmless only because the EndCard derived nothing from them.
   They are corrected and repositioned in `voice/asr-words.json`
   (1,442 atoms, zero start-order inversions, ends untouched),
   recorded in `asr-correction-record-fix1.md` — three by the
   jumped-atom rule, and the three sentence-initial atoms ("No",
   and the two "The"s) by fresh-ASR measured onsets, where the rule
   would leave a zero-length sentence-break pause. New ASR sha256
   `6a3e9791…` (was `7e9226e2…`).

## Defect 2 — book title printed in lowercase (E9_23)

The words-mode statement derived its text from ASR and printed
"…in a book called gold and the dollar crisis"; the locked
narration prints "Gold and the Dollar Crisis". Fixed by pinning
E9_23's statement text to the locked tokens at identical reveal
times (the KSWF text-only mechanism, as E9_49). The frame-verified
still now reads "called Gold and the Dollar Crisis".

**Case-sensitive audit (new).** The coordinator's subsequence audit
is case-insensitive — the hole this defect escaped through. A
case-sensitive companion (`runtime/e9/wordorder-work/case_audit.py`)
aligned every statement/quote token against the locked narration:
14 candidate drifts on the sealed shotlist. Verdicts:

- **Real drifts, fixed (2 shots):** E9_23 (above); **E9_31b** — the
  ASR title-cased a job description the locked text lowercases
  ("the Treasury's Undersecretary for Monetary Affairs" → "…
  undersecretary for monetary affairs"), fixed with the same pin.
- **Not drifts (8 tokens in 7 shots):** E9_06, E9_13, E9_20 (×2),
  E9_31, E9_37, E9_41, E9_47 — the statement re-punctuates the
  narration's colons/semicolons into full stops (or merges two
  sentences with ", and"), so the flagged word is sentence-initial
  in the statement's own punctuation and correctly capitalised (or
  correctly lowercase after a merge). Read token-by-token against
  the cue texts; no change.
- The 3 alignment non-matches (E9_07 "44", E9_15 "at", E9_45
  "$42.22") are digit/money/cross-shot artefacts of the greedy
  aligner, each already verified clean by the coordinator's
  subsequence audit.

After the fixes: the subsequence audit re-run on the new shotlist
is **CLEAN** (42 texts, 0 flags), and the case audit's remaining
flags are exactly the adjudicated non-drifts above — no new drift,
and E9_51/E9_52 (pinned texts) are clean by construction.

## Defect 3 — document/line mismatch sweep and fixes

Standard (from the coordinator's E9_14 verdict): a legible document
whose printed content concerns a different event/subject than its
spoken line is a MISMATCH (a "texture"/band_none marking does not
cure legibility); statistical table pages are texture whose subject
family and period must be compatible with the line; named
instruments (proclamations, orders, statutes, covers) must match
their line's subject. Every shot whose asset is a legible document,
table or chart was compared against its bound line (pool
`identity_as_read` + the asset itself):

| shot | asset (printed content) | bound line | verdict |
|---|---|---|---|
| E9_05 | fr-15728 — EO 11615 p.2, §§3–5 Cost of Living Council (legible) | the question passage (cues 007–009) | **MISMATCH** (allegation ~00:34 CONFIRMED) |
| E9_06 | BMS Table 15.1 liabilities | "whose money / who held the dollars" | FIT |
| E9_08 | BMS Table 14.1 gold stock (DocPage) | the Bretton Woods rules lines | FIT |
| E9_10 | BMS Table 14.2 flows 1969–70, own caption (DocPage) | "Follow one dollar out of the country…" | FIT — **allegation ~01:50 NOT sustained**: no 1949 line plays over it (the 1949 material is E9_09's chart, ending 110.8 s; the reviewer's timestamp straddles the cut) |
| E9_11 | BMS monthly gold stock, real band (DocPage) | the claim-ticket line | FIT |
| E9_13 | BMS Table 15.1 1949–66 | the defences / Oct 1960 spike lines | FIT |
| E9_14 | proc4074 — Proclamation 4074 (legible, Aug 1971 surcharge) | London Gold Pool, Nov 1961 (cue 038) | **MISMATCH** (coordinator-confirmed) |
| E9_15 | fr-subpart — Proc 4074 p.2, duty scope (legible) | "The pool held for six years. In March 1968, it collapsed…" | **MISMATCH** (found by this sweep, same class as E9_14) |
| E9_18 | BMS Table 14.3 gold reserves 1945–70 under a NumberCard | the 3.35× claims-per-gold ratio (cue 047) | FIT — **allegation ~03:34 NOT sustained**: the table is 1945–70, not 1947–56, and it is the ratio's own denominator (gold reserves) |
| E9_20 | BMS Table 15.3 claims | "the claims had simply outgrown it" | FIT |
| E9_21 | BMS Table 14.1 1951–62 | the Triffin introduction | FIT |
| E9_23 | BMS Table 15.3 cont. | the Triffin book line | FIT (the book's own subject) |
| E9_25 | BMS Table 14.2 notes page | the Triffin quote | FIT |
| E9_26 | BMS Table 14.3 texture | the warning-sat lines | FIT |
| E9_27 | BMS Table 14.2 by-country 1957–68 | "The end came in stages… the Bundesbank let the mark float" | FIT (texture class: statistical table, no legible event narrative, subject family = the gold drain) — **allegation ~05:02 NOT sustained**; the asset nevertheless moves to E9_14 (below), so this shot is re-backed |
| E9_28 | BMS Table 15.4 by-country | the UK/France/Germany/Switzerland conversion lines | FIT (its rows name those countries) |
| E9_29 | BMS Table 14.2 cont. (1968–70 quarters) | the swap-lines line | FIT |
| E9_30 | BMS Table 15.3 texture | the swap-lines figure | FIT |
| E9_31 | FR Part III cover | the Camp David lines | FIT (masthead class — the episode's own two instruments) |
| E9_31b | BMS p.915 texture | the Camp David names line | FIT |
| E9_33 | EO 11615 signature page | the line naming it | FIT |
| E9_34 | Proc 4074 p.3 (DocPage) | the line naming it | FIT |
| E9_37 | BMS Table 15.3 cont. | the ledger introduction | FIT |
| E9_40 | EO 11615 p.1, real band (DocPage) | cue 086, describing it exactly | FIT |
| E9_42 | FR issue highlights cover | the broken-promise lines | FIT (the instruments' own issue) |
| E9_45 | 31 U.S.C. §5117 p.1 | the $42.22 line | FIT |
| E9_46 | BMS Table 15.3 cont. under a NumberCard | the London gold figure | FIT |
| E9_47 | 31 U.S.C. §5117 p.2 | the statute lines | FIT |

All 46 sealed pool assets were in use — no unused spares existed.

### Fixes (every swap named, with its identity audit)

- **E9_05 ← `nara-vault-bars`** (new, photograph): "Photograph of a
  vault with gold bars — NARA 296609", B&W 3000×2336, **public
  domain** (US Government / National Archives). Read before use: a
  vault room walled floor-to-ceiling with stacked gold bars,
  workbenches in front; no legible text. Fits the question passage —
  the gold behind the promise the question asks about.
- **E9_14 ← `bms-gold-flows`** (moved from E9_27): BMS Table 14.2,
  annual net gold sales by country **1957–1968** — the London Gold
  Pool's own sales record for exactly the Pool years its line
  states. Its pool `narration_line` is updated to cue E9_038's line.
- **E9_15 ← `bmsq-gold-flows-q`** (new, document): BMS Table 14.2,
  printed p. 910 — **quarterly** net gold sales by country
  **1965–1967**, rendered from the local BMS PDF at the pool's spec
  (1152×1540), public domain (Federal Reserve / FRASER). Read
  before use: the Pool's last full years in its own record,
  including the −953 total of 1967 Q4, the final crisis quarter
  before the March 1968 collapse the line states.
- **E9_27 ← `bundesbank-hq`** (new, photograph): Wikimedia Commons
  "DeutscheBundesbank-EU-DfdB.jpg", 800×525, **CC BY-SA 3.0, author
  Kandschwar** (licence verified in the file's extmetadata).
  Read before use: the Deutsche Bundesbank headquarters facade in
  Frankfurt, German and EU flags flying — the institution the line
  names ("the Bundesbank let the mark float"). The audit records
  what the photo shows (the modern headquarters); it does not claim
  a 1971 view.
- **E9_51 ← `nixon-address-ppp`** (new, document): Public Papers of
  the Presidents (Nixon, 1971), printed pp. 887–888, rendered from
  the FRASER document PDF at 150 dpi (1280×1650), **public domain**
  (US Government Printing Office). Read before use: the August 15,
  1971 Address to the Nation as printed, legibly including "I have
  directed Secretary Connally to suspend temporarily the
  convertibility of the dollar into gold or other reserve assets" —
  the record, and the word, the lines invoke.
- **E9_52 ← `fort-knox-depository`** (new, photograph): Wikimedia
  Commons "FortKnoxGoldVault.jpg", 882×574, **public domain**.
  Read before use: the United States Bullion Depository at Fort
  Knox across a winter field behind its perimeter fence; no legible
  text.

Rejected candidates (read and refused): a 19th-century safe-door
engraving (period-wrong), a linen Fort Knox postcard with a printed
caption border, and a CGI gold-bars render (clashes with the
archival grade). The displaced assets (fr-15728, proc4074,
fr-subpart) become unused and stay in the pool; the asset-binding
audit fires only for used assets.

## Change ledger

| artifact | before (sealed) | after (fix1, final) |
|---|---|---|
| shotlist.json | `40963508…` (52 shots) | `d997c73b…` (54 shots) |
| pool.json | `4a925882…` | `1f39bdf4…` |
| manifest.json | `715af367…` (308 elements) | `c62a1916…` (320 elements) |
| voice/asr-words.json | `7e9226e2…` | `6a3e9791…` |
| cues.json | `b164741e…` | unchanged |
| preflight record | `2ce1ba7a…` (sealed) | NEW `preflight-record-fix1.json`, `523da608…` |

Shot-level diff against the sealed shotlist: 45 shots byte-identical;
changed = E9_05, E9_14, E9_15, E9_27 (asset swaps only), E9_07,
E9_23, E9_31b (statement text only), E9_51 (template + asset +
window); added = E9_52, E9_53.

Two data states were rendered from, disclosed in full: **fix1a**
(shotlist `e125d40c…`, manifest `d19b29a1…`, record `0b46e4d8…`)
carried defects 1–3 and the E9_25/triage verification; the triage
extension (item 4: E9_07 + E9_31b final-token fidelity) produced
the final state above. The parsed diff between the two states is
exactly those two shots' final tokens, so SegB/SegC/SegF rendered
from fix1a are byte-identical in data to the final state and are
used as rendered; SegA and SegD were re-rendered from the final
state (fix1b dispatch, below).

Gates on the final data — **all PASS**: validator (54 shots, 108
cues exactly once, 48 unique assets, D6 holds), word_sync (486 words
in 19 words-mode shots), window_gates (plate_lead, text_hold,
band_draw, count_window, first_reveal), still_preflight **ALL
LAYERS** (validator, layout, geometry, word_sync, window_gates,
stills pack; 54 probes bound; asset-mix flat backing **37.6%** of
runtime, under the 40% cap, improved from 39.233%). Stills for the
11 changed/new shots were re-rendered locally from the prepped
pilot; the 43 unchanged shots' stills carry over (their data is
byte-identical).

## Additional cold-review claim — E9_25 quote line "stuck dark" (ChatGPT web)

Claim: at ~290 s (04:50), the second line of the Triffin quote's
second sentence — "by the imminent threat to the once mighty U.S.
dollar." (E9_25, groups-mode statement over the BMS Table 14.2
footnotes page) — renders "extremely dark and nearly disappears,"
as if stuck in an unfinished opacity state.

**Verdict: REFUTED — a mid-reveal sample.** Verified on the pre-fix
`e9-full.mp4` (`f2d7d4a2…`): frames extracted by frame number every
0.2 s across the line's full window (frames 8685–8811, t = 289.50–
293.70 s; evidence `runtime/e9/full/claim-e925/`). The line's group
onset is 289.97 s (shot-frame 89) with the designed 0.85 s group
reveal. Glyph brightness (99.5th-percentile luminance inside the
line's manifest bbox, vs group 1's identical styling):

| t (s) | group 2 glyph | reading |
|---|---|---|
| 289.50–289.70 | — (bare document, no plate yet) | group not started |
| 289.90 | 104 | plate fading in |
| 290.10 | 157 | text mid-reveal — the reviewer's sample point |
| 290.30 | **235** | full brightness reached |
| 290.30–293.50 | **235**, unchanged | holds for 3.2 s |
| 293.70 | 202 (both lines together) | the shot's designed fade-out |

235 is exactly group 1's fully-revealed glyph brightness at every
sample. The line reaches full legibility 0.33 s after onset and
holds it; the reviewer paused at 290.0–290.1 s, inside the reveal's
first fifth. Frames f04 (290.10 s, visibly half-faded) and f11
(291.50 s, both lines at full cream) were read directly and match
the measurements. No defect #4; E9_25's data is untouched by this
batch.

## AI Studio cold-review triage (Gemini 4 Neon, 2026-11-25)

Nine further items from the Google AI Studio review of the same
pre-fix file, each verified against `e9-full.mp4` (`f2d7d4a2…`),
the sealed packet data, or both. Evidence frames:
`runtime/e9/full/triage/`. Verdicts:

**1. Voice joins at 01:50 / 04:03 / 06:38 — CONFIRMED as piece
seams; loudness measured; no voice change made (coordinator's
call).** The five TTS pieces (packet `tts-journal.jsonl`, all main
takes on key A except P3, whose assembled take is repair1) join at
110.64 s, 243.20 s, 398.68 s and 478.44 s in the master. The three
flagged times coincide with the first three seams to within
0.7 s. Per-piece integrated loudness (ffmpeg loudnorm analysis of
`voice/parts/P*.wav` as assembled): P1 −18.7 LUFS, P2 −19.5,
P3 −19.8, P4 −18.6, P5 −18.2 (true peaks −1.3/−1.3/−1.3/−1.0/−1.2
dBTP). The steps at the flagged seams are −0.8, −0.3 and +1.2 dB;
the full spread across pieces is 1.6 dB. Whether the perceived
change of person at the seams is acceptable is the coordinator's
verdict — per instructions, no voice re-render was attempted and
no sealed text was reopened.

**2. Treasury photo reuse (~03:39 vs ~08:53) — REFUTED.** Two
different photographs of the same building. E9_19 (frame at
224 s) shows the 1976 north-front portico view
(`treasury-se-1976`, credit on screen "…1976"), card "$4,500M".
E9_48 (frame at 538 s) shows the southeast-corner view
(`treasury-se-1`) — two wings at an angle, flagpole at left — card
"$42.22". Source files differ (sha256 `a34a88f9…` vs `9646ccc4…`;
16×16 average-hash Hamming distance 137/256). No image repeats.

**3. Highlight over blank paper, 02:03–02:07 (E9_11) — partially
sustained descriptively; NOT a new defect.** Frames at 123/125/127 s
confirm the band's lower strip lies on the blank margin below the
table's footnotes. But the band is the sealed, designed geometry
(shot data: page x 0.123–0.925, y 0.149–0.840) bounding the whole
Table 14.1 monthly block — roughly 70% of it covers the spoken
exhibit (the 1963–1970 gold-stock columns and their footnotes),
and it draws on across the line per `bandWindow`. This exact band
was frame-verified at scene stage and is the subject of
adjudication ADJ-E9-D11 (the §D proof cannot measure a band taller
than the frame at the pan's zoom). "Covering nothing" overstates
it; tightening the band's bottom edge to the footnote block is a
v2.7 candidate, not a fix made here.

**4. Dangling comma, ~06:00 (E9_31b) — CONFIRMED, and fixed in
this batch.** The sealed statement ended "…the Treasury's
Undersecretary for Monetary Affairs," — an ASR comma where locked
cue E9_071 closes with a period ("…undersecretary for monetary
affairs."). The words matched the narration; the closing
punctuation did not, and the shot cuts away on the comma. Root
cause = the same ASR-derivation class as Defect 2: display
punctuation came from ASR prosody, not the locked text. The batch
had already fixed this shot's case; the triage extension now pins
the final token to the locked period. A scan of every
statement/quote text for the same class found exactly one more:
**E9_07**, whose statement closed cue E9_016 inside the shot yet
ended "…and the World Bank," (locked: "World Bank."). Also fixed
(final token only; the designed digit forms "44"/"730" are pinned
unchanged). The only remaining trailing continuation mark in the
episode is E9_49's colon, which is the locked text's own split
point before E9_50's QuoteCard — as designed. Both fixed shots sit
in segments already open in this batch (SegA, SegD), which were
re-rendered from the corrected data (fix1b, below); all gates
re-passed and the subsequence audit is CLEAN on the final shotlist
(42 texts, 0 flags).

**5. EO 11615 hold, 07:15–07:43 (E9_40) — NOT a mismatch.** The
shot is one DocPage ([434.9, 464.1), 29.2 s) bound to cues
E9_085–089. Its first two cues are the order's own subject ("Who
bore the cost: everyone who worked for an American wage." / "The
order Nixon signed that Sunday froze every wage, price and rent
in America for ninety days." — EO 11615 is that order; FIT).
Cues E9_087–089 (444.7–464.1, ~19 s) turn to the Ledger's
unpriceable counterfactual while the exhibit stays on screen —
the format's designed document hold, and this shot's band is
already adjudicated (ADJ-E9-D40). The document never asserts a
different subject; hold length is a settled format element.
Reported for the coordinator's call; no change (SegE is not part
of this batch in any case).

**6. FR page furniture, ~07:52–08:03 (E9_42) — legibility
CONFIRMED; NOT an identity mismatch.** The frame at 477 s reads
exactly what the reviewer read: "HAWAIIAN PAPAYAS—USDA
determination of parity prices" and "COTTON—USDA regulations on
set-aside program of upland cotton" are legible in the render, as
are the issue's other highlight entries. But the page is the
correct document — the August 17, 1971 Federal Register issue
cover (36 FR 15507) whose own headline entries are the episode's
two instruments ("DUTY FOR BALANCE OF PAYMENTS—Presidential
proclamation … 15724" = Proclamation 4074; "PRICES, RENTS, WAGES
AND SALARIES … 15727" = EO 11615, partly under the statement
plate). The papayas/cotton lines are the same issue's own
table-of-contents furniture, not a different document or event;
the bound line is a Ledger summation that makes no claim about
the page. A tighter crop is available as a taste call for the
coordinator; no change made.

**7. Era fit — four sub-items, none sustained as a defect.**
(a) *U.S. Code pages, 08:20–08:36 (E9_45, `usc5117-2`)*: the
frame at 508 s shows §5118 "Gold clauses and consent to sue" with
Historical and Revision Notes citing the 1934/1935 source
statutes; one modern trace is legible — "10, 1997, 111 Stat.
1318" in the notes. The reviewer's "American Eagle Silver
Bullion Program" text does **not** appear on the page as
rendered (not sustained). The page is a current-edition printing
of the very statute family the Echo section is about (31 U.S.C.
§5117, gold certificates; the statute that still writes $42.22) —
a living document whose only form is a modern edition; subject
FIT. (b) *Washington aerial, ~06:26–06:34 (E9_35, `white-house`)*:
the pool identity and the on-screen credit both date the photo
**1911**, not 1931 (reviewer's year wrong). It is a NumberCard
backdrop ("$92B — foreign aid, Nixon's own figure") over a
Washington aerial whose date is disclosed in its own credit; it
does not purport to depict the 1971 speech. (c) *Vault door,
~03:05–03:17 (E9_16, `vault`)*: a modern Carol M. Highsmith
photograph (LOC, public domain) of a classic riveted circular
vault door — the depicted object is era-generic, no legible text,
no modern fittings read as content; NumberCard backdrop for the
swap-lines line. (d) *State/War/Navy Building and Philadelphia
Mint, 06:44–07:14 (E9_38/E9_39)*: both are honestly credited
antique photographs used as Ledger NumberCard backdrops. Neither
asserts the line's subject: E9_38's card ("$0.6B of uncovered
claims") plays over the seat of U.S. foreign policy for the
"foreign governments and central banks" line, and E9_39's Mint —
a Treasury bureau — backs "Who profited: first, the United
States Treasury" ("$10.2B of gold kept"), which is subject-apt.
Backdrop-class photos are judged on subject fit, and both fit;
no change (both shots are in SegE regardless).

**8. Number formats — all three as designed; displays match the
locked shot data exactly.** E9_19: value text "$4,500M", count
0→4500 (frame-verified at 224 s: "$4,500M — owed in foreign
currency — Federal Reserve and Treasury"); the narration's "four
and a half billion" is the same quantity in the card's compact
unit style. E9_29: "$2,200M", count 0→2200, label "the swap
lines". E9_46: "$43.9", count 0→43.9, label "London gold". No
mismatch between display and data in any of the three.

**9. Spelling — CLEAN; one text_lock proofing note.** Locked
narration: "advisers" ×2, "defences" ×1, "advisors" ×0,
"defenses" ×0. On-screen texts print "advisers" (E9_04 title,
E9_31 statement) and "defences" (E9_13, matching the sealed
narration verbatim). No on-screen "advisors" exists — no fidelity
mismatch. "The defences had already begun." is British spelling
inside the sealed narration prose (not a quote): recorded here
as a proofing catch for the v2.7 text_lock proofing pass; per
instructions nothing was changed for it.

## Re-render

Same GitHub Actions chunked route as the full render
(`render.yml`, ref `task/e9-topic`), segments containing changed
shots only; SegE (no changed shots) is the sealed full-render
segment, reused untouched.

- **fix1a dispatch** — prerelease `render-inputs-e9-fix1-20261125`,
  inputs zip sha256 `5d00efb1…` (shotlist `e125d40c…`), segments
  SegA, SegB, SegC, SegD, SegF: **run 45589659028**. All 19 chunk
  jobs succeeded. The join job's check_render reported exactly one
  blocking line — `D:E9_11:highlight: FAIL — highlight proof
  E9_11: no surround strips available at frame 916` — the known
  ADJ-E9-D11 measurement limitation (band taller than the frame at
  the pan's zoom; the band itself was frame-verified for triage
  item 3 above). SegE is absent from that join, so ADJ-E9-D40's
  line does not appear there. Segments were preserved and
  downloaded regardless of the gate line, per the workflow's
  design. Join log: `runtime/e9/full/fix1-join-log.txt`.
- **fix1b dispatch** (triage item 4 extension: E9_07 + E9_31b
  final tokens) — prerelease `render-inputs-e9-fix1b-20261125`,
  inputs zip sha256 `51a9dba4…` (final shotlist `d997c73b…`),
  segments SegA, SegD only: **run 45600648492**, conclusion
  **success** (its partial join contains neither §D-adjudicated
  shot; the only gate outcome recorded is the determinism
  spot-check NOT_APPLICABLE note, as in fix1a).

Final segment set (`runtime/e9/full/segments-fix1/`), frame counts
verified by `ffprobe -count_frames`:

| segment | frames | sha256 (16) | source |
|---|---|---|---|
| SegA | 2921 | `60f5d5a0ff8d8ba2` | fix1b run 45600648492 |
| SegB | 2642 | `e7d49bd00b0fe1d6` | fix1a run 45589659028 |
| SegC | 2836 | `f894393968e90278` | fix1a run 45589659028 |
| SegD | 2983 | `e06f2c66fc7fbb69` | fix1b run 45600648492 |
| SegE | 2779 | `9c2e6f24563179d4` | sealed full render (unchanged) |
| SegF | 2973 | `dbdc517d65aaa7b3` | fix1a run 45589659028 |
| **total** | **17134** | | |

Audio rejoined with `build_audio_e9_full_fix1.py` — the stock
recipe unchanged (bed self-leveling, one constant solved gain,
one-bus loudnorm, REL −13.83 target); the only variant is that
each segment's narration/bed slice is zero-padded to the full
segment length instead of truncated, so the new 5.2 s EndCard
hold plays bed alone over narration silence, sample-aligned. The
build's internal fail-closed verification passed: LUFS −14.8,
TP −1.44, REL on the final file −13.67 (delta 0.16 vs approved).

**Deliverable: `runtime/e9/full/e9-full-v2.mp4`**
sha256 `ce8c0eba34ee5916c0e6715487fa47ef68236158007c78157d2784d5b91ad74b`,
571.133 s, 17,134 frames, 1920×1080.

## Verification on e9-full-v2.mp4

- **final_gates: PASS** — frames 17134/17134, video duration
  571.13 s, audio duration 571.13 s, silence events 0, black
  events 0, LUFS −14.8, TP −1.44.
- **small_speaker: PASS** — approved-ratio REL −13.67 dB
  (approved −13.83 ± 1.5), measured on stems concatenated with
  the concat filter and padded to the full mix length. (A first
  attempt with `concat:` protocol copies and the unpadded SegF
  narration stem measured a spurious −18.39 and FAILed; that was
  a harness artefact — the SegF narration stem on disk ends at
  the master narration end, 5.2 s before the segment does, which
  is precisely the designed EndCard silence. With aligned stems
  the check passes and matches the audio build's own REL
  measurement to 0.01 dB.)
- **check_render (runner, fix1a join)**: one blocking line,
  `D:E9_11:highlight` FAIL — the ADJ-E9-D11 measurement
  limitation, quoted verbatim in the re-render section above.
- **check_render (local, on the joined v2 file)**: attempted;
  the process was killed by SIGTERM after 3,278 s of CPU before
  flushing any output (empty log, no outcomes file) — an
  environment limit on long background processes in this VM, not
  a render result. Rather than re-run blind, the check_render
  evidence for the v2 data state stands on the two runner joins,
  which together cover every frame of the final file on its
  final data: the fix1b join re-ran check_render over SegA+SegD
  (the only segments whose data changed after fix1a) with **zero
  FAIL lines**; the fix1a join covered SegB/SegC/SegF on data
  byte-identical to final, with the single adjudicated
  D:E9_11 line above; SegE is the sealed segment whose
  check_render record is the original full render's (sections
  A–C/E–J PASS; §D FAIL only on ADJ-E9-D40, artifact-bound to
  the scene artifacts). Net: across all check_render runs on
  this data, the only FAIL line is the pre-adjudicated
  D:E9_11 highlight-proof measurement limitation.
- **Spot frames** (`runtime/e9/full/fix1-spotframes/`, final
  probe frame of every changed/new shot, extracted by frame
  number from e9-full-v2.mp4) — all PASS:
  - E9_05 — question passage over the NARA gold-vault photo
    (NARA 296609); no EO 11615 anywhere in the shot.
  - E9_07 — statement closes "…and the World Bank." (locked
    period) over the Morgenthau Bretton Woods photo.
  - E9_14 — the November 1961 London Gold Pool statement over
    BMS Table 14.2 annual by-country flows (UK rows visible);
    Proclamation 4074 gone.
  - E9_15 — the Pool-collapse statement over the Table 14.2
    quarterly page (1965–1967; the −863 total at frame right).
  - E9_23 — "called Gold and the Dollar Crisis" in locked title
    case.
  - E9_27 — the May 1971 Bundesbank line over the Bundesbank's
    own Frankfurt headquarters (CC BY-SA 3.0 credit on screen).
  - E9_31b — "…the Treasury's undersecretary for monetary
    affairs." — lowercase, closing period, no dangling comma.
  - E9_51 — the full closing passage (cues 105–107) over the
    Public Papers page of the August 15, 1971 address, frosted
    plates, text pinned to the locked narration.
  - E9_52 — "The window is still closed." over the Fort Knox
    Bullion Depository photo.
  - E9_53 — the EndCard alone: "NEXT — WHAT DID ROOSEVELT DO TO
    GOLD IN 1933?", starting at 565.933 s, after the final spoken
    word; 5.2 s silent hold (bed only).

## POST-SEAL CORRECTION disclosure

The scene_sample stage was **sealed on 2026-11-25 on the pre-fix
shotlist** (`40963508…`, state digest `1fe7ee98…`). Nothing in
this batch edits any sealed record: the sealed shotlist, pool,
manifest, preflight record and adjudication register stand as
history. This report, `asr-correction-record-fix1.md` and
`preflight-record-fix1.json` are new files that disclose the
corrections, and the corrected data state (shotlist `d997c73b…`)
**supersedes the sealed shotlist for production**: the full
render of record for E9 is `e9-full-v2.mp4` (`ce8c0eba…`), not
the pre-fix `e9-full.mp4` (`f2d7d4a2…`). The full_render stage
record, when the coordinator seals it, should bind the v2 file
and cite this report. One toolchain change travels with this
batch and is flagged for the coordinator/v2.7 to adopt or revert
on main: the worktree copy of `validate_shotlist.py` exempts a
cue-less final EndCard from the unknown-cue violation (all other
checks intact; the four validator negative-test suites pass, and
two targeted mutations of the new shotlist still fail).
