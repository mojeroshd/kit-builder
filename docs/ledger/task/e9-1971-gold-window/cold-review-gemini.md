# E9 Cold Review — Gemini Web Route (sound + vision)

- **Route:** Gemini web (mandatory sound+vision route), account kokojamboooai@gmail.com
- **Date:** 2026-11-24
- **Reviewed file:** `runtime/e9/frozen/audio-samples/e9-samples.mp4`
- **File SHA-256:** `d89242da13148d11dcb93b9f95612e0dd506543f3cfe110f8beb71fefdc8c5d2`
- **Conversation:** https://gemini.google.com/app/ace8ed4a82c1d3bd
- **Review conditions:** Gemini viewed a transcoded copy and samples at ~1 fps. All findings below were frame/data-verified against the full-resolution stills (156-still review set), the shotlist, the manifest and the asset pool; shots were located by content, not by the review's timestamps.
- **Sound:** The sound+vision route raised **no sound defect** and praised the narration's clarity. The mix stands on the machine checks: LUFS −14.8 (final_gates PASS), small-speaker REL −13.81 dB (PASS).

---

## Verified findings

### 1. Camp David photo (E9_04) — dark block bottom-right; caption "in seret"
**Verdict: REJECTED (both parts).**

- (a) The dark rectangle at the bottom-right of the rendered frame is the PhotoCard's own designed title plate ("CAMP DAVID / Fifteen advisers — in secret, August 1971"), not an artifact in the photograph. In the source crop (WHPO-7020 frame 17A, `runtime/e9/photos/whpo-7020-17a-group-portrait-crop.jpg`) the same corner holds original photograph content — a seated adviser in light trousers, his chair and the window frames. No anomalous block exists in the photo itself.
- (b) The caption as rendered reads **"in secret"**. Frame-verified at full resolution in the held still (`stills/E9_04__final.png`): "Fifteen advisers — in secret, August 1971", character-identical to the shotlist subline for E9_04 and consistent with the locked narration (cue E9_005: "It had been drafted in secret that weekend at Camp David, where fifteen advisers had gathered on Friday."). "in seret" is a misread of the italic subline in the low-resolution transcode.

### 2. The crossing chart (E9_12, SlopeChart) — 1961 crossover invisible, no axis
**Verdict: ACCEPTED — the finding is factually accurate.**

- The chart's data spec carries exactly **two points per series**: GOLD $24.6B (1949) → $11.1B (1970); DOLLAR CLAIMS $6.9B (1949) → $47.0B (1970). The completed frame (frame-verified, `stills/E9_12__final.png`) draws the two series as straight lines between the 1949 and 1970 columns, with endpoint value labels and a source line — **no time axis, no scale, and no marker at the crossing**.
- The lines do cross on screen, so the chart shows *that* claims pass gold. It cannot show *when*. Read as straight-line interpolation, the crossing sits at fraction 17.7 / 53.6 ≈ 0.33 of the span — about **1956**, not 1961.
- The narration over this shot names the date: cue E9_034, "By 1961, foreign holdings of dollars were larger than the entire American gold stock." The transcribed annual data (`hero-chart-data.csv`, BMS Tables 14.1/15.1) backs the narration: total claims first exceed the gold stock at Dec 1960 ($21,027M vs $17,804M; at Dec 1959 claims were still just under, $19,428M vs $19,507M).
- Conclusion: the drawn chart does **not** show the crossing where the narration places it (~1960/61). The endpoint values are the real transcribed values; the straight-line path between them is not the real path. This is the one Gemini finding that stands as a genuine chart/narration mismatch.

### 3. E9_16 counter — counts up $3.3B → $10.2B, reads as gold increasing
**Verdict: REJECTED.**

- The shot spec (NumberCard E9_16) has a single value, "$10.2B", with count anchors **0 at 9.708 s → 10.2 at 11.008 s**. There is no $3.3B figure anywhere in the shot's spec, and no earlier gold count is shown or implied as a starting value — the count starts from zero.
- $10.2B is the story's real figure: the Federal Reserve's own count in the week the window closed (Katz memo gold stock $10,229M). It is also the only figure the narration speaks over the count — cue E9_042 "Now read the Federal Reserve's own count, taken in the week the window closed." and cue E9_043 "Gold in the vault: ten point two billion dollars."
- The "$3.3B" is a mid-count frame caught by ~1 fps sampling of the 1.3 s count (the sweep passes through ~$3.3B on its way from 0), not a designed from-value. The held final frame is frame-verified (`stills/E9_16__final.png`): "$10.2B" with the label "the Fed's gold count" in full.

### 4. Building photo reuse — State, War and Navy Building photo reused at the $34.3B shot
**Verdict: REJECTED.**

- The $34.3B shot is E9_38 (NumberCard, "$34.3B — of uncovered claims"), backed by `state-dept.jpg` (credit: "The State, War and Navy Building, Washington, D.C. — Library of Congress"). `state-dept.jpg` is used by **E9_38 only**.
- The asset pool holds 46 entries and 46 distinct files; every file backs exactly one shot, and a byte-hash pass over the pool source files finds no duplicates — the same image never appears twice under two names either.
- Every building-photo shot uses a different file: E9_04 `camp-david-whpo.jpg` · E9_12 `capitol-full.jpg` · E9_17 `fed-dedication.jpg` · E9_19 `treasury-se-1976.jpg` · E9_22 `fed-building.jpg` · E9_35 `white-house.jpg` · E9_38 `state-dept.jpg` · E9_48 `treasury-se-1.jpg`. (E9_19 and E9_48 both depict the Treasury Building but are different photographs.) This matches the rebuild audit: 46 assets, 0 duplicates.

### 5. Triffin quote — no speaker/source named on screen
**Verdict: ACCEPTED in the narrow on-screen sense — the finding is accurate, with the narration mitigation recorded.**

- The quoted sentence ("Its necessity and urgency are further highlighted today by the imminent threat to the once mighty U.S. dollar.") is the second half of Robert Triffin's November 1960 quote. It is carried on E9_25 (KineticStatement), immediately after E9_24 (QuoteCard) carries the quote's first sentence; both shots sit under the single narration cue E9_059.
- **Neither shot spec carries an attribution element.** Frame-verified: E9_24's final frame shows the quote text alone; E9_25's final frame shows the quote with only the document source credit ("Federal Reserve, Banking and Monetary Statistics 1941–1970, Table 14.2 (FRASER)"). No speaker is named anywhere on screen for this quote.
- Contrast within the same episode: the other QuoteCards do carry attribution elements — E9_02 "PRESIDENT NIXON — AUGUST 15, 1971" (reveals 1.2 s, just after the quote's 0.3 s), E9_44 "PRESIDENT NIXON — DECEMBER 1971" (1.2 s), E9_50 "ATTRIBUTED TO JOHN CONNALLY — ROME, 1971" (0.9 s).
- Mitigation: the attribution is spoken in the same breath as the quote appears. Cue E9_059 opens "In November 1960, he wrote: …", and Triffin is named and introduced across the preceding lines (the section names him, his 1960 testimony and his book *Gold and the Dollar Crisis*, cues E9_053–E9_058). A viewer listening hears who is speaking; a viewer reading the screen alone does not.

---

## Remaining points — REJECTED on settled grounds

- **Static ledger tables / long holds:** shots hold for the spoken lines' reading time by design; the muted probe over the samples passed **17/17 MATCH** (`muted-probe-results.json`). **REJECTED.**
- **Rolling counters:** settled design — counters truly count and hold their final value; the counting behaviour itself is not a defect. **REJECTED.**
- **Quote-card style / repetition:** settled frozen-format template, applied uniformly. **REJECTED.**
- **Document body text as texture, highlights on the spoken lines:** settled design — document pages are shown as texture under the episode's own typography, with highlights drawn on the lines being spoken. **REJECTED.**
- **Nixon close-up grain:** the source is archival speech film, identity-audited; the grain is the source's, not a render defect. **REJECTED.**
- **End pacing:** the EndCard hold is verified at 13.61 s, inside the design. **REJECTED.**

## Route summary

| # | Point | Line |
|---|-------|------|
| 1 | Camp David dark block / "in seret" | REJECTED |
| 2 | Crossing chart: 1961 crossover not shown, no axis | ACCEPTED |
| 3 | E9_16 counter $3.3B → $10.2B | REJECTED |
| 4 | State, War and Navy Building photo reused | REJECTED |
| 5 | Triffin quote: no on-screen attribution | ACCEPTED (narration attribution noted) |
| — | Static tables / long holds | REJECTED (settled) |
| — | Rolling counters | REJECTED (settled) |
| — | Quote-card style / repetition | REJECTED (settled) |
| — | Document text as texture + spoken-line highlights | REJECTED (settled) |
| — | Nixon close-up grain | REJECTED (settled) |
| — | End pacing | REJECTED (settled) |
| — | Sound | No defect raised |

---

## Post-fix addendum (2026-11-25, library v2.6, data-only fixes)

Full record: `scene-postfix-v26-report.md`. New samples file sha256
`1fc761ff3a28a5ed3cb2db4f3a6d42504806e709d48a066648deb1fa0d1be972`.

- **Finding 5 (Triffin quote attribution) — FIXED.** E9_24 now
  carries the attribution element in the same pattern as
  E9_02/E9_44: **"ROBERT TRIFFIN — NOVEMBER 1960"** (claim C12),
  reveal [1.2, 1.8], 0.9 s after the quote's reveal start.
  Frame-verified at full resolution (`stills/E9_24__final.png`):
  the attribution renders in gold under the quote. E9_25 is
  unchanged. (E9_24 sits in no sample window; the still is the
  evidence.)
- **Finding 2 (crossing chart, E9_12) — NOT FIXED: blocked.** The
  finding itself stands. The remedy (plot the real yearly series)
  is not representable in the frozen v2.6 library: SlopeChart
  draws one straight segment between two columns by construction
  (layout.mjs `buildSlope`; templates.tsx draws only that
  geometry), LineChart is single-series and capped at 12 points,
  and no frozen template draws two multi-point series. This step
  was data-only, so E9_12's data is unchanged and the shot was
  not re-rendered. Options recorded in the postfix report:
  (a) a library build adding a series chart (template escape —
  شورا), (b) re-aim the slope columns to 1949→1960/61 (changes
  the endpoints/labels and drops the 1970 $47.0B endpoint),
  (c) accept the endpoints comparison with the date carried by
  the narration.

## Chart-fix attempt addendum (2026-11-25) — شورا amendment attempted, still NOT FIXED

شورا decided this finding on 2026-11-24 (record:
`runtime/repo-review/shora-20261124-e9-fixes.md`): option (b) as
amended by Duck.ai — endpoints **December 1959 → December 1960**
(gold $19.5B → $17.8B; claims $19.4B → $21.0B). The fix was
attempted data-only and **blocked at the manifest build**:
`MANIFEST FAIL: E9_12: SlopeChart before labels collide`. The
frozen layout refuses endpoints closer than a label height on
either side; the Dec 1959 values ($19.507B vs $19.428B) land
≈2.7% of the plot height apart. The attempt was fully reverted —
shotlist/manifest/samples hashes are unchanged from the postfix
record above. Full record: `scene-chartfix-v26-report.md`,
including the drawn-crossing year of every representable
two-point span (closest: 1957→1960 or 1958→1960, ≈1959.1).
Defect 3 remains OPEN pending the coordinator's next decision.

## Chart-fix addendum 2 (2026-11-25) — defect 3 FIXED (شورا round 2)

شورا round 2 (same record, `runtime/repo-review/shora-20261124-e9-fixes.md`)
decided the representable span closest to the truth: E9_12's endpoints
are now **December 1958 → December 1960** — GOLD $20.6B → $17.8B,
DOLLAR CLAIMS $16.8B → $21.0B (hero-chart-data.csv Decembers:
20582/16845 → 17804/21027, same one-decimal label convention; title
and series names unchanged). Applied data-only on v2.6: the shotlist
and manifest diffs prove ONLY E9_12's chart props changed (pool
byte-identical); only SampleE and the one SegB chunk containing
E9_12 were re-rendered (every other sample window byte-identical;
E9_12 is the only shot whose key still changed). The full checker
set re-ran on the new artifacts — ALL PASS (check_render
ADJUDICATED (2), exit 0, §J PASS; preflight record rewritten).
Frame-verified at full 1920×1080: claims start BELOW gold at 1958
($16.8B vs $20.6B, labels cleanly separated, no collision) and end
ABOVE gold at 1960 ($21.0B vs $17.8B); the lines cross in the later
part of the span — drawn crossing ≈1959, inside the true window's
edge (Dec 1959–Dec 1960) and consistent with cue E9_034's "By 1961".
New samples sha256 `50eb50a4…`. Full record:
`scene-chartfix2-v26-report.md`.

**Residual (recorded, accepted by شورا):** the chart shows the
crossing year correctly but cannot show December 1959's
near-equality (claims $19.4B vs gold $19.5B) — the frozen SlopeChart
fails closed on colliding endpoint labels; the staggered-label root
fix is queued as a tracked item in the v2.7 build scope. Defect 3 is
FIXED with this residual.

---

## Addendum 2026-11-25 — word-order defect class found in re-review triage (coordinator audit)

During triage of the focused cold re-review, the Gemini route's one
real catch was on E9_49: the rendered statement read "Connally's
mouth **F**rom Rome" (capital F, comma dropped) against the locked
narration "…mouth, from Rome that autumn: …". The coordinator's
follow-up audit of ALL on-screen statement texts against the locked
narration found a defect class the re-review itself had not seen
(the four shots below are in no sample window): in four
KineticStatements built from ASR word timings, one word is rotated
to the front of its word group, scrambling the on-screen sentence
while the spoken narration is correct —

- **E9_07:** "…the International Monetary Fund and **Bank, the
  World**" for "…and **the World Bank**."
- **E9_41:** "The men who **window. closed the** Nixon and
  Connally…" for "The men who **closed the window.** Nixon and
  Connally…"
- **E9_42:** "…everyone **had who** believed it…" for "…everyone
  **who had** believed it…"
- **E9_45:** "…was devalued **time a second** to $42.22…" for
  "…was devalued **a second time,** to $42.22…"
- **E9_49** (lesser facet, same audit): statement text drops the
  locked narration's comma and capitalises "From" — corrected to
  the locked text exactly ("mouth, from Rome that autumn:").

Root cause, fix state, the E1–E8 sweep and the open gate question
are recorded in `scene-wordorder-fix-report.md`. This class is the
reason a validator check binding statement/quote word ORDER to the
locked narration is on the v2.7 scope.
